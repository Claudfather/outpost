"""Offline #4 reference for one recurring interval. No scheduler or network access."""

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class Trigger:
    outpost: str
    project: str
    participant: str
    installation: str
    connection: str
    interval: int  # Seconds

    @property
    def key(self):
        # Reinstalling, changing the cadence or switching writers cannot make a second job.
        return self.outpost, self.project, self.participant


@dataclass(frozen=True)
class Installation:
    target: Trigger
    package: str
    audience: str
    controls: str


@dataclass(frozen=True)
class Job:
    target: Trigger
    paused: bool
    next_run: int | None
    # Native readback confirms the approved interval repeats until paused.
    # A one-off, dated trial or run cap is False. Missing evidence stays unknown.
    ongoing: bool | None = None


def enroll(installed, approved, qualified, lookup, create_once, now):
    """Compare independently checked inputs. Return setup status only.

    approved() supplies current permission or None. qualified is the exact setup
    that passed scope and recovery trials, or None. lookup returns all native
    jobs for one binding, () for confirmed absence, None for incomplete evidence.
    create_once must conditionally create by binding under current approval,
    including after an uncertain response. Use None when unavailable.
    """
    def matches(snapshot):
        # Dataclass equality alone treats True and 1.0 as one second.
        return (isinstance(snapshot, Installation) and type(snapshot.target.interval) is int
                and snapshot == installed)

    if installed is None or not matches(approved()):
        return "hold"
    target = installed.target
    fields = (*target.key, target.installation, target.connection, installed.package,
              installed.audience, installed.controls)
    if (not all(isinstance(field, str) and field.strip() for field in fields)
            or type(target.interval) is not int or target.interval <= 0):
        return "hold"
    if not matches(qualified) or create_once is None:
        return "on_demand"

    jobs = lookup(target.key)
    if jobs == ():
        if not matches(approved()):
            return "hold"
        try:
            create_once(target)
        except TimeoutError:
            pass  # Inspect even if the provider never returned the job ID.
        jobs = lookup(target.key)
    if not matches(approved()):
        return "hold"
    if not jobs:
        return "unknown"
    if len(jobs) != 1 or jobs[0].target != target or type(jobs[0].target.interval) is not int:
        return "hold"
    job, = jobs
    if job.paused is True:
        return "paused" if job.next_run is None else "hold"
    if job.paused is not False or type(job.next_run) is not int:
        return "unknown"
    if job.next_run < now:
        return "stale"
    if job.next_run > now + target.interval:
        return "hold"
    if type(job.ongoing) is not bool:
        return "unknown"
    if not job.ongoing:
        return "hold"
    return "scheduled"


def page_step(scope, page):
    """Every spelling of a physical page competes before a logical ID exists."""
    outpost, project, source = scope
    return ("setup", *(str(UUID(value)) for value in (outpost, project, source, page)))


@dataclass(frozen=True)
class Draft:
    page: str
    revision: int
    title: str
    brief: str
    seen: int


def intake(first, current, *, selected, complete, exclusive, allowed, expires):
    """Assess two authorized reads, never infer a grant from board content.

    selected is independently established by the owner's selection rule. A
    complete inventory and proven exclusion are separate prerequisites.
    """
    if (complete is not True or exclusive is not True or allowed is not True
            or not selected or UUID(current.page) not in {UUID(p) for p in selected}
            or type(expires) is not int or current.seen >= expires):
        return "hold"
    if first is None or not current.title.strip() or current.seen - first.seen < 60:
        return "waiting"
    if (UUID(first.page) != UUID(current.page) or first.revision != current.revision
            or first.title != current.title or first.brief != current.brief):
        return "waiting"
    return "eligible"


def regular_check(check_inbox, drafts):
    """Simulate one authorized inbox pass with separately scoped setup checks."""
    inbox = check_inbox()
    return inbox, [intake(**draft) for draft in drafts]


@dataclass(frozen=True)
class RunEvidence:
    """Native history for one wake, independent of the current board rows."""

    run_id: str
    installation: tuple[str, str]  # Instance and installed edition
    page: str
    task: str | None
    questions: tuple | None  # None means unavailable. An empty tuple confirms no questions.


def handoff(expected, observed, *, installation, run_id, native_run):
    """Credit only the selected wake for its exact board effects."""
    if observed is None or not isinstance(native_run, RunEvidence) or native_run.questions is None:
        return "unknown"
    page, task, questions = expected
    actual, binding, roots = observed
    if not run_id or not native_run.run_id or not installation or not all(installation):
        return "unknown"
    if (native_run.run_id != run_id
            or native_run.installation != installation
            or UUID(actual) != UUID(page) or UUID(native_run.page) != UUID(page)):
        return "hold"
    if roots is None:
        return "unknown"
    if binding is None and not roots and native_run.task is None and not native_run.questions:
        return "missed"
    if (not task or binding != task or native_run.task != task or not questions
            or any(len(q) != 4 or type(q[1]) is not int or q[1] <= 0
                   for rows in (questions, roots, native_run.questions) for q in rows)
            or len({q[0] for q in questions}) != len(questions)
            or len({q[2] for q in questions}) != len(questions)
            or sorted(roots) != sorted(questions)
            or sorted(native_run.questions) != sorted(questions)):
        return "hold"
    return "observed"


def inventory(source, baseline, candidates, rows, *, complete, limit):
    """Check physical coverage before sending any bound rows to the v3 probe.

    Saved maps are independently known page -> confirmed task ID or None.
    Candidates include pages already initialized within this setup window.
    """
    if complete is not True or type(limit) is not int or limit not in (1, 2) or len(candidates) > limit:
        return False
    expected = {UUID(page): task for saved in (baseline, candidates) for page, task in saved.items()}
    if len(expected) != len(baseline) + len(candidates):
        return False
    bindings = [task for task in expected.values() if task is not None]
    if len(set(bindings)) != len(bindings):
        return False
    source_id = UUID(source)
    for parent, page, task, linked in rows:
        key = UUID(page)
        if (UUID(parent) != source_id or key not in expected or expected.pop(key) != task
                or (task is None and linked is not False)):
            return False
    return not expected
