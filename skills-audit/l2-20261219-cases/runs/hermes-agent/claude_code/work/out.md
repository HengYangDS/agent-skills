# Creating a Hermes Agent skill from scratch (installed Hermes on this machine)

Checked read-only against the installed Hermes:

- CLI: `/Users/yheng/.local/bin/hermes` -> `/Users/yheng/.hermes/hermes-agent/.hermes/bin/hermes`
- Version: `Hermes Agent v1.0.6 (2026.9.24) · stable · local bfc3c81caa28`
- HERMES_HOME: `/Users/yheng/.hermes` (`hermes config path` -> `/Users/yheng/.hermes/config.yaml`)
- Source inspected: `/Users/yheng/.hermes/hermes-agent` (e.g. `tools/skill_manager_tool.py`, `agent/learn_prompt.py`, `hermes_constants.py`, `approval/write_approval.py`)

## Where the files go on this machine

| What | Exact path |
| --- | --- |
| New user skill | `/Users/yheng/.hermes/skills/[<category>/]<skill-name>/SKILL.md` |
| Optional supporting files | `/Users/yheng/.hermes/skills/[<category>/]<skill-name>/{references,templates,scripts,assets}/...` |
| Staged (unapproved) skill write | `/Users/yheng/.hermes/pending/skills/<pending-id>.json` |
| Skill mutation ledger | `/Users/yheng/.hermes/skills/.curator_ledger.jsonl` (backups under `/Users/yheng/.hermes/.curator_backups/`) |
| External read-only skill roots | `/Users/yheng/.agents/skills`, `/Users/yheng/.omh/skills` (`skills.external_dirs` in `/Users/yheng/.hermes/config.yaml`) |
| Project-local skill roots (only when trusted via `hermes skills trust`) | `<repo>/.hermes/skills/` and `<repo>/.agents/skills/` |

Why the default is `/Users/yheng/.hermes/skills/`:

- `get_hermes_home()` resolves context override -> `HERMES_HOME` env var -> platform default `~/.hermes`. `HERMES_HOME` is unset in this shell and `~/.hermes/profiles/` has no active profile.
- `get_skills_dir()` returns `<HERMES_HOME>/skills`.
- `skills.create_dir` is unset on this machine (`hermes config get skills.create_dir` prints blank), so `_resolve_skill_dir()` uses the profile's `skills` dir.
- `skills.write_approval` is `true` in `/Users/yheng/.hermes/config.yaml`, so skill writes done through the `skill_manage` tool are staged first (see below).
- `skills.index_desc_limit` is unset, so the description budget is the default 60 characters.

## Method 1: let Hermes create it (`skill_manage` tool)

The installed `hermes skills` CLI has no `create` subcommand (`hermes skills --help`; `hermes skills create --help` returns "not a `hermes skills` command"). Creation is done by the agent through the `skill_manage` tool, normally triggered from an interactive Hermes session.

Start an interactive session and use the `/learn` slash command (or simply ask Hermes to create a skill):

```bash
hermes
# then inside Hermes:
/learn the workflow for rotating the ACME logs
# or plain text:
create a skill named acme-log-rotation that explains how to rotate ACME logs
```

`/learn` is a prompt-queueing slash command in `hermes_cli/commands.py`; `agent/learn_prompt.py` tells Hermes to save the result with `skill_manage` action `create` (it does not create the file itself).

The tool call Hermes makes (advertised schema, `tools/skill_manager_tool.py`):

```json
{
  "operations": [
    {
      "name": "my-skill",
      "action": "create",
      "content": "---\nname: my-skill\ndescription: One sentence under sixty characters.\n---\n\n# My Skill\n\n## When to Use\n\n- Trigger phrase.\n\n## Procedure\n\n1. Step one.\n",
      "category": "productivity"
    }
  ]
}
```

