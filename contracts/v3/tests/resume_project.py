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
    # If either store has lost a scan, at least one side refuses this append.
    key = (*prefix, index)
    return (reserve(path, key, card, observed, actor, witness) is True
            and recover(path, key, card, witness) == (observed, actor))


def attempt(path, witness, card, previous, before, after, intent=None, receipt=None):
    """Return send eligibility only. Independent prior receipts are never regenerated."""
    action = decision(card, before, receipt)
    if action == "hold" or not observe(path, witness, card, before):
        return False
    if action in ("quiet", "conflict") or intent is None or len(previous) >= 3:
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
        key = (*prefix, index)
        if recover(path, key, card, witness) != (saved, actor):
            return False
        proof = recover(path, (*key, "readback"), saved, witness)
        if (not proof or proof[1] != actor or proof[0]["status"] != "recorded"
                or saved["visit"] >= before.minute):
            return False
        history = [*saved["observed"], proof[0]["comment"]]
        if any(Comment(*item) not in before.comments for item in history):
            return False
    key = (*prefix, len(previous) + 1)
    data = dict(target=intent.thread, text=intent.text, root=intent.root, visit=before.minute,
                observed=list(map(list, before.comments)))
    if reserve(path, key, card, data, actor, witness) is not True:
        return False
    if recover(path, key, card, witness) != (data, actor):
        return False
    current = decision(card, after, receipt, final_read=True)
    return (current != "hold" and observe(path, witness, card, after)
            and current == action and before.comments == after.comments)


def readback(path, witness, card, key, written, observed):
    """Only one disposition per slot. Missing or differing native evidence cannot be repaired."""
    slot = recover(path, key, card, witness)
    actor = card["actor"]
    if not slot or slot[1] != actor:
        return "uncertain"
    intent = slot[0]
    confirmed = (written is not None and written == observed
                 and (written.thread, written.text, written.root) ==
                 (intent["target"], intent["text"], intent["root"]))
    proof = dict(status="recorded" if confirmed else "uncertain",
                 comment=list(observed) if observed else None)
    marker = (*key, "readback")
    if (reserve(path, marker, intent, proof, actor, witness) is not True
            or recover(path, marker, intent, witness) != (proof, actor)):
        return "uncertain"
    return proof["status"]
