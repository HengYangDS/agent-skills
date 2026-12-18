#!/usr/bin/env python3
"""Check that the skills the agents load agree with the Skills Manager.

It reads the Manager's own records and each agent's native files and commands
and prints one line per finding. A finding is new unless the config beside
this script (`skills-consistency.json`, key `accepted`) names it with a reason.
Kinds:

  missing_link   the Manager deploys a skill to an agent, but the agent's root
                 holds no link to that library package
  extra_link     the root links a library package the Manager does not deploy
                 there, or links one package twice
  broken_link    a link under an agent root resolves to nothing
  unmanaged      a real skill folder, or a link outside the library, in the root
                 of a declared agent; Hermes folders that its bundled manifest or
                 hub lock owns are not counted
  other_agent    a library link in the root of a Manager agent not declared
  allow_missing  opencode: a deployed skill, a skill of a declared plugin, or a
                 declared extra that the skill rules do not allow; opencode
                 names a skill by its folder, and the last matching rule wins
  allow_stale    opencode: an allow rule that matches none of those
  allow_open     opencode: a skill no rule names is not denied
  plugin         a declared plugin is missing, disabled, or at different
                 versions across the declared agents
  hermes_hub     `hermes skills check` reports a hub skill not up to date
  update         the Manager's upstream check finds a newer revision
                 (keyed name@revision, so a later revision is new again)
  check_error    the Manager's upstream check failed for a skill
  content_changed a library package's files or executable bits no longer hash
                 to the content_hash the Manager recorded; the recorded hash
                 stays as it was, so the finding repeats until someone reviews
                 the change and the Manager records it
  pin_drift      a package pinned in intent.toml (`[[pin]]`) is at another
                 branch or revision in the Manager, or its remote moved
  evidence_missing  a deployed package x harness pair has no row in
                 evals/evidence.json
  evidence_expired  a row in evals/evidence.json names a content hash (or
                 package) the library no longer holds; old evidence awaits re-review
  candidate_overdue a candidate in evals/evidence.json is past its date with
                 no conclusion
  native_missing a skill the Manager deploys to codex or hermes is not in that
                 agent's own skill list (`codex debug prompt-input`,
                 `hermes skills list`)
  read_error     a source could not be read, or a declared agent has no root;
                 the other sources are still checked

It installs, deploys and deletes nothing. Two native commands write their own
state as they do when the apps run them: the Manager's list commands take its
lock and touch a timestamp in its database, and `skills check --all` stores
what it found. It reads no list from Claude Code, which has no command that
lists its skills, or from opencode, whose list comes from its background
service: on 2026-12-18 that list went from 175 entries to 27 within 36 minutes
with no configuration change, and a private server listed no user skill at all. That check reuses results younger than a few hours (on 12-17 a
cold run took 283 s and a repeat 42 minutes later under 10 s), so a daily run
reads upstream afresh. `--no-updates` skips it.

Exit codes: 0 no new finding; 2 a new finding; 1 a source could not be read.
"""

import argparse
import fnmatch
import hashlib
import json
import os
import re
import signal
import sqlite3
import struct
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path

CONFIG = Path(__file__).resolve().with_name("skills-consistency.json")
INTENT = Path(__file__).resolve().parent.parent / "intent.toml"
EVIDENCE = Path(__file__).resolve().parent.parent / "evals" / "evidence.json"
SM = "skills-manager-cli"
TIMEOUT = 60
# The daily audit wraps this script in `timeout 1200`; a cold `skills check --all`
# took ~897 s on 2026-12-18 (195 packages), so 900 s had no margin. The other
# reads take ~6 s, leaving ~70 s before the outer bound.
UPDATE_TIMEOUT = 1120
DEPTH = 3  # Hermes keeps skills in category folders, e.g. mlops/inference/llama-cpp
PLAIN = {"TERM": "dumb", "NO_COLOR": "1", "COLUMNS": "200"}
ANSI = re.compile(r"\x1b\[[0-9;]*m")
# The Manager's content_hash scope: same names, same walk, same byte stream.
IGNORED = {".git", ".DS_Store", "Thumbs.db", ".gitignore", "__pycache__"}
MOVING_BRANCHES = {"main", "master", "trunk", "develop", "dev", "HEAD"}


