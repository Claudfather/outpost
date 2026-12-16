"""Five regular readers and the earlier bounded directory rehearsal."""

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from dataclasses import replace
from datetime import datetime, timezone
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from uuid import UUID, uuid4

from installed import initialize, recover
from monitor import Draft, regular_check
from personal import digest, load, normalized
from personal_sql import roundtrip
from project_start import Approval, admit, ensure_job, project_records, save_once, score, step_key
from project_start import assignment_digest, match_roles
from project_start import Visit, activate_regular, prepare_regular, score_regular
from test_project_cards import regular_settings, settings
from scripts.prepare_workshop_trial import NAMES, REGULAR_TEAM, render_project, render_regular_project


def fresh():
    return str(uuid4())


class ProjectFixture(unittest.TestCase):
    team = NAMES
    build_settings = staticmethod(settings)

    def setUp(self):
        setup = self.build_settings()
        self.setup = setup
        team = list(self.team)
        if "organizer" in setup:
            team.remove(setup["organizer"])
            team.insert(0, setup["organizer"])
        self.clock = datetime(2026, 12, 15, tzinfo=timezone.utc)
        pins = setup["pins"]
        self.scope = Approval(pins["outpost"], pins["directory"], pins["messages"],
                              pins["run"], pins["grant"], pins["audience"],
                              tuple((pins[k], pins[k + "_page"]) for k in team),
                              release=100, finish=700, cutoff=4000, expiry=5000)
        self.people = dict(self.scope.people)
        self.b, self.c, self.muse = (pins[k] for k in NAMES)
        self.first = Draft(fresh(), 1, "New park", "Plan a shaded path", 1000)
        self.current = replace(self.first, seen=1060)
        self.inputs = dict(scope=self.scope, released=self.scope, created=120,
                           receipts={p: (self.scope, "empty") for p in self.people},
                           first=self.first, current=self.current, inventory=[self.first.page],
                           complete=True, exclusive=True, permission=setup["permission"])
        fixture = load("personal.fixture.json")
        self.profiles = [dict(fixture["participants"][0], instance_id=p) for p in self.people]
        self.template = fixture["messages"][2]
        self.rows = []
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()

    def make_row(self, purpose, sender, recipient, parent=None):
        mid = fresh()
        body = dict(self.template, purpose=purpose, body=f"Proposal {len(self.rows)}",
                    message_id=mid, thread_id=parent["message"]["message_id"] if parent else mid,
                    task_id=None, sender_id=sender, recipient_id=recipient,
                    parent_id=parent["message"]["message_id"] if parent else None,
                    parent_revision=1 if parent else None)
        return {"page": fresh(), "project_id": self.first.page, "Project": [self.first.page],
                "From": [self.people[sender]], "To": [self.people[recipient]],
                "Reply to": [parent["page"]] if parent else [], "message": body}

    def project(self, rows, **kwargs):
        return project_records(self.scope, self.first.page, self.profiles, rows, **kwargs)

    def assert_roundtrip(self, graph):
        for dsn in {None, os.getenv("OUTPOST_TEST_POSTGRES")}:
            self.assertEqual(roundtrip(graph, dsn), normalized(graph))

    def witness_path(self, key):
        return self.root / ("witness-" + digest(key))

    def witness(self, key, pin, create):
        marker = self.witness_path(key)
        if create:
            try:
                with marker.open("x") as f:
                    f.write(pin)
            except FileExistsError:
                return False
        return marker.exists() and marker.read_text() == pin


