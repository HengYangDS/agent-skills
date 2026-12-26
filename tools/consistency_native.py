"""Native skill-catalogue readers for skills-consistency.py: Codex and Hermes commands."""

import json
import os
import re

PLAIN = {"TERM": "dumb", "NO_COLOR": "1", "COLUMNS": "200"}
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def hermes_native(root):
    """Folders Hermes itself owns: bundled seeds by name, hub installs by path."""
    names, paths = set(), set()
    manifest = root / ".bundled_manifest"
    if manifest.is_file():
        names = {line.split(":", 1)[0] for line in manifest.read_text().splitlines() if ":" in line}
    lock = root / ".hub" / "lock.json"
    if lock.is_file():
        paths = {
            v.get("install_path")
            for v in json.loads(lock.read_text()).get("installed", {}).values()
        }
    return names, paths


def read_plugins(agent, run):
    """{plugin: (version, enabled)} from an agent's plugin list; an enabled copy wins duplicates."""
    if agent == "claude_code":
        rows = [
            (p["id"].split("@")[0], p.get("version"), bool(p.get("enabled")))
            for p in json.loads(run(["claude", "plugin", "list", "--json"]))
        ]
    elif agent == "codex":
        rows = [
            (p["name"], p.get("version"), bool(p.get("enabled")))
            for p in json.loads(run(["codex", "plugin", "list", "--json"]))["installed"]
        ]
    elif agent == "hermes":
        rows = [
            (p["name"], p.get("version"), p.get("status") == "enabled")
            for p in json.loads(run(["hermes", "plugins", "list", "--json"]))
        ]
    else:
        raise RuntimeError(f"no plugin list reader for {agent}")
    found = {}
    for name, version, enabled in rows:
        if name not in found or enabled:
            found[name] = (version, enabled)
    return found


def skill_name(path):
    """The `name` in a SKILL.md front matter, or None."""
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            text = handle.read()
    except OSError:
        return None
    block = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    match = block and re.search(r"^name:\s*(.+?)\s*$", block[1], re.M)
    return match.group(1).strip("'\"") if match else None


def codex_catalog(run, root, entries):
    """(Library packages Codex's own prompt lists under its skills root, those manual-only).

    The prompt names each skill by its path under a root, so a link renamed
    relative to its library folder is mapped back through `entries` (the same
    way hermes_catalog matches a folded name). Codex leaves a skill out when
    its `agents/openai.yaml` sets `allow_implicit_invocation: false` (measured
    in an isolated CODEX_HOME on 2026-12-18); it stays invocable by name.
    """
    items = json.loads(run(["codex", "debug", "prompt-input"]))
    text = next(
        (
            str(part.get("text"))
            for item in items
            if isinstance(item, dict)
            for part in item.get("content") or []
            if isinstance(part, dict) and "<skills_instructions>" in str(part.get("text"))
        ),
        "",
    )
    if not text:
        raise RuntimeError("codex debug prompt-input has no skills_instructions block")
    roots = dict(re.findall(r"^- `(r\d+)` = `([^`]+)`$", text, re.M))
    entries_found = re.findall(r"^- \S+: \(file: (r\d+)/(.+)\)$", text, re.M)
    if len(re.findall(r"\(file: r\d+/", text)) != len(entries_found):
        raise RuntimeError("codex debug prompt-input has skill lines this reader does not parse")
    listed = {
        rel.split("/", 1)[0]
        for alias, rel in entries_found
        if roots.get(alias) in (str(root), os.path.realpath(root))
    }
    manual = set()
    for name in os.listdir(root):
        try:
            policy = (root / name / "agents" / "openai.yaml").read_text()
        except OSError:
            continue
        if re.search(r"^\s*allow_implicit_invocation:\s*false\s*$", policy, re.M):
            manual.add(name)

    def targets(folders):
        return {
            target
            for rel, kind, target in entries
            if kind == "library" and rel.split("/", 1)[0] in folders
        }

    return targets(listed), targets(manual)


def hermes_catalog(run, root, entries):
    """(Library packages `hermes skills list` shows, by front-matter name or by its directory name).

    Hermes lists a skill by its front-matter name when that name is unique across its
    roots, and by its path relative to the root (the directory name for a root-level
    link) when the name is ambiguous or shadowed.
    """
    text = ANSI.sub("", run(["hermes", "skills", "list", "--enabled-only"], env=PLAIN))
    rows = [[cell.strip() for cell in line.split("│")[1:-1]] for line in text.splitlines()]
    names = [cells[0] for cells in rows if len(cells) == 5 and cells[0] and cells[0] != "Name"]
    total = re.search(r"(\d+) enabled shown", text)
    if not total or int(total[1]) != len(names):
        raise RuntimeError(
            f"hermes skills list: read {len(names)} names, its summary says {total and total[1]}"
        )
    if any("…" in name for name in names):
        raise RuntimeError("hermes skills list truncates names; raise COLUMNS")
    return {
        target
        for rel, kind, target in entries
        if kind == "library" and (skill_name(root / rel / "SKILL.md") in names or rel in names)
    }, set()


def read_hub(run):
    """Rows of `hermes skills check` as (name, status), checked against its own count."""
    text = ANSI.sub("", run(["hermes", "skills", "check"], env=PLAIN))
    rows = []
    for line in text.splitlines():
        cells = [c.strip() for c in line.split("│")[1:-1]]
        if len(cells) == 3 and cells[0] and cells[0] != "Name":
            rows.append((cells[0], cells[2]))
    total = re.search(r"across (\d+) checked", text)
    if not total or int(total[1]) != len(rows):
        raise RuntimeError(
            f"hermes skills check: read {len(rows)} rows, its summary says {total and total[1]}"
        )
    return rows
