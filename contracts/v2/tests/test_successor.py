from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import json
import os
import sqlite3
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from unittest.mock import patch

import psycopg
from jsonschema import ValidationError

from admission import Board, Conflict, Unavailable
from fixtures import A, B, C, H, DATA, TASK, FINGERS, OUTPOST, P, SCOPE, T, at, authority, uid, verified
import notion
import relational as sql
import test_contract as legacy_checks
from model import (
    TASK_OPERATIONS,
    TASK_KEY,
    Unresolved,
    conversation,
    normalized,
    key,
    predecessor,
    receipt,
    upgrade,
    validate,
)

OLD = predecessor.load("conversation.json")
DSN = os.environ.get("OUTPOST_TEST_POSTGRES")
DB_ERRORS = (sqlite3.IntegrityError, psycopg.IntegrityError)


def assert_roundtrip(case, records, name):
    case.assertEqual(records, normalized(DATA))
    checksum = predecessor.digest(
        json.dumps(records, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    )
    print(f"{name}: {sum(map(len, records.values()))} normalized records sha256={checksum}")
    scope = key(TASK, TASK_KEY)
    state = validate(records)[scope]
    case.assertEqual((state.revision, state.closed_by, state.result), (8, B, "restricted-result"))
    board = Board(records, authority())
    case.assertFalse(board.may_start(SCOPE, verified(B), uid(72)))
    hidden = board.view(SCOPE, verified(C))
    control = deepcopy(records)
    control["tasks"][0].update(source_message_id=None, source_revision=None)
    control["transitions"][-1]["result_ref"] = None
    control["updates"][0]["links"] = []
    case.assertEqual(hidden, Board(control, authority()).view(SCOPE, verified(C)))
    case.assertEqual(board.view(SCOPE, verified(A))["source_message_id"], uid(30))
    case.assertEqual(board.view(SCOPE, verified(B))["updates"][0]["links"], ["restricted-review"])


class Contract(unittest.TestCase):
    def test_schemas_and_binding(self):
        ops = TASK_OPERATIONS
        envelope = dict(outpost_id=OUTPOST, project_id=P, principal_id=A, generation=1)
        ops.validate(
            dict(**envelope, op="task_post", version=2, record=TASK, transition=DATA["transitions"][0])
        )
        ops.validate(dict(**envelope, op="task_transition", version=2, record=DATA["transitions"][1]))
        ops.validate(dict(envelope, principal_id=B, op="task_update", version=2, record=DATA["updates"][0]))
        ops.validate(dict(**envelope, op="inspect", request_id=uid(150)))
        old = upgrade(OLD)
        self.assertEqual(conversation(old), OLD)
        self.assertTrue(all(p["fingerprint"] is None for p in old["principals"]))
        records = deepcopy(DATA)
        records["principals"][1]["fingerprint"] = FINGERS[A]
        with self.assertRaisesRegex(ValueError, "duplicate principal or fingerprint"):
            validate(records)

    def test_full_lifecycle_recovery_and_replay(self):
        board = Board(at(0), authority())
        board.authority.automatic.update({(OUTPOST, P, A), (OUTPOST, P, B)})
        post, claim, recover, reconcile, again, release, last, close = DATA["transitions"]
        board.apply("transitions", post, verified(A), TASK)
        board.apply("transitions", claim, verified(A))
        self.assertTrue(board.may_start(SCOPE, verified(A), claim["claim_id"]))
        losing = dict(
            claim,
            actor_id=B,
            actor_fingerprint=FINGERS[B],
            authority_ref="fixture-grant-11",
            request_id=uid(555),
            claim_id=uid(555),
        )
        with self.assertRaises(Unresolved):
            board.apply("transitions", losing, verified(B))
        self.assertEqual(board.apply("transitions", claim, verified(A)), T)
        self.assertEqual(board.inspect(SCOPE, verified(A), claim["request_id"]), T)
        with self.assertRaises(Unavailable):
            board.inspect(SCOPE, verified(B), claim["request_id"])
        with self.assertRaises(Unavailable):
            board.apply(
                "transitions",
                dict(recover, actor_id=B, actor_fingerprint=FINGERS[B], authority_ref="fixture-grant-11"),
                verified(B),
            )
        board.apply("transitions", recover, verified(H))
        self.assertFalse(board.may_start(SCOPE, verified(A), claim["claim_id"]))
        self.assertTrue(board.view(SCOPE, verified(A))["reconciliation_required"])
        with self.assertRaises(Unresolved):
            board.apply("transitions", dict(again, expected_revision=3, revision=4), verified(A))
        held = Board(board.records, board.authority)
        held.apply("transitions", dict(reconcile, disposition="hold"), verified(H))
        self.assertTrue(held.state(SCOPE).held_claim)
        with self.assertRaises(Unresolved):
            held.apply("transitions", again, verified(A))
        board.apply("transitions", reconcile, verified(H))
        board.apply("transitions", again, verified(A))
        for action in ("release", "close", "recover"):
            actor = H if action == "recover" else A
            with self.subTest(action), self.assertRaises(Unresolved):
                board.apply(
                    "transitions",
                    dict(
                        release,
                        action=action,
                        claim_id=claim["claim_id"],
                        actor_id=actor,
                        actor_fingerprint=FINGERS[actor],
                        authority_ref=board.authority.grants[OUTPOST, P, actor],
                    ),
                    verified(actor),
                )
        board.apply("transitions", release, verified(A))
        board.apply("transitions", last, verified(B))
        board.apply("transitions", close, verified(B))
        self.assertEqual(board.state(SCOPE).closed_by, B)
        text_only = Board(at(7), authority())
        text_only.apply("transitions", dict(close, result_ref=None), verified(B))
        summary = text_only.view(SCOPE, verified(C))
        self.assertEqual(
            (summary["closed_by"], summary["closing_claim"], summary["outcome"]),
            (B, close["claim_id"], close["detail"]),
        )
        with self.assertRaises(Conflict):
            board.apply("transitions", dict(close, detail="changed outcome"), verified(B))

    def test_authority_and_fingerprints(self):
        board = Board(at(1), authority())
        claim = DATA["transitions"][1]
        board.authority.automatic.update({(OUTPOST, P, B), (OUTPOST, uid(21), A)})
        for actor_proof in ((A, FINGERS[B]), (A, None), verified(A)):
            with self.assertRaises(Unavailable):
                board.apply("transitions", claim, actor_proof)
        # A sibling with the same purported verifier binding is ambiguous.
        board.authority.bindings[OUTPOST, B] = FINGERS[A]
        with self.assertRaises(Unavailable):
            board.inspect(SCOPE, verified(A), DATA["transitions"][0]["request_id"])
        board.authority.bindings[OUTPOST, B] = FINGERS[B]
        with self.assertRaises(Unavailable):
            board.apply("transitions", dict(claim, claim_mode="directed"), verified(A))
        board.authority.humans.add((OUTPOST, H))
        board.authority.verbs[OUTPOST, P, H].add("direct")
        board.direct(SCOPE, verified(H), A, 1, claim["expected_revision"], claim["request_id"])
        board.apply("transitions", dict(claim, claim_mode="directed"), verified(A))
        self.assertFalse(board.authority.directions)
        with self.assertRaises(Conflict):
            board.apply("transitions", claim, verified(A))
        board.authority.bindings[OUTPOST, A] = "a" * 64
        with self.assertRaises(Unavailable):
            board.may_start(SCOPE, verified(A), claim["claim_id"])
        with self.assertRaises(Unavailable):
            board.may_start(SCOPE, (A, "a" * 64), claim["claim_id"])
        del board.authority.grants[OUTPOST, P, A]
        with self.assertRaises(Unavailable):
            board.inspect(SCOPE, (A, "a" * 64), claim["request_id"])

    def test_envelope_binds_identity_scope_and_generation(self):
        board = Board(at(2), authority())
        update = DATA["updates"][0]
        command = dict(
            outpost_id=OUTPOST,
            project_id=P,
            principal_id=B,
            generation=1,
            op="task_update",
            version=2,
            record=update,
        )
        for edits, actor in [
            (dict(principal_id=A), A),
            (dict(project_id=uid(21)), B),
            (dict(generation=2), B),
        ]:
            with self.subTest(edits), self.assertRaises(Unavailable):
                board.submit_task(dict(command, **edits), verified(actor))
        self.assertEqual(board.submit_task(command, verified(B)), update["update_id"])
        self.assertEqual(len(board.records["updates"]), 1)
        with self.assertRaisesRegex(ValueError, "unknown operation"):
            board.apply("typo", board.records["transitions"][1], verified(A))

    def test_reader_can_inspect_but_needs_a_write_grant(self):
        board = Board(at(2), authority())
        grant = (OUTPOST, P, B)
        board.authority.verbs[grant] = set()
        self.assertEqual(board.view(SCOPE, verified(B))["holder"], A)
        with self.assertRaises(Unavailable):
            board.apply("updates", DATA["updates"][0], verified(B))

    def test_one_namespace_across_migration_projects_and_verbs(self):
        board = Board(at(0), authority())
        old = board.records["messages"][0]
        post = DATA["transitions"][0]
        with self.assertRaises(Conflict):
            board.apply("transitions", dict(post, request_id=old["request_id"]), verified(A), TASK)
        self.assertEqual(board.apply("messages", old, verified(A)), old["message_id"])
        other = dict(
            post,
            actor_id=B,
            actor_fingerprint=FINGERS[B],
            authority_ref="fixture-grant-11",
            request_id=old["request_id"],
        )
        board.apply("transitions", other, verified(B), dict(TASK, creator_id=B))
        self.assertEqual(board.inspect(SCOPE, verified(B), old["request_id"]), T)
        self.assertEqual(board.inspect(SCOPE, verified(A), old["request_id"]), old["message_id"])
        with self.assertRaises(Conflict):
            board.apply("transitions", other, verified(B), dict(TASK, creator_id=B, title="Changed"))
        private = OUTPOST, uid(21), T
        with self.assertRaises(Unavailable):
            board.inspect(private, verified(A), old["request_id"])

    def test_untrusted_order_and_update_inputs(self):
        reversed_rows = deepcopy(DATA)
        reversed_rows["transitions"].reverse()
        self.assertEqual(validate(reversed_rows), validate(DATA))
        for index in range(len(DATA["transitions"]) - 1):
            missing = deepcopy(DATA)
            del missing["transitions"][index]
            with self.subTest(index=index), self.assertRaises(Unresolved):
                validate(missing)
        divergent = deepcopy(DATA)
        divergent["transitions"].append(dict(divergent["transitions"][-1], request_id=uid(999)))
        with self.assertRaises(Unresolved):
            validate(divergent)
        board = Board(at(2), authority())
        note = DATA["updates"][0]
        before = board.state(SCOPE)
        with self.assertRaises(Unavailable):
            board.apply("updates", dict(note, links=["inaccessible-reference"]), verified(B))
        board.apply("updates", note, verified(B))
        board.apply("updates", dict(note, recorded_at="2026-01-02T12:50:00.000Z"), verified(B))
        self.assertEqual(board.inspect(SCOPE, verified(B), note["request_id"]), note["update_id"])
        self.assertEqual((board.state(SCOPE), len(board.records["updates"])), (before, 1))
        with self.assertRaises(Conflict):
            board.apply("updates", dict(note, links=["other"]), verified(B))
        with self.assertRaises(Unavailable):
            board.apply("updates", note, verified(A))
        for changes in [dict(claim_id=uid(999)), dict(project_id=uid(21)), dict(outpost_id=uid(88))]:
            with (
                self.subTest(changes),
                self.assertRaises((Unresolved, predecessor.InvalidReference, Unavailable)),
            ):
                board.apply("updates", dict(note, **changes, request_id=uid(998)), verified(B))


def upgraded_message(old):
    row = dict(old, authority_ref="fixture-grant-10", actor_fingerprint=FINGERS[A])
    row["message_id"] = row.pop("bottle_id")
    return row


def subminute_records():
    data = deepcopy(DATA)
    root = data["messages"][0]
    # Put the later ID first in time for the same recipient.
    data["messages"].insert(0, dict(root, request_id=uid(990), message_id=uid(991), thread_id=uid(991)))
    data["observations"].append(dict(data["observations"][0], observation_id=uid(992), message_id=uid(991)))
    for table, field in notion.TIMES.items():
        for i, row in enumerate(data[table], 1):
            row[field] = f"2026-01-02T12:30:01.{i:03d}Z"
    return data


def round_dates(pages):
    for p in pages:
        for prop in p["properties"].values():
            if prop["type"] == "date":
                prop["date"]["start"] = prop["date"]["start"][:17] + "00.000Z"


def legacy_projection(data):
    pages = notion.export(data)
    old = deepcopy(notion.BINDINGS)
    for table, field in notion.TIMES.items():
        del old[table]["properties"][field + "_exact"]
    for p in pages:
        props = p["properties"]
        if "projection_revision" in props:
            props["projection_revision"]["number"] = 1
        for field in notion.TIMES.values():
            props.pop(field + "_exact", None)
    round_dates(pages)
    return pages, old


class Notion(unittest.TestCase):
    def test_exact_instants_survive_rounding_rename_and_cursor_resume(self):
        data = subminute_records()
        pages = notion.export(data)
        round_dates(pages)
        for p in pages:
            props = p["properties"]
            if "submitted_at_exact" in props:
                props["Submitted UTC"] = props.pop("submitted_at_exact")
        restored = notion.restore(pages[::-1])
        self.assertEqual(restored, normalized(data))
        grant = legacy_checks.SCOPE
        current = {grant.scope: grant.generation}

        def fetch(scope):
            return sorted(
                key(m, ("submitted_at", "message_id", "revision"))
                for m in restored["messages"]
                if key(m, ("outpost_id", "project_id", "recipient_id")) == scope
            )

        first, cursor = legacy_checks.page(fetch, grant, current, size=1)
        last, end = legacy_checks.page(fetch, grant, current, cursor, size=1)
        self.assertEqual([r[1] for r in first + last], [uid(991), uid(30)])
        self.assertIsNone(end)

    def test_exact_fields_fail_closed(self):
        original = notion.export(subminute_records())
        for table, field in notion.TIMES.items():
            source = notion.BINDINGS[table]["data_source_id"]
            for bad in ("missing", "empty", "format", "calendar", "link", "href", "type", "conflict"):
                with self.subTest(table=table, bad=bad):
                    pages = deepcopy(original)
                    props = next(p["properties"] for p in pages if p["parent"]["data_source_id"] == source)
                    prop = props[field + "_exact"]
                    if bad == "missing":
                        del props[field + "_exact"]
                    elif bad == "empty":
                        prop["rich_text"] = []
                    elif bad == "format":
                        prop["rich_text"][0]["text"]["content"] = "2026-01-02T12:30:01.1Z"
                    elif bad == "calendar":
                        prop["rich_text"][0]["text"]["content"] = "2026-02-31T12:30:01.001Z"
                    elif bad == "link":
                        prop["rich_text"][0]["text"]["link"] = {"url": "https://example.org"}
                    elif bad == "href":
                        prop["rich_text"][0]["href"] = "https://example.org"
                    elif bad == "type":
                        prop["type"] = "title"
                    else:
                        props[field]["date"]["start"] = "2026-01-02T12:31:00.000Z"
                    with self.assertRaises(ValueError):
                        notion.restore(pages)

    def test_v2_migration_requires_independent_exact_export(self):
        data = subminute_records()
        pages, old = legacy_projection(data)
        custom = old["messages"]["properties"]["submitted_at"]
        custom["id"] = "my-date"
        target = deepcopy(notion.BINDINGS)
        target["messages"]["properties"]["submitted_at_exact"]["id"] = "returned-id"
        for p in pages:
            props = p["properties"]
            if "submitted_at" in props:
                props["submitted_at"]["id"] = custom["id"]
                props["Owner date"] = props.pop("submitted_at")
                props["submitted_at_exact"] = dict(notion.encode("rich_text", "keep"), id="other")
        before = deepcopy(pages)
        with self.assertRaises(notion.PrecisionGap) as gap:
            notion.migrate(pages, target, old)
        self.assertEqual({g["field"] for g in gap.exception.gaps}, set(notion.TIMES.values()))
        self.assertIn("my-date", {g["property_id"] for g in gap.exception.gaps})
        self.assertTrue(all(g["precision"] == "minute" for g in gap.exception.gaps))
        with self.assertRaises(ValueError):
            notion.restore(pages, old)
        mismatch = deepcopy(data)
        mismatch["messages"][0]["request_id"] = uid(888)
        with self.assertRaisesRegex(Unresolved, "source mismatch"):
            notion.migrate(pages, target, old, originals=mismatch)
        upgraded, bound = notion.migrate(pages, target, old, originals=data)
        self.assertEqual(before, pages)
        self.assertEqual([p["id"] for p in pages], [p["id"] for p in upgraded])
        self.assertEqual(bound["messages"]["properties"]["submitted_at"], custom)
        for p in upgraded:
            if "Owner date" in p["properties"]:
                self.assertEqual(p["properties"]["submitted_at_exact"]["id"], "other")
        self.assertEqual(notion.restore(upgraded, bound), normalized(data))
        self.assertEqual(notion.migrate(upgraded, bound), (upgraded, bound))

    def test_early_task_projection_requires_original_post_for_digest(self):
        pages, old = legacy_projection(DATA)
        del old["transitions"]["properties"]["post_intent_hash"]
        for p in pages:
            p["properties"].pop("post_intent_hash", None)
        with self.assertRaises(notion.PrecisionGap):
            notion.migrate(pages, notion.BINDINGS, old)
        upgraded, bindings = notion.migrate(pages, notion.BINDINGS, old, originals=DATA)
        self.assertEqual(notion.restore(upgraded, bindings), normalized(DATA))
        task = next(p for p in pages if "criteria" in p["properties"])
        task["properties"]["criteria"]["rich_text"] = notion.text_parts("Edited")
        with self.assertRaisesRegex(Unresolved, "post intent"):
            notion.migrate(pages, notion.BINDINGS, old, originals=DATA)

    def test_migration_rejects_boolean_editions(self):
        pages, old = legacy_projection(DATA)
        outpost = next(p for p in pages if "projection_revision" in p["properties"])
        outpost["properties"]["projection_revision"]["number"] = True
        with self.assertRaisesRegex(ValueError, "unsupported version"):
            notion.migrate(pages, notion.BINDINGS, old, originals=DATA)
        outpost["properties"]["projection_revision"]["number"] = 1.0
        upgraded, bindings = notion.migrate(pages, notion.BINDINGS, old, originals=DATA)
        self.assertEqual(notion.restore(upgraded, bindings), normalized(DATA))

    def test_migration_rejects_malformed_checkpoint_without_reallocation(self):
        pages = predecessor.notion_export(OLD)
        saved = {}
        notion.migrate(pages, notion.BINDINGS, originals=OLD, checkpoint=saved)
        first = next(iter(saved))
        for bad_id in (None, False, "", "not-a-uuid", saved[first] + "\n"):
            changed = {**saved, first: bad_id}
            with self.subTest(value=bad_id), self.assertRaisesRegex(ValueError, "checkpoint"):
                notion.migrate(pages, notion.BINDINGS, originals=OLD, checkpoint=changed)

    def test_migration_rejects_field_collisions_and_newer_editions(self):
        pages, old = legacy_projection(DATA)
        collision = deepcopy(notion.BINDINGS)
        date = collision["messages"]["properties"]["submitted_at"]
        collision["messages"]["properties"]["submitted_at_exact"]["id"] = date["id"]
        with self.assertRaisesRegex(ValueError, "ambiguous property"):
            notion.migrate(pages, collision, old, originals=DATA)
        outpost = next(p for p in pages if "projection_revision" in p["properties"])
        outpost["properties"]["projection_revision"]["number"] = 3
        with self.assertRaisesRegex(ValueError, "unsupported version"):
            notion.migrate(pages, notion.BINDINGS, old, originals=DATA)

    def test_populated_v1_upgrade_resumes_using_saved_ids(self):
        pages = predecessor.notion_export(OLD)
        round_dates(pages)
        before = deepcopy(pages)
        with self.assertRaises(notion.PrecisionGap):
            notion.migrate(pages, notion.BINDINGS)
        saved = {}
        with patch.object(notion, "restore", side_effect=RuntimeError("interrupted")):
            with self.assertRaisesRegex(RuntimeError, "interrupted"):
                notion.migrate(pages, notion.BINDINGS, originals=OLD, checkpoint=saved)
        self.assertEqual(pages, before)
        self.assertEqual(len(saved), len(OLD["participants"]))
        checkpoint = json.loads(json.dumps(saved))
        with patch.object(notion, "uuid4", side_effect=AssertionError("reallocated page")):
            final, bound = notion.migrate(pages, notion.BINDINGS, originals=OLD, checkpoint=checkpoint)
        self.assertEqual(set(saved.values()), {p["id"] for p in final[len(pages) :]})
        self.assertEqual(notion.restore(final, bound), normalized(upgrade(OLD)))

    def test_scoped_inbox_and_exact_parent(self):
        data = deepcopy(DATA)

        def fetch(scope):
            records = notion.restore(notion.export(data))
            return sorted(
                key(m, ("submitted_at", "message_id", "revision"))
                for m in records["messages"]
                if key(m, ("outpost_id", "project_id", "recipient_id")) == scope
            )

        legacy_checks.exercise_paging(
            self, fetch, lambda row: data["messages"].append(upgraded_message(row))
        )
        for changes in legacy_checks.private_edges().values():
            child = dict(DATA["messages"][1], **changes)
            with self.assertRaisesRegex(predecessor.InvalidReference, "unavailable reference"):
                notion.export(dict(DATA, messages=[DATA["messages"][0], child]))

    def test_restore_requires_the_active_task_and_original_post(self):
        pages = notion.export(at(1))
        task = next(p for p in pages if "criteria" in p["properties"])
        for flag in ("in_trash", "archived"):
            with self.subTest(flag=flag):
                task[flag] = True
                with self.assertRaisesRegex(ValueError, "inactive"):
                    notion.restore(pages)
                task[flag] = False
        task["properties"]["criteria"]["rich_text"] = notion.text_parts("Different work")
        with self.assertRaisesRegex(Unresolved, "post intent"):
            notion.restore(list(reversed(pages)))

    def test_roundtrip_and_task_page(self):
        pages = notion.export(DATA)
        task_page = next(
            p for p in pages if p["parent"]["data_source_id"] == notion.BINDINGS["tasks"]["data_source_id"]
        )
        shown = json.dumps(task_page)
        self.assertNotIn("restricted-review", shown)
        self.assertNotIn("restricted-result", shown)
        self.assertNotIn(uid(30), shown)
        self.assertIn("I tested the first step.", shown)
        task_page["properties"]["label from another editor"] = task_page["properties"].pop("title")
        task_page["properties"]["status"]["select"] = {"name": "open"}
        assert_roundtrip(self, notion.restore(list(reversed(pages))), "Notion-shaped")

    def test_project_task_pages_require_their_physical_project_source(self):
        records = deepcopy(DATA)
        project = uid(21)
        records["tasks"].append(
            dict(
                TASK,
                project_id=project,
                title="Restricted title",
                source_message_id=None,
                source_revision=None,
            )
        )
        records["transitions"].append(dict(DATA["transitions"][0], project_id=project, request_id=uid(903)))
        records["updates"].append(
            dict(
                DATA["updates"][1],
                project_id=project,
                request_id=uid(904),
                update_id=uid(905),
                body="Restricted note",
            )
        )
        pages = notion.export(records)
        sources = notion.task_sources(notion.BINDINGS)
        public_pages = [p for p in pages if p["parent"]["data_source_id"] == sources[OUTPOST, P]]
        self.assertNotIn("Restricted", json.dumps(public_pages))
        private = next(p for p in pages if p["parent"]["data_source_id"] == sources[OUTPOST, project])
        self.assertIn("Restricted note", json.dumps(private))
        assert_records = notion.restore(pages)
        self.assertEqual(assert_records, normalized(records))
        private["parent"]["data_source_id"] = sources[OUTPOST, P]
        with self.assertRaisesRegex(ValueError, "unbound task audience"):
            notion.restore(pages)
        isolated = deepcopy(notion.BINDINGS)
        isolated["tasks"]["project_sources"].pop()
        with self.assertRaisesRegex(ValueError, "unbound task audience"):
            notion.export(records, isolated)

    def test_populated_notion_migration_keeps_physical_ids_bindings_and_blocks(self):
        pages = predecessor.notion_export(OLD)
        old_bindings = deepcopy(predecessor.BINDINGS)
        src = old_bindings["bottles"]["data_source_id"]
        old_bindings["bottles"]["data_source_id"] = uid(901)
        field = old_bindings["bottles"]["properties"]["bottle_id"]
        field["id"] = "user-bound-id"
        for p in pages:
            p["children"] = [
                {
                    "id": uid(922),
                    "type": "paragraph",
                    "paragraph": {"rich_text": notion.text_parts("My notes")},
                }
            ]
            if p["parent"]["data_source_id"] == src:
                p["parent"]["data_source_id"] = uid(901)
                prop = p["properties"].pop("bottle_id")
                prop["id"] = field["id"]
                p["properties"]["renamed field"] = prop
                p["properties"]["authority_ref"] = dict(
                    notion.encode("rich_text", "owner content"), id="custom-free"
                )
        before = deepcopy(pages)
        migrated, bindings = notion.migrate(pages, notion.BINDINGS, old_bindings, originals=OLD)
        self.assertEqual(pages, before)
        self.assertEqual([p["id"] for p in before], [p["id"] for p in migrated[: len(before)]])
        self.assertEqual(bindings["messages"]["properties"]["message_id"], field)
        self.assertEqual(bindings["messages"]["data_source_id"], uid(901))
        for old, new in zip(before, migrated):
            self.assertEqual(new["children"], old["children"])
            if "authority_ref" in old["properties"]:
                self.assertEqual(new["properties"]["authority_ref"], old["properties"]["authority_ref"])
        self.assertEqual(notion.restore(migrated, bindings), normalized(upgrade(OLD)))
        self.assertEqual(notion.migrate(migrated, bindings, old_bindings), (migrated, bindings))
        future = deepcopy(migrated)
        future[0]["properties"]["contract_major"]["number"] = 3
        with self.assertRaisesRegex(ValueError, "unsupported version"):
            notion.migrate(future, bindings, old_bindings)
        with self.assertRaises(ValidationError):
            predecessor.validate(dict(OLD, outposts=notion.restore(migrated, bindings)["outposts"]))

    def test_append_recovers_or_stops_after_partial_write(self):
        pages = notion.export(at(2))
        task = next(
            p for p in pages if p["parent"]["data_source_id"] == notion.BINDINGS["tasks"]["data_source_id"]
        )
        custom = {
            "id": uid(902),
            "type": "paragraph",
            "paragraph": {"rich_text": notion.text_parts("Another editor's notes")},
        }
        task["children"].append(custom)
        note = dict(DATA["updates"][0], body="first paragraph\n" + "é" * 4500)
        other = DATA["updates"][1]
        notion.append_update(pages, note)
        first_append = deepcopy(pages)
        notion.append_update(pages, note)
        self.assertEqual(pages, first_append)
        notion.append_update(pages, other)
        self.assertIn(custom, task["children"])
        self.assertEqual(
            [u["body"] for u in notion.restore(pages)["updates"]], [note["body"], other["body"]]
        )
        orphan = deepcopy(first_append[:-1])
        with self.assertRaises(Unresolved):
            notion.append_update(orphan, note)
        for flag in ("archived", "in_trash"):
            child = task["children"][1]
            child[flag] = True
            with self.subTest(flag=flag), self.assertRaises(Unresolved):
                notion.append_update(pages, note)
            del child[flag]
        task["children"].pop(1)
        with self.assertRaises(Unresolved):
            notion.append_update(pages, note)


class Relational:
    dsn = None

    def setUp(self):
        ctx = predecessor.database(self.dsn)
        self.db = ctx.__enter__()
        self.addCleanup(ctx.__exit__, None, None, None)

    def test_restored_direction_is_a_receipt_only(self):
        board = Board(at(1), authority())
        board.authority.humans.add((OUTPOST, H))
        board.authority.verbs[OUTPOST, P, H].add("direct")
        claim = dict(DATA["transitions"][1], claim_mode="directed")
        request = claim["request_id"]
        board.direct(SCOPE, verified(H), A, 1, claim["expected_revision"], request)
        board.apply("transitions", claim, verified(A))
        sql.install(self.db)
        sql.fill(self.db, board.records)
        after = Board(sql.dump(self.db), board.authority)
        self.assertEqual(after.inspect(SCOPE, verified(A), request), T)
        self.assertEqual(after.apply("transitions", claim, verified(A)), T)
        self.assertEqual(after.state(SCOPE).claim, claim["claim_id"])
        self.assertEqual(len(after.records["transitions"]), 2)
        self.assertFalse(after.may_start(SCOPE, verified(A), claim["claim_id"]))

    def test_subminute_parity_with_rounded_notion(self):
        data = subminute_records()
        sql.install(self.db)
        sql.fill(self.db, data)
        pages = notion.export(data)
        round_dates(pages)
        self.assertEqual(sql.dump(self.db), notion.restore(pages))
        rows = self.db.execute(
            "SELECT message_id FROM messages WHERE outpost_id=? AND project_id=? AND recipient_id=? "
            "ORDER BY submitted_at,message_id",
            legacy_checks.SCOPE.scope,
        )
        self.assertEqual([row[0] for row in rows], [uid(991), uid(30)])

    def test_integral_revision_survives_ledger_roundtrip(self):
        rows = at(1)
        rows["transitions"][0]["revision"] = 1.0
        rows["tasks"][0]["source_revision"] = 1.0
        validate(rows)
        sql.install(self.db)
        sql.fill(self.db, rows)
        self.assertEqual(sql.dump(self.db), normalized(at(1)))

    def test_roundtrip_and_mutation_ledger(self):
        sql.install(self.db)
        sql.fill(self.db, DATA)
        assert_roundtrip(self, sql.dump(self.db), type(self).__name__)
        msg = DATA["messages"][0]
        collides = dict(DATA["transitions"][0], request_id=msg["request_id"])
        with self.assertRaises(DB_ERRORS):
            sql.insert(self.db, "requests", receipt("transitions", collides, TASK))
        self.db.execute(
            "UPDATE requests SET intent_hash=? WHERE request_id=?", ("f" * 64, msg["request_id"])
        )
        with self.assertRaisesRegex(ValueError, "unresolved request ledger"):
            sql.dump(self.db)

    def test_migration_preserves_nested_replies_with_reverse_sorting_ids(self):
        old = deepcopy(OLD)
        root, reply = old["bottles"]
        root.update(bottle_id=uid(930), thread_id=uid(930))
        reply.update(bottle_id=uid(730), thread_id=uid(930), parent_id=uid(930))
        old["bottles"].append(dict(reply, bottle_id=uid(330), parent_id=uid(730), request_id=uid(999)))
        old["observations"][0]["bottle_id"] = uid(930)
        predecessor.install(self.db)
        predecessor.fill(self.db, old)
        sql.migrate(self.db)
        self.assertEqual(sql.dump(self.db), normalized(upgrade(old)))

    def test_populated_migration_rollback_and_future_refusal(self):
        predecessor.install(self.db)
        predecessor.fill(self.db, OLD)
        with patch.object(sql, "fill", side_effect=ValueError("injected after DDL")):
            with self.assertRaisesRegex(ValueError, "injected"):
                sql.migrate(self.db)
        self.assertEqual(self.db.dump(), OLD)
        self.db.execute("UPDATE outposts SET projection_revision=3")
        with self.assertRaisesRegex(ValueError, "unsupported version"):
            sql.migrate(self.db)
        self.assertEqual(len(self.db.dump()["bottles"]), 2)
        self.db.execute("UPDATE outposts SET projection_revision=2")
        sql.migrate(self.db)
        sql.migrate(self.db)
        self.assertEqual(sql.dump(self.db), normalized(upgrade(OLD)))

    def test_scoped_inbox_and_exact_parent(self):
        sql.install(self.db)
        sql.fill(self.db, DATA)

        def fetch(scope):
            return list(
                self.db.execute(
                    "SELECT submitted_at,message_id,revision FROM messages "
                    "WHERE outpost_id=? AND project_id=? AND recipient_id=? ORDER BY submitted_at,message_id",
                    scope,
                )
            )

        def insert(old):
            row = upgraded_message(old)
            with sql.transaction(self.db):
                sql.insert(self.db, "requests", receipt("messages", row))
                sql.insert(self.db, "messages", row)

        legacy_checks.exercise_paging(self, fetch, insert)
        for changes in legacy_checks.private_edges().values():
            child = dict(DATA["messages"][1], **changes, message_id=uid(774), request_id=uid(775))
            with self.assertRaises(DB_ERRORS), sql.transaction(self.db):
                sql.insert(self.db, "requests", receipt("messages", child))
                sql.insert(self.db, "messages", child)

    def test_concurrent_checkouts_and_response_loss(self):
        # Two independent connections observe the same open revision before either commits.
        if self.dsn:
            db = self.db
            schema = db.execute("SELECT current_schema()").fetchone()[0]

            def connect():
                conn = psycopg.connect(self.dsn, autocommit=True)
                conn.execute(f"SET search_path TO {schema}")
                return predecessor.SqlFixture(conn, True)
        else:
            tmp = TemporaryDirectory()
            self.addCleanup(tmp.cleanup)

            def connect():
                conn = sqlite3.connect(tmp.name + "/race.db", isolation_level=None, timeout=10)
                conn.execute("PRAGMA foreign_keys=ON")
                return predecessor.SqlFixture(conn, False)

            db = connect()
            self.addCleanup(db.conn.close)
        sql.install(db)
        sql.fill(db, at(1))
        first = DATA["transitions"][1]
        second = dict(
            first,
            actor_id=B,
            actor_fingerprint=FINGERS[B],
            authority_ref="fixture-grant-11",
            request_id=uid(990),
            claim_id=uid(991),
        )
        ready = Barrier(2, timeout=12)

        def race(row):
            client = connect()
            try:
                self.assertEqual(validate(sql.dump(client))[SCOPE].status, "open")
                ready.wait()
                try:
                    with sql.transaction(client):
                        sql.insert(client, "requests", receipt("transitions", row))
                        sql.insert(client, "transitions", row)
                except DB_ERRORS:
                    return False
                return True
            finally:
                client.conn.close()

        with ThreadPoolExecutor(2) as pool:
            outcomes = list(pool.map(race, [first, second]))
        self.assertEqual(outcomes.count(True), 1)
        winner = [first, second][outcomes.index(True)]
        loser = [first, second][outcomes.index(False)]
        recovered = Board(sql.dump(db), authority())
        self.assertEqual(recovered.state(SCOPE).claim, winner["claim_id"])
        self.assertEqual(recovered.inspect(SCOPE, verified(winner["actor_id"]), winner["request_id"]), T)
        with self.assertRaises(Unavailable):
            recovered.inspect(SCOPE, verified(loser["actor_id"]), loser["request_id"])
        self.assertFalse(recovered.may_start(SCOPE, verified(winner["actor_id"]), winner["claim_id"]))


class SQLite(Relational, unittest.TestCase):
    pass


@unittest.skipUnless(DSN, "set OUTPOST_TEST_POSTGRES for real PostgreSQL")
class PostgreSQL(Relational, unittest.TestCase):
    dsn = DSN
