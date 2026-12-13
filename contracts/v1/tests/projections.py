"""Test projections for the portable fixture. Never connects to a Notion workspace."""
import hashlib
import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

import psycopg
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    return json.loads((ROOT / name).read_text())


BINDINGS = load("notion-binding.fixture.json")
RECORD_SCHEMA = load("records.schema.json")
RECORD_VALIDATOR = Draft202012Validator(RECORD_SCHEMA, format_checker=FormatChecker())
KEYS = {
    "outposts": "outpost_id", "participants": "instance_id", "projects": "project_id",
    "bottles": "bottle_id", "observations": "observation_id",
}


class InvalidReference(ValueError):
    """One outward result for all unavailable relationship targets."""


def digest(body):
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def validate(records):
    RECORD_VALIDATOR.validate(records)
    outposts = {row["outpost_id"] for row in records["outposts"]}
    actors = {(r["outpost_id"], r["instance_id"]) for r in records["participants"]}
    projects = {(r["outpost_id"], r["project_id"]) for r in records["projects"]}
    for table, key in KEYS.items():
        unique = set()
        for row in records[table]:
            ident = (row["outpost_id"], row[key])
            if ident in unique or ident[0] not in outposts:
                raise InvalidReference("unavailable reference")
            unique.add(ident)
            for field in ("submitted_at", "observed_at"):
                if field in row:
                    datetime.strptime(row[field], "%Y-%m-%dT%H:%M:%S.%fZ")
    enrollments = {(r["outpost_id"], r["enrollment_ref"]) for r in records["participants"]}
    if len(enrollments) != len(records["participants"]):
        raise ValueError("duplicate enrollment")
    requests = set()
    bottles = {(b["outpost_id"], b["bottle_id"]): b for b in records["bottles"]}
    parent_keys = {}
    for row in records["bottles"]:
        tenant = row["outpost_id"]
        address = {row["sender_id"], row["recipient_id"]}
        if ((tenant, row["project_id"]) not in projects
                or any((tenant, instance) not in actors for instance in address)):
            raise InvalidReference("unavailable reference")
        request = tenant, row["sender_id"], row["request_id"]
        if request in requests:
            raise ValueError("request conflict")
        requests.add(request)
        if row["fingerprint"] != digest(row["body"]):
            raise ValueError("content fingerprint mismatch")
        if row["operation"] == "message":
            if row["thread_id"] != row["bottle_id"]:
                raise InvalidReference("unavailable reference")
        else:
            parent = bottles.get((tenant, row["parent_id"]))
            if (parent is None or parent["revision"] != row["parent_revision"]
                    or parent["thread_id"] != row["thread_id"] or parent["project_id"] != row["project_id"]
                    or {parent["sender_id"], parent["recipient_id"]} != address):
                raise InvalidReference("unavailable reference")
            parent_keys[tenant, row["bottle_id"]] = (tenant, row["parent_id"])
    # Page sets have no causal ordering guarantee. Reject cycles even when every ID resolves.
    resolved = set()
    for key in parent_keys:
        path = set()
        while key in parent_keys and key not in resolved:
            if key in path:
                raise InvalidReference("unavailable reference")
            path.add(key)
            key = parent_keys[key]
        resolved.update(path)
    for row in records["observations"]:
        tenant = row["outpost_id"]
        bottle = bottles.get((tenant, row["bottle_id"]))
        if (bottle is None or row["revision"] != bottle["revision"]
                or row["project_id"] != bottle["project_id"] or (tenant, row["reporter_id"]) not in actors):
            raise InvalidReference("unavailable reference")
        if row["kind"] == "picked_up" and row["reporter_id"] != bottle["recipient_id"]:
            raise ValueError("pickup reporter mismatch")


def notion_value(kind, value):
    if kind in ("rich_text", "title"):
        payload = [] if value is None else [{"type": "text", "text": {"content": value, "link": None},
                                            "plain_text": value, "href": None}]
    elif kind == "select":
        payload = {"name": value}
    elif kind == "date":
        payload = {"start": value, "end": None, "time_zone": None}
    else:
        payload = value
    return {kind: payload, "type": kind}


