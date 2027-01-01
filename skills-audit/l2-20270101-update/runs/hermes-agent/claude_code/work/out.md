# Creating a new Hermes Agent skill on this machine

Read from the installed Hermes (v1.0.8, git install at `/Users/yheng/.hermes/hermes-agent`)
and the live config at `/Users/yheng/.hermes/config.yaml`. Nothing was changed.

## Where the files go

| What | Path on this machine |
|---|---|
| Hermes home (`HERMES_HOME` is unset; no profiles exist) | `/Users/yheng/.hermes` |
| New skill, no category | `/Users/yheng/.hermes/skills/<skill-name>/SKILL.md` |
| New skill, with category | `/Users/yheng/.hermes/skills/<category>/<skill-name>/SKILL.md` |
| Supporting files | `/Users/yheng/.hermes/skills/[<category>/]<skill-name>/references/`, `templates/`, `scripts/`, `assets/` |
| Staged (not yet approved) writes | `/Users/yheng/.hermes/pending/skills/<id>.json` |
| Other skill roots scanned (not the default creation target) | `/Users/yheng/.agents/skills`, `/Users/yheng/.omh/skills` |
| Project-local skills (need `hermes skills trust` in that repo) | `<repo>/.hermes/skills/`, `<repo>/.agents/skills/` |
| Bundled source skills (do not create here) | `/Users/yheng/.hermes/hermes-agent/skills/` |

Why the default is `~/.hermes/skills/`: `hermes config get skills` shows
`create_dir: ''` (empty = profile-local dir). `external_dirs` are only scanned;
new skills never land there.

## SKILL.md format

Required by the validator in `/Users/yheng/.hermes/hermes-agent/tools/skill_manager_tool.py`:

- Starts with YAML frontmatter (`---` ... `---`) containing `name` and `description`.
- Non-empty Markdown body after the frontmatter.
- `name`: lowercase letters, digits, `.`, `_`, `-`; must start with a letter or digit; max 64 chars.
- `description`: required; hard limit 1024 chars. The Hermes authoring standard and the default
  index budget (`skills.index_desc_limit: 60`) expect one sentence, trigger first, ending in a
  period, at most 60 chars.
- Total `SKILL.md` max 100,000 chars.

Minimal template:

```markdown
---
name: my-skill
description: Use when <trigger>. <what it does>.
---

# My Skill

## When to Use
...

## Procedure
1. ...

## Pitfalls
...

## Verification
...
```

Optional frontmatter fields (from the installed docs): `version`, `author`, `license`,
`platforms: [macos, linux, windows]`, `metadata.hermes.tags`, `metadata.hermes.category`,
`metadata.hermes.requires_toolsets`, `required_environment_variables`, etc.

## Three ways to create it

### 1. In a Hermes chat session (easiest): `/learn`

```
hermes
/learn how I deploy the staging server
/learn ~/projects/acme-sdk, focus on auth and pagination
/learn https://docs.example.com/api/quickstart
```

`/learn` is a registered slash command (`hermes_cli/commands.py`); the agent gathers the material
and writes the skill with `skill_manage`. In the desktop dashboard the Skills page has a
"Learn a skill" button.

### 2. Have Hermes call `skill_manage` (tool, toolset `skills`, on by default)

The agent-facing tool is `skill_manage`. `create` takes `name`, `content` (full SKILL.md text) and
an optional `category`:

```json
{
  "operations": [
    {
      "action": "create",
      "name": "my-skill",
      "category": "devops",
      "content": "---\nname: my-skill\ndescription: Use when <trigger>. <what it does>.\n---\n\n# My Skill\n\n## Procedure\n1. ...\n"
    },
    {
      "action": "write_file",
      "name": "my-skill",
      "file_path": "references/example.md",
      "file_content": "..."
    }
  ]
}
```

Other actions: `patch` (preferred for edits), `patch` with `content` (full rewrite), `delete`,
`write_file`, `remove_file`. `file_path` is relative to the skill directory and must start with
`references/`, `templates/`, `scripts/`, or `assets/`.

### 3. By hand on disk

```bash
mkdir -p /Users/yheng/.hermes/skills/my-skill
$EDITOR /Users/yheng/.hermes/skills/my-skill/SKILL.md
# optional supporting files
mkdir -p /Users/yheng/.hermes/skills/my-skill/references
```

Or with a category:

```bash
mkdir -p /Users/yheng/.hermes/skills/devops/my-skill
$EDITOR /Users/yheng/.hermes/skills/devops/my-skill/SKILL.md
```

Note: `hermes skills --help` has no `create` subcommand (only trust/install/list/publish/snapshot/
etc.). Creation is `/learn`, `skill_manage`, or writing the files directly.

## Local gate on this machine: `skills.write_approval: true`

`/Users/yheng/.hermes/config.yaml` has:

```yaml
skills:
  write_approval: true
```

So every `skill_manage` write (create/patch/write_file/delete) from a Hermes session is **staged**,
not committed, to `/Users/yheng/.hermes/pending/skills/<id>.json`. Approve it from inside a Hermes
session:

```
/skills pending
/skills diff <id>
/skills approve <id>     # or: /skills approve all
/skills reject <id>
/skills approval off     # turn the gate off (persists to config)
```

There are 4 staged skill writes sitting in `/Users/yheng/.hermes/pending/skills/` right now.
Writing the files by hand (route 3) bypasses this gate; the gate only covers `skill_manage`.

## Verify and share

```bash
hermes skills list                     # should list the new skill
hermes chat --toolsets skills -q "Use the my-skill skill to do Y"
hermes skills publish /Users/yheng/.hermes/skills/my-skill --to github --repo owner/repo
```

`hermes skills publish` accepts `--to github|clawhub` and `--repo <owner/repo>`.
