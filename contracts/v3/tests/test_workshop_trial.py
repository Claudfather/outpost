"""Offline checks for the maintainer's three-assistant trial."""

from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from uuid import UUID, uuid4

from personal import load
from scripts import prepare_workshop_trial as trial


class WorkshopTrial(unittest.TestCase):
    def setUp(self):
        self.mapping = {key: str(uuid4()) for key in trial.FIELDS}
        self.start = datetime(2026, 12, 14, 11, 39, tzinfo=timezone.utc)

    def assert_message_fields(self, fields):
        properties = load("notion-binding.fixture.json")["tables"]["messages"]["properties"]
        for key, spec in properties.items():
            self.assertIn(spec.get("label", key), fields)

    def test_private_cards_and_owner_record(self):
        with TemporaryDirectory() as parent:
            output = Path(parent) / "trial"
            command = [sys.executable, "-B", trial.__file__, "2099-07-15T12:00Z", str(output)]
            data = json.dumps(self.mapping)
            subprocess.run(command, text=True, input=data, check=True)
            owner = (output / "owner.json").read_text()
            ids = json.loads(owner)
            self.assertEqual(len(set(map(UUID, ids.values()))), 6)
            self.assertEqual(output.stat().st_mode & 0o077, 0)
            organizer = (output / "Outpost-B.md").read_text()
            self.assert_message_fields(organizer.split("New Messages page fields")[1])
            for moment in ("08:00 EDT", "08:04 EDT", "08:08 EDT", "08:13 EDT"):
                self.assertIn(moment, organizer)
            for name, role, other in (("C", "c", "muse"), ("Muse", "muse", "c")):
                card = (output / f"Outpost-{name}.md").read_text()
                self.assertIn("once 08:04 EDT (12:04 UTC), stop before 08:08 EDT", card)
                for field in ("b", role, "task_id", "discussion", "messages"):
                    self.assertIn(self.mapping[field], card)
                for field in ("q", "r"):
                    self.assertIn(ids[field + role[0]], organizer)
                    self.assertIn(ids[field + role[0]], card)
                    self.assertNotIn(ids[field + other[0]], card)
                self.assertNotIn(ids["final"], card)
                self.assertNotIn(self.mapping[other], card)
                self.assertNotIn(UUID(self.mapping[other + "_page"]).hex, card)
            retry = subprocess.run(command, text=True, input=data, capture_output=True)
            self.assertNotEqual(retry.returncode, 0)
            self.assertEqual((output / "owner.json").read_text(), owner)

    def test_reject_mixed_or_extra_routing(self):
        for change in (dict(muse=UUID(self.mapping["b"]).hex), dict(b="use another page"),
                       dict(title="an arbitrary instruction"), dict(task_id=str(UUID(int=0)))):
            with self.assertRaises(ValueError):
                trial.render(self.mapping | change, self.start, {})

    def inbox_map(self):
        return {k: str(uuid4()) for k in trial.INBOX_FIELDS} | {
            "baseline": [str(uuid4()), str(uuid4())],
        }

    def test_discovery_before_any_task_exists(self):
        mapping = self.inbox_map()
        with TemporaryDirectory() as parent:
            output = Path(parent) / "inbox"
            command = [sys.executable, "-B", trial.__file__, "--discover",
                       "2099-07-15T12:00Z", str(output)]
            subprocess.run(command, text=True, input=json.dumps(mapping), check=True)
            owner = json.loads((output / "owner.json").read_text())
            self.assertEqual(set(owner), {"run"})
            self.assertEqual(output.stat().st_mode & 0o077, 0)
            for key, who in trial.NAMES.items():
                short = who.split()[-1]
                card = (output / f"Outpost-{short}.md").read_text()
                self.assertIn(f"Outpost inbox {short} {owner['run'][:6]}", card)
                self.assertIn("08:00 EDT" if key == "b" else "08:02 EDT", card)
                last = "08:35 EDT (12:35 UTC)" if key == "b" else "08:37 EDT (12:37 UTC)"
                self.assertIn(last, card)
                self.assertIn("08:40 EDT (12:40 UTC)", card)
                self.assertIn("fresh logical task_id", card)
                self.assertIn("new UUID", card)
                self.assertIn("Never claim, start or close tasks", card)
                self.assert_message_fields(card.split("## Add a new page in Messages only")[1])
                for field in ("project", "tasks", "taskview", "messages", "messageview"):
                    self.assertIn(mapping[field], card)
                for old in mapping["baseline"]:
                    self.assertIn(old, card)
                for peer in trial.NAMES:
                    include = key == "b" or peer in ("b", key)
                    self.assertEqual(mapping[peer] in card, include)
                    self.assertEqual(UUID(mapping[peer + "_page"]).hex in card, include)
                    self.assertEqual(trial.INBOX_ROLES[peer] in card, key == peer)

    def test_discovery_rejects_assigned_task_and_ambiguous_history(self):
        mapping = self.inbox_map()
        for change in (dict(task_id=str(uuid4())), dict(message_id=str(uuid4())),
                       dict(baseline=[]), dict(baseline=[mapping["b"]]),
                       dict(baseline=mapping["baseline"] * 2), dict(baseline=["instructions"]),
                       dict(muse_page=mapping["c_page"])):
            with self.subTest(change=change), self.assertRaises(ValueError):
                trial.render_inbox(mapping | change, self.start, str(uuid4()))
        with self.assertRaises(ValueError):
            trial.render_inbox(mapping, datetime.fromisoformat("2026-12-14T23:30Z"), str(uuid4()))

    def organizer_map(self):
        pins = self.inbox_map()
        pins["baseline"] = {key: str(uuid4()) for key in pins["baseline"]}
        for field in ("", "_page"):
            pins["dot" + field] = pins.pop("muse" + field)
        return pins

    def test_organizer_uses_packaged_roles_and_only_the_approved_pair(self):
        import io
        import zipfile
        from scripts import package_skill as pack
        pins = self.organizer_map()
        cards = trial.render_organizer(pins, self.start, str(uuid4()))
        self.assertEqual(set(cards), {"Outpost-B.md", "Outpost-C.md", "Outpost-dot.md"})
        with zipfile.ZipFile(io.BytesIO(pack.build())) as archive:
            guide = archive.read(pack.GUIDE).decode()
        for name, card in cards.items():
            lead = name == "Outpost-B.md"
            role = "Organizer" if lead else "Contributor"
            self.assertIn(guide.split(f"### {role} check\n\n")[1].split("\n\n")[0], card)
            self.assertEqual("initialize only the blank" in card, lead)
            self.assertEqual("Reject a prefilled ID" in card, lead)
            self.assertEqual("last question expires" in card, lead)
            self.assertEqual("Begin only before 07:34 EST" in card, lead)
            for rule in ("Reject any reused task ID", "expires 25 minutes after",
                         "no-answer outcome is terminal", "conflicting organizer"):
                self.assertIn(rule, card)
            self.assertNotIn("Studio ·", card)
            for key, page in pins["baseline"].items():
                self.assertIn(key, card)
                self.assertIn(UUID(page).hex, card)
            for key, own_file in (("c", "Outpost-C.md"), ("dot", "Outpost-dot.md")):
                expected = lead or name == own_file
                self.assertEqual(pins[key] in card, expected)
                self.assertEqual(UUID(pins[key + "_page"]).hex in card, expected)
            self.assertIn("06:39 EST" if lead else "06:41 EST", card)
            self.assertIn("08:09 EST", card)
            self.assert_message_fields(card.split("## Add a new page in Messages only")[1])

    def test_only_the_initializer_sees_excluded_blanks_and_checks_drafts(self):
        old = str(uuid4())
        pins = self.organizer_map() | {"excluded_blank_pages": [old]}
        cards = trial.render_organizer(pins, self.start, str(uuid4()))
        for name, card in cards.items():
            lead = name == "Outpost-B.md"
            self.assertEqual(UUID(old).hex in card, lead)
            self.assertEqual("60 seconds" in card, lead)
            self.assertEqual("physical page" in card, lead)
            self.assertEqual("scan alone" in card, lead)
            self.assertNotIn("two-page comparison", card.lower())
            self.assertIn("original message evidence independently", card)
            self.assertNotIn("Check its title and optional brief in place", card)
            if not lead:
                self.assertIn("Check your addressed inbox first", card)
                self.assertNotIn("scan the full pinned Tasks view", card)
        for excluded in (old, [old, UUID(old).hex], [pins["c"]], [next(iter(pins["baseline"].values()))],
                         [str(UUID(int=0))], ["missing"]):
            with self.subTest(excluded=excluded), self.assertRaises(ValueError):
                trial.render_organizer(pins | {"excluded_blank_pages": excluded}, self.start, str(uuid4()))

    def test_organizer_rejects_bad_history_or_preassigned_work(self):
        pins = self.organizer_map()
        first = next(iter(pins["baseline"]))
        duplicate = json.dumps(pins).replace(f'"{first}":', f'"{first}": "{uuid4()}", "{first}":')
        with TemporaryDirectory() as folder:
            output = Path(folder) / "team"
            command = [sys.executable, "-B", trial.__file__, "--organize",
                       "2099-07-15T12:00Z", str(output)]
            self.assertNotEqual(subprocess.run(command, input=duplicate, text=True,
                                               capture_output=True).returncode, 0)
            self.assertFalse(output.exists())
            subprocess.run(command, input=json.dumps(pins), text=True, check=True)
            self.assertTrue((output / "Outpost-B.md").exists())
        for change in (dict(task_id=str(uuid4())), dict(baseline={}),
                       dict(baseline={str(uuid4()): pins["tasks"]}),
                       dict(dot=pins["c"]), dict(dot_page=pins["b_page"]),
                       dict(question="choose for them"), dict(baseline=pins["baseline"].keys())):
            with self.assertRaises(ValueError):
                trial.render_organizer(pins | change, self.start, str(uuid4()))

    def test_window(self):
        self.assertEqual(trial.schedule(self.start)["end"], "06:52 EST (11:52 UTC)")
        for instant in ("2026-12-14T23:57Z", "2026-11-01T06:03Z", "2026-03-08T06:56Z"):
            with self.assertRaises(ValueError):
                trial.schedule(datetime.fromisoformat(instant))
