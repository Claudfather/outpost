"""Build a standard-library-only exercise, separate from the Personal guide."""

import argparse
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo
from hashlib import sha256


def build():
    root = Path(__file__).resolve().parents[1]
    output = BytesIO()
    with ZipFile(output, "w") as archive:
        for name in ("storage_trial.py", "record_digest.py", "reply_journal.py"):
            source = root / ("contracts/v3/tests" if name == "storage_trial.py" else "skills/outpost/scripts") / name
            if source.is_symlink() or not source.is_file():
                raise ValueError("unexpected trial source")
            entry = ZipInfo("__main__.py" if name == "storage_trial.py" else name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, source.read_bytes())
    return output.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    blob = build()
    with parser.parse_args().output.open("xb") as target:
        target.write(blob)
    print(sha256(blob).hexdigest())
