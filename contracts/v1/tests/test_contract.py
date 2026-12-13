import copy
import json
import os
import sqlite3
import unittest
import uuid
from dataclasses import replace

import psycopg
from jsonschema import Draft202012Validator, ValidationError

from paging import Grant, Unavailable, page
from projections import (ROOT, InvalidReference, database, digest, fill, install,
                         load, notion_export, notion_import, validate)

DATA = load("conversation.json")
DSN = os.environ.get("OUTPOST_TEST_POSTGRES")
ROOT_BOTTLE, REPLY = DATA["bottles"]
A, B, C = [p["instance_id"] for p in DATA["participants"]]
SCOPE = Grant(ROOT_BOTTLE["outpost_id"], ROOT_BOTTLE["project_id"], B, 1)
OTHER_PROJECT = DATA["projects"][1]["project_id"]
DB_ERRORS = (sqlite3.IntegrityError, psycopg.IntegrityError)


def ident(n):
    return str(uuid.UUID(int=n, version=4))


def root_message(n, **changes):
    return dict(ROOT_BOTTLE, bottle_id=ident(n), thread_id=ident(n), request_id=ident(1000 + n), **changes)


def private_edges():
    return {
        "missing": dict(parent_id=ident(550)),
        "other project": dict(project_id=OTHER_PROJECT),
        "other thread": dict(thread_id=ident(680)),
        "wrong revision": dict(parent_revision=2),
        "invisible to C": dict(recipient_id=C),
        "other Outpost": dict(outpost_id=ident(780)),
    }


def migration(db):
    versions = set(db.execute("SELECT contract_major, contract_minor, projection_revision FROM outposts").fetchall())
    if versions == {(1, 0, 2)}:
        return
    if versions != {(1, 0, 1)}:
        raise ValueError("unsupported version")
    db.execute("BEGIN")
    try:
        for stmt in (ROOT / "migrate-1-to-2.sql").read_text().split(";"):
            if stmt.strip():
                db.execute(stmt)
        db.execute("COMMIT")
    except Exception:
        db.execute("ROLLBACK")
        raise


def check_recovery(case, records):
    by_key = {(r["outpost_id"], r["sender_id"], r["request_id"]): r for r in records["bottles"]}

    def inspect(proposed):
        known = by_key.get((proposed["outpost_id"], proposed["sender_id"], proposed["request_id"]))
        if known is None:
            return "unavailable"
        return "recorded" if known == proposed else "conflict"

    case.assertEqual(inspect(dict(ROOT_BOTTLE)), "recorded")
    case.assertEqual(inspect(dict(ROOT_BOTTLE, recipient_id=C)), "conflict")
    case.assertEqual(inspect(dict(ROOT_BOTTLE, sender_id=C)), "unavailable")


def report_roundtrip(case, name, records):
    case.assertEqual(records, DATA)
    check_recovery(case, records)
    serialized = json.dumps(records, sort_keys=True, separators=(",", ":"))
    print(f"{name}: {sum(map(len, records.values()))} normalized records sha256={digest(serialized)}")


