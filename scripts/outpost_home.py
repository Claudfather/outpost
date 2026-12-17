"""Regenerate an existing directory-enabled Notion Home. No credentials or network."""

import argparse
import json
import os
from pathlib import Path
import re
import sys
from uuid import UUID


ROOT = Path(__file__).resolve().parents[1]
LAYOUT = ROOT / "contracts/v3/home-layout.json"
URL = r'https://(?:app\.notion\.com/p/|www\.notion\.so/)([0-9a-f-]+)'


class Hold(ValueError):
    """A safe reason to stop, without printing workspace data."""


def require(ok, message):
    if not ok:
        raise Hold(message)


def unique_fields(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate JSON field")
    return result


def parse(text):
    return json.loads(text, object_pairs_hook=unique_fields)


def uid(value):
    number = UUID(value)
    require(number.int and value in (number.hex, str(number)), "invalid binding ID")
    return number.hex


def one(pattern, text):
    hits = re.findall(pattern, text, re.S)
    require(len(hits) == 1, "missing or ambiguous Notion block")
    return hits[0]


def validate_binding(layout, pins):
    require(layout["version"] == pins["version"] == 1 and layout["preserve"] == "activity",
            "unsupported Home version or activity policy")
    require(set(pins["tables"]) == set(layout["views"]), "expected the five directory views")
    ids = [pins[k] for k in ("root", "home", "guide", "tasks_database")]
    for table in pins["tables"].values():
        ids.extend(table[k] for k in ("block", "source", "view"))
    require(len(set(map(uid, ids))) == len(ids), "reused binding ID")


def database(text, block, parent, source, view=None):
    require(uid(one(r'<database url="' + URL + '"', text)) == uid(block)
            and uid(one(r'<parent-page url="' + URL + '"', text)) == uid(parent)
            and uid(one(r'<data-source url="collection://([^"]+)"', text)) == uid(source),
            "database, parent or source changed")
    if view:
        require(uid(one(r'<view url="view://([^"]+)"', text)) == uid(view),
                "unexpected Home view")


def view_change(spec, table, text):
    view_id, data = one(r'<view url="view://([^"]+)">\n(.*?)\n</view>', text)
    actual = parse(data)
    require(uid(view_id) == uid(table["view"])
            and actual["dataSourceUrl"] == "collection://" + str(UUID(table["source"]))
            and actual["type"] == "table", "wrong view type or binding")
    allowed = {"type", "dataSourceUrl", "name", "displayProperties", "columnWidths",
               "wrapCells", "sorts"}
    require(set(actual) <= allowed, "review filters, grouping or unknown view settings")
    changes = []
    widths = dict(spec["columns"])
    if actual.get("displayProperties") != list(widths):
        changes.append("SHOW " + ", ".join(map(json.dumps, widths)))
    if any(actual.get("columnWidths", {}).get(k) != w for k, w in widths.items()):
        changes.append("WIDTH " + ", ".join(f'{json.dumps(k)} {w}' for k, w in widths.items()))
    if actual.get("wrapCells") is not spec["wrap"]:
        changes.append("WRAP CELLS " + json.dumps(spec["wrap"]))
    expected = []
    if "sort" in spec:
        prop, direction = spec["sort"]
        expected = [{"property": prop, "direction": direction}]
    if actual.get("sorts", []) != expected:
        if expected:
            order = {"descending": "DESC", "ascending": "ASC"}[direction]
            changes.append(f'SORT BY {json.dumps(prop)} {order}')
        else:
            changes.append("CLEAR SORT")
    args = {}
    if actual["name"] != spec["name"]:
        args["name"] = spec["name"]
    if changes:
        args["configure"] = "\n".join(changes)
    if args:
        return {"view_id": "view://" + view_id, **args}


def page_parts(text, layout, pins):
    require(uid(one(r'<page url="' + URL + r'"[^>]*>\n<ancestor-path>', text)) == uid(pins["home"])
            and uid(one(r'<parent-page url="' + URL + '"', text)) == uid(pins["root"])
            and parse(one(r"<properties>\n(.*?)\n</properties>", text))["title"] == layout["title"],
            "wrong Home or parent")
    body = one(r"<content>\n(.*?)\n</content>", text)
    # Carry the native child tags forward verbatim. Rebuilding them from names
    # could create new databases or move children between pages.
    refs = {}
    for tag, address, block, source in re.findall(
            r'(<database url="(' + URL
            + r')" data-source-url="collection://([^"]+)" inline="true">[^<]*</database>)', body):
        key = one_table(pins, block, source)
        require(key not in refs, "duplicate Home table")
        refs[key] = tag
        refs[key + "_link"] = f'<mention url="{address}" type="database">{layout["views"][key]["name"]}</mention>'
    require(len(refs) == 2 * len(layout["views"]), "missing inline table")
    guide, guide_id = one(r'(<page url="' + URL + r'">[^<]*</page>)', body)
    require(uid(guide_id) == uid(pins["guide"]), "wrong guide")
    refs["guide"] = guide
    tasks_id = uid(pins["tasks_database"])
    refs["tasks_link"] = f'<mention url="https://app.notion.com/p/{tasks_id}" type="database">Tasks</mention>'
    return body, refs


def one_table(pins, block, source):
    for key, table in pins["tables"].items():
        if uid(block) == uid(table["block"]) and uid(source) == uid(table["source"]):
            return key
    raise Hold("foreign or rebound inline table")


def shell(layout, refs, body):
    header, footer, previous = [
        [block.format_map(refs) for block in layout[key]]
        for key in ("header", "footer", "previous_blocks")
    ]
    top, bottom = "\n\n".join(header), "\n\n".join(footer)
    start, end = header[-1], footer[0]
    known = set(header + footer + previous)
    # Exact managed blocks only. A partially edited callout may include owner notes.
    if start not in body and end not in body:
        zones = [(body, top + "\n\n" + bottom)]
    else:
        require(body.count(start) == body.count(end) == 1, "ambiguous activity boundaries")
        first, sep, rest = body.partition(start)
        activity, last, tail = rest.partition(end)
        require(last and activity.startswith("\n") and activity.endswith("\n")
                and not re.search(r'<(?:page|database)\s', activity), "check activity boundaries")
        zones = [(last + tail, bottom), (first + sep, top)]
    updates = []
    result = body
    for old, new in zones:
        require(all(part in known for part in old.split("\n\n")), "unmanaged content outside activity")
        if old != new:
            require(result.count(old) == 1, "ambiguous page update")
            updates.append({"old_str": old, "new_str": new})
            result = result.replace(old, new, 1)
    for key in [*layout["views"], "guide"]:
        require(result.count(refs[key]) == body.count(refs[key]) == 1, "child would change")
    return result, updates


def regenerate(layout, pins, snapshot):
    validate_binding(layout, pins)
    body, refs = page_parts(snapshot["home"], layout, pins)
    database(snapshot["tasks_database"], pins["tasks_database"], pins["guide"],
             pins["tables"]["tasks"]["source"])
    actions = []
    for key, spec in layout["views"].items():
        table = pins["tables"][key]
        database(snapshot["databases"][key], table["block"], pins["home"],
                 table["source"], table["view"])
        change = view_change(spec, table, snapshot["views"][key])
        if change:
            actions.append({"view": key, "arguments": change})
    rendered, updates = shell(layout, refs, body)
    if updates:
        actions.append({"page": "home", "arguments": {
            "page_id": uid(pins["home"]), "command": "update_content", "content_updates": updates}})
    return rendered, actions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("preview", help="show the unbound template")
    for command in ("check", "regenerate"):
        sub = commands.add_parser(command)
        sub.add_argument("--binding", type=Path, required=True)
        sub.add_argument("--snapshot", type=Path, required=True)
        if command == "regenerate":
            sub.add_argument("--output", type=Path, required=True, help="new private directory")
    args = parser.parse_args()
    layout = parse(LAYOUT.read_text(encoding="utf-8"))
    if args.command == "preview":
        slot = "{" + layout["preserve"] + "}"
        print("\n\n".join([layout["title"], *layout["header"], slot, *layout["footer"]]))
        for spec in layout["views"].values():
            columns = ", ".join(f"{name} ({width}px)" for name, width in spec["columns"])
            sort = " · " + " ".join(spec["sort"]) if "sort" in spec else ""
            print(f'\n{spec["name"]} · {columns} · {"wrap" if spec["wrap"] else "no wrap"}{sort}')
        return 0
    paths = [args.binding, args.snapshot]
    if args.command == "regenerate":
        paths.append(args.output)
    require(all(not path.resolve().is_relative_to(ROOT) for path in paths),
            "keep private files outside the checkout")
    rendered, actions = regenerate(layout, *[parse(p.read_text(encoding="utf-8")) for p in paths[:2]])
    print("Home v1:", ", ".join(a.get("view", "layout") for a in actions) or "in sync")
    if args.command == "check":
        return int(bool(actions))
    os.umask(0o077)
    args.output.mkdir(mode=0o700)
    (args.output / "Home.md").write_text(rendered, encoding="utf-8")
    (args.output / "changes.json").write_text(json.dumps(actions, ensure_ascii=False, indent=2) + "\n",
                                              encoding="utf-8")
    print(f"Generated {len(actions)} proposed changes. No Notion writes.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Hold as exc:
        print(f"Hold: {exc}", file=sys.stderr)
        sys.exit(2)
    except (ValueError, TypeError, KeyError, AttributeError, OSError):
        print("Hold: check private inputs, file paths and Notion response format.", file=sys.stderr)
        sys.exit(2)
