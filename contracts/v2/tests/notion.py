"""Offline Notion projection. Synthetic source IDs have a fixed audience (see README)."""

from copy import deepcopy
from datetime import datetime, timezone
import json
from uuid import uuid4

from model import (KEYS, TASK_KEY, UUID, Unresolved, intent, key, load, normalized,
                   predecessor, upgrade, validate)

BINDINGS = load("notion-binding.fixture.json")
JSON_FIELDS = {"links", "work_log_blocks"}
TIMES = {
    "messages": "submitted_at",
    "observations": "observed_at",
    "transitions": "recorded_at",
    "updates": "recorded_at",
}
NOTION_EDITION = (2, 0, 2)
VERSION_FIELDS = ("contract_major", "contract_minor", "projection_revision")


def check_bindings(bindings):
    for table, field in TIMES.items():
        props = bindings[table]["properties"]
        if (
            props.get(field, {}).get("type") != "date"
            or props.get(field + "_exact", {}).get("type") != "rich_text"
        ):
            raise ValueError("missing or incompatible time binding")
        ids = [spec.get("id") for spec in props.values()]
        if not all(isinstance(i, str) and i for i in ids) or len(ids) != len(set(ids)):
            raise ValueError("ambiguous property binding")


def exact_time(row, field):
    exact = row.pop(field + "_exact")
    if not isinstance(exact, str):
        raise ValueError("missing exact time")
    instant = datetime.strptime(exact, "%Y-%m-%dT%H:%M:%S.%fZ")
    if instant.isoformat(timespec="milliseconds") + "Z" != exact:
        raise ValueError("noncanonical exact time")
    if row[field] not in (exact, exact[:17] + "00.000Z"):
        raise ValueError("conflicting display and exact time")
    row[field] = exact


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
        if any(
            x["type"] != "text" or x.get("href") is not None or x["text"].get("link") is not None for x in v
        ):
            raise ValueError("unexpected linked content")
        return "".join(x["text"]["content"] for x in v) if v else None
    if kind == "date":
        d = datetime.fromisoformat(v["start"].replace("Z", "+00:00"))
        if d.tzinfo is None or d.microsecond % 1000 or v.get("end") is not None:
            raise ValueError("invalid date")
        return d.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    return v["name"] if kind == "select" else v


