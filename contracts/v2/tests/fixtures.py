"""Shared synthetic principals, grants, and historical task states for the v2 tests."""

from copy import deepcopy

from admission import Authority
from model import TASK_KEY, example, key

DATA = example()
TASK = DATA["tasks"][0]
SCOPE = key(TASK, TASK_KEY)
OUTPOST, P, T = SCOPE
A, B, C, H = [p["principal_id"] for p in DATA["principals"]]
FINGERS = {p["principal_id"]: p["fingerprint"] for p in DATA["principals"]}


def uid(n):
    return f"00000000-0000-4000-8000-{n:012d}"


def verified(actor):
    return actor, FINGERS[actor]


def authority():
    result = Authority()
    for p in DATA["principals"]:
        actor = p["principal_id"]
        result.verbs[OUTPOST, P, actor] = {
            "message",
            "reply",
            "update",
            "post",
            "claim",
            "release",
            "close",
            "recover",
            "reconcile",
        }
        result.generations[OUTPOST, actor] = 1
        result.bindings[OUTPOST, actor] = p["fingerprint"]
        result.grants[OUTPOST, P, actor] = "fixture-grant-" + str(int(actor[-12:]))
    result.visible_links.update(
        {(OUTPOST, P, B, "restricted-review"), (OUTPOST, P, B, "restricted-result")}
    )
    result.owners.add((OUTPOST, P, H))
    return result


def at(revision):
    records = deepcopy(DATA)
    records["transitions"] = records["transitions"][:revision]
    records["updates"] = []
    if not revision:
        records["tasks"] = []
    return records
