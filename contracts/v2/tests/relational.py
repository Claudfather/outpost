"""Relational edition migration and round trip in a disposable, owned test schema."""

from contextlib import contextmanager
import json
from graphlib import TopologicalSorter

from model import FIELDS, KEYS, normalized, ROOT, TASK_KEY, key, predecessor, receipt, upgrade, validate


@contextmanager
def transaction(db):
    db.execute("BEGIN")
    try:
        yield
        db.execute("COMMIT")
    except BaseException:
        db.execute("ROLLBACK")
        raise


def insert(db, table, row):
    cols = tuple(row) if table == "requests" else FIELDS[table]
    vals = [json.dumps(row[c], ensure_ascii=False) if c == "links" else row[c] for c in cols]
    db.execute(f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({','.join('?' for _ in cols)})", vals)


def fill(db, records):
    validate(records)
    tasks = {key(t, TASK_KEY): t for t in records["tasks"]}
    for table in KEYS:
        rows = records[table]
        if table == "messages":
            messages = {key(m, ("outpost_id", "message_id")): m for m in rows}
            graph = {k: [(k[0], m["parent_id"])] if m["parent_id"] else [] for k, m in messages.items()}
            rows = (messages[k] for k in TopologicalSorter(graph).static_order())
        for row in rows:
            if table in ("messages", "updates", "transitions"):
                task = tasks[key(row, TASK_KEY)] if row.get("action") == "post" else None
                insert(db, "requests", receipt(table, row, task))
            insert(db, table, row)


def dump(db):
    data = {}
    for table in KEYS:
        cols = FIELDS[table]
        query = f"SELECT {', '.join(cols)} FROM {table}"
        data[table] = [dict(zip(cols, r)) for r in db.execute(query)]
    for u in data["updates"]:
        u["links"] = json.loads(u["links"])
    validate(data)
    tasks = {key(t, TASK_KEY): t for t in data["tasks"]}
    wanted = set()
    columns = (
        "outpost_id",
        "actor_id",
        "request_id",
        "project_id",
        "target_id",
        "operation",
        "intent_hash",
    )
    for table in ("messages", "transitions", "updates"):
        for row in data[table]:
            task = tasks[key(row, TASK_KEY)] if row.get("action") == "post" else None
            wanted.add(key(receipt(table, row, task), columns))
    actual = set(db.execute(f"SELECT {', '.join(columns)} FROM requests"))
    if actual != wanted:
        raise ValueError("unresolved request ledger")
    return normalized(data)


def install(db):
    for stmt in (ROOT / "reference.sql").read_text().split(";"):
        if stmt.strip():
            db.execute(stmt)


def migrate(db):
    with transaction(db):
        version = set(db.execute("SELECT contract_major,contract_minor,projection_revision FROM outposts"))
        if version == {(2, 0, 1)}:
            dump(db)
            return
        if version != {(1, 0, 2)}:
            raise ValueError("unsupported version")
        original = db.dump()
        data = upgrade(original)
        # Fixture schemas are dedicated to the contract, with no external FK dependants.
        # Drop dependants first. Transactional DDL restores every old row on any failure.
        for table in reversed(tuple(predecessor.KEYS)):
            db.execute(f"DROP TABLE {table}")
        install(db)
        fill(db, data)
        if dump(db) != normalized(data):
            raise ValueError("incomplete migration")
