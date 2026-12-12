"""Exercise both stores directly, including constraints independent of validate()."""

import os
import sqlite3
import unittest
from uuid import uuid4

import psycopg

from personal import load, normalized
from personal_sql import dump, roundtrip, snapshot

DSN = os.environ.get("OUTPOST_TEST_POSTGRES")
DB_ERRORS = (sqlite3.IntegrityError, psycopg.IntegrityError)


class PersonalSQL:
    dsn = None

    def test_unordered_snapshot(self):
        data = load("personal.fixture.json")
        data["messages"].reverse()
        self.assertEqual(roundtrip(data, self.dsn), normalized(data))
        data["participants"][0]["display_name"] = "Renamed"
        data["tasks"] = []
        for message in data["messages"]:
            message["task_id"] = None
        self.assertEqual(roundtrip(data, self.dsn), normalized(data))

    def test_database_constraints(self):
        data = load("personal.fixture.json")
        third, other = str(uuid4()), str(uuid4())
        data["participants"].append(dict(data["participants"][0], instance_id=third))
        data["tasks"].append(dict(data["tasks"][0], task_id=other))
        note = next(m["message_id"] for m in data["messages"] if m["attribution"] == "verified")
        with snapshot(data, self.dsn) as db:
            for query, params in (
                ("UPDATE projects SET contract_major=2", ()),
                ("INSERT INTO participants SELECT * FROM participants", ()),
                ("UPDATE messages SET message_id=?, thread_id=?, revision=2 WHERE attribution='unknown'", (note, note)),
                ("UPDATE messages SET parent_id=? WHERE purpose='reply'", (note,)),
                ("UPDATE messages SET parent_revision=2 WHERE purpose='reply'", ()),
                ("UPDATE messages SET parent_revision=NULL WHERE purpose='reply'", ()),
                ("UPDATE messages SET recipient_id=? WHERE purpose='reply'", (third,)),
                ("UPDATE messages SET task_id=? WHERE purpose='reply'", (other,)),
                ("UPDATE messages SET task_id=NULL WHERE purpose='reply'", ()),
                ("UPDATE messages SET attribution='verified' WHERE attribution='declared'", ()),
                ("UPDATE messages SET evidence_ref=NULL WHERE attribution='signed'", ()),
                ("UPDATE observations SET reporter_id=?", (third,)),
                ("UPDATE observations SET revision=2", ()),
                ("UPDATE observations SET outpost_id=?", (str(uuid4()),)),
                ("UPDATE observations SET project_id=?", (str(uuid4()),)),
                ("UPDATE observations SET kind='picked_up'", ()),
            ):
                with self.subTest(query=query), self.assertRaises(DB_ERRORS):
                    db.execute(query, params)
            self.assertEqual(dump(db), normalized(data))


class SQLite(PersonalSQL, unittest.TestCase):
    pass


@unittest.skipUnless(DSN, "set OUTPOST_TEST_POSTGRES for disposable PostgreSQL")
class PostgreSQL(PersonalSQL, unittest.TestCase):
    dsn = DSN
