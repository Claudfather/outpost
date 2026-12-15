"""Offline packaging checks. Native installation and pickup need separate trials."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import zipfile

from personal import EDITION, OPERATIONS, load
from scripts import package_skill as pack


class SkillPackage(unittest.TestCase):
    def test_personal_capabilities_match_reviewed_fixture(self):
        caps = json.loads((pack.ROOT / pack.CAPABILITIES).read_bytes())
        fixture = load("personal.fixture.json")
        for field in EDITION:
            self.assertIs(type(caps[field]), int)
            self.assertEqual(caps[field], fixture[field])
        self.assertEqual(caps["operations"], OPERATIONS.schema["properties"]["op"]["enum"])

    def test_only_the_personal_guide_resolves_with_both_notices(self):
        skill = (pack.ROOT / pack.SKILL).read_text(encoding="utf-8")
        self.assertRegex(skill, r"\A---\nname: outpost\ndescription: .+\n---\n")
        for name in (pack.GUIDE, pack.CAPABILITIES):
            self.assertIn(f"({Path(name).relative_to(Path(pack.SKILL).parent).as_posix()})", skill)
        notice = (pack.ROOT / "UPSTREAM.md").read_bytes().split(b"```text\n")[1].split(b"```")[0]
        self.assertEqual(hashlib.sha256(notice).hexdigest(),
                         "a37e0e9697144819e1d965176ac4ae5bc3fa02d11e7812036bbcadf6dafe2400")
        self.assertIn(b"Copyright (c) 2026 Outpost contributors", (pack.ROOT / "LICENSE").read_bytes())

    def test_repeatable_local_build_exact_files_and_tamper_detection(self):
        def run(*args):
            return subprocess.run([sys.executable, "-B", pack.__file__, *args],
                                  capture_output=True, text=True)

        with TemporaryDirectory() as folder:
            path = Path(folder) / "draft.zip"
            created = run("--output", path)
            self.assertEqual(created.returncode, 0, created.stderr)
            self.assertEqual(created.stdout.strip(), f"{hashlib.sha256(pack.build()).hexdigest()}  {path}")
            self.assertNotEqual(run("--output", path).returncode, 0)
            self.assertEqual(run("--verify", path).returncode, 0)
            with zipfile.ZipFile(path) as archive:
                self.assertEqual(archive.namelist(), sorted(pack.FILES))
                self.assertEqual(len(archive.namelist()), 13)
                for file in ("__main__.py", "reply_journal.py", "record_digest.py"):
                    self.assertIn("skills/outpost/scripts/" + file, archive.namelist())
                for entry in archive.infolist():
                    self.assertEqual(entry.external_attr >> 16, 0o100644)
                    self.assertEqual(archive.read(entry), (pack.ROOT / entry.filename).read_bytes())
            path.write_bytes(path.read_bytes() + b"changed")
            self.assertNotEqual(run("--verify", path).returncode, 0)

    def test_rejects_links_hooks_and_drift(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            for name in pack.FILES:
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_bytes((pack.ROOT / name).read_bytes())
            (root / "private.txt").write_text("excluded")
            self.assertEqual(pack.build(root), pack.build())
            catalog = json.loads((root / pack.CATALOGS[1]).read_bytes())
            self.assertEqual(catalog["plugins"][0]["source"], {"source": "local", "path": "./"})
            # A URL source makes Codex try to clone the unpacked archive as a Git repository.
            catalog["plugins"][0]["source"] = {"source": "url", "url": "./"}
            helper = json.loads((root / pack.CAPABILITIES).read_bytes())["reply_helper"]
            for name, change in ((pack.CAPABILITIES, {"reply_helper": {**helper, "automatic": True}}),
                                 (pack.CAPABILITIES, {"reply_helper": {**helper, "automatic": 0}}),
                                 (pack.MANIFESTS[1], {"hooks": {"extra": True}}),
                                 (pack.CATALOGS[1], catalog),
                                 (pack.MANIFESTS[0], {"version": pack.VERSION + "-unknown"}),
                                 (pack.CATALOGS[1], {"hooks": {}}),
                                 (pack.CAPABILITIES, {"projection_revision": True}),
                                 (pack.CAPABILITIES, {"grants": ["write"]}),
                                 (pack.CAPABILITIES, {"operations": ["claim"]})):
                path = root / name
                original = path.read_bytes()
                path.write_text(json.dumps({**json.loads(original), **change}))
                with self.subTest(change=change), self.assertRaises(ValueError):
                    pack.build(root)
                path.write_bytes(original)
            (root / "skills").rename(root / "other")
            (root / "skills").symlink_to("other", target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "symlink"):
                pack.build(root)
