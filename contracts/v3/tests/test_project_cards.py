"""Check private planning cards with no live accounts, project or topic."""

from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from uuid import uuid4

from scripts import package_skill as pack
from scripts import prepare_workshop_trial as trial


def settings():
    return {
        "pins": {key: str(uuid4()) for key in trial.PROJECT_FIELDS},
        "permission": "one-synthetic-project-any-author",
        "offset_seconds": {"b": 0, "c": 0, "muse": 0},
        "release_minute": 30,
        "expiry_minute": 120,
        "bound_seconds": 120,
    }


def regular_settings(mapping):
    return dict(permission=mapping["permission"], pins=mapping["pins"],
                jobs={k: "job-" + k for k in trial.NAMES})


class ProjectCards(unittest.TestCase):
    def setUp(self):
        self.start = datetime(2026, 12, 15, 11, 30, tzinfo=timezone.utc)
        self.mapping = settings()

    def test_each_reader_knows_both_routes_but_only_its_own_private_settings(self):
        cards = trial.render_project(self.mapping, self.start)
        self.assertEqual(set(cards), {"Outpost-B.md", "Outpost-C.md", "Outpost-Muse.md"})
        self.assertNotIn("### Project planning trial", pack.build(starter=True).decode())
        guide = pack.build(setup_guide=True).decode()
        self.assertIn("### Project planning trial", guide)
        for role, name in trial.NAMES.items():
            card = cards[f"Outpost-{name.split()[-1]}.md"]
            self.assertIn(trial.section(guide, "Project planning trial"), card)
            self.assertIn("2026-12-15T12:00:00Z", card)
            self.assertIn("2026-12-15T13:30:00Z", card)
            for peer in trial.NAMES:
                pins = self.mapping["pins"]
                self.assertIn(pins[peer], card)
                self.assertIn(pins[peer + "_page"].replace("-", ""), card)
                self.assertEqual(pins[peer + "_installation"] in card, peer == role)
                self.assertEqual(pins[peer + "_connection"] in card, peer == role)
            self.assertNotIn("Welcome guide", card)
            self.assertEqual("### Organizer" in card, role == "b")

    def test_reject_ambiguous_or_presupplied_project_and_mixed_modes(self):
        for change in ({"permission": True}, {"topic": "known"}, {"task_id": str(uuid4())},
                       {"permission": "read"}, {"project_id": str(uuid4())}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                trial.render_project({**self.mapping, **change}, self.start)
        for key in ("muse_page", "messages", "outpost", "c", "c_installation"):
            pins = self.mapping["pins"].copy()
            pins[key] = pins["b"].replace("-", "").upper()
            with self.subTest(key=key), self.assertRaises(ValueError):
                trial.render_project({**self.mapping, "pins": pins}, self.start)

    def test_work_backwards_from_stop_through_two_reads_and_both_answers(self):
        window = trial.project_window(self.mapping, self.start)
        at = lambda minutes: self.start + timedelta(minutes=minutes)
        self.assertEqual(window["release"], at(30))
        self.assertTrue(at(30) < window["finish"] < at(45))
        self.assertEqual(window["ask"], at(60))
        self.assertEqual(window["answer"], {"c": at(75), "muse": at(75)})
        self.assertEqual(window["plan"], at(90))
        self.assertEqual(set(window["quiet"].values()), {at(105)})
        self.mapping["offset_seconds"].update(c=180, muse=240)
        self.mapping["expiry_minute"] = 125
        staggered = trial.project_window(self.mapping, self.start)
        self.assertGreater(staggered["answer"]["muse"], staggered["answer"]["c"])
        self.assertLess(staggered["answer"]["muse"] + timedelta(seconds=120), staggered["plan"])
        self.assertGreater(min(staggered["quiet"].values()), staggered["plan"])

    def test_missing_margin_receipt_or_wake_fails_closed(self):
        for change in ({"expiry_minute": 105}, {"bound_seconds": 0}, {"bound_seconds": 900},
                       {"bound_seconds": 9 * 60}, {"early_seconds": 300},
                       {"bound_seconds": True}, {"release_minute": 1}, {"release_minute": -1},
                       {"offset_seconds": {"b": 0, "c": 0}}, {"expiry_minute": 10**10}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                trial.render_project({**self.mapping, **change}, self.start)

    def test_cli_roundtrip_and_existing_output(self):
        with TemporaryDirectory() as parent:
            dest = Path(parent) / "private"
            cmd = [sys.executable, "-B", str(Path(trial.__file__)), "--project",
                   "2099-12-15T11:30Z", str(dest)]
            def run(*args):
                return subprocess.run([*cmd, *args], input=json.dumps(self.mapping),
                                      text=True, capture_output=True)
            self.assertNotEqual(run("--organize").returncode, 0)
            self.assertFalse(dest.exists())
            result = run()
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(dest.stat().st_mode & 0o077, 0)
            record = json.loads((dest / "owner.json").read_text())
            self.assertEqual(record["run"], self.mapping["pins"]["run"])
            self.assertEqual(len(list(dest.glob("*.md"))), 3)
            self.assertNotEqual(run().returncode, 0)
            self.assertEqual(json.loads((dest / "owner.json").read_text()), record)

    def test_regular_cards_are_private_and_have_no_fixed_slots(self):
        mapping = regular_settings(self.mapping)
        guide = pack.build(setup_guide=True).decode()
        self.assertNotIn("### Planning on a regular visit", pack.build(starter=True).decode())
        for role, card in zip(trial.NAMES, trial.render_regular_project(mapping, self.start).values()):
            self.assertIn(trial.section(guide, "Planning on a regular visit"), card)
            self.assertIn(trial.section(guide, "Project message checks"), card)
            self.assertEqual(trial.section(guide, "Regular organizer") in card, role == "b")
            self.assertEqual(trial.section(guide, "Regular contributor") in card, role != "b")
            for peer, job in mapping["jobs"].items():
                self.assertIn(mapping["pins"][peer], card)
                self.assertIn(mapping["pins"][peer + "_page"].replace("-", ""), card)
                for value in (job, mapping["pins"][peer + "_installation"],
                              mapping["pins"][peer + "_connection"]):
                    self.assertEqual(value in card, peer == role)
            self.assertIn("Never create the page.", card)
            for time in ("15T11:30", "15T13:00", "15T13:30", "16T07:30", "16T10:30", "16T11:30"):
                self.assertIn("2026-12-" + time + "Z", card)
            for other in ("### Project planning trial", "reply cutoff", "observation slots"):
                self.assertNotIn(other, card)

    def test_regular_scope_and_jobs_are_exact(self):
        mapping = regular_settings(self.mapping)
        jobs = mapping["jobs"]
        pins = mapping["pins"]
        for change in (dict(permission=False), dict(jobs={}), dict(topic="known"),
                       dict(jobs=dict(jobs, c="JOB-B")), dict(jobs=dict(jobs, b="\n")),
                       dict(jobs=dict(jobs, b=1)), dict(jobs=dict(jobs, other="other")),
                       dict(pins=dict(pins, directory=pins["b"].replace("-", "").upper()))):
            with self.subTest(change=change), self.assertRaises(ValueError):
                trial.render_regular_project({**mapping, **change}, self.start)
        for time in (self.start.replace(second=1), self.start.replace(tzinfo=None)):
            with self.assertRaises(ValueError):
                trial.render_regular_project(mapping, time)

    def test_regular_command_fingerprints_the_exact_bytes(self):
        with TemporaryDirectory() as parent:
            dest = Path(parent) / "private"
            cmd = [sys.executable, "-B", trial.__file__, "--regular-project",
                   "2099-12-15T11:30Z", str(dest)]
            mapping = regular_settings(self.mapping)
            data = json.dumps(mapping)
            for args, content in ((["--project"], data), ([], '{"jobs":{},' + data[1:])):
                result = subprocess.run([*cmd, *args], input=content, text=True, capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(dest.exists())
            subprocess.run(cmd, input=data, text=True, check=True)
            self.assertEqual(dest.stat().st_mode & 0o077, 0)
            expected = trial.render_regular_project(mapping, self.start.replace(year=2099))
            hashes = {name: sha256(card.encode()).hexdigest() for name, card in expected.items()}
            self.assertEqual(json.loads((dest / "owner.json").read_text()),
                             {"run": self.mapping["pins"]["run"], "sha256": hashes})
            self.assertEqual({p.name: sha256(p.read_bytes()).hexdigest() for p in dest.glob("*.md")},
                             hashes)
