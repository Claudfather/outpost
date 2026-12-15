"""Canonical JSON fingerprint for the Personal fixtures."""

from hashlib import sha256
import json


def digest(row):
    payload = json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return sha256(payload.encode()).hexdigest()