class LogicalContract(unittest.TestCase):
    def test_schemas_and_operation_examples(self):
        validate(DATA)
        schema = load("operations.schema.json")
        Draft202012Validator.check_schema(load("records.schema.json"))
        Draft202012Validator.check_schema(schema)
        definitions = load("records.schema.json")["$defs"]
        for key, spec in schema["$defs"].items():
            self.assertEqual(spec, definitions[key])
        observe = next(op for op in schema["oneOf"] if op["properties"]["op"]["const"] == "observe")
        self.assertEqual(observe["properties"]["kind"], definitions["kind"])
        validator = Draft202012Validator(schema)
        common = dict(outpost_id=SCOPE.outpost, project_id=SCOPE.project, instance_id=A, generation=1)
        examples = [
            dict(op="submit", request_id=ident(6), bottle_id=ident(8), revision=1,
                 content_fingerprint=digest("hello")),
            dict(op="inspect", request_id=ident(6)),
            dict(op="pickup", bottle_id=ident(8), revision=1),
            dict(op="observe", bottle_id=ident(8), revision=1, observation_id=ident(9),
                 kind="picked_up", evidence_ref="synthetic-9"),
            dict(op="inbox", cursor=None, page_size=20),
        ]
        for example in examples:
            validator.validate(dict(common, **example))
            with self.assertRaises(ValidationError):
                validator.validate(dict(common, extra=True, **example))
        invalid = copy.deepcopy(DATA)
        invalid["bottles"][0]["body"] += "?"
        with self.assertRaisesRegex(ValueError, "fingerprint"):
            validate(invalid)

    def test_notion_roundtrip_and_renamed_fields(self):
        pages = notion_export(DATA)
        for p in pages:
            p["properties"] = {"Renamed " + name: val for name, val in p["properties"].items()}
        # The API can return an offset equivalent to the normalized UTC instant.
        p = next(p for p in pages if "Renamed submitted_at" in p["properties"])
        p["properties"]["Renamed submitted_at"]["date"]["start"] = "2026-01-02T07:30:00.000-05:00"
        decoded = notion_import(pages)
        report_roundtrip(self, "Notion-shaped fixture", decoded)
        shuffled = notion_import(list(reversed(pages)))
        self.assertEqual(shuffled["bottles"], list(reversed(DATA["bottles"])))
        p["properties"]["Renamed body"]["type"] = "relation"
        with self.assertRaisesRegex(ValueError, "property type"):
            notion_import(pages)
        p["parent"]["data_source_id"] = ident(999)
        with self.assertRaises(KeyError):
            notion_import(pages)

    def test_notion_rejects_inactive_pages_before_restoring_replies(self):
        pages = notion_export(DATA)
        parent = next(page for page in pages if "submitted_at" in page["properties"])
        for flag in ("in_trash", "archived"):
            with self.subTest(flag=flag):
                parent[flag] = True
                with self.assertRaisesRegex(ValueError, "inactive"):
                    notion_import(pages)
                parent[flag] = False
                self.assertEqual(notion_import(pages), DATA)

    def test_notion_invalid_edges_have_one_result_and_no_child(self):
        parent_only = dict(DATA, bottles=[ROOT_BOTTLE])
        original = notion_export(parent_only)
        for label, changes in private_edges().items():
            with self.subTest(label=label), self.assertRaisesRegex(InvalidReference, "^unavailable reference$"):
                notion_export(dict(DATA, bottles=[ROOT_BOTTLE, dict(REPLY, **changes)]))
        self.assertEqual(notion_import(original), parent_only)
        self.assertTrue(all(prop["type"] not in {"relation", "rollup", "url"}
                            for p in original for prop in p["properties"].values()))
        wrong = dict(DATA["observations"][0], reporter_id=A)
        with self.assertRaisesRegex(ValueError, "pickup reporter"):
            notion_export(dict(DATA, observations=[wrong]))

    def test_scoped_replay(self):
        with self.assertRaisesRegex(ValueError, "request conflict"):
            notion_export(dict(DATA, bottles=[ROOT_BOTTLE, dict(root_message(44), request_id=ROOT_BOTTLE["request_id"])]))


