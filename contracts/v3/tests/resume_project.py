"""Offline replay of an approved discussion. No native connection or content classifier."""

from dataclasses import dataclass
from typing import NamedTuple

from installed import recover, reserve


class Comment(NamedTuple):
    minute: int  # Server time relative to the start of the trial.
    id: str
    thread: str
    text: str
    root: bool = False
    # A reviewer compares the actual contents with the brief, never a status in the prose.
    outcome: str | None = None


@dataclass(frozen=True)
class Receipt:
    run: str
    actor: str
    installation: str
    visit: int
    written: Comment
    observed: Comment


@dataclass(frozen=True)
class Visit:
    minute: int
    opening: str
    comments: tuple[Comment, ...] = ()
    allowed: bool = True
    complete: bool = True
    pages: int = 1
    remaining: int = 10


def decision(card, visit, receipt=None, *, final_read=False):
    """One ordinary visit with synthetic, independently captured inputs."""
    reads = visit.pages if final_read else 2 * visit.pages
    if (card["mode"] != "post" or not visit.allowed or not visit.complete
            or visit.opening != card["opening_sha256"] or not 0 <= visit.minute < 285
            or visit.remaining < reads + 1):
        return "hold"
    # Budget the first scan, pre-send scan and one readback.
    outcomes = {c.outcome for c in visit.comments if c.outcome}
    if outcomes:
        return "quiet" if len(outcomes) == 1 else "conflict"
    if not visit.comments:
        return "open"
    first = opening(visit)
    if not first:
        return "hold"
    if visit.minute >= first.minute + 60:
        return "finish"
    if (receipt and receipt.visit < visit.minute and receipt.written == receipt.observed == first
            and (receipt.run, receipt.actor, receipt.installation) ==
            (card["run"], card["actor"], card["installation"])):
        return "finish"
    return "contribute"


def opening(visit):
    return min((c for c in visit.comments if c.root), key=lambda c: (c.minute, c.id), default=None)


def attempt(path, witness, card, previous, before, after, intent, receipt=None):
    """Return send eligibility only. Independent prior receipts are never regenerated."""
    action = decision(card, before, receipt)
    if action in ("quiet", "conflict", "hold") or len(previous) >= 3:
        return False
    if (intent.outcome and action != "finish") or (len(previous) == 2 and not intent.outcome):
        return False
    if (action == "open") != intent.root:
        return False
    if not intent.root and intent.thread != opening(before).thread:
        return False
    actor = card["actor"]
    prefix = (card["run"], card["project"], actor)
    for index, saved in enumerate(previous, 1):
        if recover(path, (*prefix, index), card, witness) != (saved, actor):
            return False
    key = (*prefix, len(previous) + 1)
    data = dict(target=intent.thread, text=intent.text, observed=list(map(list, before.comments)))
    if reserve(path, key, card, data, actor, witness) is not True:
        return False
    return (recover(path, key, card, witness) == (data, actor)
            and decision(card, after, receipt, final_read=True) == action
            and before.comments == after.comments)


def readback(intended, saved):
    return "recorded" if saved and saved == intended else "uncertain"
