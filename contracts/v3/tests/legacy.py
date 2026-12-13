"""Bridge only the offline tests to the frozen v2 fixture helpers."""

from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[2] / "v2" / "tests"))
import notion as notion  # noqa: E402
from model import predecessor as predecessor  # noqa: E402
from relational import transaction as transaction  # noqa: E402