def run(cmd, timeout=TIMEOUT, env=None):
    """Run one command with closed stdin and a deadline; kill its whole group on timeout."""
    proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, cwd="/", start_new_session=True, env={**os.environ, **(env or {})})
    try:
        out, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, signal.SIGKILL)
        proc.communicate()
        raise RuntimeError(f"{' '.join(cmd[:4])} timed out after {timeout} s") from None
    if proc.returncode:
        raise RuntimeError(f"{' '.join(cmd[:4])} exited {proc.returncode}: {err.strip()[:200]}")
    return out


def managed_harnesses(intent_path=INTENT):
    """The harnesses declared in intent.toml (the audit's Python 3.9 has no tomllib)."""
    text = Path(intent_path).read_text()
    managed = re.search(r"^\[managed\]\s*$(.*?)(?=^\[|\Z)", text, re.M | re.S)
    match = managed and re.search(r"^\s*harnesses\s*=\s*\[([^\]]*)\]", managed[1], re.M)
    names = re.findall(r'"([^"]+)"', match[1]) if match else []
    if not names:
        raise RuntimeError(f"{intent_path}: no managed.harnesses list")
    return names


def load_config(path=CONFIG):
    """The check's config; without its own agent list, the managed harnesses come from intent.toml."""
    config = json.loads(Path(path).read_text())
    if "agents" not in config:
        config["agents"] = managed_harnesses()
    return config


def scan(root, library):
    """(Each skill entry under root as (relative path, kind, library folder or target), folders not listed)."""
    entries, errors = [], []

    def walk(folder, level):
        try:
            children = sorted(folder.iterdir())
        except OSError as error:
            errors.append((str(folder), str(error)))
            return
        for child in children:
            if child.name.startswith("."):
                continue
            rel = child.relative_to(root).as_posix()
            if child.is_symlink():
                target = Path(os.path.realpath(child))
                if not target.exists():
                    entries.append((rel, "broken", os.readlink(child)))
                elif target.parent == library:
                    entries.append((rel, "library", target.name))
                else:
                    entries.append((rel, "foreign", str(target)))
            elif child.is_dir():
                if (child / "SKILL.md").is_file():
                    entries.append((rel, "folder", None))
                elif level < DEPTH:
                    walk(child, level + 1)

    walk(root, 1)
    return entries, errors


def hermes_native(root):
    """Folders Hermes itself owns: bundled seeds by name, hub installs by path."""
    names, paths = set(), set()
    manifest = root / ".bundled_manifest"
    if manifest.is_file():
        names = {line.split(":", 1)[0] for line in manifest.read_text().splitlines() if ":" in line}
    lock = root / ".hub" / "lock.json"
    if lock.is_file():
        paths = {v.get("install_path") for v in json.loads(lock.read_text()).get("installed", {}).values()}
    return names, paths


def newest_packages(cache):
    """opencode's npm plugin cache: the newest copy of each top-level package."""
    found = {}
    npm = cache / "npm"
    keys = {m.parent.parent for m in [*npm.glob("*/*/node_modules"), *npm.glob("*/*/*/node_modules")]}
    for key in sorted(keys):
        modules = max(key.glob("*/node_modules"), key=lambda m: m.parent.name)
        for manifest in [*modules.glob("*/package.json"), *modules.glob("@*/*/package.json")]:
            try:
                data = json.loads(manifest.read_text())
            except (OSError, ValueError):
                continue
            found[data.get("name", "").rsplit("/", 1)[-1]] = (data.get("version"), manifest.parent)
    return found


