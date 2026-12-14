"""Personal reply reservation. No board access, delivery, scheduler or setup verbs."""

import argparse
from contextlib import closing
import json
from pathlib import Path
import re
import sqlite3
import stat
import sys
from uuid import UUID

from record_digest import digest
from reply_journal import recover, reserve


STEP_IDS = ("outpost_id", "project_id", "recipient_id", "message_id")
IDS = (*STEP_IDS, "reply_id")
HASHES = ("question_sha256", "reply_sha256")
HEX = re.compile("[0-9a-f]{64}")


def valid(request):
    return (type(request) is dict and request.keys() == {*IDS, *HASHES, "revision", "op"}
            and request["op"] in ("reserve", "inspect")
            and type(request["revision"]) is int and 1 <= request["revision"] <= 2147483647
            and all(type(request[k]) is str and len(request[k]) == 36
                    and str(UUID(request[k])) == request[k] for k in IDS)
            and request["message_id"] != request["reply_id"]
            and all(type(request[k]) is str and HEX.fullmatch(request[k]) for k in HASHES))


# The owner provisions an exact, expiring approval outside the journal's restore
# domain. Only an explicit ready row can be consumed. Absence is never permission.
CURRENT = """step = ? AND binding = ? AND request = ? AND
             typeof(expires) = 'integer' AND expires > unixepoch()"""


def regular(path):
    if path.resolve(strict=True) != path:
        return False
    info = path.stat()
    return stat.S_ISREG(info.st_mode) and info.st_nlink == 1


def check(request, owner, journal, binding):
    """Only the launcher supplies the files and installation binding."""
    try:
        if not valid(request):
            return "denied"
        if not HEX.fullmatch(binding):
            return "hold"
        step = (*(request[k] for k in STEP_IDS), request["revision"], "answer")
        approved = {k: v for k, v in request.items() if k != "op"}
        key = (json.dumps(step), binding, digest(approved))
        if (owner.is_relative_to(journal.parent) or journal.is_relative_to(owner.parent)
                or not regular(owner)):
            return "hold"
        with closing(sqlite3.connect(owner.as_uri() + "?mode=rw", uri=True, timeout=2)) as db:
            def current():
                row = db.execute("SELECT pin FROM approvals WHERE " + CURRENT, key).fetchone()
                return row[0] if row else None

            def witness(_step, fingerprint, create):
                if create:
                    # Commit first. A lost journal commit must leave this step spent.
                    with db:
                        return db.execute("UPDATE approvals SET pin = ? WHERE " + CURRENT +
                                          " AND pin = 'ready'", (fingerprint, *key)).rowcount == 1
                return current() == fingerprint

            pin = current()
            if pin is None:
                return "denied"
            if not regular(journal):
                return "hold"
            question = request["question_sha256"]
            intent = {"message_id": request["reply_id"], "sha256": request["reply_sha256"]}
            won = False
            if request["op"] == "reserve" and pin == "ready":
                won = reserve(journal, step, question, intent, binding, witness)
                if won is None:
                    return "hold"
            if recover(journal, step, question, witness) != (intent, binding):
                return "hold"
            return "reserved" if won else "pending"
    except (OSError, ValueError, RuntimeError, sqlite3.Error):
        return "hold"


def unique(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate field")
    return fields


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner", type=Path, required=True)
    parser.add_argument("--journal", type=Path, required=True)
    parser.add_argument("--binding", required=True)
    parser.add_argument("--mcp", action="store_true")
    settings = parser.parse_args()

    def outpost_reply(request: dict) -> str:
        """Reserve or inspect one preapproved reply fingerprint. Never sends a message."""
        return check(request, settings.owner, settings.journal, settings.binding)

    if settings.mcp:
        from mcp.server.fastmcp import FastMCP

        server = FastMCP("Outpost Personal", log_level="ERROR")
        server.tool()(outpost_reply)
        server.run(transport="stdio")
        return

    try:
        data = sys.stdin.buffer.read(2049)
        status = "denied" if len(data) > 2048 else outpost_reply(
            json.loads(data.decode("utf-8"), object_pairs_hook=unique))
    except (ValueError, RecursionError):
        status = "denied"
    print(json.dumps({"status": status}))
    if status in ("denied", "hold"):
        sys.exit(1)


if __name__ == "__main__":
    main()
