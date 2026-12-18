"""Available participation is independent of five-writer qualification."""

from dataclasses import asdict, replace
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from installed import digest, initialize
from project_start import Available, Visit, available_step, opening_snapshot, save_once, step_key
from test_project_cards import regular_settings, trial, pack
from test_project_start import ProjectFixture, fresh
from skills.outpost.scripts.update import check_patch


def preview(**scheduled):
    team = {k: {"mode": "on_demand"} for k in trial.REGULAR_TEAM}
    team.update(scheduled)
    return {
        "participation": team,
        "pins": {k: fresh() for k in trial.project_fields(team, scheduled)},
        "post_limit": 2 * sum(p["mode"] == "post" for p in scheduled.values()),
        "permission": "one-synthetic-project-any-author",
    }


WRITER = dict(mode="post", job="only-writer", interval_minutes=15, recipient="b")
READER = dict(mode="private_draft", job="only-reader", interval_minutes=60)


class AvailableCards(unittest.TestCase):
    start = datetime(2026, 12, 15, 11, 30, tzinfo=timezone.utc)

    def test_reuse_is_explicit_and_private(self):
        mapping = preview(c=WRITER, muse=READER)
        for card in trial.render_available_project(mapping, self.start).values():
            self.assertIn("Require an empty opening", card)
        for card in trial.render_available_project(dict(mapping, opening="existing"), self.start).values():
            self.assertIn("Use the saved opening", card)
            self.assertIn("Never include old notes", card)
            self.assertNotIn("Require an empty opening", card)
            self.assertLess(len(card.encode()), 8000)
        for option in (None, True, "latest", {"project": fresh()}):
            with self.subTest(option=option), self.assertRaises(ValueError):
                trial.render_available_project(dict(mapping, opening=option), self.start)
        with self.assertRaises(ValueError):
            trial.render_regular_project(dict(regular_settings(), opening="existing"), self.start)

    def test_one_writer_needs_no_other_installation(self):
        self.assertEqual(trial.render_available_project(preview(), self.start), {})
        for key, name in trial.REGULAR_TEAM.items():
            peer = "c" if key == "b" else "b"
            mapping = preview(**{key: dict(WRITER, recipient=peer)})
            cards = trial.render_available_project(mapping, self.start)
            self.assertEqual(list(cards), [f"Outpost-{name.split()[-1]}.md"])
            card = next(iter(cards.values()))
            self.assertIn(f"Recipient {trial.REGULAR_TEAM[peer]} only", card)
            self.assertIn("Two notes maximum", card)
            self.assertIn("every 15 minutes", card)
            self.assertNotIn("four offers", card)
            self.assertIn("2026-12-16T07:30Z", card)
            self.assertIn("2026-12-16T10:30Z", card)
            self.assertIn("2026-12-16T11:30Z", card)
            self.assertNotIn(peer + "_installation", mapping["pins"])
            self.assertLess(len(card.encode()), 8000)

    def test_mixed_intervals_and_permissions_stay_local(self):
        mapping = preview(c=WRITER, duet=READER, dot=dict(WRITER, job="third", interval_minutes=30))
        cards = trial.render_available_project(mapping, self.start)
        guide = pack.build(setup_guide=True).decode()
        self.assertNotIn("### Available project visit", pack.build(starter=True).decode())
        self.assertEqual(len(cards), 3)
        for key in ("c", "duet", "dot"):
            card = cards[f"Outpost-{trial.REGULAR_TEAM[key].split()[-1]}.md"]
            config = mapping["participation"][key]
            self.assertIn(f"every {config['interval_minutes']} minutes", card)
            self.assertIn(trial.section(guide, "Available project visit"), card)
            self.assertIn("This scheduled check cannot create a project", card)
            self.assertNotIn("Never create the project.", card)
            self.assertNotIn(trial.section(guide, "Add a project to Home"), card)
            self.assertEqual(trial.section(guide, "Project contribution") in card, key != "duet")
            self.assertEqual(trial.section(guide, "Private project draft") in card, key == "duet")
            self.assertEqual("message_id" in card, key != "duet")
            for peer in ("c", "dot", "duet"):
                self.assertEqual(mapping["participation"][peer]["job"] in card, peer == key)
                for suffix in ("_installation", "_connection"):
                    self.assertEqual(mapping["pins"][peer + suffix] in card, peer == key)
            for role in pack.CONTRIBUTORS:
                self.assertIn((pack.ROOT / f"agents/{role}.md").read_text().strip().split("\n\n")[-1], card)
            self.assertEqual(card.count("Draft only for the enrolled assistant"), 1)

    def test_check_before_post_is_local_to_an_approved_discussion_writer(self):
        light = dict(WRITER, job="discussion", deduplication="check_before_post")
        mapping = preview(dot=light, c=WRITER, duet=READER)
        cards = trial.render_available_project(mapping, self.start)
        guide = pack.build(setup_guide=True).decode()
        check = trial.section(guide, "Check before posting")
        reserve = trial.section(guide, "Reserved project send")
        for name, card in cards.items():
            self.assertEqual(check in card, name == "Outpost-dot.md")
            self.assertEqual(reserve in card, name == "Outpost-C.md")
            self.assertLess(len(card.encode()), 8000)
        card = cards["Outpost-dot.md"]
        self.assertIn("prior attempt", card)
        self.assertIn("never retry", card)
        self.assertIn("Two notes maximum", card)
        self.assertIn("Recipient Outpost B only", card)
        self.assertIn("No task, proof or writer fields", card)
        self.assertNotIn("exclusive winner", card)
        self.assertNotIn("Reserve once", card)
        for strict in trial.render_regular_project(regular_settings(), self.start).values():
            self.assertIn(reserve, strict)
            self.assertNotIn(check, strict)
        mapping["participation"]["c"] = dict(WRITER, deduplication="reserve")
        self.assertEqual(cards, trial.render_available_project(mapping, self.start))

    def test_no_implicit_relaxation_or_draft_upgrade(self):
        for option in ("", True, None, "skip", ["check_before_post"]):
            with self.subTest(option=option), self.assertRaises(ValueError):
                trial.render_available_project(preview(dot=dict(WRITER, deduplication=option)), self.start)
        for config in (READER, {"mode": "on_demand"}, dict(WRITER, recipient="dot")):
            with self.subTest(config=config), self.assertRaises(ValueError):
                trial.render_available_project(
                    preview(dot=dict(config, deduplication="check_before_post")), self.start)

    def test_missing_profiles_do_not_block_a_consented_pair(self):
        mapping = preview(c=WRITER)
        for key in ("muse", "dot", "duet"):
            del mapping["participation"][key]
            del mapping["pins"][key]
            del mapping["pins"][key + "_page"]
        card = trial.render_available_project(mapping, self.start)["Outpost-C.md"]
        self.assertIn("Recipient Outpost B only", card)
        self.assertNotIn("Duet", card)
        del mapping["pins"]["b_page"]
        self.assertRaises(ValueError, trial.render_available_project, mapping, self.start)

    def test_reject_unapproved_modes_routes_jobs_and_costs(self):
        m = preview(c=WRITER, duet=READER)
        for change in (dict(mode="execute"), dict(mode="on_demand"), dict(mode="private_draft"),
                       dict(recipient="c"), dict(recipient="other"), dict(interval_minutes=1),
                       dict(interval_minutes=15.0), dict(job="ONLY-READER"), dict(job="job\n")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                trial.render_available_project(preview(c={**WRITER, **change}, duet=READER), self.start)
        for change in (dict(post_limit=1), dict(post_limit=2.0), dict(post_limit=True),
                       dict(permission="read"), dict(organizer="c"), dict(participation={}),
                       dict(pins=dict(m["pins"], audience=m["pins"]["run"]))):
            with self.subTest(change=change), self.assertRaises(ValueError):
                trial.render_available_project({**m, **change}, self.start)
        self.assertRaises(ValueError, trial.render_available_project, regular_settings(), self.start)
        self.assertRaises(ValueError, trial.render_regular_project, m, self.start)
        self.assertRaises(ValueError, check_patch, ("0.8.0", {}, b""), (pack.VERSION, {}, b""))

    def test_private_output_and_no_implicit_writer(self):
        with TemporaryDirectory() as folder:
            dest = Path(folder) / "private"
            cmd = [sys.executable, "-B", trial.__file__, "--available-project",
                   "2099-12-15T11:30Z", str(dest)]
            data = json.dumps(preview(b=READER))
            result = subprocess.run([*cmd, "--regular-project"], input=data, text=True, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(dest.exists())
            subprocess.run(cmd, input=data, text=True, check=True)
            self.assertEqual(dest.stat().st_mode & 0o077, 0)
            card = dest / "Outpost-B.md"
            self.assertNotIn("message_id", card.read_text())
            self.assertEqual(json.loads((dest / "owner.json").read_text())["sha256"],
                             {card.name: sha256(card.read_bytes()).hexdigest()})


class AvailableVisits(ProjectFixture):
    team = trial.REGULAR_TEAM

    @staticmethod
    def build_settings():
        return preview(c=WRITER, muse=dict(WRITER, job="another-writer"), duet=READER)

    def setUp(self):
        super().setUp()
        pins = self.setup["pins"]
        configs = self.setup["participation"]
        pairs = tuple((pins[k], pins[c["recipient"]]) for k, c in configs.items() if c["mode"] == "post")
        private = tuple(pins[k] for k, c in configs.items() if c["mode"] == "private_draft")
        jobs = tuple((pins[k], digest([pins, rule]), 60 * rule["interval_minutes"])
                     for k, rule in configs.items() if rule["mode"] != "on_demand")
        self.scope = Available(**vars(self.scope), pairs=pairs, private=private, jobs=jobs)

    def wake(self, actor, sequence, draft):
        binding, interval = next(((b, t) for a, b, t in self.scope.jobs if a == actor), ("", 900))
        return Visit(actor, binding, sequence, draft.seen, draft.seen + 2,
                     draft=draft, interval=interval)

    def step(self, actor, **kwargs):
        args = dict(activation=(self.scope, actor, "empty opening"), created=120,
                    first=self.first, current=self.current, inventory=[self.first.page],
                    complete=True, exclusive=True, profiles=self.profiles, rows=self.rows,
                    originals={r["message"]["message_id"]: digest(r) for r in self.rows},
                    can_receive={self.b: True})
        args.update(kwargs)
        for i, key in enumerate(("first", "current"), 1):
            if isinstance(args[key], type(self.first)):
                args[key] = self.wake(actor, i, args[key])
        return available_step(self.scope, actor, **args)

    def test_regular_job_and_separate_occurrences_required(self):
        latest = self.wake(self.c, 2, self.current)
        for change in (dict(sequence=1), dict(start=self.first.seen), dict(actor=self.muse),
                       dict(binding="different job"), dict(interval=1800), dict(trigger="manual"),
                       dict(complete=False)):
            with self.subTest(change=change):
                self.assertIsNone(self.step(self.c, current=replace(latest, **change)))

    def follow_up(self, first, other):
        own = first["message"]["message_id"]
        readback = replace(self.wake(self.c, 2, self.current), seen=(own,),
                           posts=((own, digest(first)),))
        later = self.wake(self.c, 3, replace(self.current, seen=self.current.seen + 900))
        return dict(prior_ids=[own], new_input=(other["message"]["message_id"], 1),
                    readback=readback, current=later)

    def test_no_organizer_or_peer_receipt_and_no_implicit_draft_escalation(self):
        self.assertEqual(self.step(self.c), "first")
        self.assertEqual(self.step(self.setup["pins"]["duet"]), "private_draft")
        self.assertIsNone(self.step(self.b))
        self.assertIsNone(self.step(self.setup["pins"]["dot"]))
        for change in (dict(activation=None), dict(activation=(self.scope, self.muse, "empty opening")),
                       dict(can_receive={}), dict(can_receive={self.b: False}), dict(created=700),
                       dict(first=None), dict(first=replace(self.first, seen=419)),
                       dict(current=replace(self.current, title="Changed")),
                       dict(current=replace(self.current, seen=self.scope.cutoff)),
                       dict(complete=False), dict(exclusive=False), dict(inventory=[])):
            with self.subTest(change=change):
                self.assertIsNone(self.step(self.c, **change))

    def test_reuse_preserves_old_work_without_importing_it(self):
        old = fresh()
        old_note = self.make_row("note", self.c, self.b)
        old_note.update(project_id=old, Project=[old])
        old_note["message"]["body"] = "ACTIVE"
        baseline = {old: "original input and Discussion revision"}
        saved = opening_snapshot(baseline, [old_note])
        args = dict(activation=(self.scope, self.c, saved), inventory=[old, self.first.page],
                    previous=baseline, rows=[old_note])
        # The same writer can contribute again on the new project.
        self.assertEqual(self.step(self.c, **args), "first")
        new_note = self.make_row("note", self.muse, self.b)
        self.rows.append(new_note)
        self.assertEqual(self.step(self.c, **dict(args, rows=[new_note, old_note])), "first")
        self.assertIsNone(self.step(self.c, **dict(args, rows=[new_note, old_note],
                                                  prior_ids=[new_note["message"]["message_id"]])))
        for changed in (dict(previous={}), dict(previous={old: "edited"}), dict(rows=[]),
                        dict(activation=None), dict(activation=(self.scope, self.c, "empty opening")),
                        dict(inventory=[old]), dict(inventory=[self.first.page]),
                        dict(inventory=[old, self.first.page, fresh()]),
                        dict(inventory=[old, self.first.page, old.replace("-", "")]),
                        dict(rows=[old_note, old_note]), dict(rows=[dict(old_note, Project=[self.first.page])]),
                        dict(rows=[dict(old_note, message=dict(old_note["message"], body="changed"))]),
                        dict(rows=[old_note, dict(new_note, page=old_note["page"])]),
                        dict(rows=[old_note, dict(new_note, message=old_note["message"])])):
            with self.subTest(changed=changed):
                self.assertIsNone(self.step(self.c, **{**args, **changed}))

    def test_rereading_the_discussion_skips_a_recorded_or_uncertain_first_note(self):
        self.assertEqual(self.step(self.c), "first")
        note = self.make_row("note", self.c, self.b)
        attempted = [note["message"]["message_id"]]
        # An uncertain attempt cannot be cleared by an empty read.
        self.assertIsNone(self.step(self.c, prior_ids=attempted))
        self.rows.append(note)
        # After a restart the visible note alone prevents another first post.
        self.assertIsNone(self.step(self.c))
        self.assertIsNone(self.step(self.c, prior_ids=attempted))
        self.assertEqual(self.step(self.muse), "first")

    def test_late_join_and_only_one_material_second_turn(self):
        first = self.make_row("note", self.c, self.b)
        self.rows.append(first)
        prior = [first["message"]["message_id"]]
        self.assertIsNone(self.step(self.c, prior_ids=prior))
        self.assertEqual(self.step(self.muse), "first")
        other = self.make_row("note", self.muse, self.b)
        self.rows.append(other)
        new = other["message"]["message_id"]
        self.assert_roundtrip(self.project(self.rows, synthetic=True))
        self.assertIsNone(self.step(self.c, prior_ids=prior, new_input=(new, 2)))
        self.assertIsNone(self.step(self.c, prior_ids=prior + [new], new_input=(new, 1)))
        args = self.follow_up(first, other)
        self.assertEqual(self.step(self.c, **args), "follow-up")
        self.assertIsNone(self.step(self.c, **dict(args, current=args["readback"])))
        for change in (dict(posts=()), dict(seen=(new,)), dict(binding="wrong job"),
                       dict(posts=((prior[0], "wrong digest"),)), dict(sequence=3)):
            readback = replace(args["readback"], **change)
            self.assertIsNone(self.step(self.c, **dict(args, readback=readback)))
        self.assertIsNone(self.step(self.c, **dict(args, new_input=(new, 2))))
        self.assertIsNone(self.step(self.c, prior_ids=prior, new_input=(new, 1)))
        self.rows.append(self.make_row("note", self.c, self.b))
        self.assertIsNone(self.step(self.c, **args))
        self.assertRaises(ValueError, self.step, self.c, originals={})
        self.rows.append(self.make_row("note", self.c, self.b))
        self.assertRaises(ValueError, self.step, self.c)

    def test_linked_follow_up_with_wrong_text_cannot_replace_reserved_intent(self):
        path = self.root / "journal"
        initialize(path)
        binding = dict(scope=asdict(self.scope))
        first = self.make_row("note", self.c, self.b)
        self.rows.append(first)
        other = self.make_row("note", self.muse, self.b)
        self.rows.append(other)
        step = self.step(self.c, **self.follow_up(first, other))
        self.assertEqual(step, "follow-up")
        key = (self.first.page, self.c, step)
        intent = self.make_row("note", self.c, self.b)
        self.assertTrue(save_once(path, self.witness, binding, key, intent, self.c))
        originals = {row["message"]["message_id"]: digest(row) for row in [*self.rows, intent]}
        # Same project, participant links, message ID and revision. Only the text differs.
        actual = dict(intent, message=dict(intent["message"], body="ACTIVE"))
        with self.assertRaisesRegex(ValueError, "original missing or changed"):
            self.project([*self.rows, actual], originals=originals)
        self.assertFalse(save_once(path, self.witness, binding, key, intent, self.c))
        self.assert_roundtrip(self.project([*self.rows, intent], originals=originals))

    def test_missing_witness_does_not_reopen_a_project_note(self):
        path = self.root / "journal"
        initialize(path)
        binding = dict(scope=asdict(self.scope))
        step = (self.first.page, self.c, self.step(self.c))
        intent = self.make_row("note", self.c, self.b)
        self.assertTrue(save_once(path, self.witness, binding, step, intent, self.c))

        # The writer lost the acknowledgement and the independent file, but the journal survived.
        marker = self.witness_path(step_key(binding, step))
        marker.unlink()
        for retry in (intent, self.make_row("note", self.c, self.b)):
            self.assertFalse(save_once(path, self.witness, binding, step, retry, self.c))
            self.assertFalse(marker.exists())

        other = (self.first.page, self.muse, self.step(self.muse))
        self.assertTrue(save_once(path, self.witness, binding, other,
                                  self.make_row("note", self.muse, self.b), self.muse))

    def test_two_empty_reads_and_one_lost_response_do_not_block_others(self):
        path = self.root / "journal"
        initialize(path)
        old = path.read_bytes()
        binding = dict(scope=asdict(self.scope))
        def reserve(actor, peer):
            step = (self.first.page, actor, self.step(actor))
            return save_once(path, self.witness, binding, step, self.make_row("note", actor, peer), actor)
        self.assertTrue(reserve(self.c, self.b))
        self.assertTrue(reserve(self.muse, self.b))
        self.assertFalse(reserve(self.c, self.b))
        path.write_bytes(old)
        self.assertFalse(reserve(self.c, self.muse))
