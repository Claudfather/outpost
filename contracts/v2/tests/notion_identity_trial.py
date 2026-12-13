"""Run the repo's two-client identity qualification, offline or on a disposable Notion board."""

import argparse
from http.client import HTTPException
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
import unittest
from urllib.parse import urlencode
from uuid import UUID

from notion_trial_oauth import TrialError, request, with_grant
from test_pairing_witness import scenario


def uuid_text(value):
    return str(UUID(value))


def save_receipt(path, data):
    # Atomic replacement keeps the last persisted intent readable after an interruption.
    with NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as tmp:
        try:
            json.dump(data, tmp, indent=2)
            tmp.flush()
            os.fsync(tmp.fileno())
        except BaseException:
            os.unlink(tmp.name)
            raise
    try:
        os.replace(tmp.name, path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def comment_text(event):
    return f"Outpost reference trial {event['request_id']}\n{event['body']}"


def find_comment(api, bearer, board, bot_id, event):
    cursor = None
    visited = set()
    matches = []
    while True:
        query = {"block_id": board, "page_size": 100}
        if cursor:
            query["start_cursor"] = cursor
        status, page = api("GET", "comments?" + urlencode(query), bearer)
        if status != 200:
            raise TrialError("Comment inspection unavailable")
        for comment in page["results"]:
            text = "".join(part["plain_text"] for part in comment["rich_text"])
            if text.split("\n", 1)[0] == comment_text(event).split("\n", 1)[0]:
                matches.append((comment, text))
        if not page["has_more"]:
            break
        cursor = page.get("next_cursor")
        if not cursor or cursor in visited:
            raise TrialError("Comment inspection incomplete")
        visited.add(cursor)
    if len(matches) != 1:
        raise TrialError(
            "Comment missing or ambiguous. Inspect the original request before further writes."
        )
    comment, text = matches[0]
    comment_id = comment.get("id")
    if not isinstance(comment_id, str) or not comment_id.strip():
        raise TrialError("Missing comment identity")
    parent = comment["parent"]
    parent_type = parent.get("type")
    valid = (
        text == comment_text(event)
        and parent_type in ("page_id", "block_id")
        and parent.get(parent_type) == board
        and comment["created_by"]["id"] == bot_id
        and comment.get("display_name", {}).get("resolved_name") == event["byline"]
        and event.get("comment_id", comment_id) == comment_id
    )
    if not valid:
        raise TrialError("Comment identity, target, body or byline did not match")
    return comment_id


def exercise(args, data, record, bearer, bot_id, workspace_id, api=request):
    if workspace_id != args.workspace:
        raise TrialError("Unexpected OAuth workspace")
    status, board = api("GET", "pages/" + args.board, bearer)
    if (
        status != 200
        or board.get("id") != args.board
        or board.get("parent", {}).get("page_id") != args.control_page
    ):
        raise TrialError("Selected board or actual parent did not match")
    outside, _ = api("GET", "pages/" + args.control_page, bearer)
    if outside not in (403, 404):
        raise TrialError("Unselected parent was accessible or access could not be determined")
    record(scope="verified", control_http=outside, notion_writer=bot_id)

    def publish(label, message):
        # The fixture calls here only after signature verification, under its current enrollment.
        event = dict(message, byline=label, status="unconfirmed")
        data["comments"].append(event)
        record()  # The request identity is durable before the one permitted write.
        payload = {
            "parent": {"page_id": args.board},
            "rich_text": [{"type": "text", "text": {"content": comment_text(event)}}],
            "display_name": {"type": "custom", "custom": {"name": label}},
        }
        try:
            status, item = api("POST", "comments", bearer, payload)
        except (OSError, HTTPException, ValueError):
            pass  # The write may have reached Notion. Inspect without resending.
        else:
            if status in (200, 201) and item.get("id"):
                event["comment_id"] = item["id"]
                record()
        observed_id = find_comment(api, bearer, args.board, bot_id, event)
        if any(prior.get("comment_id") == observed_id for prior in data["comments"][:-1]):
            raise TrialError("Comment identity already used for another request")
        event["comment_id"] = observed_id
        event["status"] = "observed"
        record()

    sample = scenario(unittest.TestCase(), publish)
    record(reference_pair="passed", reference_states=[p["active"] for p in sample["clients"]])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    sub.add_parser("fixture", help="run the signed two-client trial without a workspace")
    live = sub.add_parser("live", help="post three synthetic comments on one selected board, then revoke")
    for flag in ["workspace", "board", "control-page", "client-id"]:
        live.add_argument("--" + flag, required=True, type=uuid_text)
    live.add_argument(
        "--receipt", type=Path, required=True, help="new private JSON file outside the checkout"
    )
    args = parser.parse_args(argv)
    if args.mode == "fixture":
        sample = scenario(unittest.TestCase())
        print(
            json.dumps(
                {
                    "mode": "fixture",
                    "reference_clients": len(sample["clients"]),
                    "verified_messages": len(sample["admitted"]),
                    "notion": "unexercised",
                    "named_provider_identity": "unverified",
                }
            )
        )
        return
    path = args.receipt.resolve()
    if args.board == args.control_page or path.is_relative_to(Path(__file__).resolve().parents[3]):
        parser.error("Use distinct page IDs and a private receipt path outside this checkout")
    with open(path, "x", opener=lambda name, flags: os.open(name, flags, 0o600)):
        pass
    data = {
        "mode": "live",
        "board": args.board,
        "workspace": args.workspace,
        "control_page": args.control_page,
        "comments": [],
        "grant": "not_started",
        "named_provider_identity": "unverified",
    }

    def record(**changes):
        data.update(changes)
        save_receipt(path, data)

    record()

    def run(bearer, bot_id, workspace_id):
        exercise(args, data, record, bearer, bot_id, workspace_id)

    try:
        with_grant(args.client_id, args.board, run, record)
    except (
        TrialError,
        OSError,
        HTTPException,
        KeyError,
        ValueError,
        AssertionError,
        KeyboardInterrupt,
    ) as exc:
        reason = str(exc) if isinstance(exc, TrialError) else type(exc).__name__
        record(outcome="incomplete", reason=reason)
        raise SystemExit(
            f"Trial incomplete ({reason}). Check the private receipt and temporary app."
        ) from None
    record(outcome="passed")
    print(
        json.dumps(
            {
                "mode": "live",
                "verified_reference_comments": len(data["comments"]),
                "notion_writers": 1,
                "grant": data["grant"],
                "named_provider_identity": "unverified",
            }
        )
    )


if __name__ == "__main__":
    main()
