import unittest
from copy import deepcopy
from workspace_setup_probe import inspect, layout, SELECT_OPTIONS


class WorkspaceSetup(unittest.TestCase):
    def setUp(self):
        tables = layout()
        pairs = {
            table: {"database": f"database-{i}", "source": f"source-{i}"} for i, table in enumerate(tables)
        }
        schemas = {}
        for table, fields in tables.items():
            observed = {}
            for name, kind in fields.items():
                observed[name] = {"type": "text" if kind == "rich_text" else kind}
                if kind == "select":
                    observed[name]["options"] = [{"name": opt} for opt in SELECT_OPTIONS[table, name]]
            schemas[pairs[table]["source"]] = observed
        self.bound = {
            "selected_root": "original",
            "observed_root": "original",
            "children": list(pairs.values()),
            "binding": {"root": "original", "tables": pairs},
            "schemas": schemas,
        }

    def test_empty_create_and_bound_inspect(self):
        fresh = dict(self.bound, children=[], binding=None, fresh_empty_page=True)
        creates = inspect(fresh)["creates"]
        self.assertEqual([entry["title"] for entry in creates], ["Participants", "Messages", "Tasks"])
        self.assertIn("\"operation\" SELECT('message', 'reply')", creates[1]["schema"])
        self.assertIn('"submitted_at" DATE', creates[1]["schema"])
        self.bound["schemas"]["source-2"]["Owner field"] = {"type": "text"}
        self.bound["children"].append({"database": "owner-db", "source": "owner-source"})
        self.assertEqual(inspect(self.bound), {"mode": "reuse", "creates": []})

    def test_incomplete_clone_renamed_or_unknown_stops(self):
        for changed in [
            dict(binding=None),
            dict(selected_root="copied"),
            dict(observed_root="copied"),
            dict(children=self.bound["children"][:-1]),
            dict(children=[], binding=None),
        ]:
            with self.subTest(changed), self.assertRaises(ValueError):
                inspect(dict(self.bound, **changed))
        for edit in ["rename", "change_type", "missing_option", "duplicate_binding"]:
            snap = deepcopy(self.bound)
            fields = snap["schemas"]["source-2"]
            if edit == "rename":
                fields["new name"] = fields.pop("criteria")
            elif edit == "change_type":
                fields["criteria"]["type"] = "number"
            elif edit == "missing_option":
                fields["status"]["options"].pop()
            else:
                snap["binding"]["tables"]["tasks"] = snap["binding"]["tables"]["messages"]
            with self.subTest(edit), self.assertRaises(ValueError):
                inspect(snap)
