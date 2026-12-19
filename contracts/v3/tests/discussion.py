"""Offline #10 exercise. Each call models a fresh reader of the same private test file.

No connectors, tasks, scheduling or authenticated receipts. The synthetic owner
supplies a fresh policy and the authorized view separately from editable content.
SQLite demonstrates a property a provider must independently prove.
"""

from dataclasses import dataclass
from uuid import uuid4

from personal import EDITION, OPERATIONS, RECORDS, SCHEMA, SCOPE, assess, digest, validate
from installed import recover, reserve

MESSAGE = RECORDS.evolve(schema=SCHEMA["$defs"]["message"])


@dataclass(frozen=True)
class Route:
    scope: tuple
    edition: tuple
    sender: str
    responder: str
    installation: str
    connection: str
    writer: str
    audience: str


def possible_answers(view, question, reply_id):
    """Inspect the reserved ID and any answer to this parent, including conflicts."""
    snapshot = view()
    if snapshot is None:
        return None
    rows, creators = snapshot
    if rows is None or creators is None:
        return None
    matches = []
    seen = set()
    for row in rows:
        if not MESSAGE.is_valid(row) or row["message_id"] in seen:
            return None
        seen.add(row["message_id"])
        if (row["purpose"] == "reply") != (row["parent_id"] is not None):
            return None
        if row["message_id"] == question["message_id"] and digest(row) != digest(question):
            return None
        if row["parent_id"] == question["message_id"] or row["message_id"] == reply_id:
            matches.append(row)
    return matches, creators


def answer(path, route, current, read_question, proof, post, view, witness):
    """Try the one approved discussion step. Return a status, never retry a send.

    current independently checks actual sharing, active bindings, withdrawal,
    and route retirement. It returns None on any gap. The witness atomically
    creates a pin only if absent (True) or compares without creating (False).
    The synthetic owner keeps pins outside the journal's rollback domain.
    read_question returns just the scoped question and its linked profiles/task.
    view returns (complete authorized rows or None, independently observed writers).
    """
    def eligible():
        owner = current()
        if owner is None:
            return None
        active, policy, originals = owner
        if (active != route
                or policy.get((*route.scope, route.responder, "receive")) is not True
                or policy.get((*route.scope, route.sender, "receive")) is not True
                or policy.get((*route.scope, route.responder, "reply")) != ("declared", None)):
            return None
        rule = policy.get((*route.scope, route.sender, "question"))
        if rule != ("declared", None) and not (
                isinstance(rule, tuple) and len(rule) == 2 and rule[0] in ("signed", "verified")
                and isinstance(rule[1], str) and rule[1].strip()):
            return None
        data = read_question()
        if (data is None or tuple(data[k] for k in SCOPE) != route.scope
                or tuple(data[k] for k in EDITION) != route.edition
                or len(data["messages"]) != 1):
            return None
        q = data["messages"][0]
        if (q.get("sender_id"), q.get("recipient_id"), q.get("purpose")) != (route.sender, route.responder, "question"):
            return None
        try:
            levels = assess(data, policy, proof, originals)
        except ValueError:
            return None
        return data if levels[q["message_id"]] != "hold" else None

    data = eligible()
    if data is None:
        return "hold"
    question, = data["messages"]
    # A fixed, public response makes the test independent of any model or tools.
    intent = dict(question, sender_id=route.responder, recipient_id=route.sender,
                  purpose="reply", parent_id=question["message_id"], parent_revision=question["revision"],
                  revision=1, message_id=str(uuid4()), writer=None, attribution="declared", evidence_ref=None,
                  body="Thursday appears in the shared brief.", submitted_at="2026-12-12T09:13:00.001Z")
    validate(dict(data, messages=[question, intent]))
    OPERATIONS.validate({**{k: data[k] for k in (*EDITION, *SCOPE)}, "op": "discuss", "record": intent})
    step = (*route.scope, route.responder, question["message_id"], question["revision"], "answer")
    prior = possible_answers(view, question, intent["message_id"])
    if prior is None or eligible() != data:
        return "hold"
    # A visible effect permits inspection of a previous reservation only.
    won = False if prior[0] else reserve(path, step, question, intent, route.writer, witness)
    if won is None or eligible() != data:
        return "hold"
    reservation = recover(path, step, question, witness)
    if reservation is None or eligible() != data:
        return "hold"
    original, expected_writer = reservation
    if won:
        final = possible_answers(view, question, original["message_id"])
        if final is None or final[0] or eligible() != data:
            return "hold"
        post(original.copy())
        if eligible() != data:
            return "hold"
    readback = possible_answers(view, question, original["message_id"])
    if readback is None:
        return "hold"
    rows, creators = readback
    if len(rows) != 1:
        return "hold"
    row, = rows
    if row["writer"] != expected_writer or creators.get(row["message_id"]) != expected_writer:
        return "hold"
    return "recorded" if digest(dict(row, writer=None)) == digest(original) else "hold"
