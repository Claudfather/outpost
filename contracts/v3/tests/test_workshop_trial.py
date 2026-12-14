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
            fields = organizer.split("New Messages page fields")[1]
            for key, spec in load("notion-binding.fixture.json")["tables"]["messages"]["properties"].items():
                self.assertIn(spec.get("label", key), fields)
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

    def test_window(self):
        self.assertEqual(trial.schedule(self.start)["end"], "06:52 EST (11:52 UTC)")
        for instant in ("2026-12-14T23:57Z", "2026-11-01T06:03Z", "2026-03-08T06:56Z"):
            with self.assertRaises(ValueError):
                trial.schedule(datetime.fromisoformat(instant))
