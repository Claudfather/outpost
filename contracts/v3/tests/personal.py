"""Offline conformance for one Personal project. No admission or execution APIs."""

from datetime import datetime
from hashlib import sha256
import json
from graphlib import TopologicalSorter
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker, ValidationError
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


FORMATS = FormatChecker()


@FORMATS.checks("date-time", raises=ValueError)
def canonical_instant(value):
    if not isinstance(value, str):
        return True  # The schema enforces the field type.
    instant = datetime.strptime(value, "%Y-%m-%dT%H:%M:%S.%fZ")
    return instant.isoformat(timespec="milliseconds") + "Z" == value


SCHEMA = load("records.schema.json")
RECORDS = Draft202012Validator(SCHEMA, format_checker=FORMATS)
OPERATIONS = Draft202012Validator(
    load("operations.schema.json"),
    registry=Registry().with_resource("records.schema.json", Resource.from_contents(SCHEMA)),
    format_checker=FORMATS,
)
SCOPE = ("outpost_id", "project_id")
EDITION = ("contract_major", "contract_minor", "projection_revision")
KEYS = dict(participants="instance_id", tasks="task_id", messages="message_id", observations="observation_id")


def normalized(data):
    return {**data, **{t: sorted(data[t], key=lambda row: row[k]) for t, k in KEYS.items()}}


def validate(data):
    """Reject ambiguous graphs before projection. Structural validity conveys no trust."""
    try:
        RECORDS.validate(data)
    except ValidationError as exc:
        raise ValueError(f"invalid Personal record at {exc.json_path}") from None
    if any(type(data[k]) is not int for k in EDITION):
        raise ValueError("edition must use integer tokens")
    indexes = {}
    for table, field in KEYS.items():
        indexes[table] = {row[field]: row for row in data[table]}
        if len(indexes[table]) != len(data[table]):
            raise ValueError(f"duplicate identity in {table}")

    for table in ("messages", "observations"):
        for row in data[table]:
            if type(row["revision"]) is not int or type(row.get("parent_revision")) not in (int, type(None)):
                raise ValueError("revision must use integer tokens")
    messages = indexes["messages"]
    graph = TopologicalSorter()
    for mid, message in messages.items():
        pair = {message["sender_id"], message["recipient_id"]}
        if len(pair) != 2 or not pair <= indexes["participants"].keys():
            raise ValueError("unknown or ambiguous participants")
        if message["task_id"] is not None and message["task_id"] not in indexes["tasks"]:
            raise ValueError("unknown task")
        if (message["attribution"] in ("verified", "signed")) != (message["evidence_ref"] is not None):
            raise ValueError("inconsistent evidence reference")
        if message["purpose"] == "reply":
            parent = messages.get(message["parent_id"])
            if (parent is None or parent["revision"] != message["parent_revision"]
                    or {parent["sender_id"], parent["recipient_id"]} != pair
                    or parent["thread_id"] != message["thread_id"]
                    or parent["task_id"] != message["task_id"]):
                raise ValueError("invalid parent revision, participant pair, thread or task")
            graph.add(mid, message["parent_id"])
        elif (message["thread_id"] != mid or message["parent_id"] is not None
              or message["parent_revision"] is not None):
            raise ValueError("invalid thread root")
    graph.prepare()  # Every finite parent chain must reach a root.

    for report in data["observations"]:
        message = messages.get(report["message_id"])
        if (message is None or message["revision"] != report["revision"]
                or message["recipient_id"] != report["reporter_id"]):
            raise ValueError("only the recipient can report pickup for this revision")


def statement(data, message):
    """Payload covered by the sender. The store supplies its writer separately."""
    return {
        "domain": "outpost.personal.message.3",
        "outpost_id": data["outpost_id"],
        "project_id": data["project_id"],
        "message": {k: v for k, v in message.items() if k != "writer"},
    }


def digest(row):
    payload = json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return sha256(payload.encode()).hexdigest()


def message_key(data, message):
    return data["outpost_id"], data["project_id"], message["message_id"], message["revision"]


def assess(data, policy, proof, originals):
    """Return discussion assessments. All trusted inputs are external to the snapshot.

    originals pins prior digests by scope, message and revision outside the board.
    policy is the current owner snapshot keyed by scoped instance and purpose.
    proof checks the independent, original evidence against the expected binding.
    None of these inputs can be sourced from the current editable snapshot.
    """
    validate(data)
    scope = data["outpost_id"], data["project_id"]
    outcomes = {}
    for m in data["messages"]:
        sender = (*scope, m["sender_id"], m["purpose"])
        receiver = (*scope, m["recipient_id"], "receive")
        expected = policy.get(sender)
        outcome = "hold"
        unchanged = originals.get(message_key(data, m)) == digest(m)
        if unchanged and isinstance(expected, tuple) and len(expected) == 2 and policy.get(receiver) is True:
            level, binding = expected
            if level == "declared" and m["attribution"] == level and binding is None:
                outcome = "declared"
            elif (level in ("signed", "verified") and m["attribution"] == level
                  and isinstance(binding, str) and binding.strip()):
                if proof(binding, statement(data, m)) is True:
                    outcome = level
        outcomes[m["message_id"]] = outcome
    return outcomes