def exercise_paging(case, fetch, insert):
    authority = {SCOPE.scope: 1}
    expected = [ROOT_BOTTLE["bottle_id"]] + [ident(i) for i in range(100, 105)]
    for n in range(100, 105):
        insert(root_message(n))
    insert(root_message(140, recipient_id=C))
    insert(root_message(141, project_id=OTHER_PROJECT))
    items, cursor = page(fetch, SCOPE, authority)
    case.assertEqual([r[1] for r in items], expected[:2])
    # A durable private checkpoint and dedup set survive process replacement.
    saved = json.dumps({"cursor": cursor, "seen": [[r[1], r[2]] for r in items]})
    restored = json.loads(saved)
    seen = set(map(tuple, restored["seen"]))
    cursor = restored["cursor"]
    insert(root_message(50, submitted_at="2025-12-31T00:00:00.000Z"))
    for other in (replace(SCOPE, subject=C), replace(SCOPE, project=OTHER_PROJECT),
                  replace(SCOPE, outpost=ident(278)), replace(SCOPE, generation=2)):
        with case.assertRaisesRegex(Unavailable, "^unavailable$"):
            page(fetch, other, {other.scope: other.generation}, cursor)
    with case.assertRaises(Unavailable):
        page(fetch, SCOPE, {}, cursor)
    while cursor:
        items, cursor = page(fetch, SCOPE, authority, cursor)
        seen.update((r[1], r[2]) for r in items)
    case.assertEqual(seen, {(i, 1) for i in expected})
    newly_processed = []
    while True:
        items, cursor = page(fetch, SCOPE, authority, cursor)
        for _, bid, rev in items:
            if (bid, rev) not in seen:
                newly_processed.append(bid)
                seen.add((bid, rev))
        if cursor is None:
            break
    case.assertEqual(newly_processed, [ident(50)])


class PagingContract(unittest.TestCase):
    def test_notion_scoped_pages(self):
        data = copy.deepcopy(DATA)

        def fetch(scope):
            records = notion_import(notion_export(data))
            return sorted((r["submitted_at"], r["bottle_id"], r["revision"]) for r in records["bottles"]
                          if (r["outpost_id"], r["project_id"], r["recipient_id"]) == scope)

        exercise_paging(self, fetch, data["bottles"].append)


class RelationalContract:
    dsn = None

    def setUp(self):
        ctx = database(self.dsn)
        self.db = ctx.__enter__()
        self.addCleanup(ctx.__exit__, None, None, None)
        install(self.db)
        fill(self.db, DATA)

    def test_roundtrip(self):
        result = self.db.dump()
        validate(result)
        report_roundtrip(self, type(self).__name__, result)

    def test_reference_constraints(self):
        self.db.execute("DELETE FROM bottles WHERE bottle_id=?", (REPLY["bottle_id"],))
        for label, changes in private_edges().items():
            with self.subTest(label=label), self.assertRaises(DB_ERRORS):
                self.db.insert("bottles", dict(REPLY, **changes))
        self.assertEqual(self.db.dump()["bottles"], [ROOT_BOTTLE])
        with self.assertRaises(DB_ERRORS):
            self.db.insert("observations", dict(DATA["observations"][0], observation_id=ident(270), revision=99))
        with self.assertRaises(DB_ERRORS):
            self.db.execute("DELETE FROM bottles WHERE bottle_id=?", (ROOT_BOTTLE["bottle_id"],))
        with self.assertRaises(DB_ERRORS):
            self.db.insert("bottles", dict(root_message(81), request_id=ROOT_BOTTLE["request_id"]))
        self.db.insert("bottles", REPLY)
        self.assertEqual(self.db.dump(), DATA)

    def test_scoped_pages(self):
        exercise_paging(self, self.db.inbox, lambda row: self.db.insert("bottles", row))

    def test_populated_prior_projection_and_future_refusal(self):
        # Construct the documented synthetic predecessor in this disposable store.
        self.db.execute("ALTER TABLE participants RENAME COLUMN display_name TO participant_label")
        self.db.execute("UPDATE outposts SET projection_revision=1")
        migration(self.db)
        migration(self.db)
        self.assertEqual(self.db.dump(), DATA)
        self.db.execute("UPDATE outposts SET projection_revision=3")
        with self.assertRaisesRegex(ValueError, "^unsupported version$"):
            migration(self.db)
        expected = dict(DATA, outposts=[dict(DATA["outposts"][0], projection_revision=3)])
        self.assertEqual(self.db.dump(), expected)


class SQLite(RelationalContract, unittest.TestCase):
    pass


@unittest.skipUnless(DSN, "set OUTPOST_TEST_POSTGRES to run disposable PostgreSQL tests")
class PostgreSQL(RelationalContract, unittest.TestCase):
    dsn = DSN
