"""Three independent readers, one empty directory, five declared contributions."""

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
from project_start import Visit, activate_regular, prepare_regular, score_regular
from test_project_cards import regular_settings, settings
from scripts.prepare_workshop_trial import NAMES, render_project, render_regular_project


def fresh():
    return str(uuid4())


class ProjectFixture(unittest.TestCase):
    def setUp(self):
        setup = settings()
        self.setup = setup
        self.clock = datetime(2026, 12, 15, tzinfo=timezone.utc)
        pins = setup["pins"]
        self.scope = Approval(pins["outpost"], pins["directory"], pins["messages"],
                              pins["run"], pins["grant"], pins["audience"],
                              tuple((pins[k], pins[k + "_page"]) for k in NAMES),
                              release=100, finish=700, cutoff=4000, expiry=5000)
        self.b, self.c, self.muse = self.people = dict(self.scope.people)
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

    def witness(self, key, pin, create):
        marker = self.root / ("witness-" + digest(key))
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
        for dsn in {None, os.getenv("OUTPOST_TEST_POSTGRES")}:
            self.assertEqual(roundtrip(graph, dsn), normalized(graph))

        path, binding = records[self.b]
        key = step_key(binding, ("bind", self.b))
        self.assertIsNone(recover(path, key, dict(binding, revision=2), self.witness))
        (self.root / ("witness-" + digest(key))).unlink()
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


class RegularInbox(ProjectFixture):
    def setUp(self):
        # The clock starts at midnight UTC. There are no provider occurrence IDs.
        super().setUp()
        self.scope = replace(self.scope, release=7200, finish=72000, cutoff=82800, expiry=86400)
        cards = render_regular_project(regular_settings(self.setup), self.clock)
        approved = {actor: digest([actor, card]) for actor, card in zip(self.people, cards.values())}
        self.empty = [Visit(p, approved[p], 1, 900, 910) for p in self.people]
        mark = prepare_regular(self.scope, approved, self.empty)
        b, c, muse = self.people
        self.confirmations = [(p, mark) for p in (c, muse, b)]
        self.activation = dict(approved=approved, empty=self.empty, confirmations=self.confirmations,
                               committed=1800, clear=True)
        self.decision = activate_regular(self.scope, **self.activation)
        self.assertIsNotNone(self.decision)

    def conversation(self, created=7300, gap=900):
        b, c, muse = self.people
        rows = self.rows
        originals = {}
        visits = []
        start = created + 300
        ask = start + gap

        def post(t, *route):
            row = self.make_row(*route)
            msg = row["message"]
            msg["submitted_at"] = datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
            rows.append(row)
            mid = msg["message_id"]
            originals[mid] = digest(row)
            return mid, originals[mid]

        def read(actor, seq, t, n=0, posts=()):
            draft = replace(self.first, seen=t + 1)
            visits.append(Visit(actor, self.activation["approved"][actor], seq, t, t + 10,
                                self.decision, draft, tuple(originals)[:n], posts))

        for p in self.people:
            read(p, 2, start)
        read(b, 3, ask, posts=(post(ask + 2, "question", b, c),
                               post(ask + 4, "question", b, muse)))
        read(c, 3, ask + 30, 2, (post(ask + 32, "reply", c, b, rows[0]),))
        read(muse, 3, ask + 60, 3, (post(ask + 62, "reply", muse, b, rows[1]),))
        read(b, 4, ask + 900, 4, (post(ask + 902, "note", b, c),))
        for p in self.people:
            read(p, 5 if p == b else 4, ask + 1800, 5)
        entry = (self.first.page, created)
        return dict(scope=self.scope, profiles=self.profiles, rows=rows, originals=originals,
                    activation=self.activation, released=dict.fromkeys(self.people, self.decision),
                    visits=visits, owner=entry, entry=entry, edited=created + 300,
                    opening_clear=True, intervention=False, used_both=True, retired=True)

    def test_three_empty_reads_and_confirmations_do_not_release_by_themselves(self):
        empty = self.empty
        cases = [dict(empty=empty[:2]), dict(empty=[empty[0], *empty[:2]]),
                 dict(confirmations=self.confirmations[:2]), dict(clear=False), dict(clear=None),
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
                       dict(used_both=None), dict(retired=False), dict(originals={}),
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
        for i, change in ((3, dict(sequence=2)), (3, dict(trigger="retry")), (3, dict(trigger="early")),
                          (3, dict(complete=False)), (3, dict(binding="another job")),
                          (3, dict(draft=replace(visits[3].draft, title="Different"))),
                          (4, dict(seen=visits[4].seen[:1] * 2)), (4, dict(seen=visits[4].seen[:1])),
                          (4, dict(decision=None)),
                          (4, dict(posts=visits[4].posts * 2)), (5, dict(posts=visits[4].posts)),
                          (5, dict(posts=((visits[5].posts[0][0], "changed"),))),
                          (6, dict(seen=visits[6].seen[:3])), (6, dict(start=visits[5].end)),
                          (6, dict(end=self.scope.cutoff)), (7, dict(end=self.scope.expiry))):
            with self.subTest(index=i, change=change):
                altered = visits.copy()
                altered[i] = replace(altered[i], **change)
                self.assertEqual(score_regular(**dict(run, visits=altered)), "partial")
        run["rows"][0]["message"]["writer"] = "changed"
        self.assertEqual(score_regular(**run), "partial")
