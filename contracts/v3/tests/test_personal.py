from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from jsonschema import ValidationError

from personal import KEYS, OPERATIONS, RECORDS, assess, load, normalized, statement, validate
from admission import Board, Unavailable
from fixtures import DATA, SCOPE, authority, uid
from model import validate as validate_v2
from test_pairing_witness import Client, keygen, wire


class Personal(unittest.TestCase):
    def setUp(self):
        self.doc = load("personal.fixture.json")
        self.unknown, self.history, self.question, self.reply = self.doc["messages"]
        self.a, self.b = [p["instance_id"] for p in self.doc["participants"]]
        self.scope = self.doc["outpost_id"], self.doc["project_id"]
        self.policy = {
            (*self.scope, self.a, "question"): ("declared", None),
            (*self.scope, self.a, "note"): ("verified", "receipt-source"),
            (*self.scope, self.b, "reply"): ("signed", "fixture-key"),
            (*self.scope, self.a, "receive"): True,
            (*self.scope, self.b, "receive"): True,
        }

    def test_operations_are_discussion_only(self):
        for schema in (RECORDS, OPERATIONS):
            schema.check_schema(schema.schema)
        scope = {k: v for k, v in self.doc.items() if k not in KEYS}
        for op, record in (("discuss", self.question), ("report_pickup", self.doc["observations"][0])):
            intent = dict(scope, op=op, record=record)
            OPERATIONS.validate(intent)
            for invalid in (dict(intent, op="claim"), dict(intent, grant="owner"),
                            dict(intent, record=dict(record, actor_fingerprint="self"))):
                with self.assertRaises(ValidationError):
                    OPERATIONS.validate(invalid)
        with self.assertRaises(ValidationError):
            validate_v2(self.doc)
        for field in ("contract_major", "contract_minor", "projection_revision"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate(dict(self.doc, **{field: 4}))

    def test_no_submission_or_pickup_can_grant_or_change_task_state(self):
        validate(self.doc)
        board = Board(DATA, authority())
        before = deepcopy(board.records)
        self.assertEqual(SCOPE, (*self.scope, self.doc["tasks"][0]["task_id"]))
        for message in self.doc["messages"]:
            for evidence in ("writer", "evidence_ref", "attribution"):
                with self.subTest(evidence=evidence), self.assertRaises(Unavailable):
                    board.grant(SCOPE, (message["sender_id"], message[evidence]))
        self.assertEqual(before, board.records)
        self.doc["observations"][0]["kind"] = "picked_up"
        with self.assertRaises(ValueError):
            validate(self.doc)

    def test_scope_identity_and_historical_evidence(self):
        # The verified receipt is supplied independently, never reconstructed on import.
        prior = statement(self.doc, self.history)

        def inspect(binding, payload):
            return binding == "receipt-source" and prior == payload

        self.assertEqual(list(assess(self.doc, self.policy, inspect).values()),
                         ["hold", "verified", "declared", "hold"])
        self.doc["participants"][0]["display_name"] = "New label"
        self.doc["messages"].reverse()
        self.assertEqual(normalized(self.doc)["messages"], load("personal.fixture.json")["messages"])
        self.history["body"] = "Rewritten note"
        self.assertEqual(assess(self.doc, self.policy, inspect)[self.history["message_id"]], "hold")
        self.policy[*self.scope, self.a, "question"] = ("verified", "receipt-source")
        self.assertEqual(set(assess(self.doc, self.policy, inspect).values()), {"hold"})
        self.assertEqual(self.question["attribution"], "declared")

    def test_proof_binds_the_canonical_message_and_both_scopes(self):
        with TemporaryDirectory() as folder:
            directory = Path(folder)
            signer = Client(directory, "reply")
            signature = directory / "signature"
            signature.write_bytes(signer.sign(statement(self.doc, self.reply)))
            allowed = directory / "allowed"
            allowed.write_text(" ".join([self.b, *signer.public]) + "\n")

            def check(binding, payload):
                return binding == signer.fingerprint and keygen(
                    "-Y", "verify", "-I", self.b, "-n", "outpost-test", "-f", str(allowed),
                    "-s", str(signature), data=wire(payload), check=False
                ).returncode == 0

            rule = (*self.scope, self.b, "reply")
            self.policy[rule] = ("signed", signer.fingerprint)
            mid = self.reply["message_id"]
            self.assertEqual(assess(self.doc, self.policy, check)[mid], "signed")
            for field in self.reply.keys() - {"writer"}:
                changed = dict(self.reply, **{field: "altered"})
                with self.subTest(field=field):
                    self.assertFalse(check(signer.fingerprint, statement(self.doc, changed)))
            for field in ("outpost_id", "project_id"):
                self.assertFalse(check(signer.fingerprint, statement(dict(self.doc, **{field: uid(99)}), self.reply)))
            self.reply["writer"] = "another-writer"
            self.assertEqual(assess(self.doc, self.policy, check)[mid], "signed")
            self.policy[rule] = ("signed", "replaced")
            self.assertEqual(assess(self.doc, self.policy, check)[mid], "hold")
            self.reply.update(attribution="declared", evidence_ref=None)
            self.assertEqual(assess(self.doc, self.policy, check)[mid], "hold")
            self.assertEqual(set(assess(self.doc, {}, check).values()), {"hold"})

    def test_duplicate_ids_and_inconsistent_edges(self):
        for table in KEYS:
            duplicate = deepcopy(self.doc)
            duplicate[table].append(duplicate[table][0])
            with self.subTest(table=table), self.assertRaises(ValueError):
                validate(duplicate)
        self.doc["tasks"].append(dict(task_id=uid(51), title="Different task"))
        self.doc["participants"].append(dict(self.doc["participants"][0], instance_id=uid(12)))
        for change in (dict(task_id=uid(51)), dict(recipient_id=uid(12)), dict(parent_revision=2),
                       dict(thread_id=uid(88)), dict(evidence_ref=None), dict(parent_id=uid(311))):
            bad = deepcopy(self.doc)
            bad["messages"][-1].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate(bad)
        self.doc["observations"][0]["reporter_id"] = self.a
        with self.assertRaises(ValueError):
            validate(self.doc)

    def test_profile_is_neither_authority_nor_private_storage(self):
        for changes in (dict(verified=True), dict(account_label="person@example.invalid"),
                        dict(login_email="private"), dict(grants=["claim"]), dict(last_verified_check="now")):
            data = deepcopy(self.doc)
            data["participants"][0].update(changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                validate(data)

    def test_common_snapshot_and_assessments_survive_store_changes(self):
        from personal_sql import roundtrip
        from workspace_setup_probe import encode, restore

        # An independent witness for this synthetic test, outside the restored rows.
        receipts = {"fixture-key": statement(self.doc, self.reply),
                    "receipt-source": statement(self.doc, self.history)}

        def check(binding, payload):
            return receipts.get(binding) == payload

        expected = assess(self.doc, self.policy, check)
        restored = restore(*encode(roundtrip(self.doc)))
        self.assertEqual(restored, normalized(self.doc))
        self.assertEqual(assess(restored, self.policy, check), expected)
        restored["messages"][-1]["body"] = "Edited"
        self.assertEqual(assess(restored, self.policy, check)[self.reply["message_id"]], "hold")
