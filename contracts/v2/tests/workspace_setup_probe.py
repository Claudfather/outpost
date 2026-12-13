"""Read-only test planner for an explicitly selected disposable Notion page.

Input is one JSON snapshot on stdin. This fixture has no credentials or network access.
The caller gets suggested creates *only* for a fresh, empty trial page. It can also
inspect native readback using saved database, data-source and property IDs.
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


def by_property_id(table, properties):
    # IDs (including "title") are scoped to one data source. Labels can change.
    if not isinstance(properties, dict):
        raise ValueError(f"{table} needs a property map")
    indexed = {}
    for prop in properties.values():
        prop_id = prop.get("id") if isinstance(prop, dict) else None
        if not isinstance(prop_id, str) or not prop_id.strip() or prop_id in indexed:
            raise ValueError(f"{table} has missing or ambiguous property IDs")
        indexed[prop_id] = prop
    return indexed


def inspect_properties(table, fields, saved, observed):
    by_property_id(table, saved)
    by_id = by_property_id(table, observed)
    for name, kind in fields.items():
        spec = saved.get(name, {})
        field = by_id.get(spec.get("id"), {})
        if spec.get("type") != kind or field.get("type") != kind:
            raise ValueError(f"missing or incompatible binding for {table}.{name}")
        if kind == "select":
            select = field.get("select", {})
            options = select.get("options", []) if isinstance(select, dict) else []
            available = {opt["name"] for opt in options}
            if not set(SELECT_OPTIONS[table, name]) <= available:
                raise ValueError(f"missing contract option for {table}.{name}")


def inspect(snapshot):
    fields = layout()
    root = snapshot["selected_root"]
    children = snapshot["children"]
    if not root or root != snapshot["observed_root"]:
        raise ValueError("unexpected root")
    binding = snapshot["binding"]
    if binding is None:
        if children != [] or snapshot.get("fresh_empty_page") is not True:
            raise ValueError("unbound page or uncertain prior create")
        return {"mode": "create", "creates": [creation(table, fields[table]) for table in TABLES]}
    if not isinstance(binding, dict) or binding.get("projection_revision") != 2:
        raise ValueError("inspect the saved edition before migrating to Notion projection 2")
    if binding["root"] != root or set(binding["tables"]) != set(TABLES):
        raise ValueError("incomplete or mismatched binding")
    for rows in (children, list(binding["tables"].values())):
        for field in ("database", "source"):
            ids = [row[field] for row in rows]
            if not all(isinstance(id_, str) and id_ for id_ in ids) or len(set(ids)) != len(rows):
                raise ValueError("ambiguous collection identity")
    for table, saved in binding["tables"].items():
        pair = {"database": saved["database"], "source": saved["source"]}
        if pair not in children:
            raise ValueError("bound collection missing or ambiguous")
        observed = snapshot["schemas"].get(pair["source"], {})
        inspect_properties(table, fields[table], saved.get("properties"), observed)
    return {"mode": "reuse", "creates": []}


if __name__ == "__main__":
    try:
        print(json.dumps(inspect(json.load(sys.stdin))))
    except (KeyError, TypeError, ValueError) as exc:
        print(json.dumps({"mode": "blocked", "creates": [], "reason": str(exc)}))
        sys.exit(1)
