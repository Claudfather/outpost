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
    audience: str


def initialize(path):
    """One fresh trial only. Never initialize on resume or when a file goes missing."""
    path.touch(exist_ok=False)
    with closing(sqlite3.connect(path)) as db:
        db.execute("CREATE TABLE replies (step TEXT PRIMARY KEY, intent TEXT NOT NULL)")


def reserve(path, key, question, intent):
    with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True)) as db, db:
        stored = json.dumps([digest(question), intent])
        won = db.execute(
            "INSERT INTO replies VALUES (?, ?) ON CONFLICT(step) DO NOTHING", (key, stored)
        ).rowcount
        original, = db.execute("SELECT intent FROM replies WHERE step = ?", (key,)).fetchone()
        parent, reply = json.loads(original)
        return won == 1, parent, reply


def answer(path, route, current, read_question, proof, post, view):
    """Try the one approved discussion step. Return a status, never retry a send.

    current independently checks actual sharing, active bindings, withdrawal,
    route retirement and checkpoint continuity. It returns None on any gap.
    read_question returns just the scoped question and its linked profiles/task.
    view supplies a complete authorized native readback or None for a partial one.
    """
    def check():
        owner = current()
        if owner is None:
            return None
        active, policy, originals = owner
        if (active != route or not policy.get((*route.scope, route.sender, "question"))
                or policy.get((*route.scope, route.responder, "receive")) is not True
                or policy.get((*route.scope, route.sender, "receive")) is not True
                or policy.get((*route.scope, route.responder, "reply")) != ("declared", None)):
            return None
        return policy, originals

    def eligible():
        rules = check()
        if rules is None:
            return None
        policy, originals = rules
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
    key = json.dumps([*route.scope, route.responder, question["message_id"], question["revision"], "answer"])
    if eligible() != data:
        return "hold"
    try:
        won, parent, original = reserve(path, key, question, intent)
    except sqlite3.Error:
        return "hold"
    if parent != digest(question):
        return "hold"
    if won:
        if eligible() != data:
            return "hold"
        post(original.copy())
    if eligible() != data:
        return "hold"
    rows, creators = view()
    if rows is None:
        return "hold"
    matches = [row for row in rows if row.get("message_id") == original["message_id"]]
    if len(matches) != 1 or "writer" not in matches[0]:
        return "hold"
    row, = matches
    if row["message_id"] not in creators or row["writer"] != creators[row["message_id"]]:
        return "hold"
    return "recorded" if digest(dict(row, writer=None)) == digest(original) else "hold"
