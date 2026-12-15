from copy import deepcopy
import json
import unittest
from uuid import uuid4

from monitor import inventory
from personal import KEYS, load, normalized
from workspace_setup_probe import encode, restore


class PersonalProbe(unittest.TestCase):
    def setUp(self):
        self.data = load("personal.fixture.json")
        self.saved, self.observed = encode(self.data)

    def rejected(self, obj, key, *values):
        original = obj[key]
        try:
            for value in values:
                obj[key] = value
                with self.subTest(key=key), self.assertRaises(ValueError):
                    restore(self.saved, self.observed)
        finally:
            obj[key] = original

    def pages(self, table):
        return [p for p in self.observed["pages"] if self.saved["pages"][p["id"]]["table"] == table]

    def test_account_for_excluded_and_pending_pages_before_reinstall(self):
        source = self.saved["tables"]["tasks"]["data_source_id"]
        # Allocate the eventual bound projection once. Keep its exact page IDs across restart.
        confirmed = str(uuid4())
        self.data["tasks"].append(dict(self.data["tasks"][0], task_id=confirmed))
        self.saved, self.observed = encode(self.data)
        task, promoted = self.pages("tasks")
        key = self.data["tasks"][0]["task_id"]
        old, a, b = str(uuid4()), promoted["id"], str(uuid4())
        before = {task["id"]: key, old: None}
        candidates = {a: None, b: None}
        rows = [(source, task["id"], key, True), (source, old, None, False),
                (source, a, None, False), (source, b, None, False)]

        def matches(observed, *, complete=True, limit=2):
            saved = json.loads(json.dumps([before, candidates]))
            return inventory(source, *saved, observed, complete=complete, limit=limit)

        self.assertTrue(matches(rows[::-1]))
        self.assertFalse(matches(rows, limit=True))
        self.assertFalse(inventory(source, before, {old.replace("-", ""): None}, rows[:2],
                                   complete=True, limit=1))
        self.assertFalse(matches(rows, complete=False))
        self.assertFalse(matches(rows, limit=1))
        for other in (rows[1:], rows + [rows[1]], rows + [(source, str(uuid4()), None, False)],
                      [*rows[:-1], (str(uuid4()), b, None, False)],
                      [*rows[:-1], (source, b, None, True)],
                      [*rows[:-1], (source, b, key, False)]):
            self.assertFalse(matches(other))
        # Only independent confirmation promotes a draft. It still counts against the limit.
        rows[2] = (source, a, confirmed, False)
        self.assertFalse(matches(rows))
        candidates[a] = confirmed
        self.assertTrue(matches(rows))
        self.assertFalse(matches(rows, limit=1))
        saved, observed = json.loads(json.dumps([self.saved, self.observed]))
        self.assertEqual(restore(saved, observed), normalized(self.data))
        promoted["id"] = b
        with self.assertRaises(ValueError):
            restore(self.saved, self.observed)

    def test_readable_layout_keeps_separate_logical_ids_and_no_login_details(self):
        people = self.pages("participants")
        self.assertNotEqual(people[0]["id"], people[1]["id"])
        for page, record in zip(people, self.data["participants"], strict=True):
            props = page["properties"]
            self.assertEqual(props["Name"]["title"][0]["text"]["content"], "Research")
            self.assertEqual(props["instance_id"]["rich_text"][0]["text"]["content"], record["instance_id"])
        source = self.observed["tables"]["messages"]
        names = {s["id"]: name for name, s in source["properties"].items()}
        self.assertEqual([names[i] for i in source["view"]], ["From", "To", "Message", "Time"])
        for page, row in zip(self.pages("messages"), self.data["messages"], strict=True):
            props = page["properties"]
            self.assertEqual(props["Message"]["title"][0]["text"]["content"], row["body"])
            self.assertEqual(props["message_id"]["rich_text"][0]["text"]["content"], row["message_id"])
            self.assertEqual(props["revision"]["number"], row["revision"])
        self.assertNotRegex(json.dumps(self.observed).lower(), "@|email|password|credential|token|private.key")
        self.data["participants"][0]["account_label"] = "owner@example.invalid"
        with self.assertRaises(ValueError):
            encode(self.data)

    def test_two_questions_on_the_same_task_reach_different_assistants(self):
        owner, reviewer = self.data["participants"]
        editor = dict(reviewer, instance_id=str(uuid4()), role="Editor", provider=owner["provider"])
        self.data["participants"].append(editor)
        question, reply = self.data["messages"][-2:]
        root = str(uuid4())
        rewrite = dict(question, message_id=root, thread_id=root, recipient_id=editor["instance_id"],
                       body="How would you rewrite the opening line?")
        answer = dict(reply, message_id=str(uuid4()), sender_id=editor["instance_id"],
                      thread_id=root, parent_id=root, body="Start with the day and the meeting place.",
                      attribution="declared", evidence_ref=None)
        self.data["messages"] = [question, reply, rewrite, answer]
        self.saved, self.observed = encode(self.data)
        # Reopen the same saved mapping, including two instances of one provider.
        reopened = json.loads(json.dumps((self.saved, self.observed)))
        self.assertEqual(restore(*reopened), normalized(self.data))
        first, _, second, _ = self.pages("messages")
        self.assertNotEqual(first["properties"]["To"], second["properties"]["To"])
        self.assertEqual(first["properties"]["Task"], second["properties"]["Task"])
        self.rejected(second["properties"], "To", first["properties"]["To"])
        answer["parent_id"] = question["message_id"]
        with self.assertRaisesRegex(ValueError, "invalid parent"):
            encode(self.data)

    def test_renames_reordering_and_restart_preserve_identity(self):
        self.observed["pages"].reverse()
        for obj in [self.observed["tables"]["participants"], *self.pages("participants")]:
            props = obj["properties"]
            props["Alias"] = props.pop("Name")
        label = self.pages("participants")[0]["properties"]["Alias"]["title"][0]["text"]
        label["content"] = self.data["participants"][1]["display_name"] = "New label"
        before = deepcopy((self.saved, self.observed))
        self.assertEqual(restore(self.saved, self.observed), normalized(self.data))
        self.assertEqual((self.saved, self.observed), before)
        self.assertEqual(restore(*json.loads(json.dumps(before))), normalized(self.data))

    def test_wrong_workspace_unsupported_edition_and_interrupted_setup(self):
        for field in ("root", "project_page_id", "project_id", "outpost_id"):
            self.rejected(self.observed, field, str(uuid4()))
        for field in ("contract_major", "contract_minor", "projection_revision"):
            self.rejected(self.saved, field, 99)
            self.rejected(self.observed, field, 99, False, True)
        self.rejected(self.observed, "has_more", True)
        pages = self.observed["pages"]
        self.rejected(self.observed, "pages", pages[:-1], pages + pages[:1], pages[:-1] + pages[:1])
        self.rejected(self.saved, "pages", {}, None)
        self.rejected(self.observed, "tables", {}, None)
        self.assertEqual(restore(self.saved, self.observed), normalized(self.data))

    def test_title_cutover_requires_complete_ids_and_revisions(self):
        for table, fields in (("participants", ["instance_id"]), ("messages", ["message_id", "revision"])):
            page = self.pages(table)[0]
            for field in fields:
                partial = page["properties"].copy()
                del partial[field]
                self.rejected(page, "properties", partial)
            self.rejected(self.observed, "pages", [dict(page, in_trash=True) if p is page else p
                                                   for p in self.observed["pages"]])

    def test_schema_and_page_properties_are_scoped_by_id_and_type(self):
        for table, source in self.observed["tables"].items():
            self.rejected(source, "database_id", str(uuid4()))
            self.rejected(source, "data_source_id", str(uuid4()))
            page = self.pages(table)[0]
            self.rejected(page, "parent", self.pages("tasks" if table != "tasks" else "messages")[0]["parent"])
            for owner in (source, page):
                props = owner["properties"]
                for prop in props.values():
                    self.rejected(prop, "id", "replacement")
                    self.rejected(prop, "type", "url")
                self.rejected(owner, "properties", {**props, "duplicate": next(iter(props.values()))})
            for prop in source["properties"].values():
                if prop["type"] == "relation":
                    self.rejected(prop["relation"], "data_source_id", str(uuid4()))

    def test_exact_relation_targets_including_another_row_in_the_correct_source(self):
        self.data["tasks"].append({"task_id": str(uuid4()), "title": self.data["tasks"][0]["title"]})
        self.saved, self.observed = encode(self.data)
        for table in ("messages", "observations"):
            props = self.pages(table)[-1]["properties"]
            for name, prop in props.items():
                if prop["type"] != "relation":
                    continue
                target = self.observed["tables"][table]["properties"][name]["relation"]
                other = next(p for p in self.observed["pages"]
                             if p["parent"]["data_source_id"] == target["data_source_id"]
                             and p["id"] != prop["relation"][0]["id"])
                self.rejected(prop, "relation", [], prop["relation"] * 2, [{"id": other["id"]}])
                self.rejected(prop, "has_more", True)
        root = self.pages("messages")[0]["properties"]
        self.rejected(root["Reply to"], "relation", [{"id": self.pages("messages")[1]["id"]}])
        self.rejected(root["From"], "relation", root["To"]["relation"])

    def test_neither_reassigned_page_ids_nor_rewritten_routing_can_replace_saved_ids(self):
        first, second = self.pages("participants")
        first["id"], second["id"] = second["id"], first["id"]
        with self.assertRaises(ValueError):
            restore(self.saved, self.observed)
        first["id"], second["id"] = second["id"], first["id"]
        root = self.pages("messages")[0]["properties"]
        for a, b, kind in (("From", "To", "relation"), ("sender_id", "recipient_id", "rich_text")):
            root[a][kind], root[b][kind] = root[b][kind], root[a][kind]
        with self.assertRaises(ValueError):
            restore(self.saved, self.observed)

    def test_millisecond_evidence_and_parent_revision_are_independent_of_display_dates(self):
        for table, field, label in (("participants", "reported_at", "reported_at"),
                                    ("messages", "submitted_at", "Time"),
                                    ("observations", "observed_at", "observed_at")):
            props = self.pages(table)[0]["properties"]
            date = props[label]["date"]
            self.rejected(date, "start", "2026-12-12T09:13:00.000Z")
            date["start"] = date["start"][:17] + "00.000Z"
            exact = props[field + "_exact"]
            self.rejected(exact, "rich_text", [])
            self.rejected(exact["rich_text"][0]["text"], "link", {"url": "https://example.invalid"})
        self.assertEqual(restore(self.saved, self.observed), normalized(self.data))
        self.rejected(self.pages("messages")[-1]["properties"]["parent_revision"], "number", 2, None)
        self.rejected(self.pages("observations")[0]["properties"]["revision"], "number", 2, None)

    def test_rewritten_text_and_native_creator_conflict_with_original_binding(self):
        question = self.pages("messages")[2]
        title = question["properties"]["Message"]["title"][0]["text"]
        self.rejected(title, "content", "New question with the same revision")
        self.assertNotIn("writer", question["properties"])
        self.rejected(question, "created_by", None, {"object": "user", "id": str(uuid4())})
        # A complete rewrite still leaves a valid shape. The prior digest must catch it.
        prior = self.pages("messages")[1]["properties"]
        prior["purpose"]["rich_text"][0]["text"]["content"] = "question"
        prior["attribution"]["rich_text"][0]["text"]["content"] = "declared"
        prior["evidence_ref"]["rich_text"] = []
        with self.assertRaisesRegex(ValueError, "changed page"):
            restore(self.saved, self.observed)

    def test_same_writer_label_does_not_allow_creator_substitution(self):
        question = self.pages("messages")[2]
        original = question["created_by"]["id"]
        other = str(uuid4())
        self.saved["writers"][other] = self.saved["writers"][original]
        question["created_by"]["id"] = other
        with self.assertRaisesRegex(ValueError, "native message creator"):
            restore(self.saved, self.observed)

    def test_repeated_empty_partial_and_populated_checks_preserve_custom_fields(self):
        empty = self.data | {key: [] for key in KEYS}
        for data in (empty, self.data):
            saved, observed = encode(data)
            observed["tables"]["participants"]["properties"]["Custom"] = {"id": "other", "type": "number"}
            for page in observed["pages"]:
                if saved["pages"][page["id"]]["table"] == "participants":
                    page["properties"]["Custom"] = {"id": "other", "type": "number", "number": 5}
            before = deepcopy(observed)
            for _ in range(2):
                self.assertEqual(restore(saved, observed), normalized(data))
                partial = deepcopy(observed)
                del partial["tables"]["messages"]
                with self.assertRaises(ValueError):
                    restore(saved, partial)
            self.assertEqual(observed, before)

    def test_command_outputs_counts_only_and_holds_ambiguous_input(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from unittest.mock import patch

        from workspace_setup_probe import main

        snapshot = json.dumps({"saved": self.saved, "observed": self.observed})
        with patch("sys.argv", ["probe"]), redirect_stdout(StringIO()) as output:
            with patch("sys.stdin", StringIO(snapshot)):
                main()
            self.assertEqual(json.loads(output.getvalue()), {
                "demo": False, "counts": {"participants": 2, "messages": 4, "observations": 1, "tasks": 1}
            })
            for text in ('{"saved":"private",' + snapshot[1:], snapshot[:-1], '[]',
                         snapshot.replace("Research", "private").replace('"has_more": false', '"has_more": true')):
                with patch("sys.stdin", StringIO(text)), self.assertRaisesRegex(SystemExit, "^Hold") as error:
                    main()
                self.assertNotIn("private", str(error.exception))
            self.assertNotIn("private", output.getvalue())

    def test_rejoin_requires_independent_confirmation_of_each_new_message(self):
        # The synthetic fixture supplies the owner's separate record of the new reply.
        page = self.pages("messages")[-1]["id"]
        earlier = deepcopy(self.saved)
        del earlier["pages"][page]
        del earlier["message_creators"][page]
        with self.assertRaises(ValueError):
            restore(earlier, self.observed)
        earlier["pages"][page] = self.saved["pages"][page]
        with self.assertRaises(ValueError):
            restore(earlier, self.observed)
        earlier["message_creators"][page] = self.saved["message_creators"][page]
        for _ in range(2):
            self.assertEqual(restore(deepcopy(earlier), self.observed), normalized(self.data))
