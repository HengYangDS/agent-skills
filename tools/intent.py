#!/usr/bin/env python3
"""Validate intent.toml: managed harnesses, symmetric default, and every recorded exception.

Run with any Python 3.11 or later (tomllib): python3 -I tools/intent.py [FILE]
Exit 0 when valid; 1 with one line per problem.
"""

import re
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT = HERE.parent / "intent.toml"
KINDS = ("bound", "no_facility", "acceptance_failed", "withdrawn")
FIELDS = ("package", "harness", "kind", "reason", "since")
PIN_FIELDS = ("package", "branch", "revision", "since")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
COMMIT = re.compile(r"^[0-9a-f]{40}$")


def problems(text):
    """Return one message per contract violation; an empty list means valid."""
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError as error:
        return [f"does not parse: {error}"]
    out = []
    if data.get("schema_version") != 1:
        out.append("schema_version must be 1")
    managed = data.get("managed") or {}
    harnesses = managed.get("harnesses")
    if not isinstance(harnesses, list) or not harnesses:
        out.append("managed.harnesses must list the managed harnesses")
        harnesses = []
    if len(set(harnesses)) != len(harnesses):
        out.append("managed.harnesses lists a harness twice")
    if managed.get("default") != "symmetric":
        out.append("managed.default must be symmetric")
    seen = set()
    for index, entry in enumerate(data.get("exception", []), 1):
        label = f"exception {index}"
        missing = [field for field in FIELDS if field not in entry]
        if missing:
            out.append(f"{label}: missing {', '.join(missing)}")
            continue
        name = str(entry["package"]).strip()
        if not name:
            out.append(f"{label}: package is empty")
        if entry["harness"] not in harnesses:
            out.append(f"{label}: harness {entry['harness']!r} is not managed")
        if entry["kind"] not in KINDS:
            out.append(f"{label}: kind must be one of {', '.join(KINDS)}")
        if not isinstance(entry["reason"], str) or not entry["reason"].strip():
            out.append(f"{label}: reason is empty; every exception names its evidence")
        if not isinstance(entry["since"], str) or not DATE.match(entry["since"]):
            out.append(f"{label}: since must be YYYY-MM-DD")
        pair = (name, entry["harness"])
        if pair in seen:
            out.append(f"{label}: duplicate exception for {name} on {entry['harness']}")
        seen.add(pair)
    pinned = set()
    for index, entry in enumerate(data.get("pin", []), 1):
        label = f"pin {index}"
        missing = [field for field in PIN_FIELDS if field not in entry]
        if missing:
            out.append(f"{label}: missing {', '.join(missing)}")
            continue
        name = str(entry["package"]).strip()
        if not name:
            out.append(f"{label}: package is empty")
        if not isinstance(entry["branch"], str) or not entry["branch"].strip():
            out.append(f"{label}: branch is empty")
        elif entry["branch"] in ("main", "master", "trunk", "develop", "dev", "HEAD"):
            out.append(f"{label}: branch {entry['branch']!r} is a moving branch, not a pin")
        if not isinstance(entry["revision"], str) or not COMMIT.match(entry["revision"]):
            out.append(f"{label}: revision must be a 40-character lowercase commit")
        if not isinstance(entry["since"], str) or not DATE.match(entry["since"]):
            out.append(f"{label}: since must be YYYY-MM-DD")
        if name in pinned:
            out.append(f"{label}: duplicate pin for {name}")
        pinned.add(name)
    return out


def main(argv):
    path = Path(argv[0]) if argv else DEFAULT
    found = problems(path.read_text())
    for line in found:
        print(f"{path}: {line}", file=sys.stderr)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
