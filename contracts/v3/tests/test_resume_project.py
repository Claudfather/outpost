"""Synthetic visits and editorial judgments, never evidence of a provider action."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import datetime, timezone
from threading import Barrier, Lock
from unittest.mock import patch

from installed import digest, initialize, recover, reserve
from resume_project import Comment, NativeResult, Receipt, Visit, attempt, decision, observe
from test_project_start import ProjectFixture
from test_workshop_trial import resume_settings, trial


OPEN = Comment(0, "a", "one", "River · I'll compare both weekend options.", root=True)
OTHER = Comment(0, "b", "two", OPEN.text, root=True)
INPUT = Comment(10, "c", "one", "Hill · The garden closes at noon on Sundays.")
ANSWER = Comment(61, "d", "one", "River · Hill checked the hours. Use the garden before noon "
                 "and the park after lunch. Confirm the headcount next.", outcome="garden")
BLOCK = Comment(61, "e", "one", "Hill · Both work before noon. For later, only the park works. "
                "Host, what time do guests arrive?", outcome="needs time")


class FollowThrough(ProjectFixture):
    def setUp(self):
        super().setUp()
        self.route = resume_settings()
        self.route["participation"]["muse"]["mode"] = "post"
        self.route["post_limit"] = 6
        self.snapshot = dict(title="Compare two venues", brief="", body="Paused, choose a venue",
                             project=self.route["pins"]["project"], notes=self.route["prior_pages"])
        self.route["opening_sha256"] = digest(self.snapshot)
        self.writer = self.card("b")
        self.peer = self.card("muse")
        self.receipt = Receipt(self.writer["run"], self.writer["actor"],
                               self.writer["installation"], 0, OPEN, OPEN)
        self.ready = Visit(61, digest(self.snapshot), (OPEN, INPUT))
        self.path = self.root / "resume"
        initialize(self.path)

    def card(self, actor):
        pins = self.route["pins"]
        return dict(run=pins["run"], project=pins["project"], actor=pins[actor],
                    installation=pins[actor + "_installation"], mode="post",
                    opening_sha256=self.route["opening_sha256"])

    def try_send(self, before, after, comment=ANSWER, *, actor=None, previous=(), receipt=None,
                 simulate=lambda draft: (draft, draft)):
        # A fixture call models one occurrence. Explicit IDs exercise rescans.
        if before.wake is None and after.wake is None:
            before = replace(before, wake=f"fixture-{before.minute}")
            after = replace(after, wake=before.wake)
        card = actor or self.writer
        def native(draft):
            return tuple(NativeResult(card["project"], c) if isinstance(c, Comment) else c
                         for c in simulate(draft))
        return attempt(self.path, self.witness, card, previous,
                       before, after, comment, receipt, native)

    def check_slot(self, actor, index, expected="recorded"):
        key = (actor["run"], actor["project"], actor["actor"], index)
        intent, author = recover(self.path, key, actor, self.witness)
        self.assertEqual(author, actor["actor"])
        result = recover(self.path, (*key, "readback"), intent, self.witness)
        if expected is None:
            self.assertIsNone(result)
        else:
            self.assertEqual((result[0]["status"], result[1]), (expected, author))
        return intent

    def test_competing_roots_shared_account_and_ordinary_return(self):
        cards = trial.render_resume_project(self.route, datetime(2032, 1, 1, tzinfo=timezone.utc))
        for text in cards.values():
            self.assertIn("Before 60 minutes", text)
            self.assertIn("Three attempts maximum", text)
            self.assertIn("prior ordinary visit", text)
        visit = replace(self.ready, minute=59, comments=(OTHER, OPEN))
        self.assertEqual(decision(self.writer, visit, self.receipt), "finish")
        self.assertEqual(decision(self.peer, visit, self.receipt), "contribute")
        for change in [dict(visit=59), dict(run="old"), dict(actor="other"), dict(installation="old"),
                       dict(written=OTHER, observed=OTHER), dict(observed=OPEN._replace(text="status")),
                       dict(written=OPEN._replace(id="other")), dict(observed=OPEN._replace(thread="two"))]:
            with self.subTest(change=change):
                self.assertEqual(decision(self.writer, visit, replace(self.receipt, **change)), "contribute")
        for comments in [(OPEN,), (OPEN, INPUT), (OTHER, OPEN)]:
            self.assertEqual(decision(self.peer, replace(visit, comments=comments)), "contribute")
            self.assertEqual(decision(self.peer, replace(visit, comments=comments, minute=60)), "finish")
        self.assertFalse(self.try_send(visit, visit, ANSWER._replace(thread="two"), receipt=self.receipt))

    def test_method_is_not_an_evaluation_or_conclusion(self):
        # The reviewer labels identical prose against two different briefs.
        method = Comment(1, "m", "one", "Compare hours, then cost. Confirm both with each venue.")
        for request, outcome, expected in [("Suggest a method", "method", "quiet"),
                                           ("Compare two venues", None, "finish")]:
            signature = digest(dict(self.snapshot, title=request))
            visit = Visit(62, signature, (OPEN, method._replace(outcome=outcome)))
            self.assertEqual(decision(dict(self.writer, opening_sha256=signature), visit), expected)
        for text in ("Received", "We agree. Done."):
            visit = replace(self.ready, comments=(OPEN, method, INPUT._replace(text=text)))
            self.assertEqual(decision(self.writer, visit), "finish")
        for outcome in (ANSWER, BLOCK):
            self.assertEqual(decision(self.peer, replace(visit, comments=(*visit.comments, outcome))), "quiet")

    def test_solo_work_and_late_reader(self):
        empty = replace(self.ready, minute=0, comments=())
        self.assertEqual(decision(self.writer, empty), "open")  # Manual recap alone.
        lead = replace(empty, minute=15, comments=(OPEN,))
        self.assertEqual(decision(self.writer, lead, self.receipt), "finish")
        late = replace(lead, minute=60, comments=(OPEN, ANSWER._replace(minute=15)))
        self.assertEqual(decision(self.peer, late), "quiet")

    def test_scan_rejects_pretrial_and_future_comments_before_recording(self):
        for history in ((OPEN._replace(minute=-60),), (OPEN._replace(minute=1),),
                        (OPEN, INPUT), (OPEN, ANSWER)):
            with self.subTest(history=history):
                scan = replace(self.ready, minute=0, comments=history)
                self.assertEqual(decision(self.writer, scan), "hold")
                with patch("resume_project.reserve", side_effect=self.fail):
                    self.assertFalse(self.try_send(scan, scan, INPUT, simulate=self.fail))
        self.assertEqual(decision(self.writer, replace(self.ready, minute=0, comments=(OPEN,))),
                         "contribute")

    def test_finish_requires_own_witnessed_opening_before_hour(self):
        answer = ANSWER._replace(minute=15)
        for minute in (0, 15):
            root = OPEN._replace(minute=minute)
            visit = replace(self.ready, minute=15, comments=(root,))
            supplied = replace(self.receipt, written=root, observed=root)
            if minute:
                self.assertEqual(decision(self.writer, visit, supplied), "contribute")
            self.assertFalse(self.try_send(visit, visit, answer, actor=dict(self.writer, project=f"test{minute}"),
                                           receipt=supplied, simulate=self.fail))
        empty = replace(self.ready, minute=0, comments=())
        self.assertTrue(self.try_send(empty, empty, OPEN))
        prior = [self.check_slot(self.writer, 1)]
        returned = replace(self.ready, minute=15, comments=(OPEN,))
        self.assertTrue(self.try_send(returned, returned, answer, previous=prior))
        self.check_slot(self.writer, 2)

    def test_no_send_without_provider_occurrence(self):
        self.assertFalse(attempt(self.path, self.witness, self.writer, (), self.ready,
                                 self.ready, ANSWER, None, self.fail))

    def test_opening_crosses_a_minute_and_still_requires_a_new_wake(self):
        before = replace(self.ready, minute=0, comments=(), wake="first")
        final = replace(before, minute=1)
        root = OPEN._replace(minute=2, id="server-id", thread="new-discussion")
        self.assertTrue(self.try_send(before, final, OPEN._replace(id="", thread=""),
                                      simulate=lambda _: (root, root)))
        prior = [self.check_slot(self.writer, 1)]
        self.assertEqual(prior[0]["target"], self.writer["project"])
        same = replace(final, minute=3, comments=(root,))
        answer = ANSWER._replace(minute=15, thread=root.thread)
        self.assertFalse(self.try_send(same, same, answer, previous=prior, simulate=self.fail))
        later = replace(same, minute=15, wake="second")
        self.assertFalse(self.try_send(later, later, ANSWER, previous=prior, simulate=self.fail))
        self.assertTrue(self.try_send(later, later, answer, previous=prior))
        self.assertEqual(self.check_slot(self.writer, 2)["target"], root.thread)

    def test_native_result_must_be_new_and_on_the_right_project_and_thread(self):
        foreign = NativeResult("other-page", ANSWER)
        for index, reply in enumerate((ANSWER._replace(id=INPUT.id), ANSWER._replace(thread="other"),
                                       foreign, ANSWER._replace(id=""))):
            actor = dict(self.writer, run=f"test-{index}")
            self.assertTrue(self.try_send(self.ready, self.ready, actor=actor,
                                          simulate=lambda _: (reply, reply)))
            self.check_slot(actor, 1, "uncertain")
        empty = replace(self.ready, minute=0, comments=())
        wrong = NativeResult("other-page", OPEN)
        self.assertTrue(self.try_send(empty, empty, OPEN, simulate=lambda _: (wrong, wrong)))
        self.check_slot(self.writer, 1, "uncertain")

    def test_server_time_before_final_reread_is_uncertain(self):
        before = replace(self.ready, minute=0, comments=())
        self.assertTrue(self.try_send(before, replace(before, minute=1), OPEN))
        self.check_slot(self.writer, 1, "uncertain")

    def test_incomplete_opening_or_insufficient_budget_spends_nothing(self):
        for field in ("title", "project", "body", "notes"):
            drift = digest({**self.snapshot, field: "altered"})
            self.assertFalse(self.try_send(replace(self.ready, opening=drift), self.ready))
        for change in [dict(complete=False), dict(allowed=False), dict(minute=285),
                       dict(minute=-1), dict(pages=2, remaining=4)]:
            self.assertFalse(self.try_send(replace(self.ready, **change), self.ready))
        self.assertFalse(self.try_send(self.ready, self.ready, actor=dict(self.writer, mode="private_draft")))
        self.assertTrue(self.try_send(replace(self.ready, pages=2, remaining=5),
                                     replace(self.ready, pages=2, remaining=3)))

    def test_complete_reads_survive_a_shortfall_in_send_budget(self):
        short = replace(self.ready, pages=2, remaining=4)
        missing = replace(self.ready, comments=(OPEN,))
        prefix = (self.writer["run"], self.writer["project"], self.writer["actor"])
        self.assertFalse(self.try_send(short, short, None))
        self.assertFalse(self.try_send(missing, missing))
        self.assertIsNone(recover(self.path, (*prefix, 1), self.writer, self.witness))

        # The last read completes, but there is no budget for a write readback.
        final = replace(self.ready, pages=2, remaining=2)
        self.assertFalse(self.try_send(self.ready, final, simulate=self.fail))
        self.check_slot(self.writer, 1, None)
        scan = recover(self.path, (*prefix, "scan", 3), self.writer, self.witness)
        self.assertEqual(scan, (list(map(list, final.comments)), self.writer["actor"]))

    def test_after_reservation_never_retarget_or_retry(self):
        for change in [dict(comments=(OPEN, ANSWER)), dict(comments=(OPEN, BLOCK)),
                       dict(comments=(OTHER, OPEN._replace(id="0", thread="new"))),
                       dict(pages=3, remaining=3), dict(allowed=False), dict(minute=285)]:
            actor = dict(self.writer, actor=digest(change))
            self.assertFalse(self.try_send(self.ready, replace(self.ready, **change), actor=actor))
            self.assertFalse(self.try_send(self.ready, self.ready, actor=actor))

    def test_in_flight_endings_are_preserved(self):
        for last, expected in [(ANSWER._replace(id="new"), "quiet"), (BLOCK, "conflict")]:
            board = list(self.ready.comments)
            lock = Lock()
            both_ready = Barrier(2, timeout=10)
            actors = [dict(a, run=expected) for a in (self.writer, self.peer)]

            def publish(reply):
                # Neither post can land before both writers pass the final read.
                both_ready.wait()
                with lock:
                    board.append(reply)
                    return reply, board[-1]

            def finish(actor, reply):
                before = replace(self.ready, comments=tuple(board))
                return self.try_send(before, before, reply, actor=actor, simulate=publish)

            with ThreadPoolExecutor(2) as pool:
                self.assertEqual(list(pool.map(finish, actors, [ANSWER, last])), [True, True])
            self.assertCountEqual(board, [OPEN, INPUT, ANSWER, last])
            complete = replace(self.ready, minute=self.ready.minute + 15, comments=tuple(board))
            for participant in actors:
                prior = self.check_slot(participant, 1)
                self.assertEqual(decision(participant, complete), expected)
                self.assertFalse(self.try_send(complete, complete, actor=participant,
                                               previous=[prior], simulate=self.fail))
                prefix = (expected, participant["project"], participant["actor"])
                scan = recover(self.path, (*prefix, "scan", 3), participant, self.witness)
                self.assertEqual(scan, (list(map(list, board)), participant["actor"]))
                self.assertIsNone(recover(self.path, (*prefix, 2), participant, self.witness))

    def test_distinct_page_and_intent_survive_restart_without_replay(self):
        for text in ("garden", "train"):
            self.route = resume_settings()
            actor = self.card("b")
            empty = Visit(0, actor["opening_sha256"])
            intended = OPEN._replace(text=text)
            self.assertTrue(self.try_send(empty, empty, intended, actor=actor))
            key = (actor["run"], actor["project"], actor["actor"], 1)
            intent, author = recover(self.path, key, actor, self.witness)
            self.assertEqual((intent["text"], author), (text, actor["actor"]))
            self.check_slot(actor, 1)
            self.assertFalse(self.try_send(empty, empty, intended, actor=actor))

    def check_held_visit(self, actor, status):
        prefix = (actor["run"], actor["project"], actor["actor"])
        prior = self.check_slot(actor, 1, status)
        short = replace(self.ready, pages=2, remaining=4)
        self.assertFalse(self.try_send(short, short, actor=actor,
                                       previous=[prior], simulate=self.fail))
        self.assertFalse(self.try_send(self.ready, self.ready, actor=actor,
                                       previous=[prior], simulate=self.fail))
        self.check_slot(actor, 1, status)
        scan = recover(self.path, (*prefix, "scan", 3), actor, self.witness)
        self.assertEqual(scan, (list(map(list, self.ready.comments)), actor["actor"]))
        self.assertIsNone(recover(self.path, (*prefix, 2), actor, self.witness))

    def test_lost_or_wrong_text_cannot_advance_to_a_new_slot(self):
        for run, saved in (("lost", None), ("wrong", OPEN._replace(text="posted"))):
            actor = dict(self.writer, run=run)
            empty = replace(self.ready, minute=0, comments=())
            self.assertTrue(self.try_send(empty, empty, OPEN, actor=actor, simulate=lambda c: (c, saved)))
            # A later scan looking correct cannot turn ambiguous evidence into permission.
            self.check_held_visit(actor, "uncertain")

    def test_restart_cannot_credit_a_suppressed_or_interrupted_post(self):
        def interrupt(_):
            raise InterruptedError
        empty = replace(self.ready, minute=0, comments=())
        with self.assertRaises(InterruptedError):
            self.try_send(empty, empty, OPEN, simulate=interrupt)
        self.assertFalse(self.try_send(empty, self.ready, OPEN, actor=self.peer))
        for actor in (self.writer, self.peer):
            self.check_held_visit(actor, None)

    def test_preserve_history_even_when_both_current_reads_agree(self):
        empty = replace(self.ready, minute=0, comments=())
        self.assertTrue(self.try_send(empty, empty, OPEN))
        intent = self.check_slot(self.writer, 1)
        for comments, minute, draft in [((), 15, OPEN), ((OPEN._replace(text="edit"),), 15, INPUT),
                                        ((OPEN,), 0, INPUT)]:
            changed = replace(self.ready, minute=minute, comments=comments)
            self.assertFalse(self.try_send(changed, changed, draft, previous=[intent]))
        missing_peer = replace(self.ready, comments=(OPEN,))
        self.assertFalse(self.try_send(self.ready, self.ready, None, previous=[intent]))
        self.assertFalse(self.try_send(missing_peer, missing_peer, previous=[intent]))
        self.assertTrue(self.try_send(self.ready, self.ready, previous=[intent]))

    def test_quiet_ordinary_visit_preserves_history_across_restart(self):
        first = replace(self.ready, comments=(OPEN,), minute=15)
        missing = replace(self.ready, comments=())
        edited = replace(self.ready, comments=(OPEN._replace(text="changed"),))
        self.assertFalse(self.try_send(first, first, None))
        self.assertFalse(self.try_send(missing, missing, OPEN))
        self.assertFalse(self.try_send(edited, edited))
        self.assertTrue(self.try_send(self.ready, self.ready))

    def test_restoring_one_copy_of_a_quiet_scan_cannot_reset_history(self):
        empty = self.path.read_bytes()
        self.assertFalse(self.try_send(self.ready, self.ready, None))
        self.path.write_bytes(empty)
        missing = replace(self.ready, comments=())
        self.assertFalse(self.try_send(missing, missing, OPEN))

    def test_other_reader_can_win_the_same_scan_but_never_substitute_its_contents(self):
        for expected in (True, False):
            def race(path, key, card, observed, actor, witness):
                other = observed if expected else [list(OTHER)]
                self.assertTrue(reserve(path, key, card, other, actor, witness))
                return reserve(path, key, card, observed, actor, witness)

            with patch("resume_project.reserve", side_effect=race):
                self.assertEqual(observe(self.path, self.witness, self.writer, self.ready), expected)

    def test_overlapping_last_slot_restore_and_missing_witness(self):
        prior = []
        prefix = (self.writer["run"], self.writer["project"], self.writer["actor"])
        for index, comment in enumerate((OPEN, INPUT), 1):
            visit = replace(self.ready, minute=comment.minute, comments=(OPEN,) if prior else ())
            self.assertTrue(self.try_send(visit, visit, comment, previous=prior))
            prior.append(self.check_slot(self.writer, index))
        self.assertFalse(self.try_send(self.ready, self.ready, INPUT, previous=prior))
        saved = self.path.read_bytes()
        def finish(_):
            return self.try_send(self.ready, self.ready, previous=prior)
        with ThreadPoolExecutor(2) as pool:
            self.assertCountEqual(pool.map(finish, range(2)), [True, False])
        third = recover(self.path, (*prefix, 3), self.writer, self.witness)[0]
        self.assertFalse(self.try_send(self.ready, self.ready, previous=[*prior, third]))
        self.path.write_bytes(saved)
        self.assertFalse(finish(None))
        self.witness_path((*prefix, 1)).unlink()
        self.assertFalse(finish(None))
        self.path.unlink()
        self.assertFalse(finish(None))
        self.assertFalse(self.path.exists())
