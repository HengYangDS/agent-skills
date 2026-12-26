#!/usr/bin/env python3
"""Validate intent.toml and evaluate it against live deployments.

Without flags it checks the contract and exits 1 with one line per problem.
With --evaluate it compares the symmetric default and the recorded exceptions
with the Skills Manager library's deployment pairs and each package's lineage
scope. Read-only; nothing is stored. The evaluation is a report: it exits 0
when it ran, whether or not it found discrepancies, and 1 when the contract or
a source cannot be read. With --check it also exits 1 when any missing,
unexpected, unmanaged or unused exception remains.

Run with any Python 3.11 or later (tomllib):
    python3 -I tools/intent.py [FILE] [--evaluate] [--check] [--json] [--provenance DIR]
"""

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # the daily audit's Python 3.9 imports evaluate() only
    tomllib = None

HERE = Path(__file__).resolve().parent
DEFAULT = HERE.parent / "governance" / "intent.toml"
KINDS = ("bound", "no_facility", "acceptance_failed", "withdrawn", "elsewhere")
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


def evaluate(data, packages, deployed, candidates):
    """Compare recorded intent with live deployments.

    data: parsed intent.toml
    packages: {name: {"scope": "portable" | "bound" | None, "scope_harness": str | None}}
      for every package with a lineage record
    deployed: {name: [harness, ...]} for every package in the Manager library
    candidates: names of packages whose deployment waits for a dated review

    A package is expected on every managed harness, or only on the harness
    its lineage binds it to, less each recorded exception for it. Only
    library packages with a known scope and no open candidate entry are
    evaluated.
    """
    harnesses = list(data["managed"]["harnesses"])
    managed = set(harnesses)
    exceptions = {
        (str(entry["package"]).strip(), entry["harness"]): entry["kind"]
        for entry in data.get("exception", [])
    }
    excluded = {
        "candidate": 0,
        "no_scope": 0,
        "outside_library": 0,
        "bound_without_harness": 0,
        "bound_harness_unmanaged": 0,
    }
    missing, unexpected, unmanaged = [], [], []
    conform, used = [], set()
    evaluated = {"portable": 0, "bound": 0}
    for name in sorted(set(packages) | set(deployed)):
        if name not in deployed:
            excluded["outside_library"] += 1
            continue
        info = packages.get(name) or {}
        scope = info.get("scope")
        if scope not in ("portable", "bound"):
            excluded["no_scope"] += 1
            continue
        if name in candidates:
            excluded["candidate"] += 1
            continue
        target = info.get("scope_harness") if scope == "bound" else None
        if scope == "bound" and not target:
            excluded["bound_without_harness"] += 1
            continue
        if scope == "bound" and target not in managed:
            excluded["bound_harness_unmanaged"] += 1
            continue
        evaluated[scope] += 1
        baseline = managed if scope == "portable" else {target}
        shrink = {
            harness for (package, harness) in exceptions if package == name and harness in baseline
        }
        used.update((name, harness) for harness in shrink)
        expected = baseline - shrink
        actual = set(deployed[name] or [])
        here = actual & managed
        pkg_missing = [
            harness for harness in harnesses if harness in expected and harness not in here
        ]
        pkg_unexpected = [
            harness for harness in harnesses if harness in here and harness not in expected
        ]
        pkg_unmanaged = sorted(actual - managed)
        missing += [{"package": name, "harness": harness} for harness in pkg_missing]
        for harness in pkg_unexpected:
            if harness in shrink:
                reason, detail = (
                    "exception",
                    f"exception removes it (kind {exceptions[(name, harness)]})",
                )
            else:
                reason, detail = "bound", f"bound to {target}"
            unexpected.append(
                {"package": name, "harness": harness, "reason": reason, "detail": detail}
            )
        unmanaged += [{"package": name, "harness": harness} for harness in pkg_unmanaged]
        if not (pkg_missing or pkg_unexpected or pkg_unmanaged):
            conform.append(name)
    unused = [
        {"package": package, "harness": harness, "kind": kind}
        for (package, harness), kind in sorted(exceptions.items())
        if (package, harness) not in used
    ]
    return {
        "managed": harnesses,
        "exceptions": len(exceptions),
        "evaluated": sum(evaluated.values()),
        "by_scope": evaluated,
        "conform": conform,
        "missing": missing,
        "unexpected": unexpected,
        "unmanaged": unmanaged,
        "unused_exceptions": unused,
        "excluded": excluded,
    }