def package_name(spec):
    """superpowers@git+https://…#v7.1.0 -> superpowers; @scope/ponytail -> ponytail."""
    if isinstance(spec, dict):
        spec = spec.get("package") or spec.get("name") or ""
    return re.match(r"(?:@[^/]+/)?([^@]*)", spec)[1]


def read_opencode(run):
    """The skill rules and plugins opencode merged from its config files, in order."""
    paths = dict(line.split(None, 1) for line in run(["opencode", "debug", "paths"]).splitlines() if line.strip())
    docs = json.loads(run(["opencode", "debug", "config"]))
    if not any("permissions" in (doc.get("info") or {}) for doc in docs):
        raise RuntimeError("opencode debug config shows no permissions")
    rules, specs = [], []
    for doc in docs:
        info = doc.get("info") or {}
        for rule in info.get("permissions") or []:
            if not (isinstance(rule, dict) and isinstance(rule.get("resource"), str) and rule.get("effect")):
                raise RuntimeError(f"unexpected opencode rule {rule!r:.80}")
            if rule.get("action") == "skill":
                rules.append((rule["resource"], rule["effect"]))
        specs += info.get("plugins") or []
    return {"rules": rules, "enabled": {package_name(s) for s in specs},
            "packages": newest_packages(Path(paths["cache"].strip()))}


def read_plugins(agent, run, opencode=None):
    """{plugin: (version, enabled)} from each agent's own plugin list; an enabled copy wins a duplicate name."""
    if agent == "claude_code":
        rows = [(p["id"].split("@")[0], p.get("version"), bool(p.get("enabled")))
                for p in json.loads(run(["claude", "plugin", "list", "--json"]))]
    elif agent == "codex":
        rows = [(p["name"], p.get("version"), bool(p.get("enabled")))
                for p in json.loads(run(["codex", "plugin", "list", "--json"]))["installed"]]
    elif agent == "hermes":
        rows = [(p["name"], p.get("version"), p.get("status") == "enabled")
                for p in json.loads(run(["hermes", "plugins", "list", "--json"]))]
    else:
        rows = [(name, version, name in opencode["enabled"]) for name, (version, _) in opencode["packages"].items()]
    found = {}
    for name, version, enabled in rows:
        if name not in found or enabled:
            found[name] = (version, enabled)
    return found


def skill_name(path):
    """The `name` in a SKILL.md front matter, or None."""
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            head = handle.read(4096)
    except OSError:
        return None
    block = re.match(r"^---\s*\n(.*?)\n---", head, re.S)
    match = block and re.search(r"^name:\s*(.+?)\s*$", block[1], re.M)
    return match.group(1).strip("'\"") if match else None


def codex_catalog(run, root):
    """(Packages Codex's own prompt lists under its skills root, those it leaves out on purpose).

    Codex leaves a skill out when its `agents/openai.yaml` sets `allow_implicit_invocation:
    false` (measured in an isolated CODEX_HOME on 2026-12-18); it stays invocable by name.
    """
    items = json.loads(run(["codex", "debug", "prompt-input"]))
    text = next((str(part.get("text")) for item in items if isinstance(item, dict)
                 for part in item.get("content") or [] if isinstance(part, dict)
                 and "<skills_instructions>" in str(part.get("text"))), "")
    roots = dict(re.findall(r"^- `(r\d+)` = `([^`]+)`$", text, re.M))
    entries = re.findall(r"^- \S+: \(file: (r\d+)/(.+)\)$", text, re.M)
    if not entries:
        raise RuntimeError("codex debug prompt-input lists no skills")
    listed = {rel.split("/", 1)[0] for alias, rel in entries
              if roots.get(alias) in (str(root), os.path.realpath(root))}
    manual = set()
    for name in os.listdir(root):
        try:
            policy = (root / name / "agents" / "openai.yaml").read_text()
        except OSError:
            continue
        if re.search(r"^\s*allow_implicit_invocation:\s*false\s*$", policy, re.M):
            manual.add(name)
    return listed, manual


