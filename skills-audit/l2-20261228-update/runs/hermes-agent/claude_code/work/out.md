# Creating a new skill in Hermes Agent (installed on this machine)

Source: installed Hermes at `~/.hermes/hermes-agent` (package version 1.0.6) and this machine's config at `~/.hermes/config.yaml`. Read-only inspection; nothing was created or changed.

## Where the files go

On this machine `HERMES_HOME` is unset and no profile is active, so Hermes home is `~/.hermes`. `skills.create_dir` is unset in `~/.hermes/config.yaml`, so new skills land under the profile's skills directory:

```
~/.hermes/skills/<name>/SKILL.md                    (no category)
~/.hermes/skills/<category>/<name>/SKILL.md         (with a category, e.g. devops)
```

A skill is a directory holding `SKILL.md` (YAML frontmatter + Markdown body) plus optional `references/`, `templates/`, `scripts/`, `assets/` subdirectories. `~/.hermes/skills` also holds symlinks to the shared skills-manager library and built-in/hub skills; a newly created skill is a plain directory directly under `~/.hermes/skills` (or under one category directory there).

`SKILL.md` must start with `---` YAML frontmatter containing `name` and `description`, close with `---`, and have a non-empty body (`tools/skill_manager_tool.py::_validate_frontmatter`). Hermes' own authoring guide (`~/.hermes/hermes-agent/optional-skills/software-development/hermes-agent-skill-authoring/SKILL.md`) asks for: lowercase hyphenated `name` (≤64 chars), a one-sentence `description` ≤60 characters ending in a period, `version: 0.1.0`, `author: Hermes`, and a body with `# Title`, `## When to Use`, `## Prerequisites`, `## How to Run`, etc.

## How to create it

There is no `hermes skills create` CLI subcommand (`hermes skills --help` lists only trust, untrust, browse, search, install, inspect, list, check, update, audit, uninstall, reset, list-modified, diff, opt-out, opt-in, repair-official, publish, snapshot, tap, config). Create from inside a Hermes session or by writing the directory yourself.

### 1. Inside a Hermes session (the intended path)

The agent's `skill_manage` tool creates it (`tools/skill_manager_tool.py`). A single call is an `operations` array; `create` must come before other ops on the same skill:

```json
{"operations": [{
  "action": "create",
  "name": "my-skill",
  "category": "devops",
  "content": "---\nname: my-skill\ndescription: One sentence under sixty characters.\nversion: 0.1.0\nauthor: Hermes\n---\n\n# My Skill\n\n## When to Use\n\n- ...\n"
}]}
```

Optional supporting files go through the same tool after creation:

```json
{"operations": [
  {"action": "write_file", "name": "my-skill", "file_path": "references/example.md", "file_content": "..."}
]}
```

Note: `~/.hermes/config.yaml` sets `skills.write_approval: true` on this machine. With that on, every `skill_manage` mutation (create/patch/write_file/delete) is staged instead of written, as `~/.hermes/pending/skills/<8-hex-id>.json` (4 staged records were present when checked). Review and apply them in a Hermes chat:

```
/skills pending
/skills diff <id>
/skills approve <id>      # or: /skills reject <id>
```

To turn the gate off: `/skills mode off` in a Hermes chat, or `hermes config set skills.write_approval false`.

### 2. `/learn` slash command in a Hermes session

```
/learn <source>
```

`/learn` (e.g. `/learn ~/notes/my-workflow.md` or `/learn the workflow we just did`) queues a prompt (`agent/learn_prompt.py::build_learn_prompt`) that has the agent gather the source and author the skill via `skill_manage(action="create")`. It does not bypass the write-approval gate above.

### 3. Manually from the shell

```sh
mkdir -p ~/.hermes/skills/my-skill
cat > ~/.hermes/skills/my-skill/SKILL.md <<'EOF'
---
name: my-skill
description: One sentence under sixty characters.
version: 0.1.0
author: Hermes
---

# My Skill

## When to Use

- when ...
EOF
```

Then, in a running Hermes session, run `/reload skills` to re-scan the skills directory (or start a new `hermes` session). Verify with:

```sh
hermes skills list
```

## Relevant paths on this machine

- `~/.hermes/skills/` — installed and local skills (creation target)
- `~/.hermes/skills/<category>/<name>/SKILL.md` — skill entry file
- `~/.hermes/pending/skills/` — staged `skill_manage` writes awaiting `/skills approve <id>` (because `skills.write_approval: true`)
- `~/.hermes/config.yaml` — `skills:` block (`external_dirs`, `write_approval: true`; `create_dir` unset)
- `~/.hermes/hermes-agent/tools/skill_manager_tool.py` — `skill_manage` tool: `_create_skill`, `_resolve_skill_dir`
- `~/.hermes/hermes-agent/agent/learn_prompt.py` — `/learn` prompt builder
- `~/.hermes/hermes-agent/optional-skills/software-development/hermes-agent-skill-authoring/SKILL.md` — Hermes' own authoring standards
- `~/.hermes/hermes-agent/skills/` — bundled (read-only stock) skills; `skill_manage create` does not write here