def load_roster():
    spec = importlib.util.spec_from_file_location("roster", HERE / "roster.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def live(data, provenance=None):
    """Evaluate against the live Skills Manager library and the lineage records."""
    roster = load_roster()
    consistency = roster.load()
    library = roster.read_library(consistency, consistency.run)
    _rows, candidates = consistency.read_evidence()
    lineage = roster.read_lineage(provenance or roster.PROVENANCE)
    deployed = {name: item["deployed_to"] for name, item in library.items()}
    return evaluate(data, scopes(lineage), deployed, open_candidates(candidates))


def scopes(lineage):
    """Lineage records -> the scope input of evaluate(); a record without a state has no scope."""
    return {
        name: {
            "scope": record.get("scope") if record.get("state") else None,
            "scope_harness": record.get("scope_harness"),
        }
        for name, record in lineage.items()
    }


def open_candidates(candidates):
    """Evidence-ledger candidates still waiting for a conclusion."""
    return {candidate["package"] for candidate in candidates if not candidate.get("conclusion")}


def grouped(items, value):
    out = {}
    for item in items:
        out.setdefault(item["package"], []).append(value(item))
    return out


def report(result):
    """Human-readable evaluation output."""
    excluded = result["excluded"]
    lines = [
        f"managed: {', '.join(result['managed'])} (default symmetric); "
        f"exceptions recorded: {result['exceptions']}",
        f"evaluated: {result['evaluated']} packages (portable {result['by_scope']['portable']}, "
        f"bound {result['by_scope']['bound']}); conform {len(result['conform'])}; "
        f"missing {len(result['missing'])} pairs; unexpected {len(result['unexpected'])} pairs; "
        f"unmanaged {len(result['unmanaged'])} pairs",
        f"not evaluated: candidate {excluded['candidate']}, no scope {excluded['no_scope']}, "
        f"bound without scope_harness {excluded['bound_without_harness']}, "
        f"bound to an unmanaged harness {excluded['bound_harness_unmanaged']}, "
        f"outside library {excluded['outside_library']}",
    ]
    if result["missing"]:
        lines += ["", "missing (expected, not deployed):"]
        lines += [
            f"  {package}: {', '.join(harnesses)}"
            for package, harnesses in grouped(result["missing"], lambda i: i["harness"]).items()
        ]
    if result["unexpected"]:
        lines += ["", "unexpected (deployed where the intent does not expect it):"]
        by_package = grouped(result["unexpected"], lambda i: f"{i['harness']} ({i['detail']})")
        lines += [f"  {package}: {', '.join(items)}" for package, items in by_package.items()]
    if result["unmanaged"]:
        lines += ["", "unmanaged (deployed to a harness outside managed.harnesses):"]
        lines += [f"  {item['package']}: {item['harness']}" for item in result["unmanaged"]]
    if result["unused_exceptions"]:
        lines += ["", "exceptions that remove nothing:"]
        lines += [
            f"  {item['package']}: {item['harness']} (kind {item['kind']})"
            for item in result["unused_exceptions"]
        ]
    return "\n".join(lines)


def main(argv):
    parser = argparse.ArgumentParser(
        description="Validate intent.toml and evaluate it against live deployments."
    )
    parser.add_argument(
        "path", nargs="?", type=Path, default=DEFAULT, help="intent file (default: intent.toml)"
    )
    parser.add_argument(
        "--evaluate",
        action="store_true",
        help="compare the intent with the live Skills Manager library and lineage scope",
    )
    parser.add_argument("--json", action="store_true", help="machine-readable evaluation output")
    parser.add_argument(
        "--check", action="store_true", help="with --evaluate, exit 1 when any finding remains"
    )
    parser.add_argument(
        "--provenance", type=Path, default=None, help="personal-agent-skills provenance folder"
    )
    args = parser.parse_args(argv)
    if args.json and not args.evaluate:
        parser.error("--json requires --evaluate")
    if args.check and not args.evaluate:
        parser.error("--check requires --evaluate")
    text = args.path.read_text()
    found = problems(text)
    if found:
        for line in found:
            print(f"{args.path}: {line}", file=sys.stderr)
        return 1
    if not args.evaluate:
        return 0
    try:
        result = live(tomllib.loads(text), args.provenance)
    except Exception as error:  # noqa: BLE001 -- without the sources nothing can be evaluated
        print(f"intent: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=1) if args.json else report(result))
    if args.check and any(
        result[key] for key in ("missing", "unexpected", "unmanaged", "unused_exceptions")
    ):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
