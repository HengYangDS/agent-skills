"""Derived skill roster and per-package answers.

With no package named, prints one roster row per package in the Skills Manager
library or in the personal-agent-skills lineage records, plus derived counts.
With a package named, answers in full: where it comes from, whether it is
unmodified, which revision it is pinned at, its evidence, what changed upstream
since, and on which harnesses it failed and why. Read-only; nothing is stored.
"""

import argparse
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROVENANCE = Path.home() / "projects" / "personal-agent-skills" / "provenance"
HARNESS_CODES = {"claude_code": "cc", "codex": "cx", "hermes": "hm"}
EVIDENCE_ORDER = ("pending", "passed", "failed")


def load():
    """skills-consistency.py under its hyphenated name; its readers are shared, not copied."""
    spec = importlib.util.spec_from_file_location(
        "skills_consistency", HERE / "skills-consistency.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_lineage(provenance):
    """package -> lineage record from provenance/<name>/lineage.json."""
    out = {}
    root = Path(provenance)
    if not root.is_dir():
        return out
    for path in sorted(root.glob("*/lineage.json")):
        try:
            record = json.loads(path.read_text())
        except (OSError, ValueError) as error:
            raise RuntimeError(f"{path}: {error}") from None
        if not isinstance(record, dict):
            raise RuntimeError(f"{path}: lineage record is not a JSON object")
        out[path.parent.name] = record
    return out


def read_library(consistency, run, sm=None):
    """package -> the Manager's listed entry joined with its database row and live tree hash."""
    sm = sm or consistency.SM
    repo = json.loads(run([sm, "--json", "repo", "status"]))
    listed = json.loads(run([sm, "--json", "skills", "list"]))
    db = consistency.read_db_skills(repo["db_path"])
    out = {}
    for skill in listed:
        name = skill["name"]
        row = db.get(name) or {}
        path = row.get("central_path") or skill.get("path")
        item = {
            "name": name,
            "path": path,
            "source_type": skill.get("source_type"),
            "source_ref": skill.get("source_ref"),
            "description": skill.get("description") or "",
            "tags": list(skill.get("tags") or []),
            "deployed_to": list(skill.get("deployed_to") or []),
            "source_branch": row.get("source_branch"),
            "source_revision": row.get("source_revision"),
            "remote_revision": row.get("remote_revision"),
            "content_hash": row.get("content_hash"),
            "update_status": row.get("update_status"),
            "live_hash": None,
            "hash_error": None,
        }
        try:
            item["live_hash"] = consistency.tree_hash(path) if path else None
        except OSError as error:
            item["hash_error"] = str(error)
        out[name] = item
    return out


def rows(library, lineage, pins, evidence_rows, candidates):
    """One dict per package in either the library or the lineage records, sorted by name."""
    pin_of = {pin["package"]: pin for pin in pins}
    candidate_of = {candidate["package"]: candidate for candidate in candidates}
    evidence_of = {}
    for row in evidence_rows:
        evidence_of.setdefault(row["package"], []).append(row)
    out = []
    for name in sorted(set(library) | set(lineage) | set(evidence_of)):
        lib = library.get(name)
        record = lineage.get(name)
        lin = record if record and record.get("state") else {}
        manager = None
        if lib:
            manager = {
                key: lib[key]
                for key in (
                    "source_type",
                    "source_ref",
                    "source_branch",
                    "source_revision",
                    "remote_revision",
                    "content_hash",
                    "update_status",
                )
            }
        # Acceptance is bound to the content digest, not to the repository HEAD,
        # which the Manager advances on checks even when this package's bytes stay the same.
        current = manager["content_hash"] if manager else None
        evidence = []
        for row in sorted(
            evidence_of.get(name, []),
            key=lambda r: (r.get("harness", ""), r.get("since", ""), r.get("revision", "")),
        ):
            entry = dict(row)
            entry["stale"] = True if current is None else row.get("revision") != current
            evidence.append(entry)
        pin = pin_of.get(name)
        if pin and manager and manager["source_revision"]:
            pin_matches = (
                pin["revision"] == manager["source_revision"]
                and pin["branch"] == manager["source_branch"]
            )
        else:
            pin_matches = None
        if manager and manager["remote_revision"] and manager["source_revision"]:
            upstream = (
                "moved" if manager["remote_revision"] != manager["source_revision"] else "current"
            )
        elif manager and manager["update_status"] == "update_available":
            upstream = "moved"
        else:
            upstream = None
        if lib is None or lib["live_hash"] is None:
            content_ok = None
        else:
            content_ok = lib["live_hash"] == lib["content_hash"]
        out.append(
            {
                "package": name,
                "in_library": lib is not None,
                "lineage": bool(lin),
                "lineage_record": record is not None,
                "legacy_record": record is not None and not lin,
                "state": lin.get("state"),
                "scope": lin.get("scope"),
                "license": lin.get("license_spdx"),
                "publisher_url": lin.get("publisher_url"),
                "publisher_subpath": lin.get("publisher_subpath"),
                "publisher_pin": lin.get("publisher_pin"),
                "owned_reason": lin.get("owned_reason"),
                "no_upstream_evidence": lin.get("no_upstream_evidence"),
                "observed_at_utc": lin.get("observed_at_utc"),
                "manager": manager,
                "content_ok": content_ok,
                "hash_error": lib["hash_error"] if lib else None,
                "evidence_revision": current,
                "pin": pin,
                "pin_matches": pin_matches,
                "deployed": lib["deployed_to"] if lib else [],
                "description": lib["description"] if lib else "",
                "tags": lib["tags"] if lib else [],
                "candidate": candidate_of.get(name),
                "evidence": evidence,
                "upstream_state": upstream,
            }
        )
    return out


def select(items, harness):
    """The roster rows for one harness."""
    return [item for item in items if harness in item["deployed"]]


def search(items, terms):
    """Rows whose name, description or tags contain every term, ignoring case."""
    words = [term.lower() for term in terms]
    return [
        item
        for item in items
        if all(
            word
            in " ".join(
                (item["package"], item.get("description") or "", " ".join(item.get("tags") or []))
            ).lower()
            for word in words
        )
    ]


def summary(items):
    """Derived counts over the given rows; nothing is stored."""

    def count(test):
        return sum(1 for item in items if test(item))

    deployed = Counter(harness for item in items for harness in item["deployed"])
    states = Counter(item["state"] or "none" for item in items)
    scopes = Counter(item["scope"] or "none" for item in items)
    licenses = Counter(item["license"] or "none" for item in items)
    evidence = Counter(row["state"] for item in items for row in item["evidence"])
    ordered_evidence = {state: evidence[state] for state in EVIDENCE_ORDER if evidence.get(state)}
    ordered_evidence.update(
        {
            state: number
            for state, number in sorted(evidence.items())
            if state not in ordered_evidence
        }
    )
    return {
        "packages": len(items),
        "library": count(lambda item: item["in_library"]),
        "lineage": count(lambda item: item["lineage"]),
        "legacy_records": count(lambda item: item["legacy_record"]),
        "library_without_lineage": count(lambda item: item["in_library"] and not item["lineage"]),
        "lineage_outside_library": count(lambda item: item["lineage"] and not item["in_library"]),
        "states": dict(sorted(states.items())),
        "scopes": dict(sorted(scopes.items())),
        "licenses": dict(sorted(licenses.items())),
        "deployed_by_harness": dict(sorted(deployed.items())),
        "pairs": sum(deployed.values()),
        "evidence": ordered_evidence,
        "content_changed": count(lambda item: item["content_ok"] is False),
        "upstream_moved": count(lambda item: item["upstream_state"] == "moved"),
    }


def evidence_brief(item):
    if not item["evidence"]:
        return "-"
    counts = Counter(row["state"] for row in item["evidence"])
    parts = [f"{state} {counts[state]}" for state in EVIDENCE_ORDER if counts.get(state)]
    parts += [
        f"{state} {number}"
        for state, number in sorted(counts.items())
        if state not in EVIDENCE_ORDER
    ]
    stale = sum(1 for row in item["evidence"] if row.get("stale"))
    if stale:
        parts.append(f"{stale} stale")
    return " ".join(parts)


def aligned(header, body):
    widths = [
        max(len(str(row[column])) for row in [header] + body) for column in range(len(header))
    ]

    def line(row):
        return "  ".join(str(cell).ljust(width) for cell, width in zip(row, widths)).rstrip()

    return "\n".join([line(header)] + [line(row) for row in body])


def search_table(items):
    """Search hits: the roster columns a choice needs, plus the description that matched."""
    header = ("PACKAGE", "STATE", "SCOPE", "LICENCE", "DEPLOYED", "EVIDENCE", "DESCRIPTION")
    body = []
    for item in items:
        description = " ".join((item.get("description") or "").split())
        if len(description) > 100:
            description = description[:97].rstrip() + "..."
        body.append(
            (
                item["package"],
                item["state"] or "-",
                item["scope"] or "-",
                item["license"] or "-",
                ",".join(HARNESS_CODES.get(harness, harness) for harness in item["deployed"])
                or "-",
                evidence_brief(item),
                description or "-",
            )
        )
    return aligned(header, body)


def table(items):
    """The roster as aligned text: one line per package."""
    header = (
        "PACKAGE",
        "STATE",
        "SCOPE",
        "LICENCE",
        "PIN",
        "DEPLOYED",
        "EVIDENCE",
        "CONTENT",
        "UPSTREAM",
    )
    body = []
    for item in items:
        pin = item["pin"]
        content = {True: "ok", False: "CHANGED", None: "-"}[item["content_ok"]]
        upstream = {"moved": "MOVED", "current": "current"}.get(item["upstream_state"], "-")
        body.append(
            (
                item["package"],
                item["state"] or "-",
                item["scope"] or "-",
                item["license"] or "-",
                f"{pin['branch']}@{pin['revision'][:10]}" if pin else "-",
                ",".join(HARNESS_CODES.get(harness, harness) for harness in item["deployed"])
                or "-",
                evidence_brief(item),
                content,
                upstream,
            )
        )
    return aligned(header, body)


def search_table(items):
    """Search hits: the roster columns a choice needs, plus the description that matched."""
    header = ("PACKAGE", "STATE", "SCOPE", "LICENCE", "DEPLOYED", "EVIDENCE", "DESCRIPTION")
    body = []
    for item in items:
        description = " ".join((item.get("description") or "").split())
        if len(description) > 100:
            description = description[:97].rstrip() + "..."
        body.append(
            (
                item["package"],
                item["state"] or "-",
                item["scope"] or "-",
                item["license"] or "-",
                ",".join(HARNESS_CODES.get(harness, harness) for harness in item["deployed"])
                or "-",
                evidence_brief(item),
                description or "-",
            )
        )
    return aligned(header, body)


def counts_text(counts):
    def joined(values):
        return ", ".join(f"{key} {value}" for key, value in values.items()) or "none"

    legend = ", ".join(f"{HARNESS_CODES.get(h, h)}={h}" for h in counts["deployed_by_harness"])
    return "\n".join(
        [
            f"packages: {counts['packages']} (library {counts['library']}, lineage {counts['lineage']}, "
            f"legacy records without state {counts['legacy_records']}, "
            f"library without lineage {counts['library_without_lineage']}, "
            f"lineage outside library {counts['lineage_outside_library']})",
            f"states: {joined(counts['states'])}",
            f"scopes: {joined(counts['scopes'])}",
            f"licences: {joined(counts['licenses'])}",
            f"deployed pairs: {counts['pairs']}; by harness: {joined(counts['deployed_by_harness'])}",
            f"evidence rows: {joined(counts['evidence'])}",
            f"content changed: {counts['content_changed']}; upstream moved: {counts['upstream_moved']}",
            f"harnesses: {legend}",
        ]
    )


def detail(item):
    """The full answers for one package."""
    out = [item["package"]]

    def add(label, text):
        out.append(f"  {label:<12}{text}")

    add("deployed", ", ".join(item["deployed"]) or "none")
    if not item["lineage_record"]:
        add("source", "no lineage record")
    elif item["legacy_record"]:
        add("source", "lineage record is legacy (no state or scope)")
    elif item["state"] == "Upstream":
        subpath = f" (subpath {item['publisher_subpath']})" if item["publisher_subpath"] else ""
        add("source", f"Upstream: {item['publisher_url']}{subpath}")
    elif item["state"] == "Owned":
        add("source", f"Owned: {item['owned_reason']}")
        if item["no_upstream_evidence"]:
            add("", f"no upstream: {item['no_upstream_evidence']}")
    else:
        add("source", f"unknown (lineage state {item['state']!r})")
    m = item["manager"]
    if m:
        add("manager", f"{m['source_type']} {m['source_ref']}")
    else:
        add("manager", "not in the Skills Manager library")
    if item["legacy_record"]:
        original = "unknown (legacy lineage record has no state)"
    else:
        original = {
            "Upstream": "yes (Upstream: publisher original at the pinned revision)",
            "Owned": "no (Owned: maintained in personal-agent-skills)",
        }.get(item["state"])
        if original is None:
            original = (
                f"unknown (lineage state {item['state']!r})"
                if item["state"]
                else "unknown (no lineage record)"
            )
    add("original", original)
    if item["content_ok"] is True:
        content = "unchanged (live tree hash equals the recorded content_hash)"
    elif item["content_ok"] is False:
        content = "CHANGED (live tree hash differs from the recorded content_hash)"
    elif item["hash_error"]:
        content = f"unreadable: {item['hash_error']}"
    else:
        content = "not in the library"
    add("content", content)
    if m:
        add(
            "revision",
            f"installed {m['source_revision'] or 'local (no source revision)'}; "
            f"branch {m['source_branch'] or '-'}; status {m['update_status'] or '-'}",
        )
        if m["remote_revision"]:
            add("", f"remote_revision {m['remote_revision']}")
    else:
        add("revision", "not installed in the library")
    if item["publisher_pin"]:
        add("", f"publisher pin {item['publisher_pin']}")
    pin = item["pin"]
    if pin:
        if item["pin_matches"] is True:
            verdict = "matches installed"
        elif item["pin_matches"] is False:
            verdict = f"DIFFERS from installed {m['source_revision']}"
        else:
            verdict = "no installed source revision to compare"
        add("", f"intent pin {pin['branch']} at {pin['revision']} since {pin['since']} ({verdict})")
    else:
        add("", "intent pin: none")
    if item["evidence"]:
        for index, row in enumerate(item["evidence"]):
            line = f"{row['harness']}: {row['state']} since {row['since']}"
            if row.get("layer"):
                line += f" [{row['layer']}" + (f" due {row['due']}]" if row.get("due") else "]")
            if row.get("stale"):
                now = item["evidence_revision"]
                line += (
                    f" (STALE: recorded at {row['revision'][:12]}, content hash now {now[:12]})"
                    if now
                    else f" (STALE: recorded at {row['revision'][:12]}, package not in the library)"
                )
            add("acceptance" if index == 0 else "", line)
    else:
        add("acceptance", "none (no evidence row)")
    failed = [row for row in item["evidence"] if row["state"] == "failed"]
    if failed:
        for index, row in enumerate(failed):
            reason = row.get("reason") or "no reason recorded"
            add("failed on" if index == 0 else "", f"{row['harness']} ({row['since']}): {reason}")
    else:
        add("failed on", "none")
    if item["upstream_state"] == "moved":
        add(
            "upstream",
            f"MOVED since install: source_revision {m['source_revision'] or '-'} -> "
            f"remote_revision {m['remote_revision'] or '-'} (status {m['update_status'] or '-'})",
        )
    elif item["upstream_state"] == "current":
        add(
            "upstream",
            f"unchanged: remote_revision equals source_revision ({m['source_revision']})",
        )
    else:
        add("upstream", "unknown (no remote check recorded)")
    if item["candidate"]:
        candidate = item["candidate"]
        note = f": {candidate['note']}" if candidate.get("note") else ""
        add(
            "candidate",
            f"by {candidate['by']}, conclusion {candidate['conclusion'] or 'open'}{note}",
        )
    if item["lineage"]:
        add("observed", f"lineage observed at {item['observed_at_utc'] or '-'}")
    return "\n".join(out)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Derived roster of skill packages and their lineage, pins, evidence and upstream state."
    )
    parser.add_argument("package", nargs="?", help="answer for one package in full")
    parser.add_argument("--harness", help="only packages deployed to this harness")
    parser.add_argument(
        "--search",
        nargs="+",
        metavar="TERM",
        help="only packages whose name, description or tags contain every term",
    )
    parser.add_argument(
        "--provenance",
        type=Path,
        default=PROVENANCE,
        help="personal-agent-skills provenance folder",
    )
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    args = parser.parse_args(argv)
    try:
        consistency = load()
        library = read_library(consistency, consistency.run)
        pins = consistency.read_pins()
        evidence_rows, candidates = consistency.read_evidence()
        lineage = read_lineage(args.provenance)
        items = rows(library, lineage, pins, evidence_rows, candidates)
    except Exception as error:  # noqa: BLE001 -- without the sources nothing can be answered
        print(f"roster: {error}", file=sys.stderr)
        return 1
    if args.package:
        found = [item for item in items if item["package"] == args.package]
        if not found:
            print(f"roster: no package named {args.package}", file=sys.stderr)
            return 1
        print(json.dumps(found[0], ensure_ascii=False, indent=1) if args.json else detail(found[0]))
        return 0
    if args.harness:
        items = select(items, args.harness)
    if args.search:
        total = len(items)
        items = search(items, args.search)
        if args.json:
            print(
                json.dumps({"rows": items, "summary": summary(items)}, ensure_ascii=False, indent=1)
            )
        elif items:
            print(search_table(items))
            print()
            print(f"{len(items)} of {total} packages match: {' '.join(args.search)}")
        else:
            print(f"no package matches: {' '.join(args.search)}")
        return 0
    if args.json:
        print(json.dumps({"rows": items, "summary": summary(items)}, ensure_ascii=False, indent=1))
    else:
        print(table(items))
        print()
        print(counts_text(summary(items)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