class ProjectStart(ProjectFixture):
    def test_first_page_needs_release_complete_inventory_and_stable_input(self):
        self.assertIsNotNone(admit(**self.inputs))
        for change in (dict(released=None), dict(permission=None), dict(receipts={}),
                       dict(inventory=None), dict(inventory=[]), dict(inventory=[self.first.page, fresh()]),
                       dict(receipts={p: (self.scope, "empty") for p in (self.b, self.c)}),
                       dict(complete=None), dict(exclusive=False), dict(first=None),
                       dict(created=None), dict(created=99), dict(created=100), dict(created=700),
                       dict(released=replace(self.scope, audience=fresh())),
                       dict(released=replace(self.scope, generation=fresh())),
                       dict(current=replace(self.current, seen=1059)),
                       dict(current=replace(self.current, seen=4000)),
                       dict(current=replace(self.current, seen=5000)),
                       dict(current=replace(self.current, title="Changed")),
                       dict(current=replace(self.current, brief="Changed")),
                       dict(current=replace(self.current, revision=2))):
            with self.subTest(change=change):
                self.assertIsNone(admit(**{**self.inputs, **change}))

    def test_timed_control_still_requires_its_original_three_readers(self):
        scope = replace(self.scope, people=self.scope.people[:2])
        receipts = {p: (scope, "empty") for p, _ in scope.people}
        self.assertIsNone(admit(**dict(self.inputs, scope=scope, released=scope, receipts=receipts)))

    def test_scheduled_start_cannot_replace_an_empty_read(self):
        # Both views can be empty even when a reader never accessed them.
        receipts = dict(self.inputs["receipts"])
        del receipts[self.c]
        self.assertIsNone(admit(**{**self.inputs, "receipts": receipts}))
        for outcome in ("paused", "refused", "started", "empty"):
            with self.subTest(outcome=outcome):
                receipts[self.c] = (self.scope, outcome)
                binding = admit(**{**self.inputs, "receipts": receipts})
                self.assertEqual(binding is not None, outcome == "empty")

    def test_three_separate_stores_reopen_then_roundtrip_taskless_project(self):
        records = {}
        for reader, card in zip(self.people, render_project(self.setup, self.clock).values()):
            # Reconstruct the public routes from just this card, without a peer's private map.
            routes = [line.split(" | ") for line in card.splitlines() if line.count(" | ") == 2
                      and line.split(" | ")[0] in NAMES.values()]
            scope = replace(self.scope, people=tuple((p, str(UUID(page))) for _, p, page in routes))
            other_spelling = replace(self.current, page=UUID(self.first.page).hex.upper())
            binding = admit(**dict(self.inputs, scope=scope, current=other_spelling))
            path = self.root / reader
            initialize(path)
            self.assertTrue(save_once(path, self.witness, binding, ("bind", reader),
                                      binding["project_id"], reader))
            records[reader] = path, binding
        self.assertEqual(len({digest(b) for _, b in records.values()}), 1)

        def publish(row, step, **changes):
            actor = row["message"]["sender_id"]
            path, binding = records[actor]
            if admit(**{**self.inputs, **changes}) != binding:
                return False
            key = step_key(binding, ("bind", actor))
            if recover(path, key, binding, self.witness) != (self.first.page, actor):
                return False
            if not save_once(path, self.witness, binding, step, row, actor):
                return False
            self.project(self.rows + [row], synthetic=True)
            self.rows.append(row)
            return True

        probe = self.make_row("question", self.b, self.c)
        for change in (dict(permission=False), dict(released=None), dict(complete=False),
                       dict(current=replace(self.current, seen=self.scope.cutoff)),
                       dict(released=replace(self.scope, generation=fresh()))):
            self.assertFalse(publish(probe, ("ask", self.c), **change))
        self.assertEqual(self.rows, [])
        for peer in (self.c, self.muse):
            self.assertTrue(publish(self.make_row("question", self.b, peer), ("ask", peer)))
        for question in self.rows.copy():
            peer = question["message"]["recipient_id"]
            answer = self.make_row("reply", peer, self.b, question)
            step = ("reply", question["message"]["message_id"], 1)
            self.assertTrue(publish(answer, step))
            self.assertFalse(publish(answer, step))
        final = self.make_row("note", self.b, self.c)
        self.assertTrue(publish(final, ("final",)))
        self.assertFalse(publish(self.make_row("note", self.b, self.c), ("final",)))
        before = deepcopy(self.rows)
        for seen in (self.scope.cutoff, self.scope.expiry):
            self.assertFalse(publish(self.make_row("note", self.b, self.c), ("final",),
                                     current=replace(self.current, seen=seen)))
        self.assertEqual(self.rows, before)
        self.assertEqual(len(self.rows), 5)
        graph = self.project(self.rows, synthetic=True)
        self.assert_roundtrip(graph)

        path, binding = records[self.b]
        key = step_key(binding, ("bind", self.b))
        self.assertIsNone(recover(path, key, dict(binding, revision=2), self.witness))
        self.witness_path(key).unlink()
        self.assertFalse(publish(final, ("final",)))

    def test_question_and_answer_must_resolve_in_the_original_project(self):
        q = self.make_row("question", self.b, self.c)
        r = self.make_row("reply", self.c, self.b, q)
        originals = {m["message"]["message_id"]: digest(m) for m in (q, r)}
        self.project([q, r], originals=originals)
        self.assertRaises(ValueError, self.project, [q, r])
        self.assertRaises(ValueError, self.project, [q, r], synthetic="false")
        for index in range(2):
            changed = deepcopy([q, r])
            changed[index]["message"]["body"] = "Revised"
            self.assertRaises(ValueError, self.project, changed, originals=originals)
        for change in ({"Project": [fresh()]}, {"Project": [self.first.page] * 2},
                       {"Reply to": [fresh()]}, {"From": [self.people[self.muse]]},
                       {"page": UUID(q["page"]).hex}, {"project_id": fresh()},
                       {"message": dict(r["message"], parent_revision=2)},
                       {"message": dict(r["message"], parent_id=fresh())},
                       self.make_row("reply", self.b, self.c, q),
                       self.make_row("reply", self.muse, self.b, q)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.project([q, {**r, **change}], synthetic=True)
        self.assertRaises(ValueError, self.project, [q, r, r], synthetic=True)
        self.assertRaises(ValueError, project_records, self.scope, self.first.page,
                          self.profiles[:2], [q, r], synthetic=True)
        # Same title in another project, never an alias or permission to import a reply.
        other = replace(self.first, page=fresh())
        second = {**self.make_row("question", self.b, self.c),
                  "Project": [other.page], "project_id": other.page}
        graph = project_records(self.scope, other.page, self.profiles, [second], synthetic=True)
        self.assertNotEqual(graph["project_id"], self.project([q], synthetic=True)["project_id"])
        self.assertRaises(ValueError, project_records, self.scope, other.page,
                          self.profiles, [q, r], synthetic=True)

    def test_spent_slot_survives_uncertain_write_and_local_restore(self):
        binding = admit(**self.inputs)
        path = self.root / "organizer"
        initialize(path)
        empty = path.read_bytes()
        step = ("ask", self.c)
        q = self.make_row("question", self.b, self.c)
        def attempt(_):
            return save_once(path, self.witness, binding, step, q, self.b)
        with ThreadPoolExecutor(2) as pool:
            self.assertCountEqual(pool.map(attempt, range(2)), [True, False])
        # No acknowledgement, the effect may still arrive. Never issue a second send.
        path.write_bytes(empty)
        self.assertFalse(attempt(None))

    def test_one_bounded_install_even_after_timeout_and_concurrent_setup(self):
        task_job = ("task", self.b)
        jobs = {task_job: "original"}
        barrier = Barrier(2)
        key = self.scope.job(self.b)
        def create(k, scope):
            barrier.wait(timeout=5)
            jobs.setdefault(k, ((scope, "active"),))
            raise TimeoutError
        def install(_):
            return ensure_job(self.scope, self.b, lambda k: jobs.get(k, ()), create, capacity=True)
        self.assertFalse(ensure_job(self.scope, self.b, lambda k: (), self.fail, capacity=False))
        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(list(pool.map(install, range(2))), [True, True])
        self.assertEqual(len(jobs), 2)
        self.assertEqual(jobs[task_job], "original")
        self.assertTrue(install(None))
        for status in ("paused", "expired"):
            jobs[key] = ((self.scope, status),)
            self.assertFalse(install(None))
        self.assertFalse(ensure_job(self.scope, self.b, lambda k: None, self.fail, capacity=True))

    def test_owner_origin_and_native_receipts_are_separate(self):
        entry = (self.first.page, 120)
        full = dict(scope=self.scope, owner=entry, entry=entry, native_runs=self.people,
                    quiet=self.people, retired=True)
        self.assertEqual(score(**full), "observed")
        self.assertEqual(score(**dict(full, owner=None)), "owner unconfirmed")
        self.assertEqual(score(**dict(full, owner=(fresh(), 120))), "different entry")
        for change in (dict(native_runs=[self.b, self.c, self.c]), dict(quiet=[self.b, self.c]),
                       dict(retired=False)):
            self.assertEqual(score(**{**full, **change}), "partial")


class RegularFixture(ProjectFixture):
    team = REGULAR_TEAM
    build_settings = staticmethod(regular_settings)

    def setUp(self):
        # The clock starts at midnight UTC. There are no provider occurrence IDs.
        super().setUp()
        self.scope = replace(self.scope, release=7200, finish=72000, cutoff=82800, expiry=86400)
        cards = render_regular_project(self.setup, self.clock)
        approved = {actor: digest([actor, card]) for actor, card in zip(self.people, cards.values(), strict=True)}
        self.empty = [Visit(p, approved[p], 1, 900, 910) for p in self.people]
        mark = prepare_regular(self.scope, approved, self.empty)
        b, *peers = self.people
        self.confirmations = [(p, mark) for p in (*peers, b)]
        self.activation = dict(approved=approved, empty=self.empty, confirmations=self.confirmations,
                               committed=1800, clear=True)
        self.decision = activate_regular(self.scope, **self.activation)
        self.assertIsNotNone(self.decision)

    def conversation(self, created=7300, gap=900, *, wrong_role=False):
        lead, *peers = self.people
        rows = self.rows
        originals = {}
        visits = []
        start = created + 300
        offer_at = start + gap
        ask = offer_at + 900
        pin = None

        def post(t, purpose, sender, recipient, text, parent=None):
            row = self.make_row(purpose, sender, recipient, parent)
            msg = row["message"]
            msg["body"] = text
            msg["submitted_at"] = datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
            rows.append(row)
            mid = msg["message_id"]
            originals[mid] = digest(row)
            return mid, originals[mid]

        def read(actor, seq, t, posts=()):
            seen = tuple(originals)[:len(originals) - len(posts)]
            draft = replace(self.first, seen=t + 1)
            visits.append(Visit(actor, self.activation["approved"][actor], seq, t, t + 10,
                                self.decision, draft, seen, posts, assignment=pin))

        for p in self.people:
            read(p, 2, start)
        choices = ("Architect, Planner", "Architect", "Researcher", "Challenger")
        for i, p in enumerate(peers):
            t = offer_at + i * 15
            read(p, 3, t, (post(t + 2, "note", p, lead, "Available for " + choices[i]),))
        roles, pin = assignment_digest(self.scope, self.first, [r["message"] for r in rows], originals)
        self.assertEqual([roles[p] for p in peers], ["Planner", "Architect", "Researcher", "Challenger"])
        if wrong_role:
            roles[peers[0]] = "Architect"
        questions = tuple(post(ask + i + 2, "question", lead, p,
                               roles[p] + " · What should we check?") for i, p in enumerate(peers))
        read(lead, 3, ask, questions)
        credits = set()
        for i, p in enumerate(peers):
            t = ask + (i + 1) * 30
            answer = post(t + 2, "reply", p, lead, f"Proposal {i}", rows[4 + i])
            credits.add(answer[0])
            read(p, 4, t, (answer,))
        final = post(ask + 902, "note", lead, peers[0], "Plan using proposals 0, 1, 2 and 3.")
        read(lead, 4, ask + 900, (final,))
        for p in self.people:
            read(p, 5, ask + 1800)
        entry = (self.first.page, created)
        return dict(scope=self.scope, profiles=self.profiles, rows=rows, originals=originals,
                    activation=self.activation, released=dict.fromkeys(self.people, self.decision),
                    visits=visits, owner=entry, entry=entry, edited=created + 300,
                    opening_clear=True, intervention=False, review=(final[1], credits), retired=True)


class RegularInbox(RegularFixture):
    def test_order_independent_match_reserves_required_work_and_backtracks(self):
        a, b, c, d = sorted(list(self.people)[1:])
        offers = {a: "Available for Architect, Planner", b: "Available for Architect, Researcher",
                  c: "Available for Researcher, Architect", d: "Available for Challenger"}
        expected = {a: "Planner", b: "Architect", c: "Researcher", d: "Challenger"}
        self.assertEqual(match_roles("", offers), expected)
        self.assertEqual(match_roles("", dict(reversed(offers.items()))), expected)
        brief = "Open roles · Architect, Researcher, Planner, Reviewer"
        self.assertIsNone(match_roles(brief, offers))
        self.assertEqual(match_roles(brief, {**offers, d: "Available for Reviewer"}),
                         {**expected, d: "Reviewer"})
        for bad in ("Researcher", "Architect, Architect", "Organizer", "Synthesizer",
                    "Unknown", "Architect\nextra", ""):
            self.assertIsNone(match_roles("", {**offers, a: "Available for " + bad}))
        for bad in (brief + "\n" + brief, "Other\n" + brief, "Open roles: ABC",
                    "Open roles · Researcher, Architect, Architect, Planner"):
            self.assertIsNone(match_roles(bad, offers))

    def test_conflicting_question_cannot_assign_the_same_role_twice(self):
        self.assertEqual(score_regular(**self.conversation(wrong_role=True)), "partial")

    def test_review_must_match_the_exact_final_note(self):
        run = self.conversation()
        run["review"] = ("different", run["review"][1])
        self.assertEqual(score_regular(**run), "partial")

    def test_five_empty_reads_and_confirmations_do_not_release_by_themselves(self):
        empty = self.empty
        cases = [dict(empty=[empty[0], *empty[:-1]]), dict(clear=False), dict(clear=None),
                 dict(committed=None), dict(committed=910), dict(committed=5400)]
        for change in (dict(complete=False), dict(trigger="manual"), dict(interval=60),
                       dict(binding="clipped"), dict(start=-1), dict(seen=("old",)),
                       dict(draft=self.first), dict(posts=("unexpected",))):
            cases.append(dict(empty=[replace(empty[0], **change), *empty[1:]]))
        for case in cases:
            with self.subTest(case=case):
                self.assertIsNone(activate_regular(self.scope, **{**self.activation, **case}))
        for key in ("generation", "run", "audience", "messages"):
            scope = replace(self.scope, **{key: fresh()})
            self.assertIsNone(activate_regular(scope, **self.activation))

    def test_smaller_approved_group_cannot_open_a_regular_trial(self):
        scope = replace(self.scope, people=self.scope.people[:3])
        approved = {p: self.activation["approved"][p] for p, _ in scope.people}
        self.assertIsNone(prepare_regular(scope, approved, self.empty[:3]))

    def test_duplicate_profile_cannot_preflight_as_two_assistants(self):
        people = list(self.scope.people)
        people[-1] = (people[-1][0], people[-2][1])
        scope = replace(self.scope, people=tuple(people))
        self.assertIsNone(prepare_regular(scope, self.activation["approved"], self.empty))

    def test_require_each_participant_through_retirement(self):
        run = self.conversation()
        self.assertEqual((len(run["profiles"]), len(run["rows"])), (5, 13))
        graph = self.project(run["rows"], originals=run["originals"])
        self.assert_roundtrip(graph)
        for actor in self.people:
            with self.subTest(actor=actor):
                for key, records in (("empty", self.empty), ("confirmations", self.confirmations)):
                    missing = [r for r in records if (r.actor if key == "empty" else r[0]) != actor]
                    self.assertIsNone(activate_regular(self.scope, **{**self.activation, key: missing}))
                released = run["released"].copy()
                del released[actor]
                self.assertEqual(score_regular(**dict(run, released=released)), "partial")
                quiet = [v for v in run["visits"] if v.actor != actor or len(v.seen) != 13]
                self.assertEqual(score_regular(**dict(run, visits=quiet)), "partial")

    def test_draft_missing_or_uncredited_answer_cannot_complete_the_plan(self):
        run = self.conversation()
        self.assertEqual(len(run["review"][1]), 4)
        for mid in run["review"][1]:
            credits = run["review"][1] - {mid}
            self.assertEqual(score_regular(**dict(run, review=(run["review"][0], credits))), "partial")
            # A provider's private draft is absent from the board and the sender record.
            rows = [r for r in run["rows"][:-1] if r["message"]["message_id"] != mid]
            originals = {r["message"]["message_id"]: digest(r) for r in rows}
            self.assertEqual(score_regular(**dict(run, rows=rows, originals=originals)), "partial")

    def test_inbox_work_survives_a_refused_project_read(self):
        task = replace(self.first, page=fresh(), title="Original task")
        ordinary = dict(first=task, current=replace(task, seen=task.seen + 60),
                        selected=[task.page], complete=True, exclusive=True, allowed=True,
                        expires=self.scope.expiry)
        result = regular_check(lambda: "caught up", [ordinary])
        self.assertIsNone(activate_regular(self.scope, **dict(self.activation, clear=None)))
        self.assertEqual(result, ("caught up", ["eligible"]))
        self.assertEqual(self.rows, [])

    def test_early_success_without_native_proof_or_waiting_for_window_end(self):
        run = self.conversation(gap=60)
        self.assertLess(run["visits"][-1].end, self.scope.finish)
        self.assertEqual(score_regular(**deepcopy(run)), "declared collaboration")
        self.assertEqual(score(self.scope, run["owner"], run["entry"], {}, self.people, True),
                         "partial")
        for change in (dict(owner=None), dict(owner=(fresh(), 7300)), dict(edited=7601),
                       dict(released={}), dict(opening_clear=False), dict(intervention=True),
                       dict(review=None), dict(retired=False), dict(originals={}),
                       dict(edited=None), dict(visits=None), dict(activation=None),
                       dict(rows=run["rows"][:-1]), dict(visits=run["visits"][:-1])):
            with self.subTest(change=change):
                self.assertEqual(score_regular(**{**run, **change}), "partial")

    def test_last_minute_entry_still_needs_grace_and_quiet(self):
        run = self.conversation(created=71999)
        self.assertEqual(score_regular(**run), "declared collaboration")
        for created in (7200, 72000):
            entry = (self.first.page, created)
            self.assertEqual(score_regular(**dict(run, entry=entry, owner=entry, edited=created)),
                             "partial")

    def test_rescans_drafts_and_too_close_reads_do_not_count(self):
        run = self.conversation(gap=59)
        self.assertEqual(score_regular(**run), "partial")
        first = run["visits"][0]
        run["visits"][0] = replace(first, start=7598, draft=replace(first.draft, seen=7599))
        self.assertEqual(score_regular(**run), "partial")

    def test_roles_require_originals_stable_input_and_both_prior_steps(self):
        run = self.conversation()
        visits = run["visits"]
        ask, first, second, _, last, note, quiet = range(9, 16)
        for i, change in ((5, dict(assignment="already assigned")),
                          (ask, dict(seen=visits[ask].seen[:-1])),
                          (ask, dict(assignment=None)), (first, dict(assignment="stale")),
                          (quiet, dict(assignment=None)), (ask, dict(sequence=2)), (ask, dict(trigger="retry")),
                          (ask, dict(trigger="early")), (ask, dict(complete=False)),
                          (ask, dict(binding="another job")),
                          (ask, dict(draft=replace(visits[ask].draft, title="Different"))),
                          (first, dict(seen=visits[first].seen[:1] * 4)),
                          (first, dict(seen=visits[first].seen[:-1])),
                          (first, dict(decision=None)),
                          (first, dict(posts=visits[first].posts * 2)),
                          (second, dict(posts=visits[first].posts)),
                          (second, dict(posts=((visits[second].posts[0][0], "changed"),))),
                          (note, dict(seen=visits[note].seen[:-1])),
                          (note, dict(start=visits[last].end)),
                          (note, dict(end=self.scope.cutoff)), (quiet, dict(end=self.scope.expiry))):
            with self.subTest(index=i, change=change):
                altered = visits.copy()
                altered[i] = replace(altered[i], **change)
                self.assertEqual(score_regular(**dict(run, visits=altered)), "partial")
        run["rows"][0]["message"]["writer"] = "changed"
        self.assertEqual(score_regular(**run), "partial")


class RotatedOrganizer(RegularFixture):
    build_settings = staticmethod(lambda: dict(regular_settings(), organizer="duet"))

    def test_organizer_is_chosen_independently_from_the_provider(self):
        self.assertEqual(next(iter(self.people)), self.setup["pins"]["duet"])
        self.assertEqual(score_regular(**self.conversation()), "declared collaboration")
