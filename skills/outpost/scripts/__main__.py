"""Rehearse a Personal message reservation. No board access, delivery or scheduler."""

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
HEX = re.compile("[0-9a-f]{64}")


def valid_id(value):
    try:
        return type(value) is str and len(value) == 36 and str(UUID(value)) == value
    except ValueError:
        return False


def valid(request, extra_id, hashes, *extra):
    return (type(request) is dict and request.keys() == {*STEP_IDS, extra_id, *hashes, *extra, "revision", "op"}
            and request["op"] in ("reserve", "inspect")
            and type(request["revision"]) is int and 1 <= request["revision"] <= 2147483647
            and all(valid_id(request[k]) for k in (*STEP_IDS, extra_id))
            and all(type(request[k]) is str and HEX.fullmatch(request[k]) for k in hashes))


def reservation(request, discussion):
    if discussion is None:
        if (not valid(request, "reply_id", ("question_sha256", "reply_sha256"))
                or request["message_id"] == request["reply_id"]):
            return None
        step = (*(request[k] for k in STEP_IDS), request["revision"], "answer")
        intent = {"message_id": request["reply_id"], "sha256": request["reply_sha256"]}
        return step, request["question_sha256"], intent

    if (not valid_id(discussion) or not valid(request, "task_id", ("context_sha256", "message_sha256"), "purpose")
            or request["revision"] != 1 or request["purpose"] not in ("question", "note")):
        return None
    # New IDs and different summary recipients must still contend for the same step.
    step = (request["outpost_id"], request["project_id"], request["task_id"], discussion, request["purpose"])
    if request["purpose"] == "question":
        step += (request["recipient_id"],)
    intent = {"message_id": request["message_id"], "sha256": request["message_sha256"]}
    return step, request["context_sha256"], intent


# The owner provisions an exact, expiring approval outside the journal's restore
# domain. Only an explicit ready row can be consumed. Absence is never permission.
CURRENT = """step = ? AND binding = ? AND request = ? AND
             typeof(expires) = 'integer' AND expires > unixepoch()"""


def regular(path):
    if path.resolve(strict=True) != path:
        return False
    info = path.stat()
    return stat.S_ISREG(info.st_mode) and info.st_nlink == 1


def check(request, owner, journal, binding, discussion=None):
    """Only the launcher supplies the files, installation binding and approved discussion."""
    try:
        proposal = reservation(request, discussion)
        if proposal is None:
            return "denied"
        if not HEX.fullmatch(binding):
            return "hold"
        step, context, intent = proposal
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
            won = False
            if request["op"] == "reserve":
                won = reserve(journal, step, context, intent, binding, witness, ready=pin == "ready")
                if won is None:
                    return "hold"
            if recover(journal, step, context, witness) != (intent, binding):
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
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--mcp", action="store_true")
    mode.add_argument("--discussion", help="owner-approved discussion UUID for an organizer rehearsal")
    settings = parser.parse_args()

    def outpost_reply(request: dict) -> str:
        """Reserve or inspect one preapproved reply fingerprint. Never sends a message."""
        return check(request, settings.owner, settings.journal, settings.binding)

    if settings.mcp:
        from mcp.server.fastmcp import FastMCP

        from mcp.types import TextContent

        class ReplyServer(FastMCP):
            async def call_tool(self, name, arguments):
                # FastMCP can discard extra arguments or parse a JSON string as an object.
                # Check the envelope before either conversion can change the request.
                if name == "outpost_reply" and (type(arguments) is not dict
                        or arguments.keys() != {"request"} or type(arguments["request"]) is not dict):
                    return [TextContent(type="text", text="denied")], {"result": "denied"}
                return await super().call_tool(name, arguments)

        server = ReplyServer("Outpost Personal", log_level="ERROR")
        server.tool()(outpost_reply)
        server.run(transport="stdio")
        return

    try:
        data = sys.stdin.buffer.read(2049)
        status = "denied" if len(data) > 2048 else check(
            json.loads(data.decode("utf-8"), object_pairs_hook=unique),
            settings.owner, settings.journal, settings.binding, settings.discussion)
    except (ValueError, RecursionError):
        status = "denied"
    print(json.dumps({"status": status}))
    if status in ("denied", "hold"):
        sys.exit(1)


if __name__ == "__main__":
    main()
