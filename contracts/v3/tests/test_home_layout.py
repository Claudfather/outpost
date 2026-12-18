"""Native-shaped, synthetic Home snapshots. No connection or Notion token."""

import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from uuid import UUID

from scripts import outpost_home as home


LAYOUT = json.loads(home.LAYOUT.read_text())
BASE = "https://app.notion.com/p/"
ACTIVITY = "An owner's **private** note\n\n<toggle>\nEarlier\n[Plan](https://example.org)\n</toggle>"


def fixture():
    ids = iter(str(UUID(int=i)) for i in range(1, 30))
    pins = dict(version=1, root=next(ids), home=next(ids), guide=next(ids),
                tasks_database=next(ids), tables={})
    snap = dict(complete=True, databases={}, views={}, schemas={})
    children = [f'<page url="{BASE}{pins["guide"]}">\nWelcome guide\n</page>']
    for key, spec in LAYOUT["views"].items():
        block, source, view = next(ids), next(ids), next(ids)
        columns = list(dict(spec["columns"]))
        if "sort" in spec:
            columns.append(spec["sort"][0])
        fields = {f"collectionProperty://{source}/key-{i}": {"name": name, "type": "text"}
                  for i, name in enumerate(columns)}
        pins["tables"][key] = dict(block=block, source=source, view=view, fields=fields)
        snap["schemas"][key] = copy.deepcopy(fields)
        state = dict(url="collection://" + source, schema={v["name"]: v for v in fields.values()})
        children.append(f'<database url="{BASE}{block}" data-source-url="collection://{source}" '
                        'inline="true"></database>')
        snap["databases"][key] = (
            f'<database url="{BASE}{block}" inline="true">\n<parent-page url="{BASE}{pins["home"]}"/>'
            f'\n<data-source url="collection://{source}">\n<data-source-state>\n{json.dumps(state)}'
            f'\n</data-source-state>\n<view url="view://{view}">\n</database>')
        config = dict(name=spec["name"], type="table", dataSourceUrl="collection://" + source,
                      displayProperties=[k for k, w in spec["columns"]],
                      columnWidths=dict(spec["columns"]), wrapCells=spec["wrap"])
        if "sort" in spec:
            k, order = spec["sort"]
            config["sorts"] = [dict(property=k, direction=order)]
        snap["views"][key] = f'<view url="view://{view}">\n{json.dumps(config)}\n</view>'
    snap["tasks_database"] = (
        f'<database url="{BASE}{pins["tasks_database"]}">\n<parent-page url="{BASE}{pins["guide"]}"/>'
        f'\n<data-source url="collection://{pins["tables"]["tasks"]["source"]}">\n</database>')
    snap["home"] = (
        f'<page url="{BASE}{pins["home"]}">\n<ancestor-path>\n<parent-page url="{BASE}{pins["root"]}"/>'
        '\n</ancestor-path>\n<properties>\n{"title":"Outpost · Home"}\n</properties>\n<content>\n'
        + "\n\n".join(children) + "\n</content>\n</page>")
    return pins, snap


def apply_page(snapshot, args):
    for update in args["content_updates"]:
        old = update["old_str"]
        assert snapshot["home"].count(old) == 1
        snapshot["home"] = snapshot["home"].replace(old, update["new_str"], 1)


