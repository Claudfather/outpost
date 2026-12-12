"""Read-only test planner for an explicitly selected disposable Notion page.

Input is one JSON snapshot on stdin. This fixture has no credentials or network access.
The caller gets suggested creates *only* for a fresh, empty trial page. It can also
inspect native readback using the saved database and data-source IDs.
"""

import json
from pathlib import Path
import sys

EDITION = Path(__file__).resolve().parents[1]
TABLES = ("participants", "messages", "tasks")
RECORD_TYPES = json.loads((EDITION / "records.schema.json").read_text())["$defs"]
SELECT_OPTIONS = {
    ("participants", "state"): RECORD_TYPES["lifecycle"]["enum"],
    ("messages", "operation"): RECORD_TYPES["operation"]["enum"],
    ("tasks", "status"): ["open", "claimed", "closed"],
}


def layout():
    binding = json.loads((EDITION / "notion-binding.fixture.json").read_text())
    return {
        table: {name: field["type"] for name, field in binding[table]["properties"].items()}
        for table in TABLES
    }


def creation(table, fields):
    columns = []
    for name, kind in fields.items():
        definition = kind.upper()
        if kind == "select":
            options = ", ".join(f"'{item}'" for item in SELECT_OPTIONS[table, name])
            definition += f"({options})"
        columns.append(f'"{name}" {definition}')
    return {"title": table.capitalize(), "schema": "CREATE TABLE (" + ", ".join(columns) + ")"}


def inspect(snapshot):
    fields = layout()
    root = snapshot["selected_root"]
    children = snapshot["children"]
    if not root or root != snapshot["observed_root"]:
        raise ValueError("unexpected root")
    binding = snapshot["binding"]
    if binding is None:
        if children or not snapshot.get("fresh_empty_page"):
            raise ValueError("unbound page or uncertain prior create")
        return {"mode": "create", "creates": [creation(table, fields[table]) for table in TABLES]}
    if binding["root"] != root or set(binding["tables"]) != set(TABLES):
        raise ValueError("incomplete or mismatched binding")
    for rows in (children, list(binding["tables"].values())):
        for field in ("database", "source"):
            ids = [row[field] for row in rows]
            if not all(isinstance(id_, str) and id_ for id_ in ids) or len(set(ids)) != len(rows):
                raise ValueError("ambiguous collection identity")
    for table, pair in binding["tables"].items():
        if children.count(pair) != 1:
            raise ValueError("bound collection missing or ambiguous")
        observed = snapshot["schemas"].get(pair["source"], {})
        for name, kind in fields[table].items():
            field = observed.get(name, {})
            expected_type = "text" if kind == "rich_text" else kind
            if field.get("type") != expected_type:
                raise ValueError("required property needs stable-ID inspection")
            if kind == "select":
                available = {opt["name"] for opt in field.get("options", [])}
                if not set(SELECT_OPTIONS[table, name]) <= available:
                    raise ValueError("missing contract option")
    return {"mode": "reuse", "creates": []}


if __name__ == "__main__":
    try:
        print(json.dumps(inspect(json.load(sys.stdin))))
    except (KeyError, TypeError, ValueError) as exc:
        print(json.dumps({"mode": "blocked", "creates": [], "reason": str(exc)}))
        sys.exit(1)
