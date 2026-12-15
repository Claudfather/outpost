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
from monitor import Draft
from personal import digest, load, normalized
from personal_sql import roundtrip
from project_start import Approval, admit, ensure_job, project_records, save_once, score, step_key
from test_project_cards import settings
from scripts.prepare_workshop_trial import NAMES, render_project


def fresh():
    return str(uuid4())


class ProjectStart(unittest.TestCase):
    def setUp(self):
        setup = settings()
        self.cards = render_project(setup, datetime(2026, 12, 15, 11, 30, tzinfo=timezone.utc))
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
        for reader, card in zip(self.people, self.cards.values()):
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
