"""Private synthetic installation evidence and scheduler. No provider jobs or grants."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier, Lock
from uuid import UUID, uuid4
import json
import unittest

from installed import digest, initialize, recover, reserve
from monitor import Draft, Installation, Job, RunEvidence, Trigger, enroll, handoff, intake, page_step
from personal import load


class Monitor(unittest.TestCase):
    def setUp(self):
        project = load("personal.fixture.json")
        self.target = Trigger(project["outpost_id"], project["project_id"],
                              project["participants"][0]["instance_id"], "install-a", "route-a", 300)
        self.install = Installation(self.target, "build-a", "team", "control-a")
        self.now = 1000  # Seconds on the synthetic scheduler's clock.
        self.job = Job(self.target, False, 1200, ongoing=True)
        self.jobs = {}
        self.created = []
        self.lock = Lock()

    def lookup(self, key):
        with self.lock:
            return self.jobs.get(key, ())

    def create_once(self, target):
        # Conditional create models the capability under test. The response is lost.
        with self.lock:
            if target.key not in self.jobs:
                self.created.append(target)
                self.jobs[target.key] = (replace(self.job, target=target),)
        raise TimeoutError("acknowledgement lost")

    def setup(self, **changes):
        args = dict(installed=self.install, approved=lambda: self.install, qualified=self.install,
                    lookup=self.lookup, create_once=self.create_once, now=self.now)
        return enroll(**(args | changes))

    def test_concurrent_installs_lose_ack_and_reuse_the_one_job(self):
        race = Barrier(2)

        def run(_):
            def create(target):
                race.wait(timeout=5)
                self.create_once(target)
            return self.setup(create_once=create)

        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(list(pool.map(run, range(2))), ["scheduled"] * 2)
        self.assertEqual(self.setup(), "scheduled")
        self.assertEqual(self.created, [self.target])

    def test_changed_evidence_or_missing_controls_cannot_enable_a_monitor(self):
        for field in ("package", "audience", "controls"):
            with self.subTest(field=field):
                self.assertEqual(self.setup(qualified=replace(self.install, **{field: "old"})), "on_demand")
        self.assertEqual(self.setup(qualified=None), "on_demand")
        self.assertEqual(self.setup(create_once=None), "on_demand")
        self.assertEqual(self.setup(approved=lambda: None), "hold")
        decisions = iter([self.install, None])
        self.assertEqual(self.setup(approved=lambda: next(decisions)), "hold")
        self.assertFalse(self.created)

    def test_interval_type_must_match_at_each_evidence_check(self):
        # True and 1.0 compare equal to 1 in dataclass equality.
        target = replace(self.target, interval=1)
        valid = replace(self.install, target=target)
        for interval in (True, 1.0):
            invalid = replace(valid, target=replace(target, interval=interval))
            with self.subTest(interval=interval, phase="qualification"):
                self.assertEqual(self.setup(installed=valid, approved=lambda: valid,
                                            qualified=invalid), "on_demand")
                self.assertFalse(self.created)
            for phase in range(3):
                with self.subTest(interval=interval, approval=phase):
                    decisions = iter([valid] * phase + [invalid] + [valid] * (2 - phase))
                    views = iter([(), (Job(target, False, self.now + 1),)])
                    calls = []
                    state = self.setup(installed=valid, qualified=valid, approved=lambda: next(decisions),
                                       lookup=lambda _: next(views), create_once=calls.append)
                    self.assertEqual(state, "hold")
                    # Only a change after creation allows the initial request.
                    self.assertEqual(calls, [target] if phase == 2 else [])

    def test_incomplete_target_or_ambiguous_schedule_stays_blocked(self):
        for target in (replace(self.target, participant=""), replace(self.target, interval=True),
                       replace(self.target, interval=0)):
            missing = replace(self.install, target=target)
            self.assertEqual(self.setup(installed=missing, approved=lambda: missing, qualified=missing), "hold")
        self.assertFalse(self.created)
        self.jobs[self.target.key] = (replace(self.job, paused=True),)
        self.assertEqual(self.setup(), "hold")

    def test_unknown_creation_requires_inspection_and_preserves_pause(self):
        self.assertEqual(self.setup(lookup=lambda _: None), "unknown")
        self.assertFalse(self.created)
        # The job exists even though both the acknowledgement and readback were lost.
        views = iter([(), None])
        self.assertEqual(self.setup(lookup=lambda _: next(views)), "unknown")
        self.assertEqual(self.setup(), "scheduled")
        self.jobs[self.target.key] = (Job(self.target, True, None),)
        self.assertEqual(self.setup(), "paused")
        changed = replace(self.install, package="build-b")
        update = dict(installed=changed, approved=lambda: changed)
        self.assertEqual(self.setup(**update), "on_demand")
        self.assertEqual(self.setup(**update, qualified=changed), "paused")
        self.assertEqual(self.created, [self.target])

    def test_reconcile_actual_target_and_next_run_without_overwriting(self):
        for field, other in (("outpost", "other"), ("project", "other"), ("participant", "other"),
                             ("installation", "other"), ("connection", "other"), ("interval", 600)):
            with self.subTest(field=field):
                wrong = replace(self.target, **{field: other})
                self.jobs[self.target.key] = (replace(self.job, target=wrong),)
                self.assertEqual(self.setup(), "hold")
        for jobs, expected in [((self.job, self.job), "hold"),
                               ((replace(self.job, next_run=None),), "unknown"),
                               ((replace(self.job, next_run=999),), "stale"),
                               ((replace(self.job, next_run=1500),), "hold")]:
            self.jobs[self.target.key] = jobs
            self.assertEqual(self.setup(), expected)
        self.assertFalse(self.created)

    def test_next_wake_cannot_prove_ongoing_coverage(self):
        self.jobs[self.target.key] = (Job(self.target, False, 1200),)
        self.assertEqual(self.setup(), "unknown")  # Legacy receipt, end conditions unavailable.
        for value, status in ((False, "hold"), (1, "unknown"), (True, "scheduled")):
            with self.subTest(ongoing=value):
                self.jobs[self.target.key] = (replace(self.job, ongoing=value),)
                self.assertEqual(self.setup(), status)
        self.assertFalse(self.created)

    def test_compatible_upgrade_preserves_a_custom_schedule(self):
        target = replace(self.target, interval=1800)
        before = replace(self.install, target=target)
        after = replace(before, package="build-b")
        for version in (before, after):
            self.assertEqual(self.setup(installed=version, approved=lambda: version,
                                        qualified=version), "scheduled")
        self.assertEqual(self.created, [target])
        self.assertEqual(self.lookup(target.key), (replace(self.job, target=target),))

    def test_same_name_siblings_each_get_one_check(self):
        other = load("personal.fixture.json")["participants"][1]["instance_id"]
        target = replace(self.target, participant=other, installation="install-b")
        sibling = replace(self.install, target=target)
        self.assertEqual(self.setup(), "scheduled")
        self.assertEqual(self.setup(installed=sibling, approved=lambda: sibling, qualified=sibling), "scheduled")
        self.assertEqual(self.created, [self.target, target])


class Intake(unittest.TestCase):
    """The owner and board are separate synthetic inputs. No production task writes."""

    def setUp(self):
        self.source = str(uuid4())
        self.page = str(uuid4())
        self.scope = (str(uuid4()), str(uuid4()), self.source)
        self.first = Draft(self.page, 1, "Improve our welcome guide", "", 100)
        self.current = replace(self.first, seen=160)

    def status(self, **changes):
        inputs = dict(first=self.first, current=self.current, selected={self.page},
                      complete=True, exclusive=True, allowed=True, expires=500)
        return intake(**(inputs | changes))

    def test_draft_edits_restart_the_wait_and_do_not_poison_a_sibling(self):
        edit = replace(self.first, revision=2, title="Improve our first page", seen=145)
        self.assertEqual(self.status(first=None), "waiting")
        self.assertEqual(self.status(current=edit), "waiting")
        for elapsed, expected in ((59, "waiting"), (60, "eligible"), (300, "eligible")):
            later = replace(edit, seen=edit.seen + elapsed)
            self.assertEqual(self.status(first=edit, current=later), expected)
        for change in (dict(title=" "), dict(brief="one more thing"), dict(revision=2)):
            self.assertEqual(self.status(current=replace(self.current, **change)), "waiting")
        sibling = replace(self.current, page=str(uuid4()))
        self.assertEqual(self.status(current=sibling), "hold")  # Same title, shared writer.
        self.assertEqual(self.status(allowed=False), "hold")  # Mixed brief.
        self.assertEqual(self.status(first=replace(sibling, seen=100), current=sibling,
                                     selected={sibling.page}), "eligible")

    def test_never_infer_selection_or_permission_from_the_window(self):
        for change in (dict(selected=set()), dict(exclusive=None), dict(complete=False),
                       dict(allowed=None), dict(expires=160), dict(expires=None)):
            with self.subTest(change=change):
                self.assertEqual(self.status(**change), "hold")

    def test_two_eligible_pages_each_need_their_own_binding_and_exact_questions(self):
        # Each root is a checked (message ID, revision, recipient, original digest).
        peers = [str(uuid4()), str(uuid4())]
        pages = [self.page, str(uuid4())]
        expected = [(page, str(uuid4()), [(str(uuid4()), 1, peer, digest([page, peer]))
                                         for peer in peers]) for page in pages]
        installed = ("organizer", "reviewed edition")
        for intent in expected:
            page, task, roots = intent

            receipt = RunEvidence("wake-1", installed, UUID(page).hex, task, tuple(roots))

            def score(observed, run=receipt):
                return handoff(intent, observed, installation=installed, run_id="wake-1", native_run=run)

            self.assertEqual(score(intent, None), "unknown")
            self.assertEqual(score(intent, (installed, page)), "unknown")
            self.assertEqual(score(intent, replace(receipt, run_id="")), "unknown")
            self.assertEqual(score(intent, replace(receipt, questions=tuple(roots[::-1]))), "observed")
            forged = ((roots[0][0], True, *roots[0][2:]), roots[1])
            self.assertEqual(score(intent, replace(receipt, questions=forged)), "hold")
            self.assertEqual(score(None), "unknown")
            self.assertEqual(score(intent, replace(receipt, questions=None)), "unknown")
            scan = replace(receipt, task=None, questions=())
            self.assertEqual(score((page, None, []), scan), "missed")
            self.assertEqual(score(intent, scan), "hold")
            self.assertEqual(score((page, None, [])), "hold")
            for change in (dict(installation=("organizer", "old edition")), dict(run_id="wake-2"),
                           dict(page=str(uuid4())), dict(task=str(uuid4())), dict(questions=tuple(roots[:1]))):
                self.assertEqual(score(intent, replace(receipt, **change)), "hold")
            for index, value in enumerate((str(uuid4()), 2, str(uuid4()), digest("changed"))):
                changed = list(roots[0])
                changed[index] = value
                alternate = (page, task, [tuple(changed), roots[1]])
                # Matching board rows from a different wake cannot qualify this run.
                self.assertEqual(handoff(alternate, alternate, installation=installed,
                                         run_id="wake-1", native_run=receipt), "hold")
            self.assertEqual(score((page, task, [])), "hold")
            self.assertEqual(score((page, task, roots[:1])), "hold")
            self.assertEqual(score((page, task, [roots[0]] * 2)), "hold")
            self.assertEqual(score((page, task, roots[::-1])), "observed")
            other = next(item for item in expected if item != intent)
            self.assertEqual(score(other), "hold")
            self.assertEqual(score((page, task, other[2])), "hold")

    def test_lost_ack_and_journal_restore_cannot_reopen_setup(self):
        for delayed in (True, False):
            with self.subTest(delayed=delayed):
                self.check_recovery(delayed)

    def check_recovery(self, delayed):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "trial.sqlite"
            initialize(path)
            empty = path.read_bytes()
            independent = Path(folder) / "owner.json"
            start = Barrier(2)
            page_file = Path(folder) / "page.json"
            page_file.write_text(json.dumps({"page": self.page, "task": None}))
            submissions = []

            def apply_write():
                step, task = submissions[0]
                page_file.write_text(json.dumps({"page": step[-1], "task": task}))

            def write_id(step, task):
                submissions.append((step, task))
                if not delayed:
                    apply_write()
                raise TimeoutError

            context = dict(approval="trial", expires=500, organizer="installation-a",
                           revision=1, brief=digest([self.first.title, self.first.brief]))

            def witness(step, value, create):
                if create:
                    try:
                        with independent.open("x") as saved:
                            json.dump([list(step), value], saved)
                    except FileExistsError:
                        return False
                return json.loads(independent.read_text()) == [list(step), value]

            def attempt(page):
                step = page_step(self.scope, page)
                intent = dict(task=str(uuid4()), discussion=str(uuid4()))
                start.wait(timeout=5)
                won = reserve(path, step, context, intent, "installation-a", witness)
                if won:
                    self.assertEqual(recover(path, step, context, witness), (intent, "installation-a"))
                    self.assertEqual(self.status(), "eligible")
                    with self.assertRaises(TimeoutError):
                        write_id(step, intent["task"])
                return won, intent

            with ThreadPoolExecutor(max_workers=2) as pool:
                runs = list(pool.map(attempt, (self.page, UUID(self.page).hex)))
            self.assertCountEqual([won for won, _ in runs], [True, False])
            winner, = [intent for won, intent in runs if won]
            step = page_step(self.scope, self.page)
            self.assertIsNone(recover(path, step, dict(context, revision=2), witness))
            self.assertEqual(recover(path, step, context, witness), (winner, "installation-a"))
            # The only winner dispatched one write. The provider has not applied it yet.
            stored = path.read_bytes()
            path.write_bytes(empty)
            other = dict(task=str(uuid4()), discussion=str(uuid4()))
            self.assertIsNone(reserve(path, step, context, other, "installation-a", witness))
            self.assertIsNone(recover(path, step, context, witness))
            path.write_bytes(stored)
            self.assertIs(reserve(path, step, context, other, "installation-a", witness), False)
            # Recover in a fresh reader. The submission is never a board read.
            questions = []

            def resume():
                saved, _ = recover(path, step, context, witness)
                row = json.loads(page_file.read_text())
                if row == {"page": self.page, "task": saved["task"]}:
                    questions.append(saved["task"])

            if delayed:
                resume()
                self.assertEqual(questions, [])
                page_file.write_text(json.dumps({"page": self.page, "task": str(uuid4())}))
                resume()
                self.assertEqual(questions, [])
                apply_write()
            resume()
            self.assertEqual(questions, [winner["task"]])
            self.assertEqual(submissions, [(step, winner["task"])])
