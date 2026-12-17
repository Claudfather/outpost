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
            or visit.remaining < reads + 1
            or len({c.id for c in visit.comments}) != len(visit.comments)):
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


def observe(path, witness, card, visit):
    """Append a witnessed scan even on quiet visits. A missing copy cannot reset the sequence."""
    actor = card["actor"]
    prefix = (card["run"], card["project"], actor, "scan")
    observed = list(map(list, visit.comments))
    index = 1
    while recorded := recover(path, (*prefix, index), card, witness):
        history, writer = recorded
        if writer != actor or any(item not in observed for item in history):
            return False
        index += 1
    # Concurrent readers can corroborate an identical scan. Only the separate
    # send reservation below requires an exclusive fresh winner.
    key = (*prefix, index)
    stored = reserve(path, key, card, observed, actor, witness)
    return stored is not None and recover(path, key, card, witness) == (observed, actor)


def attempt(path, witness, card, previous, before, after, intent, receipt, simulate):
    """Return whether a synthetic send was attempted, independently of its disposition."""
    action = decision(card, before, receipt)
    if action == "hold":
        return False
    actor = card["actor"]
    prefix = (card["run"], card["project"], actor)
    can_advance = True
    for index, saved in enumerate(previous, 1):
        key = (*prefix, index)
        if recover(path, key, card, witness) != (saved, actor):
            return False
        proof = recover(path, (*key, "readback"), saved, witness)
        if not proof or proof[1] != actor or proof[0]["status"] != "recorded":
            # A fresh scan can witness history, never repair a missing disposition.
            can_advance = False
            continue
        if saved["visit"] >= before.minute:
            can_advance = False
        history = [*saved["observed"], proof[0]["comment"]]
        if any(Comment(*item) not in before.comments for item in history):
            return False
    if not observe(path, witness, card, before) or not can_advance:
        return False
    if action in ("quiet", "conflict") or intent is None or len(previous) >= 3:
        return False
    if (intent.outcome and action != "finish") or (len(previous) == 2 and not intent.outcome):
        return False
    if (action == "open") != intent.root:
        return False
    if not intent.root and intent.thread != opening(before).thread:
        return False
    key = (*prefix, len(previous) + 1)
    data = dict(target=intent.thread, text=intent.text, root=intent.root, visit=before.minute,
                observed=list(map(list, before.comments)))
    if reserve(path, key, card, data, actor, witness) is not True:
        return False
    if recover(path, key, card, witness) != (data, actor):
        return False
    current = decision(card, after, receipt, final_read=True)
    if (current == "hold" or not observe(path, witness, card, after)
            or current != action or before.comments != after.comments):
        return False
    # Only this fresh reservation winner can bind the first disposition. A crash
    # here leaves a spent slot with no evidence and no path to repair it.
    written, observed = simulate(intent)
    confirmed = written == observed == intent
    proof = dict(status="recorded" if confirmed else "uncertain",
                 comment=list(observed) if observed else None)
    reserve(path, (*key, "readback"), data, proof, actor, witness)
    return True
