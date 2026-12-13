"""Offline, single-writer checks for one directed checkout and the right to start."""

import unittest

from jsonschema import ValidationError

import notion
from admission import Board, Conflict, Unavailable
from model import Unresolved
from fixtures import A, B, DATA, FINGERS, H, OUTPOST, P, SCOPE, T, at, authority, uid, verified


CLAIM = dict(DATA["transitions"][1], claim_mode="directed")
REQUEST = CLAIM["request_id"]
CHECKOUT = CLAIM["claim_id"]
ASSISTANT = OUTPOST, P, A
HUMAN = OUTPOST, P, H


def manual_board():
    auth = authority()
    auth.humans.add((OUTPOST, H))
    auth.verbs[HUMAN].add("direct")
    auth.owners.clear()
    return Board(at(1), auth)


def direct(board, director=verified(H), generation=1):
    board.direct(SCOPE, director, A, generation, CLAIM["expected_revision"], REQUEST)


class Directions(unittest.TestCase):
    def test_direction_needs_a_valid_uncommitted_request(self):
        board = manual_board()
        with self.assertRaises(ValidationError):
            board.direct(SCOPE, verified(H), A, 1, 1, "not-a-uuid")
        with self.assertRaises(Conflict):
            board.direct(SCOPE, verified(H), A, 1, 1, DATA["transitions"][0]["request_id"])
        self.assertFalse(board.authority.directions)
        direct(board)
        direct(board)
        self.assertEqual(len(board.authority.directions), 1)
        board.authority.generations[OUTPOST, H] = 2
        with self.assertRaises(Conflict):
            direct(board)

    def test_verified_human_and_explicit_project_permission_are_both_required(self):
        board = manual_board()
        auth = board.authority
        auth.owners.add(HUMAN)
        auth.verbs[HUMAN].remove("direct")
        auth.verbs[OUTPOST, uid(21), H] = {"direct"}
        with self.assertRaises(Unavailable):
            direct(board)
        auth.verbs[HUMAN].add("direct")
        with self.assertRaises(Unavailable):
            direct(board, (H, FINGERS[B]))
        auth.humans.clear()
        with self.assertRaises(Unavailable):
            direct(board)
        auth.verbs[OUTPOST, P, B].add("direct")
        for marked_human in (False, True):
            if marked_human:
                auth.humans.add((OUTPOST, B))
            with self.subTest(marked_human), self.assertRaises(Unavailable):
                direct(board, verified(B))
        self.assertFalse(auth.directions)

    def test_only_the_designated_request_can_consume_the_direction(self):
        board = manual_board()
        direct(board)
        board.authority.grants[OUTPOST, uid(21), A] = CLAIM["authority_ref"]
        board.authority.verbs[OUTPOST, uid(21), A] = {"claim"}
        for changes in (
            dict(request_id=uid(990)),
            dict(task_id=uid(991)),
            dict(project_id=uid(21)),
            dict(expected_revision=2, revision=3),
            dict(actor_id=B, actor_fingerprint=FINGERS[B], authority_ref="fixture-grant-11"),
            dict(claim_mode="automatic"),
            dict(claim_mode="human"),
        ):
            row = dict(CLAIM, **changes)
            with self.subTest(changes), self.assertRaises(Unavailable):
                board.apply("transitions", row, verified(row["actor_id"]))
        with self.assertRaises(Unresolved):
            board.apply("transitions", dict(CLAIM, revision=3), verified(A))
        self.assertEqual(board.records, at(1))
        self.assertEqual(len(board.authority.directions), 1)
        board.apply("transitions", CLAIM, verified(A))  # The response is lost.
        self.assertFalse(board.authority.directions)
        self.assertEqual(board.inspect(SCOPE, verified(A), REQUEST), T)
        self.assertEqual(board.apply("transitions", CLAIM, verified(A)), T)
        self.assertEqual(board.state(SCOPE).claim, CHECKOUT)
        self.assertTrue(board.may_start(SCOPE, verified(A), CHECKOUT))
        with self.assertRaises(Conflict):
            board.apply("transitions", dict(CLAIM, claim_id=uid(992)), verified(A))
        self.assertEqual(len(board.records["transitions"]), 2)

    def test_director_and_claimant_must_still_be_authorized_at_admission_and_start(self):
        changes = {
            "human verification": lambda auth: auth.humans.clear(),
            "direction permission": lambda auth: auth.verbs[HUMAN].remove("direct"),
            "director revoked": lambda auth: auth.grants.pop(HUMAN),
            "director grant": lambda auth: auth.grants.update({HUMAN: "changed"}),
            "director generation": lambda auth: auth.generations.update({(OUTPOST, H): 2}),
            "claim permission": lambda auth: auth.verbs[ASSISTANT].remove("claim"),
            "claimant grant": lambda auth: auth.grants.update({ASSISTANT: "changed"}),
            "claimant generation": lambda auth: auth.generations.update({(OUTPOST, A): 2}),
        }
        for name, change in changes.items():
            with self.subTest(name, step="admit"):
                board = manual_board()
                direct(board)
                change(board.authority)
                row = dict(CLAIM, authority_ref=board.authority.grants[ASSISTANT])
                with self.assertRaises(Unavailable):
                    board.apply("transitions", row, verified(A))
                self.assertEqual(len(board.authority.directions), 1)
                self.assertEqual(board.state(SCOPE).status, "open")
            with self.subTest(name, step="start"):
                board = manual_board()
                board.authority.automatic.add(ASSISTANT)
                direct(board)
                board.apply("transitions", CLAIM, verified(A))
                self.assertTrue(board.may_start(SCOPE, verified(A), CHECKOUT))
                change(board.authority)
                self.assertEqual(board.apply("transitions", CLAIM, verified(A)), T)
                self.assertFalse(board.may_start(SCOPE, verified(A), CHECKOUT))

    def test_generation_is_bound_even_if_the_enrollment_row_also_changes(self):
        board = manual_board()
        with self.assertRaises(Unavailable):
            direct(board, generation=2)
        direct(board)
        board.authority.generations[OUTPOST, A] = 2
        board.records["participants"][0]["generation"] = 2
        command = dict(
            outpost_id=OUTPOST,
            project_id=P,
            principal_id=A,
            generation=2,
            op="task_transition",
            version=2,
            record=CLAIM,
        )
        for generation in (1, 2):
            with self.subTest(generation), self.assertRaises(Unavailable):
                board.submit_task(dict(command, generation=generation), verified(A))
        self.assertEqual(board.state(SCOPE).status, "open")

    def test_pending_direction_reserves_the_request_across_mutations(self):
        note = dict(DATA["updates"][1], actor_id=A, actor_fingerprint=FINGERS[A],
                    request_id=REQUEST, authority_ref=CLAIM["authority_ref"], links=[])
        for table, row in (("updates", note), ("transitions", dict(CLAIM, claim_mode="automatic"))):
            board = manual_board()
            board.authority.automatic.add(ASSISTANT)
            direct(board)
            with self.subTest(table=table):
                with self.assertRaises(Unavailable):
                    board.apply(table, row, verified(A))
                self.assertEqual(board.records, at(1))
                self.assertEqual(board.apply("transitions", CLAIM, verified(A)), T)

    def test_automatic_opt_out_fences_start_even_with_a_pending_direction(self):
        board = manual_board()
        board.authority.automatic.add(ASSISTANT)
        direct(board)
        automatic = dict(CLAIM, claim_mode="automatic", request_id=uid(992))
        board.apply("transitions", automatic, verified(A))
        self.assertTrue(board.may_start(SCOPE, verified(A), CHECKOUT))
        board.authority.automatic.remove(ASSISTANT)
        self.assertEqual(board.apply("transitions", automatic, verified(A)), T)
        self.assertFalse(board.may_start(SCOPE, verified(A), CHECKOUT))

    def test_new_enrollment_cannot_start_the_previous_automatic_claim(self):
        board = manual_board()
        board.authority.automatic.add(ASSISTANT)
        automatic = DATA["transitions"][1]
        board.apply("transitions", automatic, verified(A))
        board.authority.generations[OUTPOST, A] = 2
        board.records["participants"][0]["generation"] = 2
        self.assertEqual(board.apply("transitions", automatic, verified(A)), T)
        self.assertFalse(board.may_start(SCOPE, verified(A), CHECKOUT))

    def test_restored_or_released_claim_is_inspectable_but_cannot_start(self):
        board = manual_board()
        direct(board)
        board.apply("transitions", CLAIM, verified(A))
        restored = Board(notion.restore(notion.export(board.records)), board.authority)
        self.assertEqual(restored.inspect(SCOPE, verified(A), REQUEST), T)
        self.assertEqual(restored.apply("transitions", CLAIM, verified(A)), T)
        self.assertFalse(restored.may_start(SCOPE, verified(A), CHECKOUT))
        release = dict(DATA["transitions"][5], claim_id=CHECKOUT, expected_revision=2, revision=3)
        board.apply("transitions", release, verified(A))
        self.assertEqual(board.apply("transitions", CLAIM, verified(A)), T)
        self.assertFalse(board.may_start(SCOPE, verified(A), CHECKOUT))
        again = dict(CLAIM, claim_id=uid(998), expected_revision=3, revision=4)
        with self.assertRaises(Conflict):
            board.apply("transitions", again, verified(A))
        with self.assertRaises(Unavailable):
            board.apply("transitions", dict(again, request_id=uid(999)), verified(A))
