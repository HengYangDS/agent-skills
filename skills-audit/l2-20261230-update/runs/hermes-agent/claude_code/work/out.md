# Creating a new skill in Hermes Agent on this machine

Installed Hermes: `hermes` v1.0.8 (2026.9.24), install dir `/Users/yheng/.hermes/hermes-agent`.
Source of truth for skills: `/Users/yheng/.hermes/skills/` (the default profile `default`).

## 1. Let the agent create it (normal route)

Inside `hermes chat`, either:

- `/learn <description, path, URL or notes>` — e.g. `/learn how I just deployed the staging server`.
  Hermes builds a standards-guided prompt and the agent authors the skill with `skill_manage`.
- Or just ask the agent to save the workflow as a skill; it calls the `skill_manage` tool:

```json
{"operations": [{"name": "my-skill", "action": "create", "category": "devops",
  "content": "---\nname: my-skill\ndescription: One sentence, 60 chars max.\n---\n\n# My Skill\n..."}]}
```

`skill_manage` actions: `create` (name, content, optional category), `patch`, `write_file`
(file_path must start with `references/`, `templates/`, `scripts/` or `assets/`), `remove_file`, `delete`.

### Approval gate is ON on this machine

`/Users/yheng/.hermes/config.yaml` has `skills.write_approval: true`, so every `skill_manage` write is
staged, not committed. Staged files sit in `/Users/yheng/.hermes/pending/skills/<8-hex-id>.json`
(4 are pending as of this reading). Review and apply them in chat:

```
/skills pending
/skills diff <id>
/skills approve <id>     # or 'all'
/skills reject <id>
```

## 2. Write the files by hand

```bash
mkdir -p ~/.hermes/skills/my-skill
cat > ~/.hermes/skills/my-skill/SKILL.md <<'EOF'
---
name: my-skill
description: One sentence, 60 chars max.
---

# My Skill

## When to Use
...
EOF
```

With a category: `~/.hermes/skills/<category>/<name>/SKILL.md` (category is one directory name,
e.g. `devops`). Supporting files go under the skill dir: `references/`, `templates/`, `scripts/`, `assets/`.

## Where files go on this machine

| Path | Purpose |
|-------|---------|
| `/Users/yheng/.hermes/skills/<name>/SKILL.md` | New skill, no category (this is the default) |
| `/Users/yheng/.hermes/skills/<category>/<name>/SKILL.md` | New skill with `category` |
| `/Users/yheng/.hermes/skills/<name>/{references,templates,scripts,assets}/` | Optional supporting files |
| `/Users/yheng/.hermes/pending/skills/<id>.json` | Staged writes awaiting `/skills approve` (write_approval is on) |
| `/Users/yheng/.hermes/skills/.archive/<name>/` | Curator archive (agent-created skills only, never deleted) |
| `/Users/yheng/.hermes/skills/.usage.json` | Usage/state ledger (`created_by: agent`) |
| `/Users/yheng/.hermes/skills/.hub/` | Skills Hub state (lock, quarantine, audit log) |

Related config on this machine (`/Users/yheng/.hermes/config.yaml`, `skills:` section):

```yaml
skills:
  external_dirs:
    - /Users/yheng/.agents/skills
    - /Users/yheng/.omh/skills
  creation_nudge_interval: 15
  write_approval: true
```

- `skills.create_dir` is not set, so new agent-created skills always land in `/Users/yheng/.hermes/skills/`.
- `external_dirs` are scanned read-only for new skills; they do not receive new skills.
- Precedence: project `.hermes/skills` → `~/.hermes/skills/` → `skills.create_dir` → `external_dirs`.
- Project-local skills (`<repo>/.hermes/skills/` or `<repo>/.agents/skills/`) load only after
  `hermes skills trust`.

## Rules the create call enforces

- `name`: `^[a-z0-9][a-z0-9._-]*$`, max 64 chars, must not already exist.
- `category`: optional, a single directory name (no `/`).
- `SKILL.md` must start with YAML frontmatter containing `name` and `description`, with a non-empty body.
- `description` on create must fit the skill index width: 60 chars by default (`SKILL_PROMPT_DESC_LIMIT`);
  hard maximum 1024.
- Advisory linter warns (does not block) on standards issues; `SKILL.md` body should stay under ~24k chars.
- Hand-written skills are user-owned; the curator only auto-archives skills recorded with `created_by: agent`.

## Verify and publish

```bash
hermes skills list                 # the new skill appears (source: local)
hermes skills inspect my-skill     # preview details
hermes skills publish /Users/yheng/.hermes/skills/my-skill --to github --repo <owner>/<repo>
```
