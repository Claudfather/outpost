"""Offline Notion projection. Synthetic source IDs have a fixed audience (see README)."""

from copy import deepcopy
from datetime import datetime, timezone
import json
from uuid import uuid4

from model import TASK_KEY, Unresolved, intent, key, load, normalized, predecessor, upgrade, validate

BINDINGS = load("notion-binding.fixture.json")
JSON_FIELDS = {"links", "work_log_blocks"}


def text_parts(text):
    return [
        {"type": "text", "text": {"content": text[i : i + 2000], "link": None}}
        for i in range(0, len(text), 2000)
    ]


def encode(kind, value):
    if value is None:
        return {kind: [] if kind in ("rich_text", "title") else None, "type": kind}
    if kind in ("rich_text", "title"):
        return {kind: text_parts(value), "type": kind}
    return predecessor.notion_value(kind, value)


def decode(prop, kind):
    if prop["type"] != kind:
        raise ValueError("incompatible property type")
    v = prop[kind]
    if v is None:
        return None
    if kind in ("rich_text", "title"):
        if any(x["type"] != "text" or x["text"].get("link") for x in v):
            raise ValueError("unexpected linked content")
        return "".join(x["text"]["content"] for x in v) if v else None
    if kind == "date":
        d = datetime.fromisoformat(v["start"].replace("Z", "+00:00"))
        if d.tzinfo is None or d.microsecond % 1000 or v.get("end") is not None:
            raise ValueError("invalid date")
        return d.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    return v["name"] if kind == "select" else v


def page(binding, values):
    props = {}
    for field, spec in binding["properties"].items():
        value = values[field]
        if field in JSON_FIELDS:
            value = json.dumps(value, ensure_ascii=False)
        props[field] = dict(encode(spec["type"], value), id=spec["id"])
    return {
        "object": "page",
        "id": str(uuid4()),
        "parent": {"type": "data_source_id", "data_source_id": binding["data_source_id"]},
        "properties": props,
        "children": [],
    }


def values(page, binding):
    props = {p["id"]: p for p in page["properties"].values()}
    if len(props) != len(page["properties"]):
        raise ValueError("duplicate property binding")
    row = {}
    for field, spec in binding["properties"].items():
        value = decode(props[spec["id"]], spec["type"])
        row[field] = json.loads(value) if field in JSON_FIELDS else value
    return row


def work_text(update):
    return f"{update['recorded_at']} · {update['actor_id']} · {update['update_id']}\n" + update["body"]


def task_sources(bindings):
    rows = bindings["tasks"]["project_sources"]
    sources = {key(r, ("outpost_id", "project_id")): r["data_source_id"] for r in rows}
    protected = {b["data_source_id"] for t, b in bindings.items() if t != "tasks"}
    if (
        len(rows) != len(sources)
        or len(rows) != len(set(sources.values()))
        or protected.intersection(sources.values())
        or bindings["tasks"]["data_source_id"] not in sources.values()
    ):
        raise ValueError("ambiguous project source binding")
    return sources


def work_blocks(row):
    return [
        {"object": "block", "id": str(uuid4()), "type": "paragraph", "paragraph": {"rich_text": [part]}}
        for part in text_parts(work_text(row))
    ]


def export(records, bindings=BINDINGS):
    states = validate(records)
    sources = task_sources(bindings)
    pages = []
    tasks = {}
    task_rows = {key(t, TASK_KEY): t for t in records["tasks"]}
    for table, rows in normalized(records).items():
        for row in rows:
            view = dict(row)
            if table == "tasks":
                scope = key(row, TASK_KEY)
                state = states[scope]
                view.update(
                    status=state.status,
                    claimant=state.holder,
                    closed_by=state.closed_by,
                    closing_claim=state.closing_claim,
                    outcome=state.outcome,
                    reconciliation_required=bool(state.held_claim),
                )
            if table == "transitions":
                t = task_rows[key(row, TASK_KEY)] if row["action"] == "post" else {}
                view.update(
                    source_message_id=t.get("source_message_id"), source_revision=t.get("source_revision"),
                    post_intent_hash=intent(row, t) if t else None,
                )
            if table == "updates":
                blocks = work_blocks(row)
                tasks[key(row, TASK_KEY)]["children"].extend(blocks)
                view["work_log_blocks"] = [b["id"] for b in blocks]
            p = page(bindings[table], view)
            if table == "tasks":
                if scope[:2] not in sources:
                    raise ValueError("unbound task audience")
                p["parent"]["data_source_id"] = sources[scope[:2]]
                tasks[scope] = p
            pages.append(p)
    return pages


def inactive(item):
    return item.get("in_trash", False) is not False or item.get("archived", False) is not False


