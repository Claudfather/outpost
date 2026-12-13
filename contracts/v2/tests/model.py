"""Logical conformance oracle. All grants and verified subjects in these tests are synthetic."""

from collections import defaultdict
from copy import deepcopy
from dataclasses import dataclass
import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "v1" / "tests"))
import projections as predecessor  # noqa: E402 -- explicitly load the frozen edition


def load(name):
    return json.loads((ROOT / name).read_text())


SCHEMA = load("records.schema.json")
VALIDATOR = Draft202012Validator(SCHEMA, format_checker=FormatChecker())
UUID = VALIDATOR.evolve(schema=SCHEMA["$defs"]["uuid"])
POSITIVE = VALIDATOR.evolve(schema=SCHEMA["$defs"]["positive"])
TASK_OPERATIONS = Draft202012Validator(
    load("operations.schema.json"),
    registry=Registry().with_resource("records.schema.json", Resource.from_contents(SCHEMA)),
    format_checker=FormatChecker(),
)
FIELDS = {name: SCHEMA["$defs"][name]["required"] for name in SCHEMA["required"]}
TASK_KEY = ("outpost_id", "project_id", "task_id")


def key(row, fields):
    return tuple(row[field] for field in fields)


KEYS = dict(
    outposts=("outpost_id",),
    participants=("outpost_id", "instance_id"),
    projects=("outpost_id", "project_id"),
    principals=("outpost_id", "principal_id"),
    messages=("outpost_id", "message_id"),
    observations=("outpost_id", "observation_id"),
    tasks=TASK_KEY,
    transitions=(*TASK_KEY, "revision"),
    updates=("outpost_id", "update_id"),
)


def normalized(records):
    return {t: sorted(records[t], key=lambda row: key(row, KEYS[t])) for t in KEYS}


def translate(data, old, new):
    return [{(new if field == old else field): value for field, value in row.items()} for row in data]


def upgrade(old):
    predecessor.validate(old)
    records = deepcopy(old)
    for outpost in records["outposts"]:
        outpost.update(contract_major=2, projection_revision=1)
    records["messages"] = translate(records.pop("bottles"), "bottle_id", "message_id")
    for row in records["messages"]:
        row["actor_fingerprint"] = None
        row["authority_ref"] = None  # The predecessor never recorded a grant binding.
    records["observations"] = translate(records["observations"], "bottle_id", "message_id")
    records["principals"] = [
        dict(outpost_id=p["outpost_id"], principal_id=p["instance_id"], kind="assistant", fingerprint=None)
        for p in records["participants"]
    ]
    records.update(tasks=[], transitions=[], updates=[])
    return records


def conversation(records):
    # Reuse the predecessor's pair, cycle, scope, digest and pickup-evidence checks.
    old = {table: records[table] for table in ("participants", "projects")}
    old["outposts"] = [dict(o, contract_major=1, projection_revision=2) for o in records["outposts"]]
    old["bottles"] = translate(records["messages"], "message_id", "bottle_id")
    for row in old["bottles"]:
        del row["actor_fingerprint"]
        del row["authority_ref"]
    old["observations"] = translate(records["observations"], "message_id", "bottle_id")
    return old


@dataclass(frozen=True)
class State:
    revision: int = 0
    status: str = "unposted"
    claim: str | None = None
    holder: str | None = None
    held_claim: str | None = None
    closing_claim: str | None = None
    outcome: str | None = None
    closed_by: str | None = None
    result: str | None = None


class Unresolved(ValueError):
    pass


def reduce_task(task, history):
    state = State()
    used = set()
    for row in sorted(history, key=lambda r: r["revision"]):
        before, after = row["expected_revision"], row["revision"]
        if key(task, TASK_KEY) != key(row, TASK_KEY) or before != state.revision or after != before + 1:
            raise Unresolved("unresolved history")
        action, actor, claim = row["action"], row["actor_id"], row["claim_id"]
        if (action == "claim") != (row["claim_mode"] is not None):
            raise Unresolved("missing or unexpected claim mode")
        if (action == "reconcile") != (row["disposition"] is not None):
            raise Unresolved("missing or unexpected owner disposition")
        if row["result_ref"] is not None and action != "close":
            raise Unresolved("unexpected result")
        if action == "post" and before == 0 and claim is None and actor == task["creator_id"]:
            state = State(after, "open")
        elif (
            action == "claim"
            and state.status == "open"
            and not state.held_claim
            and claim
            and claim not in used
        ):
            used.add(claim)
            state = State(after, "claimed", claim, actor)
        elif action == "reconcile" and claim and claim == state.held_claim and row["detail"]:
            state = State(after, "open", held_claim=claim if row["disposition"] == "hold" else None)
        elif state.status == "claimed" and claim == state.claim:
            if action == "recover" and row["detail"]:
                state = State(after, "open", held_claim=claim)
            elif action == "release" and actor == state.holder and row["detail"]:
                state = State(after, "open")
            elif action == "close" and actor == state.holder and (row["detail"] or row["result_ref"]):
                state = State(
                    after,
                    "closed",
                    closing_claim=claim,
                    outcome=row["detail"],
                    closed_by=actor,
                    result=row["result_ref"],
                )
            else:
                raise Unresolved("invalid claim transition")
        else:
            raise Unresolved("unresolved history")
    if not state.revision:
        raise Unresolved("missing post")
    return state


