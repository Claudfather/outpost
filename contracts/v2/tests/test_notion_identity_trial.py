"""Exercise the disposable identity runner without access to a workspace."""

from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from notion_identity_trial import comment_text, exercise, find_comment
from notion_trial_oauth import TrialError, with_grant


BOARD = "selected-board"
PARENT = "unselected-parent"
WRITER = "installation-bot"
WORKSPACE = "selected-workspace"


def observed(text, label, comment_id):
    return {
        "id": comment_id,
        "parent": {"type": "block_id", "block_id": BOARD},
        "created_by": {"id": WRITER},
        "display_name": {"resolved_name": label},
        "rich_text": [{"plain_text": text}],
    }


class IdentityTrial(unittest.TestCase):
    def setUp(self):
        self.args = SimpleNamespace(workspace=WORKSPACE, board=BOARD, control_page=PARENT)
        self.data = {"comments": []}

    def run_trial(self, api, workspace=WORKSPACE):
        exercise(self.args, self.data, self.data.update, "trial-bearer", WRITER, workspace, api)

    def test_three_admitted_signatures_share_one_writer_even_after_lost_response(self):
        writes = self.post_comments()
        events = self.data["comments"]
        self.assertEqual([e["comment_id"] for e in events], ["1", "2", "3"])
        self.assertEqual([e["byline"] for e in events], ["Reference A", "Reference B", "Reference B"])
        self.assertEqual(len({e["actor_fingerprint"] for e in events}), 2)
        self.assertTrue(all(e["status"] == "observed" for e in events))
        self.assertEqual(self.data["reference_states"], [False, True])
        self.assertEqual(self.data["notion_writer"], WRITER)
        self.assertEqual(len(writes), 3)

    def test_invalid_or_reused_comment_id_stops_before_another_post(self):
        for comment_id, expected in ((None, 1), ("  ", 1), (True, 1), ("shared", 2)):
            with self.subTest(comment_id=comment_id):
                self.data = {"comments": []}
                with self.assertRaises(TrialError):
                    self.post_comments(lambda _: comment_id)
                self.assertEqual(len(self.data["comments"]), expected)
                self.assertEqual(self.data["comments"][-1]["status"], "unconfirmed")
                self.assertNotIn("reference_pair", self.data)

    def post_comments(self, make_id=str):
        writes = []

        def api(method, route, bearer, payload=None):
            if route == "pages/" + BOARD:
                return 200, {"id": BOARD, "parent": {"page_id": PARENT}}
            if route == "pages/" + PARENT:
                return 404, {}
            if method == "POST" and route == "comments":
                self.assertEqual(payload["parent"], {"page_id": BOARD})
                self.assertEqual(self.data["comments"][-1]["status"], "unconfirmed")
                item = observed(
                    payload["rich_text"][0]["text"]["content"],
                    payload["display_name"]["custom"]["name"],
                    make_id(len(writes) + 1),
                )
                writes.append(item)
                if len(writes) == 1:
                    raise ConnectionError("lost response")
                return 201, {"id": item["id"]}
            self.assertTrue(method == "GET" and route.startswith("comments?"))
            return 200, {"results": writes, "has_more": False}

        self.run_trial(api)
        return writes

    def test_scope_mismatch_stops_before_any_write(self):
        board = {"id": BOARD, "parent": {"page_id": PARENT}}
        for workspace, responses in [
            ("other", []),
            (WORKSPACE, [(200, dict(board, id="other"))]),
            (WORKSPACE, [(200, dict(board, parent={"page_id": "other"}))]),
            (WORKSPACE, [(200, board), (200, {})]),
            (WORKSPACE, [(200, board), (500, {})]),
        ]:
            with self.subTest(workspace=workspace, responses=responses):
                api = Mock(side_effect=responses)
                with self.assertRaises(TrialError):
                    self.run_trial(api, workspace)
                self.assertTrue(all(call.args[0] == "GET" for call in api.call_args_list))
                self.assertEqual(self.data["comments"], [])

    def test_uncertain_write_with_no_readback_stops_at_the_original_request(self):
        api = Mock(
            side_effect=[
                (200, {"id": BOARD, "parent": {"page_id": PARENT}}),
                (404, {}),
                ConnectionError("unknown effect"),
                (200, {"results": [], "has_more": False}),
            ]
        )
        with self.assertRaisesRegex(TrialError, "missing or ambiguous"):
            self.run_trial(api)
        self.assertEqual([c.args[0] for c in api.call_args_list], ["GET", "GET", "POST", "GET"])
        (event,) = self.data["comments"]
        self.assertEqual(event["status"], "unconfirmed")
        self.assertIn(event["request_id"], api.call_args_list[2].args[3]["rich_text"][0]["text"]["content"])
        self.assertNotIn("reference_pair", self.data)

    def test_readback_checks_unique_marker_target_writer_byline_body_and_id(self):
        event = dict(request_id="request", byline="Reference A", body="hello", comment_id="one")
        item = observed(comment_text(event), event["byline"], "one")
        for rows in [
            [],
            [item, item],
            [dict(item, parent={"type": "page_id", "page_id": PARENT})],
            [dict(item, created_by={"id": "other-writer"})],
            [dict(item, display_name={"resolved_name": "other name"})],
            [dict(item, rich_text=[{"plain_text": comment_text(event) + "!"}])],
            [dict(item, id="other-id")],
        ]:
            with self.subTest(rows=rows):
                api = Mock(return_value=(200, {"results": rows, "has_more": False}))
                with self.assertRaises(TrialError):
                    find_comment(api, "bearer", BOARD, WRITER, event)
        api = Mock(
            side_effect=[
                (200, {"results": [], "has_more": True, "next_cursor": "second"}),
                (200, {"results": [item], "has_more": False}),
            ]
        )
        self.assertEqual(find_comment(api, "bearer", BOARD, WRITER, event), "one")
        self.assertIn("start_cursor=second", api.call_args.args[1])
        api = Mock(return_value=(200, {"results": [], "has_more": True, "next_cursor": "loop"}))
        with self.assertRaisesRegex(TrialError, "incomplete"):
            find_comment(api, "bearer", BOARD, WRITER, event)

    def test_grant_cleanup_after_trial_failure_and_uncertain_revocation(self):
        tokens = {"access_token": "fixture-only", "bot_id": WRITER, "workspace_id": WORKSPACE}
        for revoke, read, expected in [
            ((200, {}), (401, {}), "revoked"),
            (OSError(), (401, {}), "cleanup_required"),
            ((200, {}), OSError(), "cleanup_required"),
            ((200, {}), (200, {}), "cleanup_required"),
        ]:
            with self.subTest(revoke=revoke, read=read):
                api = Mock(side_effect=[(200, tokens), revoke, read])
                receipt = {}
                run = Mock(side_effect=TrialError("scope check failed"))
                with self.assertRaises(TrialError):
                    with_grant("client", BOARD, run, receipt.update, api, lambda _: ("basic", "code"))
                self.assertEqual(receipt["grant"], expected)
                self.assertEqual(
                    [c.args[1] for c in api.call_args_list],
                    ["oauth/token", "oauth/revoke", "pages/" + BOARD],
                )
                run.assert_called_once_with("Bearer fixture-only", WRITER, WORKSPACE)