def hermes_catalog(run, root, entries):
    """(Library packages `hermes skills list` shows, matched by the `name` in each SKILL.md)."""
    text = ANSI.sub("", run(["hermes", "skills", "list", "--enabled-only"], env=PLAIN))
    rows = [[cell.strip() for cell in line.split("│")[1:-1]] for line in text.splitlines()]
    names = [cells[0] for cells in rows if len(cells) == 5 and cells[0] and cells[0] != "Name"]
    total = re.search(r"(\d+) enabled shown", text)
    if not total or int(total[1]) != len(names):
        raise RuntimeError(f"hermes skills list: read {len(names)} names, its summary says {total and total[1]}")
    if any("…" in name for name in names):
        raise RuntimeError("hermes skills list truncates names; raise COLUMNS")
    return {target for rel, kind, target in entries
            if kind == "library" and skill_name(root / rel / "SKILL.md") in names}, set()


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
        raise RuntimeError(f"hermes skills check: read {len(rows)} rows, its summary says {total and total[1]}")
    return rows


def tree_hash(root):
    """The Manager's content_hash of a package tree: sorted paths, file bytes, executable bits.

    Mirrors content_hash.rs so a live tree can be compared with the recorded hash.
    Rust sorts PathBufs by components, not by the joined string: `a/b.md` sorts
    before `a-b.md`, and `x/y.md` before `x.md`. Sorting the relative paths as
    plain strings misorders such siblings and reports a false content change.
    """
    entries = []
    for folder, folders, files in os.walk(root):
        folders[:] = [name for name in folders if name not in IGNORED]
        for name in files:
            if name in IGNORED or name.endswith(".pyc"):
                continue
            path = os.path.join(folder, name)
            if os.path.isfile(path) and not os.path.islink(path):
                relative = os.path.relpath(path, root).replace(os.sep, "/")
                entries.append((tuple(relative.split("/")), relative, path))
    entries.sort()
    digest = hashlib.sha256()
    for _, relative, path in entries:
        digest.update(relative.encode("utf-8", "surrogateescape"))
        with open(path, "rb") as handle:
            digest.update(handle.read())
        digest.update(struct.pack("<I", os.stat(path).st_mode & 0o111))
    return digest.hexdigest()


def read_db_skills(db_path):
    """name -> the Manager's record of each skill. Older SQLite refuses mode=ro on a WAL file
    with no -shm beside it; retry as immutable."""
    columns = "name, central_path, content_hash, source_branch, source_revision, remote_revision, update_status"
    for query in ("mode=ro", "mode=ro&immutable=1"):
        try:
            db = sqlite3.connect(f"file:{db_path}?{query}", uri=True)
            try:
                rows = db.execute(f"select {columns} from skills").fetchall()
            finally:
                db.close()
            keys = ("name", "central_path", "content_hash", "source_branch", "source_revision",
                    "remote_revision", "update_status")
            return {row[0]: dict(zip(keys, row)) for row in rows}
        except sqlite3.OperationalError:
            wal = Path(f"{db_path}-wal")
            if query.endswith("immutable=1") or (wal.is_file() and wal.stat().st_size):
                raise


def read_pins(intent_path=INTENT):
    """[[pin]] blocks from intent.toml: the packages whose source is pinned to a tag."""
    text = Path(intent_path).read_text()
    pins = []
    for block in re.finditer(r"^\[\[pin\]\]\s*$(.*?)(?=^\[|\Z)", text, re.M | re.S):
        fields = dict(re.findall(r'^\s*(\w+)\s*=\s*"([^"]*)"', block[1], re.M))
        if not all(fields.get(key) for key in ("package", "branch", "revision")):
            raise RuntimeError(f"incomplete [[pin]] block: {fields}")
        pins.append(fields)
    return pins


def read_evidence(path=EVIDENCE):
    """(rows, candidates) from evals/evidence.json."""
    data = json.loads(Path(path).read_text())
    if data.get("schema_version") != 1:
        raise RuntimeError(f"{path}: schema_version must be 1")
    return data.get("rows", []), data.get("candidates", [])