def intent(row, task=None):
    # The admitted input is immutable. Observation time is assigned by the writer.
    # JSON Schema allows 1.0 for integer fields. Both SQL stores read it back as 1.
    def canonical(fields):
        return {k: int(v) if isinstance(v, float) and v.is_integer() else v for k, v in fields.items()}

    fields = canonical(row)
    fields.pop("recorded_at", None)
    if task is not None:
        fields["task"] = canonical(task)
    serialized = json.dumps([2, fields], sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return predecessor.digest(serialized)


def receipt(table, row, task=None):
    if table == "messages":
        actor, target, op = row["sender_id"], row["message_id"], row["operation"]
    elif table == "updates":
        actor, target, op = row["actor_id"], row["update_id"], "update"
    elif table == "transitions":
        actor, target, op = row["actor_id"], row["task_id"], row["action"]
    else:
        raise ValueError("unknown operation")
    return dict(
        outpost_id=row["outpost_id"],
        actor_id=actor,
        request_id=row["request_id"],
        project_id=row["project_id"],
        target_id=target,
        operation=op,
        intent_hash=intent(row, task),
    )


def validate(records):
    VALIDATOR.validate(records)
    predecessor.validate(conversation(records))
    actors = {}
    prints = set()
    for p in records["principals"]:
        ident = key(p, ("outpost_id", "principal_id"))
        fingerprint = p["outpost_id"], p["fingerprint"]
        if ident in actors or (p["fingerprint"] and fingerprint in prints):
            raise ValueError("duplicate principal or fingerprint")
        actors[ident] = p
        prints.add(fingerprint)
    outposts = {r["outpost_id"] for r in records["outposts"]}
    participants = {key(r, ("outpost_id", "instance_id")) for r in records["participants"]}
    if {k for k, p in actors.items() if p["kind"] == "assistant"} != participants or any(
        k[0] not in outposts for k in actors
    ):
        raise ValueError("invalid principal scope")
    projects = {key(r, ("outpost_id", "project_id")) for r in records["projects"]}
    messages = {key(r, ("outpost_id", "project_id", "message_id", "revision")) for r in records["messages"]}
    tasks = {key(t, TASK_KEY): t for t in records["tasks"]}
    if len(tasks) != len(records["tasks"]):
        raise ValueError("duplicate task")
    for scope, t in tasks.items():
        source = t["source_message_id"], t["source_revision"]
        if (
            scope[:2] not in projects
            or (scope[0], t["creator_id"]) not in actors
            or (source != (None, None) and (*scope[:2], *source) not in messages)
        ):
            raise predecessor.InvalidReference("unavailable reference")
    seen = set()
    updates = set()
    claims = {}
    history = defaultdict(list)
    for table in ("messages", "transitions", "updates"):
        for row in records[table]:
            actor_field = "sender_id" if table == "messages" else "actor_id"
            req = key(row, ("outpost_id", actor_field, "request_id"))
            if req in seen:
                raise ValueError("request conflict")
            seen.add(req)
            if table == "messages":
                continue
            scope = key(row, TASK_KEY)
            if scope not in tasks or req[:2] not in actors:
                raise predecessor.InvalidReference("unavailable reference")
            claim = scope[0], row["claim_id"]
            if table == "transitions":
                history[scope].append(row)
                if row["action"] == "claim":
                    if claim in claims:
                        raise Unresolved("reused claim")
                    claims[claim] = scope
            else:
                update = scope[0], row["update_id"]
                if update in updates or (row["claim_id"] and claims.get(claim) != scope):
                    raise Unresolved("unresolved update")
                updates.add(update)
    return {scope: reduce_task(t, history[scope]) for scope, t in tasks.items()}


def example():
    data = upgrade(predecessor.load("conversation.json"))
    data.update(load("task.fixture.json"))
    validate(data)
    return data