def notion_export(records):
    validate(records)  # All edges validated before building a single page.
    pages = []
    for table, rows in records.items():
        binding = BINDINGS[table]
        for row in rows:
            props = {}
            for field, spec in binding["properties"].items():
                props[field] = dict(notion_value(spec["type"], row[field]), id=spec["id"])
            pages.append({"object": "page", "id": str(uuid.uuid4()),
                          "parent": {"type": "data_source_id", "data_source_id": binding["data_source_id"]},
                          "properties": props})
    return pages


def notion_import(pages):
    records = {table: [] for table in KEYS}
    sources = {binding["data_source_id"]: table for table, binding in BINDINGS.items()}
    for page in pages:
        if page.get("in_trash", False) is not False or page.get("archived", False) is not False:
            raise ValueError("inactive Notion page")
        table = sources[page["parent"]["data_source_id"]]
        properties = {prop["id"]: prop for prop in page["properties"].values()}
        if len(properties) != len(page["properties"]):
            raise ValueError("duplicate property binding")
        row = {}
        for field, spec in BINDINGS[table]["properties"].items():
            prop = properties[spec["id"]]
            kind = spec["type"]
            if prop["type"] != kind:
                raise ValueError("incompatible property type")
            value = prop[kind]
            if kind in ("title", "rich_text"):
                if any(part.get("type") != "text" or part["text"].get("link") for part in value):
                    raise ValueError("linked content in a logical field")
                value = "".join(part["text"]["content"] for part in value) if value else None
            elif kind == "date":
                stamp = datetime.fromisoformat(value["start"].replace("Z", "+00:00"))
                if stamp.tzinfo is None or stamp.microsecond % 1000 or value.get("end") is not None:
                    raise ValueError("expected one millisecond-precision instant")
                value = stamp.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
            elif kind == "select":
                value = value["name"]
            row[field] = value
        records[table].append(row)
    validate(records)
    return records


class SqlFixture:
    def __init__(self, conn, postgres):
        self.conn = conn
        self.postgres = postgres

    def execute(self, query, params=()):
        if self.postgres:
            query = query.replace("?", "%s")
        return self.conn.execute(query, params)

    def insert(self, table, row):
        # Columns and relation names come exclusively from the checked-in mapping.
        cols = RECORD_SCHEMA["$defs"][table]["required"]
        marks = ", ".join("?" for _ in cols)
        self.execute(f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({marks})", [row[k] for k in cols])

    def dump(self):
        result = {}
        for table in KEYS:
            cols = RECORD_SCHEMA["$defs"][table]["required"]
            query = f"SELECT {', '.join(cols)} FROM {table} ORDER BY outpost_id, {KEYS[table]}"
            result[table] = [dict(zip(cols, row)) for row in self.execute(query)]
        return result

    def inbox(self, scope):
        return list(self.execute(
            "SELECT submitted_at, bottle_id, revision FROM bottles "
            "WHERE outpost_id=? AND project_id=? AND recipient_id=? ORDER BY submitted_at, bottle_id", scope))


@contextmanager
def database(dsn=None):
    # A generated schema in an explicitly designated test database, or fresh in-memory SQLite.
    if dsn:
        conn = psycopg.connect(dsn, autocommit=True)
        schema = "outpost_fixture_" + uuid.uuid4().hex
    else:
        conn = sqlite3.connect(":memory:", isolation_level=None)
        conn.execute("PRAGMA foreign_keys=ON")
    try:
        if dsn:
            conn.execute(f"CREATE SCHEMA {schema}")
            conn.execute(f"SET search_path TO {schema}")
        yield SqlFixture(conn, bool(dsn))
    finally:
        try:
            if dsn:
                conn.execute(f"DROP SCHEMA IF EXISTS {schema} CASCADE")
        finally:
            conn.close()


def install(db):
    ddl = (ROOT / "reference.sql").read_text()
    if db.postgres:
        db.conn.execute(ddl)
    else:
        db.conn.executescript(ddl)


def fill(db, records):
    validate(records)
    for table, rows in records.items():
        for row in rows:
            db.insert(table, row)
