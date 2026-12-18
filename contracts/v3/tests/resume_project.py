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


class NativeResult(NamedTuple):
    project: str
    comment: Comment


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
    wake: str | None = None  # Independent provider occurrence, required to send.


def readable(card, visit):
    """A complete authorized scan stands on its own, even without send budget."""
    return (card["mode"] == "post" and visit.allowed and visit.complete
            and visit.opening == card["opening_sha256"] and 0 <= visit.minute < 285
            and 0 < visit.pages <= visit.remaining
            and all(type(c.minute) is int and 0 <= c.minute <= visit.minute for c in visit.comments)
            and len({c.id for c in visit.comments}) == len(visit.comments))


def decision(card, visit, receipt=None):
    """Classify the observed discussion independently of a possible send."""
    if not readable(card, visit):
        return "hold"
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
    if (receipt and 0 <= receipt.visit <= first.minute < visit.minute
            and receipt.written == receipt.observed == first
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
    if not readable(card, before):
        return False
    actor = card["actor"]
    prefix = (card["run"], card["project"], actor)
    can_advance = True
    verified_opening = None
    for index, saved in enumerate(previous, 1):
        key = (*prefix, index)
        if recover(path, key, card, witness) != (saved, actor):
            return False
        proof = recover(path, (*key, "readback"), saved, witness)
        if not proof or proof[1] != actor or proof[0]["status"] != "recorded":
            # A fresh scan can witness history, never repair a missing disposition.
            can_advance = False
            continue
        comment = Comment(*proof[0]["comment"])
        if (comment.minute >= before.minute or saved["visit"] > comment.minute
                or not saved.get("wake") or saved["wake"] == before.wake):
            can_advance = False
        if saved["root"]:
            if (not comment.root or not comment.thread or saved["target"] != card["project"]
                    or comment.text != saved["text"]):
                return False
            verified_opening = Receipt(card["run"], actor, card["installation"],
                                       saved["visit"], comment, comment)
        history = [*saved["observed"], proof[0]["comment"]]
        if any(Comment(*item) not in before.comments for item in history):
            return False
    if not observe(path, witness, card, before) or not can_advance:
        return False
    # Allow for the first scan, pre-send scan and one readback before reserving.
    if (intent is None or not before.wake or len(previous) >= 3
            or before.remaining < 2 * before.pages + 1):
        return False
    # Caller testimony alone cannot authorize an early finish. Both the opening
    # reservation and its confirmed native disposition must survive recovery.
    if receipt is not None and receipt != verified_opening:
        return False
    action = decision(card, before, verified_opening)
    if action in ("hold", "quiet", "conflict"):
        return False
    if (intent.outcome and action != "finish") or (len(previous) == 2 and not intent.outcome):
        return False
    if (action == "open") != intent.root:
        return False
    if not intent.root and intent.thread != opening(before).thread:
        return False
    key = (*prefix, len(previous) + 1)
    target = card["project"] if intent.root else opening(before).thread
    data = dict(target=target, text=intent.text, root=intent.root, visit=before.minute,
                wake=before.wake,
                observed=list(map(list, before.comments)))
    if reserve(path, key, card, data, actor, witness) is not True:
        return False
    if recover(path, key, card, witness) != (data, actor):
        return False
    if not readable(card, after) or not observe(path, witness, card, after):
        return False
    if (after.remaining < after.pages + 1 or before.comments != after.comments
            or after.wake != before.wake or after.minute < before.minute
            or decision(card, after, verified_opening) != action):
        return False
    # Only this fresh reservation winner can bind the first disposition. A crash
    # here leaves a spent slot with no evidence and no path to repair it.
    written, observed = simulate(intent)
    # A new root gets its discussion ID from the server. Replies already have
    # a target. In both cases verify the page, fresh native ID and exact body.
    comment = observed.comment if isinstance(observed, NativeResult) else None
    confirmed = (isinstance(written, NativeResult) and written == observed
                 and written.project == card["project"] and isinstance(comment, Comment)
                 and bool(comment.id) and bool(comment.thread)
                 and all(c.id != comment.id for c in after.comments)
                 and after.minute <= comment.minute < 285
                 and (comment.text, comment.root) == (data["text"], data["root"])
                 and (comment.root or comment.thread == target))
    proof = dict(status="recorded" if confirmed else "uncertain",
                 comment=list(comment) if isinstance(comment, Comment) else None)
    reserve(path, (*key, "readback"), data, proof, actor, witness)
    return True
