"""Check four private storage trial results offline, without printing the markers."""

from datetime import datetime, timedelta
from hashlib import sha256
import json
import re
import sys


def require(condition):
    if not condition:
        raise ValueError("inconsistent storage trial")


def fields(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs))
    return obj


def verify(stream):
    rows = json.load(stream, object_pairs_hook=fields)
    require(isinstance(rows, list) and len(rows) == 4)
    by_name = {row["action"]: row for row in rows}
    require(set(by_name) == {"prepare", "east", "west", "inspect"})
    start, end = {}, {}
    for name, row in by_name.items():
        expected = {"action", "start", "end", "seed"}
        if name != "prepare":
            expected.add("race")
        require(set(row) == expected)
        for field, times in (("start", start), ("end", end)):
            value = row[field]
            times[name] = datetime.fromisoformat(value)
            require(value.endswith("+00:00") and times[name].isoformat(timespec="milliseconds") == value)
        require(start[name] <= end[name])

    for name in ("east", "west"):
        require(end["prepare"] <= start[name] and end[name] <= start["inspect"])
    final = by_name["inspect"]
    winner = final["race"]["winner"]
    require(winner in ("east", "west"))
    require(start[winner] <= min(end["east"], end["west"]))
    require(final["seed"]["marker"] != final["race"]["marker"])
    for step, label in (("seed", "prepare"), ("race", winner)):
        marker = final[step]["marker"]
        require(re.fullmatch("[0-9a-f]{32}", marker))
        saved = {"winner": label, "sha256": sha256(marker.encode("ascii")).hexdigest()}
        require(final[step] == dict(saved, marker=marker))
        for name in ("prepare", "east", "west"):
            if step == "race" and name == "prepare":
                continue
            actual = by_name[name][step]
            if step == "race" or name == "prepare":
                require(actual["won"] is (name == label))
                require(actual == dict(saved, won=name == label))
            else:
                require(actual == saved)
    overlap = min(end["east"], end["west"]) - max(start["east"], start["west"])
    return winner, max(0, overlap // timedelta(milliseconds=1))


if __name__ == "__main__":
    try:
        winner, overlap = verify(sys.stdin)
    except (KeyError, TypeError, ValueError, RecursionError):
        sys.exit("hold: cannot confirm the storage trial")
    print(f"Both markers match. Single winner {winner}. Reported execution overlap {overlap} ms.")
