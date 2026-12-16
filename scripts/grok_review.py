"""Prepare a static Grok Bot trial or compare its returned files. No installation."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import stat
import subprocess
import zipfile

from scripts import package_skill as pack


REPOSITORY = "chrisrogers37/outpost"


def stamp(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def review(revision, package):
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("expected a full reviewed commit")
    if not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*\.zip", package.name):
        raise ValueError("use a generic ZIP filename")
    expected = pack.build()
    if package.is_symlink() or not package.is_file() or package.read_bytes() != expected:
        raise ValueError("package differs from the local review build")
    with zipfile.ZipFile(io.BytesIO(expected)) as source:
        files = {name: source.read(name) for name in pack.FILES}

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=pack.ROOT)

    if git("rev-parse", "--verify", revision + "^{commit}").decode().strip() != revision:
        raise ValueError("expected the commit itself")
    for name, data in files.items():
        if (not git("ls-tree", revision, "--", name).startswith(b"100644 blob ")
                or git("show", f"{revision}:{name}") != data):
            raise ValueError(f"reviewed source differs for {name}")

    header = re.match(r"\A---\nname: outpost\ndescription: ([^\n]+)\n---\n", files[pack.SKILL].decode())
    if not header:
        raise ValueError("check the native skill description before adapting it")
    members = {name: stamp(data) for name, data in files.items()}
    stage = f"/workspace/outpost/releases/{revision}"
    hashes = "\n".join(f"{members[n]['sha256']}  {n}" for n in sorted((pack.SKILL, pack.GUIDE, pack.CAPABILITIES, *pack.AGENTS)))
    body = (
        f"Outpost Personal {pack.VERSION} review, {REPOSITORY}, commit {revision}. "
        f"Verify all SHA-256 values below relative to {stage}/ before use. "
        f"Read {stage}/{pack.SKILL} and follow its references relative to that file. "
        "If missing or different, report unavailable and stop. This shared guide grants no access. "
        "Never infer a binding from this library, shared files, Bot name or chat. "
        "Never search directories for enrollment. If this Bot’s private record is unknown, stop. "
        "Without an independently confirmed private binding and current owner approval, "
        "stop before inbox or connector access. For owner-requested recovery only, use "
        f"https://github.com/{REPOSITORY}/blob/{revision}/docs/setup/personal-package.md "
        "or ask the owner for the reviewed package. This static pointer cannot update itself. Use a separate owner-approved launcher for the staged trial.\n" + hashes
    )
    return {"package": "Outpost Personal review", "version": pack.VERSION, "source_commit": revision,
            "artifacts": {package.name: stamp(expected)}, "members": members, "stage": stage,
            "pointer": {"name": "outpost", "description": header[1], "body": body, "scope": "user"}}


def compare_snapshot(path, members):
    # Repacking can change the container. Compare the exact files without extracting.
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected a regular snapshot ZIP")
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        if sorted(e.orig_filename for e in entries) != sorted(members):
            raise ValueError("expected exactly the reviewed file list")
        for entry in entries:
            expected = members[entry.filename]
            if (not stat.S_ISREG(entry.external_attr >> 16)
                    or entry.file_size != expected["bytes"]
                    or stamp(archive.read(entry)) != expected):
                raise ValueError(f"expected reviewed regular file {entry.filename}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rev", required=True)
    parser.add_argument("--package", type=Path, required=True)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--output", type=Path)
    action.add_argument("--snapshot", type=Path)
    args = parser.parse_args()
    try:
        record = review(args.rev, args.package)
        if args.output:
            data = (json.dumps(record, indent=2, sort_keys=True) + "\n").encode()
            with args.output.open("xb") as target:
                target.write(data)
            print(f"{stamp(data)['sha256']}  {args.output}")
        else:
            compare_snapshot(args.snapshot, record["members"])
            print(f"Snapshot files match the package at {args.rev}. Native loading untested.")
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError, zipfile.BadZipFile) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