def read_updates(run, db_path):
    """The Manager's upstream check, with the remote revision from its own database."""
    checked = json.loads(run([SM, "--json", "skills", "check", "--all"], UPDATE_TIMEOUT))
    revisions = {name: row["remote_revision"] for name, row in read_db_skills(db_path).items()}
    return [(c["name"], c.get("update_status"), revisions.get(c["name"]), c.get("last_check_error"))
            for c in checked if not c.get("skipped")]


def read_state(config, run=run, updates=True):
    """Every fact the checks need, read once; a failed source becomes a read_error."""
    state = {"errors": []}

    def guard(name, read):
        try:
            return read()
        except Exception as error:  # noqa: BLE001 -- one source failing must not hide the others
            state["errors"].append((name, str(error)))
            return None

    repo = json.loads(run([SM, "--json", "repo", "status"]))
    library = Path(os.path.realpath(repo["skills_dir"]))
    state["skills"] = [{"name": s["name"], "dir": Path(s["path"]).name, "deployed_to": s["deployed_to"]}
                       for s in json.loads(run([SM, "--json", "skills", "list"]))]
    roots = {a["key"]: Path(a["skills_dir"]) for a in json.loads(run([SM, "--json", "agents", "list"]))}
    state["roots"] = {}
    for key, root in roots.items():
        if root.is_dir():
            entries, scan_errors = scan(root, library)
            state["roots"][key] = entries
            state["errors"] += [(f"{key} scan", f"{folder}: {error}") for folder, error in scan_errors]
    state["errors"] += [(f"{agent} root", "not found") for agent in config["agents"] if agent not in state["roots"]]
    if "hermes" in roots:
        state["hermes_native"] = guard("hermes native files", lambda: hermes_native(roots["hermes"]))
    if "opencode" in config["agents"]:
        state["opencode"] = guard("opencode config", lambda: read_opencode(run))
    state["plugins"] = {agent: guard(f"{agent} plugins", lambda a=agent: read_plugins(a, run, state.get("opencode")))
                        for agent in config["agents"] if agent != "opencode" or state.get("opencode")}
    if "hermes" in config["agents"]:
        state["hub"] = guard("hermes skills check", lambda: read_hub(run))
    state["native"] = {}
    for agent, read in {"codex": lambda: codex_catalog(run, roots["codex"]),
                        "hermes": lambda: hermes_catalog(run, roots["hermes"],
                                                         state["roots"].get("hermes", []))}.items():
        if agent in state["roots"]:
            listed = guard(f"{agent} skill list", read)
            if listed is not None:
                state["native"][agent] = listed
    if updates:
        state["updates"] = guard("skills check --all", lambda: read_updates(run, repo["db_path"]))
    state["library"] = guard("library rows", lambda: read_db_skills(repo["db_path"]))
    state["live_hashes"] = {}
    for name, row in (state["library"] or {}).items():
        try:
            state["live_hashes"][name] = tree_hash(row["central_path"])
        except OSError as error:
            state["errors"].append((f"hash {name}", str(error)))
    state["pins"] = guard("intent pins", read_pins)
    state["evidence"] = guard("evals evidence", read_evidence)
    return state


def effect(rules, name):
    """opencode's verdict for a skill: the last matching rule wins; none matching allows."""
    return next((verdict for pattern, verdict in reversed(rules) if fnmatch.fnmatchcase(name, pattern)), "allow")


def expected_opencode_skills(state, config):
    """Skill folder names opencode's rules should allow: deployed, plugin and declared extra."""
    opencode = state.get("opencode") or {}
    enabled = opencode.get("enabled", set())
    plugin_skills = {f.parent.name for name, (_, folder) in opencode.get("packages", {}).items()
                     if name in config["plugins"] and name in enabled for f in folder.glob("skills/*/SKILL.md")}
    return ({s["dir"] for s in state["skills"] if "opencode" in s["deployed_to"]} | plugin_skills
            | set(config.get("opencode_allow_extra", {})))