def restore(pages, bindings=BINDINGS):
    sources = {b["data_source_id"]: t for t, b in bindings.items()}
    if len(sources) != len(bindings):
        raise ValueError("duplicate source binding")
    projects = task_sources(bindings)
    sources.update({source: "tasks" for source in projects.values()})
    records = {t: [] for t in bindings}
    posts, blocks_by_task, work = {}, {}, []
    ids = set()
    for p in pages:
        if inactive(p):
            raise ValueError("inactive Notion page")
        if p["id"] in ids:
            raise ValueError("duplicate page ID")
        ids.add(p["id"])
        if p["parent"].get("type") != "data_source_id":
            raise ValueError("unexpected parent type")
        source = p["parent"]["data_source_id"]
        table = sources[source]
        row = values(p, bindings[table])
        if table == "tasks":
            scope = key(row, TASK_KEY)
            if projects.get(scope[:2]) != source:
                raise ValueError("unbound task audience")
            blocks_by_task[scope] = {b["id"]: b for b in p["children"]}
            if len(blocks_by_task[scope]) != len(p["children"]):
                raise Unresolved("duplicate block")
            for field in (
                "status",
                "claimant",
                "reconciliation_required",
                "closed_by",
                "closing_claim",
                "outcome",
            ):
                del row[field]
        elif table == "transitions":
            source = row.pop("source_message_id"), row.pop("source_revision")
            digest = row.pop("post_intent_hash")
            if row["action"] == "post":
                posts[key(row, TASK_KEY)] = row, source, digest
            elif source != (None, None) or digest is not None:
                raise Unresolved("unexpected source")
        elif table == "updates":
            work.append((row, row.pop("work_log_blocks")))
        records[table].append(row)
    for t in records["tasks"]:
        scope = key(t, TASK_KEY)
        if scope not in posts:
            raise Unresolved("missing post intent")
        post, source, digest = posts[scope]
        t["source_message_id"], t["source_revision"] = source
        if intent(post, t) != digest:
            raise Unresolved("changed post intent")
    for update, ids in work:
        blocks = blocks_by_task.get(key(update, TASK_KEY), {})
        if not isinstance(ids, list) or not ids or len(set(ids)) != len(ids):
            raise Unresolved("unresolved update")
        fragments = []
        for ident in ids:
            block = blocks.get(ident)
            if not block or inactive(block) or block["type"] != "paragraph":
                raise Unresolved("unresolved update")
            parts = block["paragraph"]["rich_text"]
            fragments.append(decode({"type": "rich_text", "rich_text": parts}, "rich_text") or "")
        if "".join(fragments) != work_text(update):
            raise Unresolved("unresolved update")
    validate(records)
    return normalized(records)


def migrate(pages, bindings, old_bindings=None):
    """Return staged pages/bindings. On refusal the original installation stays intact."""
    if old_bindings is None:
        old_bindings = predecessor.BINDINGS
    original = deepcopy(pages)
    old_sources = {b["data_source_id"]: t for t, b in old_bindings.items()}
    outpost_source = old_bindings["outposts"]["data_source_id"]
    edition = {
        (r["contract_major"], r["contract_minor"], r["projection_revision"])
        for p in original
        if p["parent"]["data_source_id"] == outpost_source
        for r in [values(p, old_bindings["outposts"])]
    }
    if edition == {(2, 0, 1)}:
        restore(original, bindings)
        return original, deepcopy(bindings)
    if edition != {(1, 0, 2)}:
        raise ValueError("unsupported version")
    old = {t: [] for t in old_bindings}
    result = deepcopy(bindings)
    for table, b in old_bindings.items():
        target = "messages" if table == "bottles" else table
        result[target]["data_source_id"] = b["data_source_id"]
        for field, spec in b["properties"].items():
            result[target]["properties"]["message_id" if field == "bottle_id" else field] = deepcopy(spec)
    for p in original:
        table = old_sources[p["parent"]["data_source_id"]]
        old[table].append(values(p, old_bindings[table]))
        if table == "outposts":
            props = {prop["id"]: prop for prop in p["properties"].values()}
            for f, n in (("contract_major", 2), ("projection_revision", 1)):
                props[old_bindings[table]["properties"][f]["id"]]["number"] = n
        if table == "bottles":
            for field in ("authority_ref", "actor_fingerprint"):
                spec = result["messages"]["properties"][field]
                if any(prop["id"] == spec["id"] for prop in p["properties"].values()):
                    raise ValueError("occupied migration property ID")
                label = field
                while label in p["properties"]:
                    label += "_"
                p["properties"][label] = dict(encode(spec["type"], None), id=spec["id"])
    data = upgrade(old)
    original.extend(page(result["principals"], p) for p in data["principals"])
    if restore(original, result) != normalized(data):
        raise ValueError("incomplete migration")
    return original, result


def append_update(pages, row, bindings=BINDINGS):
    """Project an already admitted note. Inspect its stable ID before issuing any append."""
    records = restore(pages, bindings)
    for old in records["updates"]:
        if (old["outpost_id"], old["update_id"]) == (row["outpost_id"], row["update_id"]):
            if old != row:
                raise Unresolved("conflicting update")
            return
    records["updates"].append(row)
    validate(records)
    task_binding = bindings["tasks"]
    source_id = task_sources(bindings)[key(row, TASK_KEY)[:2]]
    target = next(
        p
        for p in pages
        if p["parent"]["data_source_id"] == source_id
        and key(values(p, task_binding), TASK_KEY) == key(row, TASK_KEY)
    )
    # An append can land before its protected record. User-authored markers can also exist.
    # Neither supplies authenticated authorship. Leave ambiguity for reconciliation.
    for b in target["children"]:
        parts = b.get("paragraph", {}).get("rich_text", [])
        if row["update_id"] in "".join(x.get("text", {}).get("content", "") for x in parts):
            raise Unresolved("unresolved update")
    blocks = work_blocks(row)
    record = page(bindings["updates"], dict(row, work_log_blocks=[b["id"] for b in blocks]))
    target["children"].extend(blocks)
    pages.append(record)
