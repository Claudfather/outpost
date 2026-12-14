"""Private synthetic installation evidence and scheduler. No provider jobs or grants."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Barrier, Lock
import unittest

from monitor import Installation, Job, Trigger, enroll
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

    def test_same_name_siblings_each_get_one_check(self):
        other = load("personal.fixture.json")["participants"][1]["instance_id"]
        target = replace(self.target, participant=other, installation="install-b")
        sibling = replace(self.install, target=target)
        self.assertEqual(self.setup(), "scheduled")
        self.assertEqual(self.setup(installed=sibling, approved=lambda: sibling, qualified=sibling), "scheduled")
        self.assertEqual(self.created, [self.target, target])