def findings(state, config, today=None):
    """All findings as (kind, key, detail); pure, so the tests can feed it a state."""
    out = [("read_error", name, error) for name, error in state["errors"]]
    library = state.get("library") or {}
    for name, live in sorted((state.get("live_hashes") or {}).items()):
        recorded = (library.get(name) or {}).get("content_hash")
        if recorded and live != recorded:
            out.append(("content_changed", name,
                        f"live {live[:12]} != recorded {recorded[:12]}; needs re-review"))
    for pin in state.get("pins") or []:
        row = library.get(pin["package"])
        if not row:
            out.append(("pin_drift", pin["package"], "pinned in intent, not in the library"))
        elif row["source_branch"] != pin["branch"] or row["source_revision"] != pin["revision"]:
            out.append(("pin_drift", pin["package"],
                        f"at {row['source_branch'] or 'default branch'} {(row['source_revision'] or '')[:12]}, "
                        f"pinned {pin['branch']} {pin['revision'][:12]}"))
        elif row["remote_revision"] and row["remote_revision"] != pin["revision"]:
            out.append(("pin_drift", pin["package"],
                        f"remote {row['remote_revision'][:12]} != pinned {pin['revision'][:12]}"))
    evidence = state.get("evidence")
    if evidence is not None:
        rows, candidates = evidence
        deployed = {(s["name"], harness) for s in state["skills"] for harness in s["deployed_to"]}
        recorded_pairs = set()
        for row in rows:
            pair = f"{row['package']}:{row['harness']}"
            recorded_pairs.add((row["package"], row["harness"]))
            current = library.get(row["package"])
            if not current:
                out.append(("evidence_expired", pair, "package not in the library"))
            elif current["content_hash"] != row["revision"]:
                now = current["content_hash"] or ""
                out.append(("evidence_expired", pair,
                            f"recorded at {row['revision'][:12]}, content hash now {now[:12]}"))
        out += [("evidence_missing", f"{package}:{harness}", "deployed, no evidence row")
                for package, harness in sorted(deployed - recorded_pairs)]
        today = today or date.today().isoformat()
        out += [("candidate_overdue", c["package"], f"due {c['by']}, no conclusion") for c in candidates
                if not c.get("conclusion") and c.get("by") and c["by"] < today]
    declared = config["agents"]
    native_names, native_paths = state.get("hermes_native") or (set(), set())
    for agent, entries in state["roots"].items():
        linked = [target for _, kind, target in entries if kind == "library"]
        out += [("broken_link", f"{agent}:{rel}", target) for rel, kind, target in entries if kind == "broken"]
        if agent not in declared:
            out += [("other_agent", f"{agent}:{name}", "library link") for name in sorted(set(linked))]
            continue
        want = {s["dir"] for s in state["skills"] if agent in s["deployed_to"]}
        out += [("missing_link", f"{agent}:{name}", "deployed, no link") for name in sorted(want - set(linked))]
        out += [("extra_link", f"{agent}:{name}", "linked, not deployed") for name in sorted(set(linked) - want)]
        out += [("extra_link", f"{agent}:{name}", "linked twice") for name in sorted({n for n in linked if linked.count(n) > 1})]
        for rel, kind, target in entries:
            native = agent == "hermes" and (rel in native_paths or (kind == "folder" and rel.rsplit("/", 1)[-1] in native_names))
            if kind in ("folder", "foreign") and not native:
                out.append(("unmanaged", f"{agent}:{rel}", target or "real folder"))
    opencode = state.get("opencode")
    if opencode:
        rules = opencode["rules"]
        expected = expected_opencode_skills(state, config)
        if effect(rules, "\0no-such-skill") != "deny":
            out.append(("allow_open", "opencode", "a skill no rule names is allowed"))
        out += [("allow_missing", name, "not allowed") for name in sorted(expected) if effect(rules, name) != "allow"]
        out += [("allow_stale", pattern, "matches no deployed, plugin or declared skill") for pattern, verdict in rules
                if verdict == "allow" and pattern != "*" and not any(fnmatch.fnmatchcase(n, pattern) for n in expected)]
    for agent, (listed, manual) in (state.get("native") or {}).items():
        want = {s["dir"] for s in state["skills"] if agent in s["deployed_to"]}
        out += [("native_missing", f"{agent}:{name}", "deployed, not in the harness's own skill list")
                for name in sorted(want - listed - manual)]
    plugins = state.get("plugins") or {}
    for plugin in config["plugins"]:
        seen = {agent: (found or {}).get(plugin) for agent, found in plugins.items() if found is not None}
        missing = [agent for agent, value in seen.items() if not value or not value[1]]
        versions = {value[0] for value in seen.values() if value and value[1]}
        if missing or len(versions) > 1:
            detail = ", ".join(f"{a} {v[0] if v else '-'}{'' if v and v[1] else ' off'}" for a, v in sorted(seen.items()))
            out.append(("plugin", plugin, detail))
    out += [("hermes_hub", name, status) for name, status in state.get("hub") or [] if status != "up_to_date"]
    for name, status, revision, error in state.get("updates") or []:
        if error:
            out.append(("check_error", name, error[:160]))
        elif status != "up_to_date":
            out.append(("update", f"{name}@{(revision or '?')[:12]}", status))
    return out


