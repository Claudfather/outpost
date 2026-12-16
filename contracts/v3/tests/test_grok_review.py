"""Groundskeeper-style private-skill checks are local evidence only."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zipfile

from scripts import grok_review as grok
from scripts import package_skill as pack


class GrokReview(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.archive = self.folder / "personal.zip"
        self.archive.write_bytes(pack.build())

    def test_reviewed_package_and_native_description(self):
        revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=pack.ROOT, text=True).strip()
        receipt = self.folder / "review.json"
        args = [sys.executable, "-B", "-m", "scripts.grok_review", "--rev", revision,
                "--package", str(self.archive), "--output", str(receipt)]
        result = subprocess.run(args, cwd=pack.ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.split()[0], hashlib.sha256(receipt.read_bytes()).hexdigest())
        data = json.loads(receipt.read_bytes())
        self.assertEqual(data["source_commit"], revision)
        self.assertEqual(data["artifacts"], {"personal.zip": grok.stamp(pack.build())})
        self.assertEqual(set(data["members"]), set(pack.FILES))
        self.assertEqual(data["stage"], "/workspace/outpost/releases/" + revision)
        pointer = data["pointer"]
        self.assertEqual((pointer["scope"], pointer["name"]), ("user", "outpost"))
        self.assertIn("description: " + pointer["description"] + "\n", (pack.ROOT / pack.SKILL).read_text())
        self.assertIn(data["stage"] + "/" + pack.SKILL, pointer["body"])
        self.assertIn(f"chrisrogers37/outpost, commit {revision}", pointer["body"])
        self.assertIn(f"https://github.com/chrisrogers37/outpost/blob/{revision}/docs/setup/personal-package.md",
                      pointer["body"])
        self.assertIn("Never search directories for enrollment", pointer["body"])
        self.assertIn("If this Bot’s private record is unknown, stop", pointer["body"])
        self.assertIn("stop before inbox", pointer["body"])
        for name in (pack.SKILL, pack.GUIDE, pack.CAPABILITIES, *pack.AGENTS):
            self.assertIn(hashlib.sha256((pack.ROOT / name).read_bytes()).hexdigest(), pointer["body"])
        self.assertNotIn(str(self.folder), receipt.read_text())
        self.assertNotEqual(subprocess.run(args, cwd=pack.ROOT, capture_output=True).returncode, 0)

    def test_unpinned_tampered_or_modified_local_source(self):
        with self.assertRaisesRegex(ValueError, "full reviewed commit"):
            grok.review("main", self.archive)
        self.archive.write_bytes(pack.build() + b"changed")
        with self.assertRaisesRegex(ValueError, "differs from the local"):
            grok.review("0" * 40, self.archive)
        revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=pack.ROOT, text=True).strip()
        with zipfile.ZipFile(self.archive) as source:
            files = {name: source.read(name) for name in pack.FILES}
        with zipfile.ZipFile(self.archive, "w") as target:
            for name, data in files.items():
                target.writestr(name, data + (b"extra" if name == pack.GUIDE else b""))
        with patch.object(pack, "build", return_value=self.archive.read_bytes()):
            with self.assertRaisesRegex(ValueError, "reviewed source differs"):
                grok.review(revision, self.archive)

    def test_snapshot_compares_actual_members_without_extracting(self):
        files = {name: (pack.ROOT / name).read_bytes() for name in pack.FILES}
        members = {name: grok.stamp(data) for name, data in files.items()}
        snapshot = self.folder / "snapshot.zip"
        for case in ("repacked", "extra", "missing", "duplicate", "link", "same-length edit"):
            with self.subTest(case=case):
                with zipfile.ZipFile(snapshot, "w") as target:
                    for name, data in files.items():
                        if name == pack.GUIDE and case == "missing":
                            continue
                        entry = zipfile.ZipInfo(name)
                        entry.external_attr = 0o100644 << 16
                        if name == pack.GUIDE and case == "link":
                            entry.external_attr = 0o120777 << 16
                        if name == pack.GUIDE and case == "same-length edit":
                            data = b"!" + data[1:]
                        target.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED)
                    if case == "extra":
                        target.writestr("private-setting.json", b"extra")
                    if case == "duplicate":
                        with self.assertWarns(UserWarning):
                            target.writestr(pack.SKILL, files[pack.SKILL])
                if case == "repacked":
                    self.assertNotEqual(snapshot.read_bytes(), self.archive.read_bytes())
                    grok.compare_snapshot(snapshot, members)
                else:
                    with self.assertRaises(ValueError):
                        grok.compare_snapshot(snapshot, members)
        self.assertEqual(set(self.folder.iterdir()), {snapshot, self.archive})
