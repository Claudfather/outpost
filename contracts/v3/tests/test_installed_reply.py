"""Launch the installed helper against an independent synthetic owner and journal."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
import unittest
from uuid import uuid4
from zipfile import ZipFile

from installed import initialize
from personal import EDITION, OPERATIONS, SCOPE, digest, load, validate
from scripts import package_skill


def provision(root):
    """Synthetic launcher, separate from the package. No live authority or board."""
    data = load("personal.fixture.json")
    question, original = data["messages"][2:4]
    reply = dict(original, attribution="declared", writer=None, evidence_ref=None)
    validate(dict(data, messages=[question, reply], observations=[]))
    scope = {k: data[k] for k in SCOPE}
    edition = {k: data[k] for k in EDITION}
    OPERATIONS.validate({**scope, **edition, "op": "discuss", "record": reply})
    recipient = question["recipient_id"]
    binding = digest([scope, edition, recipient, "installation-A", "writer-A", "audience-A"])
    request = dict(scope, recipient_id=recipient, message_id=question["message_id"],
                   revision=question["revision"], question_sha256=digest(question),
                   reply_id=reply["message_id"], reply_sha256=digest(reply))
    step = (*scope.values(), recipient, request["message_id"], request["revision"], "answer")
    owner, journal = stores(root)
    approve(owner, step, binding, request)
    return owner, journal, binding, dict(request, op="reserve")


def stores(root):
    owner = root / "owner" / "approvals.sqlite"
    journal = root / "assistant" / "pending.sqlite"
    owner.parent.mkdir()
    journal.parent.mkdir()
    initialize(journal)
    with closing(sqlite3.connect(owner)) as db, db:
        db.execute("""CREATE TABLE approvals (
            step TEXT PRIMARY KEY, binding TEXT NOT NULL, request TEXT NOT NULL,
            expires INTEGER NOT NULL, pin TEXT NOT NULL)""")
    return owner, journal


def approve(owner, step, binding, request, *, deadline=None):
    expires = int(time.time()) + 300
    if deadline is not None:
        expires = min(expires, deadline)
    with closing(sqlite3.connect(owner)) as db, db:
        db.execute("INSERT INTO approvals VALUES (?, ?, ?, ?, 'ready')",
                   (json.dumps(step), binding, digest(request), expires))


def launch(root, owner, journal, binding):
    return [sys.executable, "-I", "-B", str(root / "skills/outpost/scripts"),
            "--owner", str(owner), "--journal", str(journal), "--binding", binding]


def unpack(root, archive_bytes):
    with ZipFile(BytesIO(archive_bytes)) as archive:
        archive.extractall(root)


class InstalledHelper(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.package = package_skill.build()

    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        unpack(self.root, self.package)

    def run_cli(self, request=None, command=None):
        request = self.request if request is None else request
        result = subprocess.run(command or self.command, cwd=self.root,
                                input=request if isinstance(request, str) else json.dumps(request),
                                capture_output=True, text=True, timeout=12)
        self.assertEqual(result.stderr, "")
        status = json.loads(result.stdout)["status"]
        self.assertEqual(result.stdout, json.dumps({"status": status}) + "\n")
        self.assertEqual(result.returncode, int(status in ("hold", "denied")))
        return status

    def inspect(self, request=None):
        return self.run_cli(dict(self.request if request is None else request, op="inspect"))

    def assert_expired(self, request):
        with closing(sqlite3.connect(self.owner)) as db, db:
            db.execute("UPDATE approvals SET expires = 0")
        self.assertEqual(self.inspect(request), "denied")
        self.assertEqual(self.run_cli(request), "denied")


class InstalledReply(InstalledHelper):
    def setUp(self):
        super().setUp()
        self.owner, self.journal, self.binding, self.request = provision(self.root)
        self.command = launch(self.root, self.owner, self.journal, self.binding)

    def test_lost_response_and_concurrent_wakes_leave_one_pending_reply(self):
        self.assertEqual(self.inspect(), "hold")
        with ThreadPoolExecutor(4) as pool:
            results = list(pool.map(lambda _: self.run_cli(), range(4)))
        self.assertCountEqual(results, ["reserved", "pending", "pending", "pending"])
        self.assertEqual(self.inspect(), "pending")
        self.assertEqual(self.run_cli(), "pending")
        with closing(sqlite3.connect(self.journal)) as db:
            row, = db.execute("SELECT intent FROM replies").fetchall()
            self.assertIn(self.request["reply_id"], row[0])
            self.assertNotIn("Thursday", row[0])

    def test_restore_assistant_folder_cannot_consume_owner_approval_again(self):
        snapshot = self.root / "before"
        shutil.copytree(self.journal.parent, snapshot)
        self.assertEqual(self.run_cli(), "reserved")
        self.journal.parent.rename(self.root / "after")
        snapshot.rename(self.journal.parent)
        self.assertEqual(self.run_cli(), "hold")
        self.assertEqual(self.inspect(), "hold")
        with closing(sqlite3.connect(self.journal)) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM replies").fetchone()[0], 0)

    def test_independent_journals_cannot_both_consume_one_step(self):
        second = self.root / "other" / "pending.sqlite"
        second.parent.mkdir()
        initialize(second)
        commands = [self.command, launch(self.root, self.owner, second, self.binding)]
        with ThreadPoolExecutor(2) as pool:
            outcomes = list(pool.map(lambda args: self.run_cli(command=args), commands))
        self.assertCountEqual(outcomes, ["reserved", "hold"])

    def test_wrong_scope_or_unapproved_input_cannot_reserve_or_read(self):
        for field in ("outpost_id", "project_id", "recipient_id", "message_id", "reply_id"):
            self.assertEqual(self.run_cli(dict(self.request, **{field: "00000000-0000-4000-8000-00000000abcd"})),
                             "denied")
        self.assertEqual(self.run_cli(dict(self.request, project_id="x" * 36)), "denied")
        for change in ({"op": "claim"}, {"op": "report_pickup"}, {"revision": True}, {"revision": 2},
                       {"reply_sha256": "a" * 64}, {"question_sha256": "b" * 64},
                       {"body": "private data"}, {"owner": str(self.owner)}, {"path": "outside"}):
            self.assertEqual(self.run_cli(self.request | change), "denied")
        self.assertEqual(self.run_cli(command=[*self.command[:-1], "a" * 64]), "denied")
        self.assertEqual(self.run_cli('{"op":"reserve","op":"inspect"}'), "denied")
        self.assertEqual(self.run_cli("x" * 10000), "denied")
        self.assertEqual(self.run_cli(), "reserved")
        self.assert_expired(self.request)

    def test_incomplete_control_or_changed_journal_holds(self):
        self.assertEqual(self.run_cli(), "reserved")
        with closing(sqlite3.connect(self.journal)) as db, db:
            db.execute("UPDATE replies SET intent = 'changed'")
        self.assertEqual(self.inspect(), "hold")
        self.assertEqual(self.run_cli(), "hold")
        self.journal.unlink()
        self.assertEqual(self.run_cli(), "hold")
        self.assertFalse(self.journal.exists())
        self.owner.unlink()
        self.assertEqual(self.run_cli(), "hold")
        self.assertFalse(self.owner.exists())

    def test_missing_or_revoked_approval_blocks_before_journal_access(self):
        self.journal.unlink()
        with closing(sqlite3.connect(self.owner)) as db, db:
            db.execute("DELETE FROM approvals")
        self.assertEqual(self.run_cli(), "denied")
        self.assertFalse(self.journal.exists())

    def test_reject_linked_files_and_overlapping_restore_roots(self):
        for file in (self.owner, self.journal):
            original = file.rename(file.with_suffix(".original"))
            file.symlink_to(original)
            self.assertEqual(self.run_cli(), "hold")
            file.unlink()
            file.hardlink_to(original)
            self.assertEqual(self.run_cli(), "hold")
            file.unlink()
            original.rename(file)
        nested = self.journal.parent / "control" / "approvals.sqlite"
        nested.parent.mkdir()
        shutil.copyfile(self.owner, nested)
        self.assertEqual(self.run_cli(command=launch(self.root, nested, self.journal, self.binding)), "hold")
        self.assertEqual(self.run_cli(), "reserved")

    def test_replacing_only_the_owner_with_an_earlier_copy_cannot_rearm_a_saved_reply(self):
        snapshot = self.root / "earlier"
        shutil.copyfile(self.owner, snapshot)
        self.assertEqual(self.run_cli(), "reserved")
        shutil.copyfile(snapshot, self.owner)
        self.assertEqual(self.run_cli(), "hold")
        self.assertEqual(self.inspect(), "hold")


def instant(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


class InstalledOrganizer(InstalledHelper):
    def setUp(self):
        super().setUp()
        self.owner, self.journal = stores(self.root)
        self.data = load("personal.fixture.json")
        self.question, self.answer = self.data["messages"][2:4]
        start = int(time.time()) - 60
        self.deadline = start + 180
        self.question["submitted_at"] = instant(start)
        self.answer["submitted_at"] = instant(start + 10)
        self.note_time = instant(start + 30)
        self.data.update(messages=[], observations=[])
        self.data["participants"].append(dict(self.data["participants"][1], instance_id=str(uuid4())))
        organizer, *self.peers = [p["instance_id"] for p in self.data["participants"]]
        self.task = self.data["tasks"][0]
        self.scope = {k: self.data[k] for k in SCOPE}
        self.binding = digest([self.scope, {k: self.data[k] for k in EDITION}, organizer,
                               "installation-B", "writer-B", "audience-B"])
        self.discussion = str(uuid4())
        self.command = [*launch(self.root, self.owner, self.journal, self.binding),
                        "--discussion", self.discussion]

    def proposal(self, task, peer, answers=()):
        # Synthetic owner picks the plan and supplies the exact approved evidence.
        purpose = "note" if answers else "question"
        mid = str(uuid4())
        root = dict(self.question, task_id=task["task_id"], recipient_id=peer, message_id=mid,
                    thread_id=mid, purpose=purpose, writer=None)
        if answers:
            root.update(body="Both sources agree.", submitted_at=self.note_time)
        else:
            root["body"] = "Check the launch day?" if peer == self.peers[0] else "Can we publish Thursday?"
        validate(dict(self.data, messages=[*self.data["messages"], root]))
        OPERATIONS.validate({**self.scope, **{k: self.data[k] for k in EDITION},
                             "op": "discuss", "record": root})
        context = [self.discussion, task, self.peers, instant(self.deadline), answers]
        request = dict(self.scope, task_id=task["task_id"], recipient_id=peer, purpose=purpose,
                       revision=1, message_id=mid, context_sha256=digest(context), message_sha256=digest(root))
        step = (*self.scope.values(), task["task_id"], self.discussion, purpose)
        if not answers:
            step += (peer,)
        approve(self.owner, step, self.binding, request, deadline=None if answers else self.deadline)
        return dict(request, op="reserve"), root

    def race(self, request):
        other = dict(request, message_id=str(uuid4()), message_sha256=digest("different draft"))
        if request["purpose"] == "note":
            other["recipient_id"] = self.peers[1]
        with ThreadPoolExecutor(4) as pool:
            results = list(pool.map(self.run_cli, [request, other, request, request]))
        self.assertEqual(results[1], "denied")
        self.assertCountEqual(results, ["reserved", "pending", "pending", "denied"])
        self.assertEqual(self.inspect(request), "pending")
        self.assertEqual(self.run_cli(request), "pending")

    def questions_and_answers(self, task, *, race=False):
        answers = []
        for peer in self.peers:
            request, root = self.proposal(task, peer)
            if race:
                self.race(request)
            else:
                self.assertEqual(self.run_cli(request), "reserved")
            answer = dict(self.answer, task_id=task["task_id"], sender_id=peer, message_id=str(uuid4()),
                          thread_id=root["message_id"], parent_id=root["message_id"],
                          attribution="declared", evidence_ref=None)
            self.data["messages"].extend([root, answer])
            answers.append(answer)
        return answers

    def test_two_tasks_with_the_same_title_one_question_per_peer_and_one_summary_per_task(self):
        self.data["tasks"].append(dict(self.task, task_id=str(uuid4())))
        for task in self.data["tasks"]:
            answers = self.questions_and_answers(task, race=True)
            request, note = self.proposal(task, self.peers[0], answers)
            self.assertEqual(self.run_cli(dict(request, context_sha256=digest(answers[:1]))), "denied")
            self.race(request)
            self.data["messages"].append(note)
        validate(self.data)
        with closing(sqlite3.connect(self.journal)) as db:
            saved = db.execute("SELECT step, intent FROM replies").fetchall()
            self.assertCountEqual([json.loads(step)[4] for step, _ in saved], ["question"] * 4 + ["note"] * 2)
            for message in self.data["messages"]:
                self.assertNotIn(message["body"], str(saved))

    def test_deadline_and_late_answer_share_one_final_note_after_lost_ack(self):
        answers = self.questions_and_answers(self.task)
        answers[1]["submitted_at"] = instant(self.deadline + 1)
        self.note_time = instant(self.deadline)
        partial, _ = self.proposal(self.task, self.peers[0], answers[:1])
        # Two deadline wakes lose the response. Only the original reservation survives.
        with ThreadPoolExecutor(2) as pool:
            self.assertCountEqual(pool.map(self.run_cli, (partial, partial)), ["reserved", "pending"])
        self.assertEqual(self.inspect(partial), "pending")
        with closing(sqlite3.connect(self.owner)) as db, db:
            db.execute("DELETE FROM approvals")
        self.note_time = instant(self.deadline + 2)
        late, _ = self.proposal(self.task, self.peers[1], answers)
        self.assertEqual(self.run_cli(late), "hold")

    def test_replaced_owner_approval_cannot_reopen_question_or_retarget_summary(self):
        answers = self.questions_and_answers(self.task)
        note, _ = self.proposal(self.task, self.peers[0], answers)
        self.assertEqual(self.run_cli(note), "reserved")
        with closing(sqlite3.connect(self.owner)) as db, db:
            db.execute("DELETE FROM approvals")
        replacement, _ = self.proposal(self.task, self.peers[0])
        redirected, _ = self.proposal(self.task, self.peers[1], answers)
        for attempt in (replacement, redirected):
            self.assertEqual(self.run_cli(attempt), "hold")

    def test_changed_plan_wrong_mode_unselected_or_expired_cannot_consume(self):
        request, _ = self.proposal(self.task, self.peers[0])
        self.assertEqual(self.run_cli(request, self.command[:-2]), "denied")
        for other in (str(uuid4()), "x" * 36):
            self.assertEqual(self.run_cli(request, [*self.command[:-1], other]), "denied")
        for change in ({"task_id": str(uuid4())}, {"recipient_id": str(uuid4())},
                       {"message_id": str(uuid4())}, {"message_sha256": digest("edited")},
                       {"context_sha256": digest("changed brief")}, {"revision": 2}, {"revision": True},
                       {"purpose": "note"}, {"op": "claim"}, {"discussion": self.discussion}):
            self.assertEqual(self.run_cli(request | change), "denied")
        self.assertEqual(self.inspect(request), "hold")
        self.assertEqual(self.run_cli(request), "reserved")
        self.assert_expired(request)

    def test_lost_journal_cannot_repeat_the_question(self):
        question, _ = self.proposal(self.task, self.peers[0])
        self.assertEqual(self.run_cli(question), "reserved")
        self.journal.unlink()
        initialize(self.journal)
        self.assertEqual(self.run_cli(question), "hold")

    def test_retry_between_owner_pin_and_journal_commit_waits_for_original(self):
        request, _ = self.proposal(self.task, self.peers[0])
        self.assertEqual(self.run_cli(request), "reserved")
        with ThreadPoolExecutor(1) as pool, closing(sqlite3.connect(self.journal)) as db:
            # Restage the exact row with its owner pin visible but the INSERT still uncommitted.
            row = db.execute("SELECT step, intent FROM replies").fetchone()
            with db:
                db.execute("DELETE FROM replies")
            with db:
                db.execute("INSERT INTO replies VALUES (?, ?)", row)
                self.assertEqual(self.inspect(request), "hold")
                retry = pool.submit(self.run_cli, request)
                with self.assertRaises(TimeoutError):
                    retry.result(timeout=0.5)
            self.assertEqual(retry.result(timeout=10), "pending")

    def test_expiry_before_first_scan_leaves_no_reservation(self):
        self.deadline = int(time.time())
        question, _ = self.proposal(self.task, self.peers[0])
        self.assertEqual(self.run_cli(question), "denied")
        with closing(sqlite3.connect(self.journal)) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM replies").fetchone()[0], 0)