def judge(found, accepted):
    """Split findings into new and accepted; list accepted entries no longer seen."""
    keys = [f"{kind}:{key}" for kind, key, _ in found]
    matched = lambda pattern: [k for k in keys if fnmatch.fnmatchcase(k, pattern)]
    accepted_keys = {k for entry in accepted for k in matched(entry["finding"])}
    new = [f for f, k in zip(found, keys) if k not in accepted_keys]
    old = [f for f, k in zip(found, keys) if k in accepted_keys]
    unseen = [entry["finding"] for entry in accepted if not matched(entry["finding"])]
    return new, old, unseen


def report(new, old, unseen, now):
    lines = [f"技能一致性 {now:%m-%d %H:%M}：新问题 {len(new)}，已接受 {len(old)}"]
    lines += [f"  {kind}  {key}  {detail}" for kind, key, detail in new]
    if unseen:
        lines.append(f"已接受但这次没出现（可从配置里删去）：{', '.join(unseen)}")
    return "\n".join(lines)


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--json", action="store_true", help="print the findings as JSON")
    parser.add_argument("--no-updates", action="store_true", help="skip the upstream check")
    parser.add_argument("--config", type=Path, default=CONFIG)
    args = parser.parse_args(argv)
    try:
        config = load_config(args.config)
    except Exception as error:  # noqa: BLE001 -- without a config nothing can be checked
        print(f"技能一致性：读不到配置：{error}", file=sys.stderr)
        return 1
    try:
        state = read_state(config, updates=not args.no_updates)
    except Exception as error:  # noqa: BLE001 -- without the Manager's records nothing can be judged
        print(f"技能一致性：读不到 Skills Manager：{error}", file=sys.stderr)
        return 1
    found = findings(state, config)
    new, old, unseen = judge(found, config.get("accepted", []))
    if state["errors"]:
        unseen = []  # a source that was not read cannot show an accepted finding is gone
    elif args.no_updates:
        unseen = [u for u in unseen if not u.startswith(("update:", "check_error:"))]
    if args.json:
        rows = lambda items: [dict(zip(("kind", "key", "detail"), f)) for f in items]
        print(json.dumps({"new": rows(new), "accepted": rows(old), "unseen": unseen}, ensure_ascii=False, indent=1))
    else:
        print(report(new, old, unseen, datetime.now()))
    if state["errors"]:
        return 1
    return 2 if new else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
