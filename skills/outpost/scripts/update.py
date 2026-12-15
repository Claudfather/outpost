"""Read a pinned Personal guide or check one pre-approved patch on a regular wake."""

import argparse
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import tempfile
import time
import zipfile


GUIDE = "skills/outpost/references/personal.md"
CATALOG = "skills/outpost/references/capabilities.json"
DAY = 86_400
LIMIT = 1_048_576
PACKAGE_ERRORS = (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile, RuntimeError)


def read_regular(path, limit):
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    with os.fdopen(os.open(path, flags), "rb") as source:
        if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
            raise ValueError("expected a regular file")
        data = source.read(limit + 1)
        if len(data) > limit:
            raise ValueError("file exceeds size limit")
        return data


def read_archive(path, digest):
    data = read_regular(path, LIMIT)
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("unrecognized package")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        files = {}
        for entry in archive.infolist():
            if (entry.orig_filename != entry.filename or entry.filename in files
                    or entry.external_attr >> 16 != 0o100644 or entry.compress_type != zipfile.ZIP_STORED
                    or entry.file_size > LIMIT):
                raise ValueError("unexpected archive member")
            files[entry.filename] = archive.read(entry)
    catalog = json.loads(files[CATALOG])
    version = catalog["version"]
    if (catalog["edition"] != "personal" or not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", version)
            or not files[GUIDE].decode().strip()):
        raise ValueError("invalid Personal package")
    return version, files, data


def check_patch(original, candidate):
    before, source, _ = original
    after, target, _ = candidate
    series, patch = before.rsplit(".", 1)
    new_series, new_patch = after.rsplit(".", 1)
    if series != new_series or int(new_patch) <= int(patch) or source.keys() != target.keys():
        raise ValueError("expected a newer patch of this edition")
    # Only guide text and the release number can change in this trial.
    for name, content in source.items():
        if name.endswith(".json"):
            content = content.replace(f'"version": "{before}"'.encode(), f'"version": "{after}"'.encode())
        if name != GUIDE and content != target[name]:
            raise ValueError("requires a separate review")


def replace(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)


def load(root, base, patch, *, check=False):
    """Pins come from the approved launcher. The software store has no participant state."""
    if not all(re.fullmatch("[a-f0-9]{64}", pin) for pin in (base, patch)) or base == patch:
        raise ValueError("need distinct owner-approved digests")
    if root.is_symlink() or not root.is_dir():
        raise ValueError("expected the dedicated software directory")
    # Lock the directory itself, so replacement cannot split the lock across two Bots.
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        original = read_archive(root / "bootstrap.zip", base)
        active = root / "active.zip"
        if active.exists() or active.is_symlink():
            selected = read_archive(active, patch)
            check_patch(original, selected)
            return "current", selected

        attempt = root / "last-attempt"
        now = int(time.time())
        if attempt.exists() or attempt.is_symlink():
            stamp = read_regular(attempt, 12)
            if not stamp.isdigit() or int(stamp) > now:
                raise ValueError("check the installation clock")
            if not check or now - int(stamp) < DAY:
                return "held", original
        elif not check:
            return "ready", original

        # Reserve before inspecting the candidate. Interrupted attempts use the same budget.
        replace(attempt, str(now).encode())
        try:
            selected = read_archive(root / "incoming.zip", patch)
            check_patch(original, selected)
            replace(active, selected[2])
        except PACKAGE_ERRORS:
            return "held", original
        return "activated", read_archive(active, patch)
    finally:
        os.close(fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("store", type=Path)
    parser.add_argument("bootstrap_sha256")
    parser.add_argument("patch_sha256")
    parser.add_argument("--check", action="store_true", help="regular approved wake only")
    parser.add_argument("--guide", action="store_true", help="include the verified guide and catalog")
    args = parser.parse_args()
    try:
        result, (version, files, data) = load(args.store, args.bootstrap_sha256, args.patch_sha256,
                                              check=args.check)
        print(json.dumps({"state": result, "version": version, "sha256": hashlib.sha256(data).hexdigest()}))
        if args.guide:
            print(files[GUIDE].decode())
            print(files[CATALOG].decode())
    except PACKAGE_ERRORS:
        parser.exit(1, "Installation unavailable. Stop before inbox access and verify the saved package.\n")


if __name__ == "__main__":
    main()
