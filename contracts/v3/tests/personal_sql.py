"""Project one Personal snapshot into the existing disposable SQL fixtures."""

from contextlib import contextmanager
import json

from personal import KEYS, ROOT, SCHEMA, normalized, validate
from model import predecessor
from relational import transaction

SCOPE = ("outpost_id", "project_id")
PROJECT = (*SCOPE, "contract_major", "contract_minor", "projection_revision")
FIELDS = {
    table: SCHEMA["$defs"][table.removesuffix("s")]["required"]
    for table in KEYS
}


@contextmanager
def snapshot(data, dsn=None):
    validate(data)
    with predecessor.database(dsn) as db:
        # Defer parent references until commit so a reply can arrive before its root.
        with transaction(db):
            for statement in (ROOT / "reference.sql").read_text().split(";"):
                if statement.strip():
                    db.execute(statement)
            db.execute(
                f"INSERT INTO projects ({', '.join(PROJECT)}) VALUES (?, ?, ?, ?, ?)",
                [data[k] for k in PROJECT],
            )
            scope = [data[k] for k in SCOPE]
            for table, fields in FIELDS.items():
                columns = (*SCOPE, *fields)
                marks = ", ".join("?" for _ in columns)
                insert = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({marks})"
                for row in data[table]:
                    values = [json.dumps(row[k]) if k == "capabilities" else row[k] for k in fields]
                    db.execute(insert, scope + values)
        yield db


def dump(db):
    (project,) = db.execute(f"SELECT {', '.join(PROJECT)} FROM projects")
    data = dict(zip(PROJECT, project))
    for table, fields in FIELDS.items():
        rows = db.execute(f"SELECT {', '.join(fields)} FROM {table}")
        data[table] = [dict(zip(fields, row)) for row in rows]
    for profile in data["participants"]:
        profile["capabilities"] = json.loads(profile["capabilities"])
    validate(data)
    return normalized(data)


def roundtrip(data, dsn=None):
    with snapshot(data, dsn) as db:
        return dump(db)
