"""Offline #10 exercise. Each call models a fresh reader of the same private test file.

No connectors, tasks, scheduling or authenticated receipts. The synthetic owner
supplies a fresh policy and the authorized view separately from editable content.
SQLite demonstrates a property a provider must independently prove.
"""

from contextlib import closing
from dataclasses import dataclass
import json
import sqlite3
from uuid import uuid4

from personal import EDITION, OPERATIONS, SCOPE, assess, digest, validate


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


def initialize(path):
    """One fresh trial only. Never initialize on resume or when a file goes missing."""
    path.touch(exist_ok=False)
    with closing(sqlite3.connect(path)) as db:
        db.execute("CREATE TABLE replies (step TEXT PRIMARY KEY, intent TEXT NOT NULL)")


def reserve(path, step, question, intent, writer, witness):
    """Only a new step in both stores may post, even for a byte-identical retry."""
    encoded = json.dumps([digest(question), intent, writer])
    try:
        with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True)) as db, db:
            won = db.execute(
                "INSERT INTO replies VALUES (?, ?) ON CONFLICT(step) DO NOTHING",
                (json.dumps(step), encoded),
            ).rowcount == 1
            # Pin the intended bytes independently, never a value read from the journal.
            # If commit fails after this point, the pin still blocks a second send.
            if won and witness(step, digest(encoded), create=True) is not True:
                db.rollback()
                return None
            return won
    except sqlite3.Error:
        return None


def recover(path, step, question, witness):
    """A separate reader must find the exact committed record without creating state."""
    try:
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
            stored, = db.execute("SELECT intent FROM replies WHERE step = ?", (json.dumps(step),)).fetchone()
        if witness(step, digest(stored), create=False) is not True:
            return None
        parent, reply, writer = json.loads(stored)
        if parent != digest(question):
            return None
        return reply, writer
    except (sqlite3.Error, ValueError, TypeError):
        return None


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
        if (tuple(data[k] for k in SCOPE) != route.scope or tuple(data[k] for k in EDITION) != route.edition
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
    if eligible() != data:
        return "hold"
    won = reserve(path, step, question, intent, route.writer, witness)
    if won is None or eligible() != data:
        return "hold"
    reservation = recover(path, step, question, witness)
    if reservation is None or eligible() != data:
        return "hold"
    original, expected_writer = reservation
    if won:
        post(original.copy())
        if eligible() != data:
            return "hold"
    readback = view()
    if readback is None:
        return "hold"
    rows, creators = readback
    if rows is None:
        return "hold"
    matches = (row for row in rows if row.get("message_id") == original["message_id"])
    row = next(matches, None)
    if row is None or next(matches, None) is not None or "writer" not in row:
        return "hold"
    if row["writer"] != expected_writer or creators.get(row["message_id"]) != expected_writer:
        return "hold"
    return "recorded" if digest(dict(row, writer=None)) == digest(original) else "hold"
