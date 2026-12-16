"""Offline wake rehearsal with the launcher from the packaged ZIP."""

from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zipfile

from scripts import package_skill as pack
from skills.outpost.scripts import update


def digest(data):
    return hashlib.sha256(data).hexdigest()


class UpdateTrial(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.store = self.root / "software"
        self.store.mkdir()
        self.base = pack.build()
        (self.store / "bootstrap.zip").write_bytes(self.base)
        self.launcher = self.root / "update.py"
        with zipfile.ZipFile(io.BytesIO(self.base)) as archive:
            self.launcher.write_bytes(archive.read("skills/outpost/scripts/update.py"))
        series, revision = pack.VERSION.rsplit(".", 1)
        self.new = f"{series}.{int(revision) + 1}"
        self.candidate = self.release(self.new)
        self.incoming = self.store / "incoming.zip"
        self.pins = (digest(self.base), digest(self.candidate))

    def release(self, version, change=None):
        source = io.BytesIO(self.base)
        target = io.BytesIO()
        with zipfile.ZipFile(source) as current, zipfile.ZipFile(target, "w") as candidate:
            for entry in current.infolist():
                data = current.read(entry)
                if entry.filename.endswith(".json"):
                    data = data.replace(pack.VERSION.encode(), version.encode())
                if entry.filename == pack.GUIDE:
                    data += b"\nTrial readback marker.\n"
                if change:
                    data = change(entry, data)
                if data is not None:
                    candidate.writestr(entry, data)
        return target.getvalue()


    def run_cli(self, *options, pins=None):
        return subprocess.run([sys.executable, "-I", "-B", self.launcher, self.store,
                               *(pins or self.pins), *options], capture_output=True, text=True, cwd=self.root, timeout=10)

    def test_two_bots_one_activation_independent_fresh_readbacks(self):
        settings = {"B": b"organizer, journal 12, 15 min", "C": b"contributor, journal 47, 15 min"}
        for name, data in settings.items():
            (self.root / name).write_bytes(data)
        self.incoming.write_bytes(self.candidate)
        first = self.run_cli("--guide")
        self.assertEqual(json.loads(first.stdout.splitlines()[0])["state"], "ready")
        self.assertNotIn("Trial readback marker", first.stdout)
        with ThreadPoolExecutor(max_workers=2) as workers:
            results = list(workers.map(lambda _: self.run_cli("--check", "--guide"), settings))
        self.assertCountEqual([json.loads(r.stdout.splitlines()[0])["state"] for r in results],
                              ["activated", "current"])
        self.incoming.unlink()
        for result in results + [self.run_cli("--guide")]:
            self.assertEqual(result.returncode, 0, result.stderr)
            receipt = json.loads(result.stdout.splitlines()[0])
            self.assertEqual((receipt["version"], receipt["sha256"]), (self.new, self.pins[1]))
            self.assertIn("Trial readback marker", result.stdout)
            self.assertNotIn("journal 47", result.stdout)
        for name, data in settings.items():
            self.assertEqual((self.root / name).read_bytes(), data)
        self.assertEqual((self.store / "bootstrap.zip").read_bytes(), self.base)

    def test_missing_then_staged_daily_limit_across_restarts(self):
        def wake(when, check=True):
            with patch.object(update.time, "time", return_value=when):
                return update.load(self.store, *self.pins, check=check)[0]
        self.assertEqual(wake(100, False), "ready")
        self.assertFalse((self.store / "last-attempt").exists())
        self.assertEqual(wake(100), "held")
        self.incoming.write_bytes(self.candidate)
        self.assertEqual(wake(100 + update.DAY - 1), "held")
        with self.assertRaises(ValueError):
            wake(99)
        self.assertEqual(wake(100 + update.DAY, False), "held")
        self.assertEqual(wake(100 + update.DAY), "activated")
        self.assertEqual(wake(100 + 2 * update.DAY), "current")

    def test_damaged_check_marker_cannot_block_another_process(self):
        marker = self.store / "last-attempt"
        for make in (lambda: marker.write_bytes(b"0" * 13), lambda: os.mkfifo(marker),
                     lambda: marker.symlink_to("unknown"), lambda: marker.write_bytes(b"1_2")):
            make()
            self.assertNotEqual(self.run_cli("--check").returncode, 0)
            marker.unlink()
        self.assertEqual(json.loads(self.run_cli().stdout)["state"], "ready")

    def test_interrupted_promotion_keeps_bootstrap_and_budget(self):
        replace = update.os.replace

        def interrupt(path, target):
            if target.name == "active.zip":
                raise OSError("interrupted before rename")
            replace(path, target)

        self.incoming.write_bytes(self.candidate)
        with patch.object(update.os, "replace", side_effect=interrupt):
            self.assertEqual(update.load(self.store, *self.pins, check=True)[0], "held")
        self.assertFalse((self.store / "active.zip").exists())
        self.assertEqual(json.loads(self.run_cli("--check").stdout),
                         {"state": "held", "version": pack.VERSION, "sha256": self.pins[0]})

    def test_tampered_staging_and_invalid_active_or_pins(self):
        self.incoming.write_bytes(self.candidate + b"modified")
        self.assertEqual(json.loads(self.run_cli("--check").stdout)["state"], "held")
        (self.store / "active.zip").write_bytes(b"private unrelated data")
        for args in (self.pins, (self.pins[0], "unknown"), (self.pins[1], self.pins[1])):
            result = self.run_cli("--guide", pins=args)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")
            self.assertNotIn(str(self.store), result.stderr)
        (self.store / "active.zip").unlink()
        (self.store / "bootstrap.zip").write_bytes(self.candidate)
        self.assertNotEqual(self.run_cli().returncode, 0)

    def test_even_pinned_incompatible_packages_are_held(self):
        def link(entry, data):
            if entry.filename == pack.GUIDE:
                entry.external_attr = 0o120777 << 16
            return data

        samples = [b"bad zip", self.release("0.0.0"), self.release(pack.VERSION), self.release("9.0.0"),
                   self.release(self.new, link),
                   self.release(self.new, lambda e, d: None if e.filename == "LICENSE" else d)]
        for name in (pack.SKILL, pack.AGENTS[0], pack.CAPABILITIES, pack.MANIFESTS[1], "skills/outpost/scripts/update.py"):
            samples.append(self.release(self.new, lambda e, d: d + b" " if e.filename == name else d))
        for candidate in samples:
            with self.subTest(digest=digest(candidate)):
                self.incoming.write_bytes(candidate)
                state, package = update.load(self.store, self.pins[0], digest(candidate), check=True)
                self.assertEqual((state, package[0]), ("held", pack.VERSION))
                self.assertFalse((self.store / "active.zip").exists())
                (self.store / "last-attempt").unlink()