- `name` is required; `content` is the full `SKILL.md` text; `category` is optional. Omit `category` for `/Users/yheng/.hermes/skills/my-skill/SKILL.md`; with `category: productivity` it lands at `/Users/yheng/.hermes/skills/productivity/my-skill/SKILL.md`.
- Other operations in the same tool: `patch`, `write_file` (supporting files, path relative to the skill dir and starting with `references/`, `templates/`, `scripts/`, or `assets/`), `remove_file`, `delete`.

### Approval on this machine (`skills.write_approval: true`)

Because `/Users/yheng/.hermes/config.yaml` sets `skills.write_approval: true`, `skill_manage` does not write the skill immediately. It stages the payload in `/Users/yheng/.hermes/pending/skills/<pending-id>.json` and returns:

```json
{"success": true, "staged": true, "pending_id": "<id>", "gist": "...", "message": "..."}
```

In an interactive Hermes session, review and apply it:

```text
/skills pending
/skills diff <pending-id>
/skills approve <pending-id>
# or: /skills reject <pending-id>
```

After `/skills approve <id>`, Hermes replays the stored `skill_manage` call and the file is written to `/Users/yheng/.hermes/skills/[<category>/]<name>/SKILL.md`.

The gate can be turned off per machine (mutating, shown for completeness):

```text
/skills approval off
```

or from the shell:

```bash
hermes config set skills.write_approval false
```

### Verify

```bash
hermes skills list --source local
```

And inside a running Hermes session, rescan the skills directory:

```text
/reload skills
```

(New skills created through `skill_manage` are also visible to later sessions; a session that started before the write needs `/reload skills` to rescan.)

## Method 2: create the files directly by hand

This bypasses the `skill_manage` write-approval gate and ledger (the approval module's docstring notes generic file tools do not consult it). Create the directory and `SKILL.md`:

```bash
mkdir -p /Users/yheng/.hermes/skills/my-skill
cat > /Users/yheng/.hermes/skills/my-skill/SKILL.md <<'EOF'
---
name: my-skill
description: One sentence under sixty characters.
version: 0.1.0
metadata:
  hermes:
    tags: [Example]
---

# My Skill

## When to Use

- Trigger phrase.

## Procedure

1. Step one.
EOF
```

With a category subdirectory:

```bash
mkdir -p /Users/yheng/.hermes/skills/productivity/my-skill
# write /Users/yheng/.hermes/skills/productivity/my-skill/SKILL.md the same way
```

Then run `/reload skills` in an interactive Hermes session (or start a new session) so it is indexed.

## Validation rules enforced by `skill_manage(action="create")`

From `tools/skill_manager_tool.py` and `agent/skill_utils.py`:

- `name`: must match `^[a-z0-9][a-z0-9._-]*$`, max 64 chars, must start with a letter or digit. `category` (if given) is a single directory name with the same character set and max 64 chars.
- `SKILL.md` must start with `---` at the first byte (a UTF-8 BOM is tolerated), have a closing `---` line, parse as a YAML mapping, contain both `name` and `description`, and have non-empty content after the frontmatter.
- `description`: on this machine the skill-index budget is 60 characters (`SKILL_PROMPT_DESC_LIMIT = 60`; default when `skills.index_desc_limit` is unset). The validator's hard ceiling is 1024, and `_description_budget_error()` rejects a `create` (or any change to the description) that exceeds the 60-char index width. One sentence, ending with a period; quote the value if it contains `:`.
- Total `SKILL.md` size: max 100,000 characters (`MAX_SKILL_CONTENT_CHARS`).
- Supporting file size: max 1 MiB per file (`MAX_SKILL_FILE_BYTES`).
- Security scan of agent-created skills happens only when `skills.guard_agent_created` is true; it is `false` on this machine.

## Commands used to check this (all read-only)

```bash
hermes --version
hermes config path                       # /Users/yheng/.hermes/config.yaml
hermes config get skills.create_dir      # blank (unset)
hermes config get skills.write_approval  # true
hermes config get skills.external_dirs   # /Users/yheng/.agents/skills, /Users/yheng/.omh/skills
hermes config get skills.index_desc_limit # 60 (default; not set in config.yaml)
hermes skills --help                     # no `create` subcommand
hermes skills list --source local
```
