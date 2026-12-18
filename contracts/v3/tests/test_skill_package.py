"""Offline packaging checks. Native installation and pickup need separate trials."""

import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import zipfile

from personal import EDITION, OPERATIONS, SCHEMA, load
from scripts import package_skill as pack
from scripts.prepare_workshop_trial import section


class SkillPackage(unittest.TestCase):
    def guide_section(self, guide, heading):
        _, marker, section = guide.partition(heading + "\n")
        self.assertTrue(marker, f"Missing guide section: {heading}")
        return section.split("\n### ", 1)[0]

    def test_personal_capabilities_match_reviewed_fixture(self):
        caps = json.loads((pack.ROOT / pack.CAPABILITIES).read_bytes())
        fixture = load("personal.fixture.json")
        for field in EDITION:
            self.assertIs(type(caps[field]), int)
            self.assertEqual(caps[field], fixture[field])
        self.assertEqual(caps["operations"], OPERATIONS.schema["properties"]["op"]["enum"])

    def test_all_portable_roles_use_the_native_prompt_bodies(self):
        expected = {"organizer", "synthesizer", "researcher", "architect", "challenger",
                    "product-strategist", "planner", "reviewer"}
        setup = pack.build(setup_guide=True).decode()
        starter = pack.build(starter=True).decode()
        with zipfile.ZipFile(io.BytesIO(pack.build())) as archive:
            agents = {name for name in archive.namelist() if name.startswith("agents/")}
            self.assertEqual(agents, {f"agents/{name}.md" for name in expected})
            skill = archive.read(pack.SKILL).decode()
            for agent in agents:
                prompt = archive.read(agent).decode()
                self.assertIn("tools: []", prompt)
                body = prompt.split("\n---\n")[1].strip()
                self.assertEqual(setup.count(body), 1)
                self.assertNotIn(body, starter)
                self.assertIn(f"(../../{agent})", skill)
                self.assertNotRegex(body, r"Outpost [BC]|Grok|Muse|Duet|\bdot\b")
        with self.assertRaises(ValueError):
            pack.agent_guide({agent: prompt.replace("tools: []", "tools: [Write]").encode()},
                             [Path(agent).stem])

    def test_only_the_personal_guide_resolves_with_both_notices(self):
        skill = (pack.ROOT / pack.SKILL).read_text(encoding="utf-8")
        self.assertRegex(skill, r"\A---\nname: outpost\ndescription: .+\n---\n")
        for name in (pack.GUIDE, pack.CAPABILITIES):
            self.assertIn(f"({Path(name).relative_to(Path(pack.SKILL).parent).as_posix()})", skill)
        notice = (pack.ROOT / "UPSTREAM.md").read_bytes().split(b"```text\n")[1].split(b"```")[0]
        self.assertEqual(hashlib.sha256(notice).hexdigest(),
                         "a37e0e9697144819e1d965176ac4ae5bc3fa02d11e7812036bbcadf6dafe2400")
        self.assertIn(b"Copyright (c) 2026 Outpost contributors", (pack.ROOT / "LICENSE").read_bytes())

    def test_packaged_setup_matches_project_fields_and_links(self):
        with zipfile.ZipFile(io.BytesIO(pack.build())) as archive:
            guide = archive.read(pack.GUIDE).decode()
            skill = archive.read(pack.SKILL).decode()
        for heading in ("Create a project", "Join or return", "Turn on team monitoring"):
            self.assertIn(f"## {heading}\n", guide)
            self.assertIn("references/personal.md#" + heading.lower().replace(" ", "-"), skill)
        self.assertIn("From · To · Message · Time", guide)
        schema = json.loads(guide.split("```json\n")[1].split("\n```")[0],
                            object_pairs_hook=pack.unique_fields)
        tables = load("notion-binding.fixture.json")["tables"]
        targets = {table["data_source_id"]: name.title() for name, table in tables.items()}
        expected = {}
        for name, table in tables.items():
            fields = expected[name.title()] = {}
            for key, prop in table["properties"].items():
                label = prop.get("label", key)
                if prop["type"] == "relation":
                    fields.setdefault("relation", {})[label] = targets[prop["relation"]["data_source_id"]]
                else:
                    fields.setdefault(prop["type"], []).append(label)
        self.assertEqual(list(schema), list(expected))
        self.assertEqual(schema, expected)

        home = self.guide_section(guide, "### One home")
        self.assertIn(home, pack.build(starter=True).decode())
        rows = [line.strip("| ").split(" | ") for line in home.splitlines()
                if line.startswith("| ")][2:]
        self.assertEqual(rows, [
            ["Tasks", "Tasks", "Task"],
            ["Team", "Participants", "Name · role · provider · status"],
            ["Recent messages", "Messages", "From · To · Message · Time · Task"],
        ])
        for _, source, fields in rows:
            allowed = {field for group in schema[source].values() for field in group}
            self.assertLessEqual(set(fields.split(" · ")), allowed)

    def test_home_navigation_reaches_all_editions_without_expanding_permissions(self):
        with zipfile.ZipFile(io.BytesIO(pack.build())) as archive:
            guide = archive.read(pack.GUIDE).decode()
        for label, content in (("plugin", guide), ("starter", pack.build(starter=True).decode()),
                               ("setup", pack.build(setup_guide=True).decode())):
            with self.subTest(edition=label):
                home = self.guide_section(content, "### One home")
                self.assertLess(home.index("**Projects → New**"), home.index("**Tasks → New**"))
                self.assertIn("Without a directory", home)
                route = self.guide_section(content, "### Follow a conversation")
                for field in ("Discussion", "Project messages", "Reply to", "submitted_at_exact"):
                    self.assertIn(field, route)
                self.assertIn("Personal cannot check out work", route)
                self.assertIn("never grants permission", route)

    def test_owner_can_add_a_row_without_joining_or_enabling_monitoring(self):
        with zipfile.ZipFile(io.BytesIO(pack.build())) as archive:
            guide = archive.read(pack.GUIDE).decode()
        for label, content in (("plugin", guide), ("starter", pack.build(starter=True).decode()),
                               ("setup", pack.build(setup_guide=True).decode())):
            with self.subTest(edition=label):
                route = section(content, "Add a project to Home")
                self.assertEqual(route, section(guide, "Add a project to Home"))
                join = content.split("## Join or return\n", 1)[1].split("1. **Match the project.", 1)[0]
                self.assertIn("(#add-a-project-to-home)", join)
                self.assertNotIn("Only the owner's explicit setup request permits creation", content)
                for check in ("direct owner request", "existing Projects", "one row", "**Project**",
                              "**Brief**", "**Discussion**", "prior attempt", "never retry",
                              "property IDs and types", "missing map", "rebound field",
                              "read it back", "same property IDs", "No call", "scheduled check"):
                    self.assertIn(check, route)

    def test_resume_requires_the_full_guide_and_separate_release(self):
        with zipfile.ZipFile(io.BytesIO(pack.build())) as archive:
            guide = archive.read(pack.GUIDE).decode()
            self.assertIn("references/personal.md#resume-an-existing-project",
                          archive.read(pack.SKILL).decode())
        setup = pack.build(setup_guide=True).decode()
        starter = pack.build(starter=True).decode()
        for name in ("Resume an existing project", "Private review only", "Comment on the project"):
            self.assertEqual(section(guide, name), section(setup, name))
            self.assertNotIn("### " + name, starter)
        self.assertIn("Start disabled", section(guide, "Resume an existing project"))
        every = self.guide_section(guide, "### What to do on every check")
        self.assertIn("](#resume-an-existing-project)", every)
        history = self.guide_section(guide, "### Follow a conversation")
        self.assertIn("server creation time", history)
        self.assertIn("discussion and reply links", history)
        self.assertIn("Never post", section(guide, "Private review only"))
        self.assertNotIn("Comment on the project", section(guide, "Available project visit"))

    def test_chat_setup_is_portable_and_does_not_turn_on_the_starter(self):
        setup = pack.build(setup_guide=True).decode()
        with zipfile.ZipFile(io.BytesIO(pack.build())) as archive:
            guide = archive.read(pack.GUIDE).decode()
            skill = archive.read(pack.SKILL).decode()
        heading = "## Set up from chat"
        prompt = guide.split(heading + "\n", 1)[-1].split("\n## ", 1)[0]
        self.assertIn(heading, guide)
        self.assertIn(prompt, setup)
        invitation = " ".join(line[2:] for line in prompt.splitlines() if line.startswith("> "))
        self.assertIn("https://github.com/chrisrogers37/outpost", invitation.split())
        for route in ("project’s Discussion", "task’s Messages", "original notes", "Don’t claim"):
            self.assertIn(route, invitation)
        self.assertIn("#set-up-from-chat", skill)
        self.assertNotIn(heading, pack.build(starter=True).decode())
        for term in ("your own routine", "when you’re active", "on request",
                     "Never create a second", "private drafts", "observed"):
            self.assertIn(term, prompt)

    def test_setup_guide_carries_installed_monitor_procedure_without_enabling_starter(self):
        with zipfile.ZipFile(io.BytesIO(pack.build())) as archive:
            guide = archive.read(pack.GUIDE).decode()
        setup = pack.build(setup_guide=True).decode()
        starter = pack.build(starter=True).decode()
        self.assertIn(guide.replace("](capabilities.json)", "](#catalog)"), setup)
        self.assertNotRegex(setup, r"\]\((?!#)")
        for edition in (guide, setup, starter):
            self.assertIn("blank ID or no discussion, pause invitations", edition)
            self.assertIn("Only the owner or a person explicitly authorized for setup", edition)
            self.assertIn("For a prepared task, reuse its ID and discussion", edition)
            self.assertIn("Never create, edit, claim or close a task", edition)
        skill = (pack.ROOT / pack.SKILL).read_text()
        self.assertIn("Before any manual, regular or early check", skill)
        self.assertIn("An update-only request authorizes no inbox read or profile write", skill)
        self.assertNotIn("## Check a staged update", starter)
        for expected in ("## Check a staged update", "one software directory", "24 hours",
                         "Every enrolled Bot", "only your exact Participants row", "regular wakes only",
                         "Keep the reply budget and reminders separate for each enrolled assistant"):
            self.assertIn(expected, setup)
        self.assertNotIn("## Turn on team monitoring", starter)
        every = self.guide_section(guide, "### What to do on every check")
        self.assertRegex(every, r"Available project\*\* .*\(#available-project-visit\)")
        self.assertRegex(every, r"Five-writer qualification\*\* .*\(#planning-on-a-regular-visit\)")
        self.assertIn("](#first-setup-of-a-title-only-page)", every)
        self.assertIn("scan alone", self.guide_section(guide, "### Organizer check"))
        self.assertNotIn("scan alone", every)
        self.assertIn("### Two-page comparison", setup)
        self.assertNotIn("### Two-page comparison", starter)
        intake = self.guide_section(guide, "### First setup of a title-only page")
        for rule in ("60 seconds", "physical page", "one winner", "45 seconds", "Never retry"):
            self.assertIn(rule, intake)
        self.assertNotIn("#first-setup-of-a-title-only-page", starter)
        self.assertNotIn("### First setup of a title-only page", starter)
        heading = "### While waiting for a reply"
        waiting = self.guide_section(guide, heading)
        self.assertIn("one check after five minutes", waiting)
        self.assertIn("30 seconds → 1 minute → 2 minutes → 4 minutes → 8 minutes", waiting)
        limits = waiting.partition("**Respect limits.**")[2]
        self.assertIn("five extra checks per regular interval per installation", limits)
        self.assertIn("regular check takes priority", waiting)
        self.assertIn("reset the wait, never the budget", waiting)
        self.assertNotIn(heading, starter)
        self.assertNotIn("Adaptive polling", starter)
        self.assertIn("## Enable a monitor only after proof", setup)
        self.assertIn("until paused", setup)
        self.assertIn("one question per selected recipient", setup)
        self.assertIn("one recommendation for the entire discussion", setup)
        self.assertIn((pack.ROOT / "LICENSE").read_text(), setup)
        with self.assertRaises(ValueError):
            pack.build(starter=True, setup_guide=True)

    def test_repeatable_local_build_exact_files_and_tamper_detection(self):
        def run(*args):
            return subprocess.run([sys.executable, "-B", pack.__file__, *args],
                                  capture_output=True, text=True)

        with TemporaryDirectory() as folder:
            starter = Path(folder) / "Outpost.md"
            setup = Path(folder) / "Outpost-setup.md"
            path = Path(folder) / "draft.zip"
            for target, options in ((starter, ["--starter"]), (setup, ["--setup-guide"]), (path, [])):
                created = run(*options, "--output", target)
                self.assertEqual(created.returncode, 0, created.stderr)
                data = target.read_bytes()
                self.assertEqual(data, pack.build(starter=target == starter, setup_guide=target == setup))
                self.assertEqual(created.stdout.strip(), f"{hashlib.sha256(data).hexdigest()}  {target}")
                self.assertEqual(run(*options, "--verify", target).returncode, 0)
                self.assertNotEqual(run(*options, "--output", target).returncode, 0)
                changed = Path(folder) / "changed"
                changed.write_bytes(data + b"changed")
                self.assertNotEqual(run(*options, "--verify", changed).returncode, 0)

            self.assertNotEqual(run("--verify", starter).returncode, 0)
            self.assertNotEqual(run("--starter", "--verify", setup).returncode, 0)
            self.assertNotEqual(run("--starter", "--setup-guide").returncode, 0)
            text = starter.read_text(encoding="utf-8")
            enrollment, discussion = text.split("### Start a discussion", 1)
            for term in ("get_version_changes", "view_version", "collectionProperty", "end_time"):
                self.assertIn(term, enrollment)
            fields = discussion.split("Logical message fields", 1)[1].split("`")[1]
            self.assertCountEqual(fields.split(), SCHEMA["$defs"]["message"]["required"])
            self.assertIn("On demand only", text)
            self.assertIn("## Join or return", text)
            self.assertIn("### Before and after each write", text)
            self.assertNotIn("## Enable a monitor", text)
            self.assertIn((pack.ROOT / pack.CAPABILITIES).read_text(), text)
            self.assertIn((pack.ROOT / "LICENSE").read_text(), text)
            self.assertNotRegex(text, r"\]\((?!#)")
            self.assertNotIn("00000000-0000-", text)
            with zipfile.ZipFile(path) as archive:
                self.assertEqual(archive.namelist(), sorted(pack.FILES))
                self.assertEqual(len(archive.namelist()), 22)
                for file in ("__main__.py", "reply_journal.py", "record_digest.py", "update.py"):
                    self.assertIn("skills/outpost/scripts/" + file, archive.namelist())
                for entry in archive.infolist():
                    self.assertEqual(entry.external_attr >> 16, 0o100644)
                    self.assertEqual(archive.read(entry), (pack.ROOT / entry.filename).read_bytes())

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
            caps = json.loads((root / pack.CAPABILITIES).read_bytes())
            helper = caps["reply_helper"]
            organizer = caps["organizer_helper"]
            for name, change in ((pack.CAPABILITIES, {"reply_helper": {**helper, "automatic": True}}),
                                 (pack.CAPABILITIES, {"reply_helper": {**helper, "automatic": 0}}),
                                 (pack.CAPABILITIES, {"organizer_helper": {**organizer, "automatic": True}}),
                                 (pack.CAPABILITIES, {"organizer_helper": helper}),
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
