"""Exercise the exact ZIP across processes and verify its private readback."""

from contextlib import closing
from copy import deepcopy
from io import StringIO
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
import unittest
from zipfile import ZipFile

from scripts import check_storage_trial, prepare_storage_trial


class StorageTrial(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.sample = self.root / "sample"
        self.zip = self.root / "trial.zip"
        self.zip.write_bytes(prepare_storage_trial.build())
        self.command = [sys.executable, "-I", "-B", self.zip]

    def step(self, action, *, hold=False):
        result = subprocess.run([*self.command, action], cwd=self.root, text=True,
                                capture_output=True, timeout=15)
        if hold:
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")
            self.assertTrue(result.stderr.startswith("hold:"))
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)

    def test_disposable_archive_contains_only_the_three_fixture_sources(self):
        self.assertEqual(self.zip.read_bytes(), prepare_storage_trial.build())
        with ZipFile(self.zip) as archive:
            self.assertEqual(archive.namelist(), ["__main__.py", "record_digest.py", "reply_journal.py"])
            for name in archive.namelist():
                path = Path(__file__).with_name("storage_trial.py") if name == "__main__.py" else (
                    Path(__file__).resolve().parents[3] / "skills/outpost/scripts" / name)
                self.assertEqual(archive.read(name), path.read_bytes())

    def test_two_processes_share_one_reservation_and_retries_only_read_it(self):
        setup = self.step("prepare")

        # Observe the actual INSERT in each child, without changing the ZIP.
        # Starting two processes alone can leave both writes entirely serial.
        probe = """
from pathlib import Path
import runpy, sqlite3, sys

connect = sqlite3.connect
def observed(*args, **kwargs):
    db = connect(*args, **kwargs)
    def trace(sql):
        if sql.startswith("INSERT INTO replies"):
            Path(sys.argv[1] + ".ready").touch()
    db.set_trace_callback(trace)
    return db
sqlite3.connect = observed
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
"""

        def writer(name):
            return subprocess.Popen([sys.executable, "-I", "-B", "-c", probe, self.zip, name],
                                    cwd=self.root, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        with closing(sqlite3.connect(self.sample / "pending.sqlite")) as db:
            db.execute("BEGIN IMMEDIATE")
            with writer("east") as east, writer("west") as west:
                deadline = time.monotonic() + 4
                while not all((self.root / name).exists() for name in ("east.ready", "west.ready")):
                    self.assertLess(time.monotonic(), deadline, "both writers must reach INSERT")
                    time.sleep(0.005)
                db.rollback()
                rows = []
                for proc in (east, west):
                    output, err = proc.communicate(timeout=15)
                    self.assertEqual(proc.returncode, 0, err)
                    rows.append(json.loads(output))
        snapshot = self.step("inspect")
        winner, overlap = check_storage_trial.verify(StringIO(json.dumps([setup, *rows, snapshot])))
        self.assertGreater(overlap, 0)
        retry = self.step(winner)["race"]
        self.assertIs(retry["won"], False)
        self.assertEqual(retry["sha256"], snapshot["race"]["sha256"])
        self.assertEqual(self.step("inspect")["race"], snapshot["race"])

    def test_lost_or_changed_state_cannot_initialize_or_resume(self):
        self.step("east", hold=True)
        self.step("prepare")
        self.step("prepare", hold=True)
        self.step("inspect", hold=True)
        self.step("west")
        pin = self.sample / "race.pin"
        pin.write_text("changed")
        self.step("inspect", hold=True)
        pin.unlink()
        self.step("east", hold=True)
        self.assertFalse(pin.exists())
        journal = self.sample / "pending.sqlite"
        journal.unlink()
        self.step("west", hold=True)
        self.assertFalse(journal.exists())

    def test_a_whole_directory_restore_loses_the_local_witness_too(self):
        # Negative control for this disposable setup only. A real monitor must
        # consult independent evidence before permitting any further send.
        self.step("prepare")
        snapshot = self.root / "before"
        shutil.copytree(self.sample, snapshot)
        first = self.step("east")
        self.sample.rename(self.root / "after")
        snapshot.rename(self.sample)
        second = self.step("west")
        self.assertEqual(first["seed"], second["seed"])
        self.assertIs(first["race"]["won"], True)
        self.assertIs(second["race"]["won"], True)
        self.assertNotEqual(first["race"]["sha256"], second["race"]["sha256"])

    def test_checker_distinguishes_overlap_and_rejects_inconsistent_receipts(self):
        rows = [self.step(name) for name in ("prepare", "east", "west", "inspect")]

        def check(data):
            return check_storage_trial.verify(StringIO(json.dumps(data)))

        self.assertEqual(check(rows), ("east", 0))
        # Synthetic intervals for the checker. CI does not need a timing threshold.
        for row, (begin, end) in zip(rows, [(0, 1), (2, 6), (3, 7), (8, 9)]):
            row["start"] = f"2026-12-14T00:00:00.00{begin}+00:00"
            row["end"] = f"2026-12-14T00:00:00.00{end}+00:00"
        self.assertEqual(check(rows), ("east", 3))
        for index, field, value in (
            (0, "seed", {"won": 1}), (1, "race", {"marker": rows[3]["race"]["marker"]}),
            (2, "race", {"won": True}), (2, "seed", {"sha256": "changed"}),
            (3, "race", {"marker": rows[3]["seed"]["marker"]}),
        ):
            changed = deepcopy(rows)
            changed[index][field].update(value)
            with self.subTest(index=index, field=field), self.assertRaises(ValueError):
                check(changed)
        rows[3]["start"] = rows[1]["start"]
        with self.assertRaises(ValueError):
            check(rows)
        result = subprocess.run([sys.executable, "-B", check_storage_trial.__file__],
                                input=json.dumps(rows), capture_output=True, text=True, timeout=15)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr.strip(), "hold: cannot confirm the storage trial")
