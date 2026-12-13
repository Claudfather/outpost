from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import json
import os
import sqlite3
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from unittest.mock import patch

import psycopg
from jsonschema import ValidationError

from admission import Authority, Board, Conflict, Unavailable
import notion
import relational as sql
import test_contract as legacy_checks
from model import (
    TASK_OPERATIONS,
    TASK_KEY,
    Unresolved,
    conversation,
    example,
    key,
    predecessor,
    receipt,
    upgrade,
    validate,
)

DATA = example()
OLD = predecessor.load("conversation.json")
TASK = DATA["tasks"][0]
SCOPE = key(TASK, TASK_KEY)
OUTPOST, P, T = SCOPE
A, B, C, H = [p["principal_id"] for p in DATA["principals"]]
FINGERS = {p["principal_id"]: p["fingerprint"] for p in DATA["principals"]}
DSN = os.environ.get("OUTPOST_TEST_POSTGRES")
DB_ERRORS = (sqlite3.IntegrityError, psycopg.IntegrityError)


def uid(n):
    return f"00000000-0000-4000-8000-{n:012d}"


def verified(actor):
    return actor, FINGERS[actor]


def authority():
    result = Authority()
    for p in DATA["principals"]:
        actor = p["principal_id"]
        result.verbs[OUTPOST, P, actor] = {
            "message",
            "reply",
            "update",
            "post",
            "claim",
            "release",
            "close",
            "recover",
            "reconcile",
        }
        result.generations[OUTPOST, actor] = 1
        result.bindings[OUTPOST, actor] = p["fingerprint"]
        result.grants[OUTPOST, P, actor] = "fixture-grant-" + str(int(actor[-12:]))
    result.visible_links.update(
        {(OUTPOST, P, B, "restricted-review"), (OUTPOST, P, B, "restricted-result")}
    )
    result.owners.add((OUTPOST, P, H))
    return result


def at(revision):
    records = deepcopy(DATA)
    records["transitions"] = records["transitions"][:revision]
    records["updates"] = []
    if not revision:
        records["tasks"] = []
    return records


