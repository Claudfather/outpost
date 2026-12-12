import json
from pathlib import Path
import subprocess
import sys
import unittest
from copy import deepcopy
from workspace_setup_probe import inspect, layout, SELECT_OPTIONS


class WorkspaceSetup(unittest.TestCase):
    def setUp(self):
        tables, schemas, children = {}, {}, []
        for i, (table, fields) in enumerate(layout().items()):
            pair = {"database": f"database-{i}", "source": f"source-{i}"}
            children.append(pair)
            saved, observed = {}, {}
            for j, (name, kind) in enumerate(fields.items()):
                prop_id = "title" if kind == "title" else f"returned%3A{i}-{j}"
                saved[name] = {"id": prop_id, "type": kind}
                observed[name] = dict(saved[name])
                if kind == "select":
                    options = [{"name": opt} for opt in SELECT_OPTIONS[table, name]]
                    observed[name]["select"] = {"options": options}
            tables[table] = dict(pair, properties=saved)
            schemas[pair["source"]] = observed
        self.bound = {
            "selected_root": "original",
            "observed_root": "original",
            "children": children,
            "binding": {"root": "original", "projection_revision": 2, "tables": tables},
            "schemas": schemas,
        }

    def test_fresh_plan_only_proposes_the_three_trial_tables(self):
        fresh = dict(self.bound, children=[], binding=None, fresh_empty_page=True)
        creates = inspect(fresh)["creates"]
        self.assertEqual([entry["title"] for entry in creates], ["Participants", "Messages", "Tasks"])
        self.assertIn("\"operation\" SELECT('message', 'reply')", creates[1]["schema"])
        self.assertIn('"submitted_at" DATE', creates[1]["schema"])
        self.assertIn('"submitted_at_exact" RICH_TEXT', creates[1]["schema"])

    def test_rename_tracks_ids_and_preserves_owner_content(self):
        messages = self.bound["schemas"]["source-1"]
        messages["Exact UTC"] = messages.pop("submitted_at_exact")
        tasks = self.bound["schemas"]["source-2"]
        tasks["Completion criteria"] = tasks.pop("criteria")
        tasks["criteria"] = {"id": "owner", "type": "rich_text"}
        tasks["status"]["select"]["options"].append({"name": "Owner option"})
        self.bound["children"].append({"database": "owner-db", "source": "owner-source"})
        before = deepcopy(self.bound)
        self.assertEqual(inspect(self.bound), {"mode": "reuse", "creates": []})
        self.assertEqual(self.bound, before)

    def test_incomplete_clone_or_unknown_stops(self):
        for changed in [
            dict(binding=None),
            dict(selected_root="copied"),
            dict(observed_root="copied"),
            dict(children=self.bound["children"][:-1]),
            dict(children=[], binding=None),
            dict(children=[], binding=None, fresh_empty_page="false"),
            dict(children=None, binding=None, fresh_empty_page=True),
        ]:
            with self.subTest(changed), self.assertRaises(ValueError):
                inspect(dict(self.bound, **changed))
        tables = self.bound["binding"]["tables"]
        tables["tasks"] = tables["messages"]
        with self.assertRaises(ValueError):
            inspect(self.bound)

    def test_all_required_properties_are_bound_by_source_id_and_type(self):
        for table, binding in self.bound["binding"]["tables"].items():
            for name in binding["properties"]:
                for change in ({"id": "replacement"}, {"type": "url"}):
                    snap = deepcopy(self.bound)
                    snap["schemas"][binding["source"]][name].update(change)
                    with self.subTest(table=table, name=name, change=change), self.assertRaises(ValueError):
                        inspect(snap)

    def test_missing_or_ambiguous_exact_property_stops(self):
        for side in ("saved", "observed"):
            for change in (None, {"id": ""}, {"id": "missing"}, {"type": "date"}, "duplicate"):
                snap = deepcopy(self.bound)
                if side == "saved":
                    props = snap["binding"]["tables"]["messages"]["properties"]
                else:
                    props = snap["schemas"]["source-1"]
                if change is None:
                    del props["submitted_at_exact"]
                elif change == "duplicate":
                    props["submitted_at_exact"]["id"] = props["body"]["id"]
                else:
                    props["submitted_at_exact"].update(change)
                with self.subTest(side=side, change=change), self.assertRaises(ValueError):
                    inspect(snap)

    def test_owner_field_cannot_alias_a_bound_property(self):
        messages = self.bound["schemas"]["source-1"]
        messages["Owner field"] = dict(messages["submitted_at_exact"])
        with self.assertRaisesRegex(ValueError, "ambiguous property IDs"):
            inspect(self.bound)

    def test_renamed_select_still_checks_options(self):
        tasks = self.bound["schemas"]["source-2"]
        tasks["Progress"] = tasks.pop("status")
        tasks["Progress"]["select"]["options"].pop()
        with self.assertRaisesRegex(ValueError, "missing contract option"):
            inspect(self.bound)

    def test_unversioned_trial_and_other_projections_block_without_creates(self):
        for revision in (1, 3):
            self.bound["binding"]["projection_revision"] = revision
            with self.assertRaises(ValueError):
                inspect(self.bound)
        del self.bound["binding"]["projection_revision"]
        for table in self.bound["binding"]["tables"].values():
            del table["properties"]
        result = subprocess.run(
            [sys.executable, "-B", str(Path(__file__).with_name("workspace_setup_probe.py"))],
            input=json.dumps(self.bound),
            text=True,
            capture_output=True,
        )
        self.assertEqual(result.returncode, 1)
        output = json.loads(result.stdout)
        self.assertEqual(output["mode"], "blocked")
        self.assertEqual(output["creates"], [])
        self.assertIn("projection", output["reason"])
