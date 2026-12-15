"""Private test journal. The caller supplies an independent witness."""

from contextlib import closing
import json
import sqlite3

from record_digest import digest


def initialize(path):
    """One fresh trial only. Never initialize on resume or when a file goes missing."""
    path.touch(exist_ok=False)
    with closing(sqlite3.connect(path)) as db:
        db.execute("CREATE TABLE replies (step TEXT PRIMARY KEY, intent TEXT NOT NULL)")


def reserve(path, step, question, intent, writer, witness, *, ready=True):
    """Only a new step in both stores may post, even for a byte-identical retry."""
    encoded = json.dumps([digest(question), intent, writer])
    try:
        with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True)) as db, db:
            if not ready:
                # The pin can become visible before the first writer commits.
                # Wait for that writer without inserting or repairing a spent step.
                db.execute("BEGIN IMMEDIATE")
                return False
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