def assert_roundtrip(case, records, name):
    case.assertEqual(records, sql.normalized(DATA))
    checksum = predecessor.digest(
        json.dumps(records, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    )
    print(f"{name}: {sum(map(len, records.values()))} normalized records sha256={checksum}")
    scope = key(TASK, TASK_KEY)
    state = validate(records)[scope]
    case.assertEqual((state.revision, state.closed_by, state.result), (8, B, "restricted-result"))
    board = Board(records, authority())
    case.assertFalse(board.may_start(SCOPE, verified(B), uid(72)))
    hidden = board.view(SCOPE, verified(C))
    control = deepcopy(records)
    control["tasks"][0].update(source_message_id=None, source_revision=None)
    control["transitions"][-1]["result_ref"] = None
    control["updates"][0]["links"] = []
    case.assertEqual(hidden, Board(control, authority()).view(SCOPE, verified(C)))
    case.assertEqual(board.view(SCOPE, verified(A))["source_message_id"], uid(30))
    case.assertEqual(board.view(SCOPE, verified(B))["updates"][0]["links"], ["restricted-review"])


class Contract(unittest.TestCase):
    def test_schemas_and_binding(self):
        ops = TASK_OPERATIONS
        envelope = dict(outpost_id=OUTPOST, project_id=P, principal_id=A, generation=1)
        ops.validate(
            dict(**envelope, op="task_post", version=2, record=TASK, transition=DATA["transitions"][0])
        )
        ops.validate(dict(**envelope, op="task_transition", version=2, record=DATA["transitions"][1]))
        ops.validate(dict(envelope, principal_id=B, op="task_update", version=2, record=DATA["updates"][0]))
        ops.validate(dict(**envelope, op="inspect", request_id=uid(150)))
        old = upgrade(OLD)
        self.assertEqual(conversation(old), OLD)
        self.assertTrue(all(p["fingerprint"] is None for p in old["principals"]))
        records = deepcopy(DATA)
        records["principals"][1]["fingerprint"] = FINGERS[A]
        with self.assertRaisesRegex(ValueError, "duplicate principal or fingerprint"):
            validate(records)

    def test_full_lifecycle_recovery_and_replay(self):
        board = Board(at(0), authority())
        board.authority.automatic.update({(OUTPOST, P, A), (OUTPOST, P, B)})
        post, claim, recover, reconcile, again, release, last, close = DATA["transitions"]
        board.apply("transitions", post, verified(A), TASK)
        board.apply("transitions", claim, verified(A))
        self.assertTrue(board.may_start(SCOPE, verified(A), claim["claim_id"]))
        losing = dict(
            claim,
            actor_id=B,
            actor_fingerprint=FINGERS[B],
            authority_ref="fixture-grant-11",
            request_id=uid(555),
            claim_id=uid(555),
        )
        with self.assertRaises(Unresolved):
            board.apply("transitions", losing, verified(B))
        self.assertEqual(board.apply("transitions", claim, verified(A)), T)
        self.assertEqual(board.inspect(SCOPE, verified(A), claim["request_id"]), T)
        with self.assertRaises(Unavailable):
            board.inspect(SCOPE, verified(B), claim["request_id"])
        with self.assertRaises(Unavailable):
            board.apply(
                "transitions",
                dict(recover, actor_id=B, actor_fingerprint=FINGERS[B], authority_ref="fixture-grant-11"),
                verified(B),
            )
        board.apply("transitions", recover, verified(H))
        self.assertFalse(board.may_start(SCOPE, verified(A), claim["claim_id"]))
        self.assertTrue(board.view(SCOPE, verified(A))["reconciliation_required"])
        with self.assertRaises(Unresolved):
            board.apply("transitions", dict(again, expected_revision=3, revision=4), verified(A))
        held = Board(board.records, board.authority)
        held.apply("transitions", dict(reconcile, disposition="hold"), verified(H))
        self.assertTrue(held.state(SCOPE).held_claim)
        with self.assertRaises(Unresolved):
            held.apply("transitions", again, verified(A))
        board.apply("transitions", reconcile, verified(H))
        board.apply("transitions", again, verified(A))
        for action in ("release", "close", "recover"):
            actor = H if action == "recover" else A
            with self.subTest(action), self.assertRaises(Unresolved):
                board.apply(
                    "transitions",
                    dict(
                        release,
                        action=action,
                        claim_id=claim["claim_id"],
                        actor_id=actor,
                        actor_fingerprint=FINGERS[actor],
                        authority_ref=board.authority.grants[OUTPOST, P, actor],
                    ),
                    verified(actor),
                )
        board.apply("transitions", release, verified(A))
        board.apply("transitions", last, verified(B))
        board.apply("transitions", close, verified(B))
        self.assertEqual(board.state(SCOPE).closed_by, B)
        text_only = Board(at(7), authority())
        text_only.apply("transitions", dict(close, result_ref=None), verified(B))
        summary = text_only.view(SCOPE, verified(C))
        self.assertEqual(
            (summary["closed_by"], summary["closing_claim"], summary["outcome"]),
            (B, close["claim_id"], close["detail"]),
        )
        with self.assertRaises(Conflict):
            board.apply("transitions", dict(close, detail="changed outcome"), verified(B))

    def test_authority_and_fingerprints(self):
        board = Board(at(1), authority())
        claim = DATA["transitions"][1]
        board.authority.automatic.update({(OUTPOST, P, B), (OUTPOST, uid(21), A)})
        for actor_proof in ((A, FINGERS[B]), (A, None), verified(A)):
            with self.assertRaises(Unavailable):
                board.apply("transitions", claim, actor_proof)
        # A sibling with the same purported verifier binding is ambiguous.
        board.authority.bindings[OUTPOST, B] = FINGERS[A]
        with self.assertRaises(Unavailable):
            board.inspect(SCOPE, verified(A), DATA["transitions"][0]["request_id"])
        board.authority.bindings[OUTPOST, B] = FINGERS[B]
        with self.assertRaises(Unavailable):
            board.apply("transitions", dict(claim, claim_mode="directed"), verified(A))
        board.authority.directions.add((*SCOPE, A, claim["expected_revision"]))
        board.apply("transitions", dict(claim, claim_mode="directed"), verified(A))
        self.assertFalse(board.authority.directions)
        with self.assertRaises(Conflict):
            board.apply("transitions", claim, verified(A))
        board.authority.bindings[OUTPOST, A] = "a" * 64
        with self.assertRaises(Unavailable):
            board.may_start(SCOPE, verified(A), claim["claim_id"])
        with self.assertRaises(Unavailable):
            board.may_start(SCOPE, (A, "a" * 64), claim["claim_id"])
        del board.authority.grants[OUTPOST, P, A]
        with self.assertRaises(Unavailable):
            board.inspect(SCOPE, (A, "a" * 64), claim["request_id"])

    def test_envelope_binds_identity_scope_and_generation(self):
        board = Board(at(2), authority())
        update = DATA["updates"][0]
        command = dict(
            outpost_id=OUTPOST,
            project_id=P,
            principal_id=B,
            generation=1,
            op="task_update",
            version=2,
            record=update,
        )
        for edits, actor in [
            (dict(principal_id=A), A),
            (dict(project_id=uid(21)), B),
            (dict(generation=2), B),
        ]:
            with self.subTest(edits), self.assertRaises(Unavailable):
                board.submit_task(dict(command, **edits), verified(actor))
        self.assertEqual(board.submit_task(command, verified(B)), update["update_id"])
        self.assertEqual(len(board.records["updates"]), 1)
        with self.assertRaisesRegex(ValueError, "unknown operation"):
            board.apply("typo", board.records["transitions"][1], verified(A))

    def test_reader_can_inspect_but_needs_a_write_grant(self):
        board = Board(at(2), authority())
        grant = (OUTPOST, P, B)
        board.authority.verbs[grant] = set()
        self.assertEqual(board.view(SCOPE, verified(B))["holder"], A)
        with self.assertRaises(Unavailable):
            board.apply("updates", DATA["updates"][0], verified(B))

    def test_one_namespace_across_migration_projects_and_verbs(self):
        board = Board(at(0), authority())
        old = board.records["messages"][0]
        post = DATA["transitions"][0]
        with self.assertRaises(Conflict):
            board.apply("transitions", dict(post, request_id=old["request_id"]), verified(A), TASK)
        self.assertEqual(board.apply("messages", old, verified(A)), old["message_id"])
        other = dict(
            post,
            actor_id=B,
            actor_fingerprint=FINGERS[B],
            authority_ref="fixture-grant-11",
            request_id=old["request_id"],
        )
        board.apply("transitions", other, verified(B), dict(TASK, creator_id=B))
        self.assertEqual(board.inspect(SCOPE, verified(B), old["request_id"]), T)
        self.assertEqual(board.inspect(SCOPE, verified(A), old["request_id"]), old["message_id"])
        with self.assertRaises(Conflict):
            board.apply("transitions", other, verified(B), dict(TASK, creator_id=B, title="Changed"))
        private = OUTPOST, uid(21), T
        with self.assertRaises(Unavailable):
            board.inspect(private, verified(A), old["request_id"])

    def test_untrusted_order_and_update_inputs(self):
        reversed_rows = deepcopy(DATA)
        reversed_rows["transitions"].reverse()
        self.assertEqual(validate(reversed_rows), validate(DATA))
        for index in range(len(DATA["transitions"]) - 1):
            missing = deepcopy(DATA)
            del missing["transitions"][index]
            with self.subTest(index=index), self.assertRaises(Unresolved):
                validate(missing)
        divergent = deepcopy(DATA)
        divergent["transitions"].append(dict(divergent["transitions"][-1], request_id=uid(999)))
        with self.assertRaises(Unresolved):
            validate(divergent)
        board = Board(at(2), authority())
        note = DATA["updates"][0]
        before = board.state(SCOPE)
        with self.assertRaises(Unavailable):
            board.apply("updates", dict(note, links=["inaccessible-reference"]), verified(B))
        board.apply("updates", note, verified(B))
        board.apply("updates", dict(note, recorded_at="2026-01-02T12:50:00.000Z"), verified(B))
        self.assertEqual(board.inspect(SCOPE, verified(B), note["request_id"]), note["update_id"])
        self.assertEqual((board.state(SCOPE), len(board.records["updates"])), (before, 1))
        with self.assertRaises(Conflict):
            board.apply("updates", dict(note, links=["other"]), verified(B))
        with self.assertRaises(Unavailable):
            board.apply("updates", note, verified(A))
        for changes in [dict(claim_id=uid(999)), dict(project_id=uid(21)), dict(outpost_id=uid(88))]:
            with (
                self.subTest(changes),
                self.assertRaises((Unresolved, predecessor.InvalidReference, Unavailable)),
            ):
                board.apply("updates", dict(note, **changes, request_id=uid(998)), verified(B))


def upgraded_message(old):
    row = dict(old, authority_ref="fixture-grant-10", actor_fingerprint=FINGERS[A])
    row["message_id"] = row.pop("bottle_id")
    return row


class Notion(unittest.TestCase):
    def test_scoped_inbox_and_exact_parent(self):
        data = deepcopy(DATA)

        def fetch(scope):
            records = notion.restore(notion.export(data))
            return sorted(
                key(m, ("submitted_at", "message_id", "revision"))
                for m in records["messages"]
                if key(m, ("outpost_id", "project_id", "recipient_id")) == scope
            )

        legacy_checks.exercise_paging(
            self, fetch, lambda row: data["messages"].append(upgraded_message(row))
        )
        for changes in legacy_checks.private_edges().values():
            child = dict(DATA["messages"][1], **changes)
            with self.assertRaisesRegex(predecessor.InvalidReference, "unavailable reference"):
                notion.export(dict(DATA, messages=[DATA["messages"][0], child]))

    def test_restore_requires_the_active_task_and_original_post(self):
        pages = notion.export(at(1))
        task = next(p for p in pages if "criteria" in p["properties"])
        for flag in ("in_trash", "archived"):
            with self.subTest(flag=flag):
                task[flag] = True
                with self.assertRaisesRegex(ValueError, "inactive"):
                    notion.restore(pages)
                task[flag] = False
        task["properties"]["criteria"]["rich_text"] = notion.text_parts("Different work")
        with self.assertRaisesRegex(Unresolved, "post intent"):
            notion.restore(list(reversed(pages)))

    def test_roundtrip_and_task_page(self):
        pages = notion.export(DATA)
        task_page = next(
            p for p in pages if p["parent"]["data_source_id"] == notion.BINDINGS["tasks"]["data_source_id"]
        )
        shown = json.dumps(task_page)
        self.assertNotIn("restricted-review", shown)
        self.assertNotIn("restricted-result", shown)
        self.assertNotIn(uid(30), shown)
        self.assertIn("I tested the first step.", shown)
        task_page["properties"]["label from another editor"] = task_page["properties"].pop("title")
        task_page["properties"]["status"]["select"] = {"name": "open"}
        assert_roundtrip(self, notion.restore(list(reversed(pages))), "Notion-shaped")

    def test_project_task_pages_require_their_physical_project_source(self):
        records = deepcopy(DATA)
        project = uid(21)
        records["tasks"].append(
            dict(
                TASK,
                project_id=project,
                title="Restricted title",
                source_message_id=None,
                source_revision=None,
            )
        )
        records["transitions"].append(dict(DATA["transitions"][0], project_id=project, request_id=uid(903)))
        records["updates"].append(
            dict(
                DATA["updates"][1],
                project_id=project,
                request_id=uid(904),
                update_id=uid(905),
                body="Restricted note",
            )
        )
        pages = notion.export(records)
        sources = notion.task_sources(notion.BINDINGS)
        public_pages = [p for p in pages if p["parent"]["data_source_id"] == sources[OUTPOST, P]]
        self.assertNotIn("Restricted", json.dumps(public_pages))
        private = next(p for p in pages if p["parent"]["data_source_id"] == sources[OUTPOST, project])
        self.assertIn("Restricted note", json.dumps(private))
        assert_records = notion.restore(pages)
        self.assertEqual(assert_records, sql.normalized(records))
        private["parent"]["data_source_id"] = sources[OUTPOST, P]
        with self.assertRaisesRegex(ValueError, "unbound task audience"):
            notion.restore(pages)
        isolated = deepcopy(notion.BINDINGS)
        isolated["tasks"]["project_sources"].pop()
        with self.assertRaisesRegex(ValueError, "unbound task audience"):
            notion.export(records, isolated)

    def test_populated_notion_migration_keeps_physical_ids_bindings_and_blocks(self):
        pages = predecessor.notion_export(OLD)
        old_bindings = deepcopy(predecessor.BINDINGS)
        src = old_bindings["bottles"]["data_source_id"]
        old_bindings["bottles"]["data_source_id"] = uid(901)
        field = old_bindings["bottles"]["properties"]["bottle_id"]
        field["id"] = "user-bound-id"
        for p in pages:
            p["children"] = [
                {
                    "id": uid(922),
                    "type": "paragraph",
                    "paragraph": {"rich_text": notion.text_parts("My notes")},
                }
            ]
            if p["parent"]["data_source_id"] == src:
                p["parent"]["data_source_id"] = uid(901)
                prop = p["properties"].pop("bottle_id")
                prop["id"] = field["id"]
                p["properties"]["renamed field"] = prop
                p["properties"]["authority_ref"] = dict(
                    notion.encode("rich_text", "owner content"), id="custom-free"
                )
        before = deepcopy(pages)
        migrated, bindings = notion.migrate(pages, notion.BINDINGS, old_bindings)
        self.assertEqual(pages, before)
        self.assertEqual([p["id"] for p in before], [p["id"] for p in migrated[: len(before)]])
        self.assertEqual(bindings["messages"]["properties"]["message_id"], field)
        self.assertEqual(bindings["messages"]["data_source_id"], uid(901))
        for old, new in zip(before, migrated):
            self.assertEqual(new["children"], old["children"])
            if "authority_ref" in old["properties"]:
                self.assertEqual(new["properties"]["authority_ref"], old["properties"]["authority_ref"])
        self.assertEqual(notion.restore(migrated, bindings), sql.normalized(upgrade(OLD)))
        self.assertEqual(notion.migrate(migrated, bindings, old_bindings), (migrated, bindings))
        future = deepcopy(migrated)
        future[0]["properties"]["contract_major"]["number"] = 3
        with self.assertRaisesRegex(ValueError, "unsupported version"):
            notion.migrate(future, bindings, old_bindings)
        with self.assertRaises(ValidationError):
            predecessor.validate(dict(OLD, outposts=notion.restore(migrated, bindings)["outposts"]))

    def test_append_recovers_or_stops_after_partial_write(self):
        pages = notion.export(at(2))
        task = next(
            p for p in pages if p["parent"]["data_source_id"] == notion.BINDINGS["tasks"]["data_source_id"]
        )
        custom = {
            "id": uid(902),
            "type": "paragraph",
            "paragraph": {"rich_text": notion.text_parts("Another editor's notes")},
        }
        task["children"].append(custom)
        note = dict(DATA["updates"][0], body="first paragraph\n" + "é" * 4500)
        other = DATA["updates"][1]
        notion.append_update(pages, note)
        first_append = deepcopy(pages)
        notion.append_update(pages, note)
        self.assertEqual(pages, first_append)
        notion.append_update(pages, other)
        self.assertIn(custom, task["children"])
        self.assertEqual(
            [u["body"] for u in notion.restore(pages)["updates"]], [note["body"], other["body"]]
        )
        orphan = deepcopy(first_append[:-1])
        with self.assertRaises(Unresolved):
            notion.append_update(orphan, note)
        for flag in ("archived", "in_trash"):
            child = task["children"][1]
            child[flag] = True
            with self.subTest(flag=flag), self.assertRaises(Unresolved):
                notion.append_update(pages, note)
            del child[flag]
        task["children"].pop(1)
        with self.assertRaises(Unresolved):
            notion.append_update(pages, note)


class Relational:
    dsn = None

    def setUp(self):
        ctx = predecessor.database(self.dsn)
        self.db = ctx.__enter__()
        self.addCleanup(ctx.__exit__, None, None, None)

    def test_integral_revision_survives_ledger_roundtrip(self):
        rows = at(1)
        rows["transitions"][0]["revision"] = 1.0
        rows["tasks"][0]["source_revision"] = 1.0
        validate(rows)
        sql.install(self.db)
        sql.fill(self.db, rows)
        self.assertEqual(sql.dump(self.db), sql.normalized(at(1)))

    def test_roundtrip_and_mutation_ledger(self):
        sql.install(self.db)
        sql.fill(self.db, DATA)
        assert_roundtrip(self, sql.dump(self.db), type(self).__name__)
        msg = DATA["messages"][0]
        collides = dict(DATA["transitions"][0], request_id=msg["request_id"])
        with self.assertRaises(DB_ERRORS):
            sql.insert(self.db, "requests", receipt("transitions", collides, TASK))
        self.db.execute(
            "UPDATE requests SET intent_hash=? WHERE request_id=?", ("f" * 64, msg["request_id"])
        )
        with self.assertRaisesRegex(ValueError, "unresolved request ledger"):
            sql.dump(self.db)

    def test_migration_preserves_nested_replies_with_reverse_sorting_ids(self):
        old = deepcopy(OLD)
        root, reply = old["bottles"]
        root.update(bottle_id=uid(930), thread_id=uid(930))
        reply.update(bottle_id=uid(730), thread_id=uid(930), parent_id=uid(930))
        old["bottles"].append(dict(reply, bottle_id=uid(330), parent_id=uid(730), request_id=uid(999)))
        old["observations"][0]["bottle_id"] = uid(930)
        predecessor.install(self.db)
        predecessor.fill(self.db, old)
        sql.migrate(self.db)
        self.assertEqual(sql.dump(self.db), sql.normalized(upgrade(old)))

    def test_populated_migration_rollback_and_future_refusal(self):
        predecessor.install(self.db)
        predecessor.fill(self.db, OLD)
        with patch.object(sql, "fill", side_effect=ValueError("injected after DDL")):
            with self.assertRaisesRegex(ValueError, "injected"):
                sql.migrate(self.db)
        self.assertEqual(self.db.dump(), OLD)
        self.db.execute("UPDATE outposts SET projection_revision=3")
        with self.assertRaisesRegex(ValueError, "unsupported version"):
            sql.migrate(self.db)
        self.assertEqual(len(self.db.dump()["bottles"]), 2)
        self.db.execute("UPDATE outposts SET projection_revision=2")
        sql.migrate(self.db)
        sql.migrate(self.db)
        self.assertEqual(sql.dump(self.db), sql.normalized(upgrade(OLD)))

    def test_scoped_inbox_and_exact_parent(self):
        sql.install(self.db)
        sql.fill(self.db, DATA)

        def fetch(scope):
            return list(
                self.db.execute(
                    "SELECT submitted_at,message_id,revision FROM messages "
                    "WHERE outpost_id=? AND project_id=? AND recipient_id=? ORDER BY submitted_at,message_id",
                    scope,
                )
            )

        def insert(old):
            row = upgraded_message(old)
            with sql.transaction(self.db):
                sql.insert(self.db, "requests", receipt("messages", row))
                sql.insert(self.db, "messages", row)

        legacy_checks.exercise_paging(self, fetch, insert)
        for changes in legacy_checks.private_edges().values():
            child = dict(DATA["messages"][1], **changes, message_id=uid(774), request_id=uid(775))
            with self.assertRaises(DB_ERRORS), sql.transaction(self.db):
                sql.insert(self.db, "requests", receipt("messages", child))
                sql.insert(self.db, "messages", child)

    def test_concurrent_checkouts_and_response_loss(self):
        # Two independent connections observe the same open revision before either commits.
        if self.dsn:
            db = self.db
            schema = db.execute("SELECT current_schema()").fetchone()[0]

            def connect():
                conn = psycopg.connect(self.dsn, autocommit=True)
                conn.execute(f"SET search_path TO {schema}")
                return predecessor.SqlFixture(conn, True)
        else:
            tmp = TemporaryDirectory()
            self.addCleanup(tmp.cleanup)

            def connect():
                conn = sqlite3.connect(tmp.name + "/race.db", isolation_level=None, timeout=10)
                conn.execute("PRAGMA foreign_keys=ON")
                return predecessor.SqlFixture(conn, False)

            db = connect()
            self.addCleanup(db.conn.close)
        sql.install(db)
        sql.fill(db, at(1))
        first = DATA["transitions"][1]
        second = dict(
            first,
            actor_id=B,
            actor_fingerprint=FINGERS[B],
            authority_ref="fixture-grant-11",
            request_id=uid(990),
            claim_id=uid(991),
        )
        ready = Barrier(2, timeout=12)

        def race(row):
            client = connect()
            try:
                self.assertEqual(validate(sql.dump(client))[SCOPE].status, "open")
                ready.wait()
                try:
                    with sql.transaction(client):
                        sql.insert(client, "requests", receipt("transitions", row))
                        sql.insert(client, "transitions", row)
                except DB_ERRORS:
                    return False
                return True
            finally:
                client.conn.close()

        with ThreadPoolExecutor(2) as pool:
            outcomes = list(pool.map(race, [first, second]))
        self.assertEqual(outcomes.count(True), 1)
        winner = [first, second][outcomes.index(True)]
        loser = [first, second][outcomes.index(False)]
        recovered = Board(sql.dump(db), authority())
        self.assertEqual(recovered.state(SCOPE).claim, winner["claim_id"])
        self.assertEqual(recovered.inspect(SCOPE, verified(winner["actor_id"]), winner["request_id"]), T)
        with self.assertRaises(Unavailable):
            recovered.inspect(SCOPE, verified(loser["actor_id"]), loser["request_id"])
        self.assertFalse(recovered.may_start(SCOPE, verified(winner["actor_id"]), winner["claim_id"]))


class SQLite(Relational, unittest.TestCase):
    pass


@unittest.skipUnless(DSN, "set OUTPOST_TEST_POSTGRES for real PostgreSQL")
class PostgreSQL(Relational, unittest.TestCase):
    dsn = DSN
