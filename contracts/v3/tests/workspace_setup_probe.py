"""Offline Personal snapshot. Saved IDs are independent of editable Notion properties."""

import argparse
from copy import deepcopy
import json
import sys
from uuid import uuid4

from personal import EDITION, SCOPE, KEYS, digest, load, normalized, validate
from legacy import notion  # Frozen v2 plain-text, number and exact-time codecs.

LAYOUT = load("notion-binding.fixture.json")
TIMES = dict(participants="reported_at", messages="submitted_at", observations="observed_at")
LINKS = {
    "messages": {
        "From": ("participants", "sender_id"),
        "To": ("participants", "recipient_id"),
        "Task": ("tasks", "task_id"),
        "Reply to": ("messages", "parent_id"),
    },
    "observations": {"Reporter": ("participants", "reporter_id"), "Message": ("messages", "message_id")},
}


def binding(table, row):
    # Retain routing IDs and revisions before showing names or text as titles.
    if table in ("messages", "observations"):
        return {"table": table, KEYS[table]: row[KEYS[table]], "digest": digest(row)}
    return {"table": table, **{k: v for k, v in row.items() if k.endswith(("_id", "revision"))}}


def index(pages):
    return {(pin["table"], pin[KEYS[pin["table"]]]): pid for pid, pin in pages.items()}


def relation(table, name, row, ids):
    target, field = LINKS[table][name]
    return [] if row[field] is None else [{"id": ids[target, row[field]]}]


def encode(data):
    """Model a completed setup with synthetic returned IDs, never actual creates."""
    validate(data)
    saved = deepcopy(LAYOUT)
    saved.update({k: data[k] for k in SCOPE})
    observed = dict(deepcopy(saved), pages=[], has_more=False)
    # The trusted connection maps native creator IDs to public labels.
    saved["writers"] = {str(uuid4()): label for label in
                        {m["writer"] for m in data["messages"] if m["writer"] is not None}}
    creators = {label: {"object": "user", "id": uid} for uid, label in saved["writers"].items()}
    saved["message_creators"] = {}
    saved["pages"] = {str(uuid4()): binding(t, r) for t in KEYS for r in data[t]}
    ids = index(saved["pages"])
    for table, source in observed["tables"].items():
        schema = source["properties"]
        source["properties"] = {s.pop("label", f): s for f, s in schema.items()}
        for row in data[table]:
            props = {}
            for field, spec in saved["tables"][table]["properties"].items():
                kind = spec["type"]
                if kind == "relation":
                    value = relation(table, field, row, ids)
                else:
                    value = row[field.removesuffix("_exact")]
                    if field == "capabilities":
                        value = json.dumps(value)
                prop = notion.encode(kind, value)
                if kind == "relation":
                    prop["has_more"] = False
                props[spec.get("label", field)] = dict(prop, id=spec["id"])
            page_id = ids[table, row[KEYS[table]]]
            creator = creators.get(row.get("writer"))
            if table == "messages":
                saved["message_creators"][page_id] = creator["id"] if creator else None
            observed["pages"].append({
                "object": "page",
                "created_by": deepcopy(creator),
                "id": page_id,
                "parent": {"type": "data_source_id", "data_source_id": source["data_source_id"]},
                "properties": props,
            })
    return saved, observed


def distinct(ids):
    if not all(isinstance(i, str) and i.strip() for i in ids) or len(set(ids)) != len(ids):
        raise ValueError("missing or ambiguous physical ID")


def properties(specs, observed):
    distinct([s["id"] for s in specs.values()])
    distinct([s["id"] for s in observed.values()])
    by_id = {s["id"]: s for s in observed.values()}
    for field, spec in specs.items():
        prop = by_id[spec["id"]]
        if prop["type"] != spec["type"]:
            raise ValueError("wrong property type")
        yield field, prop