class HomeLayout(unittest.TestCase):
    def setUp(self):
        self.pins, self.snap = fixture()

    def generate(self):
        return home.regenerate(LAYOUT, self.pins, self.snap)

    def test_existing_children_only_to_canonical_and_back(self):
        rendered, actions = self.generate()
        self.assertEqual(len(actions), 1)
        args = actions[0]["arguments"]
        self.assertEqual(set(args), {"page_id", "command", "content_updates"})
        self.assertEqual(args["command"], "update_content")
        apply_page(self.snap, args)
        self.assertEqual(self.generate(), (rendered, []))
        self.assertEqual(rendered.count("<database "), 5)
        self.assertTrue(rendered.startswith('<database url="' + BASE + self.pins["tables"]["projects"]["block"]))
        self.assertIn(home.uid(self.pins["tasks_database"]) + '" type="database">Tasks', rendered)
        self.assertLess(rendered.index("## What changed"), rendered.index("## Tasks and team"))
        self.assertEqual(LAYOUT["views"]["projects"]["columns"][0][0], "Project")
        self.assertFalse(LAYOUT["views"]["projects"]["wrap"])

    def test_complete_capture_required_even_for_matching_display(self):
        _, changes = self.generate()
        apply_page(self.snap, changes[0]["arguments"])
        for evidence in (None, False, "true", 1):
            with self.subTest(evidence=evidence), self.assertRaises(home.Hold):
                self.snap.pop("complete", None)
                if evidence is not None:
                    self.snap["complete"] = evidence
                self.generate()
        self.snap["complete"] = True
        self.snap["home"] = self.snap["home"].replace("## What changed", "## What changed\n\n<unknown />")
        with self.assertRaises(home.Hold):
            self.generate()

    def test_buried_projects_and_tall_rows_with_interrupted_restore(self):
        body, refs = home.page_parts(self.snap["home"], LAYOUT, self.pins)
        legacy = "\n\n".join([LAYOUT["previous_blocks"][0].format_map(refs),
                              LAYOUT["header"][2].format_map(refs), "## What changed", ACTIVITY,
                              "## Tasks and team", refs["guide"], refs["tasks"], refs["team"],
                              refs["recent_messages"], refs["projects"], refs["project_messages"]])
        self.snap["home"] = self.snap["home"].replace(body, legacy)
        original = self.snap["views"]["projects"]
        self.snap["views"]["projects"] = original.replace('"wrapCells": false', '"wrapCells": true')
        result, changes = self.generate()
        self.assertEqual(changes[0]["arguments"]["configure"], "WRAP CELLS false")
        self.assertEqual(changes[1]["page"], "home")
        self.assertNotIn("private", json.dumps(changes))
        self.assertIn("\n\n" + ACTIVITY + "\n\n", result)
        self.assertTrue(result.startswith(refs["projects"] + "\n\n<callout"))
        self.snap["views"]["projects"] = original
        self.assertEqual(self.generate(), (result, changes[1:]))
        apply_page(self.snap, changes[1]["arguments"])
        self.assertEqual(self.generate(), (result, []))

    def test_views_restore_specific_display_settings(self):
        views = self.snap["views"]
        views["project_messages"] = views["project_messages"].replace("ascending", "descending")
        views["projects"] = views["projects"].replace("340", "800").replace('["Project", ', '[')
        changes = self.generate()[1]
        self.assertEqual(changes[0]["arguments"]["configure"],
                         'SHOW "Project", "Brief", "Discussion"\nWIDTH "Project" 340, "Brief" 360, "Discussion" 330')
        self.assertEqual(changes[1]["arguments"]["configure"], 'SORT BY "submitted_at_exact" ASC')

    def test_projects_between_private_notes_and_prior_heading_pair(self):
        _, actions = self.generate()
        apply_page(self.snap, actions[0]["arguments"])
        _, refs = home.page_parts(self.snap["home"], LAYOUT, self.pins)
        layout = copy.deepcopy(LAYOUT)
        layout["previous_headings"].append([layout["header"][-1], layout["footer"][0]])
        layout["header"][-1], layout["footer"][0] = "## Activity", "## Team"
        quote = "An example of ## Tasks and team in a sentence"
        self.snap["home"] = self.snap["home"].replace(refs["projects"] + "\n\n", "").replace(
            "## Tasks and team", "\n\n".join([ACTIVITY, refs["projects"], quote, "## Tasks and team"]))
        result, changes = home.regenerate(layout, self.pins, self.snap)
        self.assertTrue(result.startswith(refs["projects"]))
        self.assertIn("\n\n".join(["## Activity", ACTIVITY, quote, "## Team"]), result)
        self.assertNotIn("private", json.dumps(changes))
        apply_page(self.snap, changes[0]["arguments"])
        self.assertEqual(home.regenerate(layout, self.pins, self.snap), (result, []))

    def test_only_migrate_link_to_pinned_projects_view(self):
        table = self.pins["tables"]["projects"]
        link = f'[Projects]({BASE}{table["block"]}?v={table["view"]})'
        self.snap["home"] = self.snap["home"].replace("<content>\n", "<content>\n" + link + "\n\n")
        result, changes = self.generate()
        foreign = copy.deepcopy(self.snap)
        foreign["home"] = foreign["home"].replace(table["view"], self.pins["guide"])
        with self.assertRaises(home.Hold):
            home.regenerate(LAYOUT, self.pins, foreign)
        apply_page(self.snap, changes[0]["arguments"])
        self.assertEqual(self.generate(), (result, []))

    def test_hold_on_nested_table_or_incomplete_move(self):
        _, changes = self.generate()
        apply_page(self.snap, changes[0]["arguments"])
        _, refs = home.page_parts(self.snap["home"], LAYOUT, self.pins)
        without = self.snap["home"].replace(refs["projects"] + "\n\n", "")
        for container in ("<toggle>", '<callout icon="!">', "```md", ""):
            with self.subTest(container=container):
                content = container + "\n\n" + refs["projects"] + "\n\n" if container else ""
                self.snap["home"] = without.replace("## Tasks and team", content + "## Tasks and team")
                with self.assertRaises(home.Hold):
                    self.generate()

    def test_same_name_replacement_or_missing_evidence_holds(self):
        for key, name in [("projects", "Brief"), ("recent_messages", "submitted_at_exact")]:
            for failure in ("id", "type", "missing", "duplicate", "unbound", "projection"):
                with self.subTest(key=key, failure=failure):
                    pins, snapshot = fixture()
                    schema = snapshot["schemas"][key]
                    prop = next(k for k, v in schema.items() if v["name"] == name)
                    if failure == "id":
                        schema[prop + "new"] = schema.pop(prop)
                    elif failure == "type":
                        schema[prop]["type"] = "date"
                    elif failure == "missing":
                        del snapshot["schemas"][key]
                    elif failure == "unbound":
                        del pins["tables"][key]["fields"][prop]
                    elif failure == "projection":
                        snapshot["databases"][key] = snapshot["databases"][key].replace('"text"', '"date"')
                    else:
                        schema[prop + "duplicate"] = schema[prop]
                    with self.assertRaises(home.Hold):
                        home.regenerate(LAYOUT, pins, snapshot)

    def test_reject_rebinding_unknown_content_or_filtered_views(self):
        pins, original = self.pins, self.snap
        projects = pins["tables"]["projects"]
        for section, key, before, after in (
            (None, "home", pins["root"], pins["home"]),
            (None, "home", projects["source"], pins["guide"]),
            (None, "home", "<content>\n", "<content>\nAn owner's note\n\n"),
            (None, "home", "<content>\n", "<content>\n## What changed\n\n"),
            (None, "tasks_database", pins["guide"], pins["root"]),
            ("databases", "projects", projects["view"], pins["root"]),
            ("views", "projects", projects["source"], pins["root"]),
            ("views", "projects", projects["view"], pins["root"]),
            ("views", "projects", '"type": "table"', '"type": "table", "filters": [1]'),
        ):
            with self.subTest(section=section, key=key, before=before):
                self.snap = copy.deepcopy(original)
                target = self.snap[section] if section else self.snap
                target[key] = target[key].replace(before, after)
                with self.assertRaises(home.Hold):
                    self.generate()

    def test_incomplete_or_alias_bindings_hold(self):
        self.pins["root"] = home.uid(self.pins["guide"])
        with self.assertRaises(home.Hold):
            self.generate()
        self.pins["tables"].pop("projects")
        with self.assertRaises(home.Hold):
            self.generate()

    def test_cli_private_export_no_overwrite_or_leak(self):
        with tempfile.TemporaryDirectory() as private:
            work = Path(private)
            binding, snapshot, out = work/"binding", work/"snapshot", work/"proposed"
            binding.write_text(json.dumps(self.pins))
            snapshot.write_text(json.dumps(self.snap))

            def run(command, *args):
                proc = subprocess.run([sys.executable, "-B", home.__file__, command,
                                       "--binding", binding, "--snapshot", snapshot, *args],
                                      capture_output=True, text=True)
                for value in (self.pins["home"], "sensitive-value", "Traceback"):
                    self.assertNotIn(value, proc.stdout + proc.stderr)
                return proc.returncode

            self.assertEqual(run("check"), 1)
            self.assertEqual(run("regenerate", "--output", out), 0)
            self.assertEqual((out/"Home.md").stat().st_mode & 0o077, 0)
            self.assertEqual(run("regenerate", "--output", out), 2)
            apply_page(self.snap, json.loads((out/"changes.json").read_text())[0]["arguments"])
            snapshot.write_text(json.dumps(self.snap))
            self.assertEqual(run("check"), 0)
            snapshot.write_text('{"sensitive-value":1,"sensitive-value":2}')
            self.assertEqual(run("check"), 2)