def page(binding, values, *, page_id=None):
    props = {}
    for field, spec in binding["properties"].items():
        value = values[field.removesuffix("_exact")]
        if field in JSON_FIELDS:
            value = json.dumps(value, ensure_ascii=False)
        props[field] = dict(encode(spec["type"], value), id=spec["id"])
    return {
        "object": "page",
        "id": str(uuid4()) if page_id is None else page_id,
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
        if spec["id"] not in props:
            raise ValueError("missing bound property")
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
    check_bindings(bindings)
    states = validate(records)
    sources = task_sources(bindings)
    pages = []
    tasks = {}
    task_rows = {key(t, TASK_KEY): t for t in records["tasks"]}
    for table, rows in normalized(records).items():
        for row in rows:
            view = dict(row)
            if table == "outposts":
                view["projection_revision"] = NOTION_EDITION[2]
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
    check_bindings(bindings)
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
        if source not in sources:
            raise ValueError("unbound source")
        table = sources[source]
        row = values(p, bindings[table])
        if table == "outposts":
            if key(row, VERSION_FIELDS) != NOTION_EDITION:
                raise ValueError("unsupported version")
            row["projection_revision"] = 1  # Logical and SQL projection are unchanged.
        if table in TIMES:
            exact_time(row, TIMES[table])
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


class PrecisionGap(Unresolved):
    """Legacy dates can be inspected, but cannot establish a pickup cursor."""

    def __init__(self, gaps):
        self.gaps = gaps
        super().__init__(f"missing exact time evidence for {len(gaps)} properties")


def add_property(p, binding, field, value):
    spec = binding["properties"][field]
    if any(prop["id"] == spec["id"] for prop in p["properties"].values()):
        raise ValueError("occupied migration property ID")
    # A custom field can already use our preferred label.
    label = field
    while label in p["properties"]:
        label += "_"
    p["properties"][label] = dict(encode(spec["type"], value), id=spec["id"])


def migrate(pages, bindings, old_bindings=None, *, originals=None, checkpoint=None):
    """Stage the new physical projection. Only the verified return value can replace the old one.

    originals is an independently verified logical export of the *source* edition.
    checkpoint holds only the physical IDs allocated for new principal pages.
    """
    check_bindings(bindings)
    outpost = (old_bindings or bindings)["outposts"]
    versions = [
        key(values(p, outpost), VERSION_FIELDS)
        for p in pages
        if p["parent"]["data_source_id"] == outpost["data_source_id"]
    ]
    # Numeric equality below accepts integral JSON numbers but also True == 1.
    if any(type(field) not in (int, float) for version in versions for field in version):
        raise ValueError("unsupported version")
    editions = set(versions)
    if editions == {NOTION_EDITION}:
        restore(pages, bindings)
        return deepcopy(pages), deepcopy(bindings)
    legacy = editions == {(1, 0, 2)}
    if not legacy and editions != {(2, 0, 1)}:
        raise ValueError("unsupported version")

    if old_bindings is None:
        old_bindings = predecessor.BINDINGS if legacy else bindings
    result = deepcopy(bindings)
    # Copy the actual bound IDs. Only newly introduced fields use the target IDs.
    for name, source in old_bindings.items():
        target = result["messages" if name == "bottles" else name]
        target["data_source_id"] = source["data_source_id"]
        if "project_sources" in source:
            target["project_sources"] = deepcopy(source["project_sources"])
        for field, spec in source["properties"].items():
            if not field.endswith("_exact"):
                target["properties"]["message_id" if field == "bottle_id" else field] = deepcopy(spec)
    check_bindings(result)

    expected = None
    evidence = {}
    if originals is not None:
        expected = upgrade(originals) if legacy else originals
        validate(expected)
        for table, field in TIMES.items():
            for row in expected[table]:
                evidence[table, key(row, KEYS[table])] = row[field]

    previous = {}
    for table, field in TIMES.items():
        columns = result[table]["properties"].copy()
        del columns[field + "_exact"]
        previous[table] = {"properties": columns}

    # Early projection 1 boards predate the protected post digest. Only the
    # independently retained originals can supply it, never the editable page.
    backfill_posts = not legacy and "post_intent_hash" not in old_bindings["transitions"]["properties"]
    post_hashes = {}
    if backfill_posts:
        del previous["transitions"]["properties"]["post_intent_hash"]
        if expected is not None:
            tasks = {key(t, TASK_KEY): t for t in expected["tasks"]}
            for row in expected["transitions"]:
                if row["action"] == "post":
                    post_hashes[key(row, KEYS["transitions"])] = intent(row, tasks[key(row, TASK_KEY)])

    staged = deepcopy(pages)
    sources = {b["data_source_id"]: table for table, b in result.items()}
    gaps = []
    for p in staged:
        source = p["parent"]["data_source_id"]
        table = sources.get(source)
        if table == "outposts":
            props = {v["id"]: v for v in p["properties"].values()}
            for field, number in zip(VERSION_FIELDS, NOTION_EDITION):
                props[outpost["properties"][field]["id"]]["number"] = number
        if table not in TIMES:
            continue
        binding = result[table]
        if legacy and table == "messages":
            for field in ("authority_ref", "actor_fingerprint"):
                add_property(p, binding, field, None)
        field = TIMES[table]
        old = values(p, previous[table])
        instant = evidence.get((table, key(old, KEYS[table])))
        if instant is None:
            gaps.append(
                dict(
                    source_id=source,
                    page_id=p["id"],
                    property_id=binding["properties"][field]["id"],
                    field=field,
                    display=old[field],
                    precision="minute",
                )
            )
            continue
        add_property(p, binding, field + "_exact", instant)
        if backfill_posts and table == "transitions":
            add_property(p, binding, "post_intent_hash", post_hashes.get(key(old, KEYS[table])))
    if gaps:
        raise PrecisionGap(gaps)
    if expected is None:
        raise Unresolved("missing independent source export")
    if legacy:
        saved = checkpoint if checkpoint is not None else {}
        if not isinstance(saved, dict) or any(
            not UUID.is_valid(value) or len(value) != 36 for value in saved.values()
        ):
            raise ValueError("invalid checkpoint")
        for principal in expected["principals"]:
            ident = ":".join(key(principal, KEYS["principals"]))
            if ident not in saved:
                saved[ident] = str(uuid4())
            staged.append(page(result["principals"], principal, page_id=saved[ident]))
    if restore(staged, result) != normalized(expected):
        raise Unresolved("incomplete migration or source mismatch")
    return staged, result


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
