# Create a local Hermes skill on this Mac

For the current profile, put one file at `/Users/yheng/.hermes/skills/brief-notes/SKILL.md`. Replace `brief-notes` throughout with your own unique skill name. Hermes Agent v1.0.8 has no `hermes skills create` subcommand.

## Create it in Terminal

This example stops if the directory already exists. Keep the opening YAML block at the very top, match `name` to the folder, and describe when Hermes should use the instructions.

```sh
mkdir /Users/yheng/.hermes/skills/brief-notes &&
cat > /Users/yheng/.hermes/skills/brief-notes/SKILL.md <<'SKILL'
---
name: brief-notes
description: Use when turning rough notes into decisions and next steps.
---

# Brief notes

1. List confirmed decisions under Decisions.
2. Under Next steps, list each action with its owner and due date.
3. Mark missing owners or dates as unknown. Never infer them.
SKILL
```

Only `SKILL.md` is needed. Optional `references/`, `templates/`, `scripts/` and `assets/` go beside it. For a category, use a path such as `/Users/yheng/.hermes/skills/local/brief-notes/SKILL.md` instead. Leave existing Skills Manager links untouched.

Alternatively, in Hermes chat ask “Use skill_manage to create brief-notes with the SKILL.md below” and paste the file contents. The agent tool takes an `operations` array with one object containing `action: "create"`, `name: "brief-notes"` and `content` (the complete file). Use one creation method.

## Verify and try it

In Terminal, look for an enabled row, then open Hermes.

```sh
hermes skills list --enabled-only | grep -F brief-notes
hermes
```

In an already open Hermes chat, run `/reload skills` first. Then try this in chat.

```text
/brief-notes We agreed to ship Friday. Maya will draft the announcement.
```

Expect a Friday release decision and a drafting task for Maya with an unknown due date.

## Local evidence

`/Users/yheng/.local/bin/hermes` reported v1.0.8. `hermes config path` returned `/Users/yheng/.hermes/config.yaml`. No `skills.create_dir` override was set. Other profiles can use a different `$HERMES_HOME/skills/`.

I checked `hermes skills --help`, `hermes skills list --help` and the installed files under `/Users/yheng/.hermes/hermes-agent/` (`tools/skill_manager_tool.py`, `agent/skill_utils.py`, `hermes_cli/commands.py` and `agent/skill_commands.py`). The creation and chat examples were not run.
