"""Offline #4 reference for one recurring interval. No scheduler or network access."""

from dataclasses import dataclass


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
    if installed is None or approved() != installed:
        return "hold"
    target = installed.target
    fields = (*target.key, target.installation, target.connection, installed.package,
              installed.audience, installed.controls)
    if (not all(isinstance(field, str) and field.strip() for field in fields)
            or type(target.interval) is not int or target.interval <= 0):
        return "hold"
    if qualified != installed or create_once is None:
        return "on_demand"

    jobs = lookup(target.key)
    if jobs == ():
        if approved() != installed:
            return "hold"
        try:
            create_once(target)
        except TimeoutError:
            pass  # Inspect even if the provider never returned the job ID.
        jobs = lookup(target.key)
    if approved() != installed:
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
