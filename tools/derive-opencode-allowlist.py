#!/usr/bin/env python3
"""Derive opencode's permission.skill allowlist from the Skills Manager and plugins.

The source is the same one `skills-consistency.py` checks against: the skills the
Manager deploys to opencode, the skills of the enabled plugins named in
`skills-consistency.json`, and its declared `opencode_allow_extra`. Dry run by
default: prints what `~/.config/opencode/opencode.json` would change. `--apply`
rewrites only `permission.skill`, keeping every other key as it was.

Run with any Python 3.9 or later: python3 -I tools/derive-opencode-allowlist.py [--apply]
"""

import argparse
import importlib.util
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG = HERE / "skills-consistency.json"
OPENCODE_CONFIG = Path.home() / ".config" / "opencode" / "opencode.json"


def load_check():
    spec = importlib.util.spec_from_file_location("skills_consistency", HERE / "skills-consistency.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def allowlist(expected):
    """Rules in opencode's last-match-wins order: deny everything, then allow each folder."""
    return {"*": "deny", **{name: "allow" for name in sorted(expected)}}


def changes(current, wanted):
    """(added, removed, changed names, same rules in another order) between the current rules and the wanted ones."""
    added = sorted(set(wanted) - set(current))
    removed = sorted(set(current) - set(wanted))
    changed = sorted(name for name in set(current) & set(wanted) if current[name] != wanted[name])
    reordered = set(current) == set(wanted) and list(current) != list(wanted)
    return added, removed, changed, reordered


def current_rules(text):
    """The permission.skill object of opencode.json; a string shorthand counts as empty; no permission object raises."""
    permission = json.loads(text).get("permission")
    if not isinstance(permission, dict):
        raise ValueError("opencode.json has no permission object")
    skill = permission.get("skill", {})
    return skill if isinstance(skill, dict) else {}


def render(text, wanted):
    """Return text with only permission.skill replaced."""
    data = json.loads(text)
    if not isinstance(data.get("permission"), dict):
        raise ValueError("opencode.json has no permission object")
    data["permission"]["skill"] = wanted
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--apply", action="store_true", help="write the derived allowlist to opencode.json")
    parser.add_argument("--file", type=Path, default=OPENCODE_CONFIG, help="opencode config file to compare or write")
    args = parser.parse_args(argv)
    check = load_check()
    config = json.loads(CONFIG.read_text())
    state = check.read_state({**config, "agents": ["opencode"]}, updates=False)
    if state["errors"]:
        print("derive-opencode-allowlist: source could not be read:", file=sys.stderr)
        for name, error in state["errors"]:
            print(f"  {name}: {error}", file=sys.stderr)
        return 1
    wanted = allowlist(check.expected_opencode_skills(state, config))
    text = args.file.read_text(encoding="utf-8")
    try:
        current = current_rules(text)
    except ValueError as error:
        print(f"derive-opencode-allowlist: {args.file}: {error}", file=sys.stderr)
        return 1
    added, removed, changed, reordered = changes(current, wanted)
    print(f"derived allowlist: {len(wanted) - 1} allowed names, '*' deny")
    print(f"{args.file}: {sum(v == 'allow' for v in current.values())} allowed names")
    for label, names in (("add", added), ("remove", removed), ("change", changed)):
        for name in names:
            print(f"  {label}: {name} {current.get(name, '-')} -> {wanted.get(name, '-')}")
    if reordered:
        print("  reorder: same rules, a different order")
    if not (added or removed or changed or reordered):
        print("already matches; nothing to write")
        return 0
    if not args.apply:
        print("dry run; pass --apply to write")
        return 0
    target = args.file.resolve()
    tmp = target.with_name(target.name + ".tmp")
    tmp.write_text(render(text, wanted), encoding="utf-8")
    os.replace(tmp, target)
    reread = json.loads(target.read_text(encoding="utf-8")).get("permission", {}).get("skill", {})
    if not isinstance(reread, dict) or list(reread.items()) != list(wanted.items()):
        print("write check failed: permission.skill does not read back as derived", file=sys.stderr)
        return 1
    print(f"wrote {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