def inspect(saved, observed):
    for snapshot in (saved, observed):
        if any(type(snapshot[k]) is not int or snapshot[k] != LAYOUT[k] for k in EDITION):
            raise ValueError("unsupported edition")
        if set(snapshot["tables"]) != KEYS.keys():
            raise ValueError("incomplete layout")
    if any(saved[k] != observed[k] for k in (*SCOPE, "root", "project_page_id")):
        raise ValueError("wrong workspace or project")
    if observed["has_more"] is not False or not isinstance(observed["pages"], list):
        raise ValueError("incomplete snapshot")
    physical = [saved["root"], saved["project_page_id"], *saved["pages"]]
    for table, source in saved["tables"].items():
        current = observed["tables"][table]
        for k in ("database_id", "data_source_id"):
            if current[k] != source[k]:
                raise ValueError("wrong collection")
            physical.append(source[k])
        specs = source["properties"]
        expected = LAYOUT["tables"][table]["properties"]
        if specs.keys() != expected.keys():
            raise ValueError("incomplete properties")
        for name, prop in properties(specs, current["properties"]):
            if prop["type"] != expected[name]["type"]:
                raise ValueError("incompatible binding")
            if prop["type"] == "relation":
                target, _ = LINKS[table][name]
                dest = saved["tables"][target]["data_source_id"]
                if any(p["relation"]["data_source_id"] != dest for p in (specs[name], prop)):
                    raise ValueError("wrong relation source")
        if table == "messages":
            view = [specs[k]["id"] for k in ("From", "To", "body", "submitted_at")]
            if source["view"] != view or current["view"] != view:
                raise ValueError("unexpected reading view")
    distinct(physical)


def read_page(page, table, source, ids):
    if page.get("archived") or page.get("in_trash"):
        raise ValueError("inactive bound page")
    parent = {"type": "data_source_id", "data_source_id": source["data_source_id"]}
    if page["object"] != "page" or page["parent"] != parent:
        raise ValueError("wrong page source")
    row, links = {}, {}
    for name, prop in properties(source["properties"], page["properties"]):
        kind = prop["type"]
        if kind == "relation":
            if prop["has_more"] is not False:
                raise ValueError("partial relation")
            links[name] = prop[kind]
        else:
            value = notion.decode(prop, kind)
            row[name] = json.loads(value) if name == "capabilities" else value
    if table in TIMES:
        notion.exact_time(row, TIMES[table])
    for name, values in links.items():
        if values != relation(table, name, row, ids):
            raise ValueError("wrong relation cardinality or page")
    return row


def restore(saved, observed):
    """Read a complete normalized snapshot. No repairs, grants or pickup."""
    try:
        inspect(saved, observed)
        result = {k: saved[k] for k in (*EDITION, *SCOPE)}
        result.update({t: [] for t in KEYS})
        ids = index(saved["pages"])
        pending = saved["pages"].copy()
        for page in observed["pages"]:
            pin = pending.pop(page["id"])
            table = pin["table"]
            row = read_page(page, table, saved["tables"][table], ids)
            if table == "messages":
                author = page["created_by"]
                creator_id = None if author is None else author["id"]
                if creator_id != saved["message_creators"][page["id"]]:
                    raise ValueError("native message creator changed")
                row["writer"] = None if creator_id is None else saved["writers"][creator_id]
            if pin != binding(table, row):
                raise ValueError("changed page identity or routing")
            result[table].append(row)
        if pending:
            raise ValueError("missing pages")
        validate(result)  # Includes exact message revisions, task and participant pair.
        return normalized(result)
    except (KeyError, TypeError, AttributeError, OverflowError) as exc:
        raise ValueError("incomplete or ambiguous snapshot") from exc


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate field")
    return fields


def main():
    parser = argparse.ArgumentParser(description="Check normalized Personal bindings offline from stdin.")
    parser.add_argument("--demo", action="store_true", help="use the synthetic project instead")
    args = parser.parse_args()
    try:
        if args.demo:
            saved, observed = encode(load("personal.fixture.json"))
        else:
            snapshot = json.load(sys.stdin, object_pairs_hook=unique_fields)
            if not isinstance(snapshot, dict) or snapshot.keys() != {"saved", "observed"}:
                raise ValueError("expected saved and observed")
            saved, observed = snapshot["saved"], snapshot["observed"]
        data = restore(saved, observed)
    except (ValueError, RecursionError, OSError):
        # The private snapshot can include account metadata and message text.
        sys.exit("Hold. Recheck the complete snapshot against the original bindings.")
    print(json.dumps({"demo": args.demo, "counts": {k: len(data[k]) for k in KEYS}}))


if __name__ == "__main__":
    main()
