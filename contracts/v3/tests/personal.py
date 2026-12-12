"""Offline conformance for one Personal project. No admission or execution APIs."""

import json
from graphlib import TopologicalSorter
from pathlib import Path
import sys

from jsonschema import Draft202012Validator, FormatChecker, ValidationError
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT.parent / "v2" / "tests"))


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


SCHEMA = load("records.schema.json")
RECORDS = Draft202012Validator(SCHEMA, format_checker=FormatChecker())
OPERATIONS = Draft202012Validator(
    load("operations.schema.json"),
    registry=Registry().with_resource("records.schema.json", Resource.from_contents(SCHEMA)),
    format_checker=FormatChecker(),
)
KEYS = dict(participants="instance_id", tasks="task_id", messages="message_id", observations="observation_id")


def normalized(data):
    return {**data, **{t: sorted(data[t], key=lambda row: row[k]) for t, k in KEYS.items()}}


def _validate(schema, data):
    try:
        schema.validate(data)
    except ValidationError as exc:
        raise ValueError(f"invalid Personal record at {exc.json_path}") from None


def validate(data):
    """Reject ambiguous graphs before projection. Structural validity conveys no trust."""
    _validate(RECORDS, data)
    indexes = {}
    for table, field in KEYS.items():
        indexes[table] = {row[field]: row for row in data[table]}
        if len(indexes[table]) != len(data[table]):
            raise ValueError(f"duplicate identity in {table}")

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


def assess(data, policy, proof):
    """Return discussion assessments. All trusted inputs are external to the snapshot.

    policy is the current owner snapshot keyed by scoped instance and purpose.
    proof checks the independent, original evidence against the expected binding.
    Neither callback can be sourced from message data.
    """
    validate(data)
    scope = data["outpost_id"], data["project_id"]
    outcomes = {}
    for m in data["messages"]:
        sender = (*scope, m["sender_id"], m["purpose"])
        receiver = (*scope, m["recipient_id"], "receive")
        expected = policy.get(sender)
        outcome = "hold"
        if expected and policy.get(receiver):
            level, binding = expected
            if level == "declared" and m["attribution"] == level and binding is None:
                outcome = "declared"
            elif level in ("signed", "verified") and m["attribution"] == level and binding:
                if proof(binding, statement(data, m)):
                    outcome = level
        outcomes[m["message_id"]] = outcome
    return outcomes
