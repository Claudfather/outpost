"""Disposable storage exercise. No live messages, credentials or external effects.

Run as a ZIP in a new, dedicated working directory. The adjacent test pins
exercise comparisons only. They cannot detect rollback of the whole directory.
"""

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from secrets import token_hex
import sys

from reply_journal import initialize, recover, reserve


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def run(folder, action):
    started = utc()
    path = folder / "pending.sqlite"
    if action not in ("prepare", "east", "west", "inspect"):
        raise ValueError("unknown test action")
    if action == "prepare":
        folder.mkdir()
        initialize(path)
    if folder.is_symlink() or not folder.is_dir() or path.is_symlink() or not path.is_file():
        raise ValueError("missing or unexpected test storage")

    def witness(step, fingerprint, create):
        pin = folder / (step[3] + ".pin")
        if pin.is_symlink():
            return False
        if create:
            try:
                with pin.open("x", encoding="ascii") as stream:
                    stream.write(fingerprint)
            except FileExistsError:
                return False
        return pin.is_file() and pin.read_text(encoding="ascii") == fingerprint

    def check(name, attempt):
        step = ("sample", "garden", "reader", name, 1, "answer")
        parent = {"id": name, "revision": 1}
        won = False
        if attempt:
            candidate = {"label": action, "marker": token_hex(16)}
            won = reserve(path, step, parent, candidate, "fixture", witness)
            if won is None:
                raise ValueError("unconfirmed reservation")
        saved = recover(path, step, parent, witness)
        if saved is None or saved[1] != "fixture" or (won and saved[0] != candidate):
            raise ValueError("unconfirmed readback")
        intent = saved[0]
        marker = intent["marker"]
        result = {"winner": intent["label"], "sha256": sha256(marker.encode("ascii")).hexdigest()}
        if attempt:
            result["won"] = won
        if action == "inspect":
            result["marker"] = marker
        return result

    result = {"action": action, "start": started, "seed": check("seed", action == "prepare")}
    if action != "prepare":
        result["race"] = check("race", action != "inspect")
    return dict(result, end=utc())


if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError("expected one action")
        print(json.dumps(run(Path.cwd() / "sample", sys.argv[1]), sort_keys=True))
    except (ValueError, OSError, KeyError, TypeError):
        sys.exit("hold: cannot confirm the synthetic journal")
