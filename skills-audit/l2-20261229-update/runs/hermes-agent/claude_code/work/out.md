# Creating a new Hermes Agent skill from scratch (installed Hermes on this machine)

Verified read-only against the installed Hermes on 2026-12-29:
- CLI: `/Users/yheng/.local/bin/hermes` -> `/Users/yheng/.hermes/hermes-agent/.hermes/bin/hermes`
- Version: Hermes Agent v1.0.8 (2026.9.24), install method git, install dir `/Users/yheng/.hermes/hermes-agent`
- `HERMES_HOME` is unset in the shell; Hermes defaults to `/Users/yheng/.hermes`
- Config: `/Users/yheng/.hermes/config.yaml`

## Where the files go

| What | Path on this machine |
|---|---|
| Skills root (profile) | `/Users/yheng/.hermes/skills/` |
| New skill, no category | `/Users/yheng/.hermes/skills/<name>/SKILL.md` |
| New skill, with category | `/Users/yheng/.hermes/skills/<category>/<name>/SKILL.md` |
| Supporting files | `<skill dir>/references/*.md`, `<skill dir>/templates/*`, `<skill dir>/scripts/*`, `<skill dir>/assets/*` |
| Staged skill writes (awaiting approval) | `/Users/yheng/.hermes/pending/skills/<8-hex-id>.json` |

Why `/Users/yheng/.hermes/skills/`:
- `hermes_constants.py:1634` — `get_skills_dir()` returns `get_hermes_home() / "skills"`.
- `skills.create_dir` is not set in `/Users/yheng/.hermes/config.yaml` (the `skills:` block has only `external_dirs`, `creation_nudge_interval: 15`, `write_approval: true`), so `_resolve_skill_dir()` (`tools/skill_manager_tool.py:233`) falls back to the profile skills dir.
- Other roots Hermes also scans (not where `create` writes):
  - `skills.external_dirs` in `config.yaml`: `/Users/yheng/.agents/skills`, `/Users/yheng/.omh/skills`
  - Trusted project-local dirs (`agent/skill_utils.py`): `<project root>/.hermes/skills/` and `<project root>/.agents/skills/`, only after `hermes skills trust <path>`

## How to create one

### 1. Inside a Hermes session: the `skill_manage` tool (the normal way)

Hermes has a built-in tool `skill_manage` (toolset `skills`). Ask Hermes to create the skill, or the agent calls:

```
skill_manage(
  action="create",
  name="my-skill",
  category="devops",            # optional; becomes the subdirectory
  content="""---
name: my-skill
description: Use when <trigger>. <one-sentence behavior>.
---

# My Skill

## When to Use
- ...

## Procedure
1. ...
"""
)
```

Batch shape (advertised schema, `tools/skill_manager_tool.py`):

```
skill_manage(operations=[{"action": "create", "name": "my-skill", "category": "devops", "content": "<full SKILL.md text>"}])
```

Add supporting files after create:

```
skill_manage(action="write_file", name="my-skill", file_path="references/example.md", file_content="...")
```

### 2. `skills.write_approval: true` on this machine — writes are staged first

`/Users/yheng/.hermes/config.yaml` sets `write_approval: true` under `skills:`. Per `approval/write_approval.py`, every `skill_manage` write (create included) is staged to `/Users/yheng/.hermes/pending/skills/<id>.json`; the tool returns `{"success": true, "staged": true, "pending_id": "<id>", ...}`. Nothing lands in `/Users/yheng/.hermes/skills/` until approved.

Approve inside a Hermes CLI session (`hermes_cli/write_approval_commands.py`, `hermes_cli/cli_commands_mixin.py`):

```
/skills pending          # list staged skill writes with their ids
/skills diff <id>        # show the full diff of one staged write
/skills approve <id>     # apply it (writes ~/.hermes/skills/[<category>/]<name>/SKILL.md)
/skills approve all      # apply every staged skill write
/skills reject <id>      # discard it
/skills approval off     # turn the gate off so future creates write directly
```

As of this check, 4 staged skill writes exist in `/Users/yheng/.hermes/pending/skills/` (`266f57b7.json`, `4cbf4f1e.json`, `55dcc43c.json`, `697d614d.json`).

### 3. From a conversation: `/learn`

The CLI slash command `/learn <source>` (`hermes_cli/commands.py:266`, `agent/learn_prompt.py`, `hermes_cli/cli_commands_mixin.py:1149`) queues a turn that has Hermes author the skill with `skill_manage` (`action="create"`, or patch/extend an existing skill). Same staging/approval applies.

### 4. Manually on disk (no approval gate)

The loader scans `~/.hermes/skills/**/SKILL.md`. The generic file tools do not consult `write_approval`, so writing the files directly works:

```sh
mkdir -p ~/.hermes/skills/<category>/<name>
cat > ~/.hermes/skills/<category>/<name>/SKILL.md <<'EOF'
---
name: <name>
description: Use when <trigger>. <one-sentence behavior>.
---

# <Name>

## When to Use
- ...

## Procedure
1. ...
EOF
```

Then reload in the running Hermes session with `/reload skills` (`hermes_cli/commands.py:292,396`), or start a new session.

## Validation rules `create` enforces (`tools/skill_manager_tool.py`)

- `name`: regex `^[a-z0-9][a-z0-9._-]*$`, max 64 chars. Must be unique across all scanned roots.
- `category`: optional, one directory name (no `/` or `\`), same character rule.
- `content` (SKILL.md):
  - must start with `---` (UTF-8 BOM tolerated);
  - frontmatter closed by a line `---` (`_FRONTMATTER_END_RE = r'\n---\s*\n'`);
  - YAML mapping with `name` and `description`;
  - non-empty body after the frontmatter;
  - `description` within the skill index width: 60 chars by default (`SKILL_PROMPT_DESC_LIMIT = 60`, `agent/skill_utils.py:811`; hard ceiling 1024);
  - total content max 100,000 chars (`MAX_SKILL_CONTENT_CHARS`).
- Supporting files via `write_file`: max 1 MiB each (`MAX_SKILL_FILE_BYTES = 1_048_576`); first path segment must be `references/`, `templates/`, `scripts/`, or `assets/` (`ALLOWED_SUBDIRS`).

## Commands to verify what is installed

```sh
hermes skills list --source local      # list local skills
hermes skills inspect <identifier>     # preview a skill
hermes skills trust <path>             # trust a project so ./.hermes/skills and ./.agents/skills load
```

Inside a Hermes session: `/skills`, `/reload skills`, `/help skills`.

## What the CLI does NOT offer

`hermes skills --help` lists only: `trust, untrust, browse, search, install, inspect, list, check, update, audit, uninstall, reset, list-modified, diff, opt-out, opt-in, repair-official, publish, snapshot, tap, config`. There is no `hermes skills create` subcommand. Creating a new skill from scratch is done through `skill_manage` inside Hermes (or by writing the files directly as in step 4).
