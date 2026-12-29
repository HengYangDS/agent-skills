# Create a local skill in Hermes Agent 1.0.8

On this Mac, the default profile uses `/Users/yheng/.hermes/skills/`. A skill needs one file, such as **`/Users/yheng/.hermes/skills/meeting-brief/SKILL.md`**. The installed CLI has no `hermes skills create` or `init` subcommand. Hermes discovers the file automatically.

## Create the file

Run this in Terminal. If the directory already exists, `mkdir` stops the example before it can overwrite anything.

```sh
mkdir /Users/yheng/.hermes/skills/meeting-brief &&
cat > /Users/yheng/.hermes/skills/meeting-brief/SKILL.md <<'SKILL'
---
name: meeting-brief
description: Turn meeting notes into decisions and action items with owners and deadlines.
---

# Meeting brief

When given meeting notes, list decisions first, then action items.
For each action, include the owner and deadline. Mark missing details as unknown.
Check every item against the notes before replying.
SKILL
```

Keep the folder name and YAML `name` identical. Add optional `references/`, `templates/` or `scripts/` beside `SKILL.md` and refer to them by relative path in the instructions. A category folder is optional, for example `/Users/yheng/.hermes/skills/productivity/meeting-brief/SKILL.md`. Use only one location.

## Verify and try it

```sh
/Users/yheng/.local/bin/hermes skills list --enabled-only | grep -F meeting-brief
/Users/yheng/.local/bin/hermes chat -q '/meeting-brief We chose Friday for launch. Lee will send the announcement by Thursday.'
```

The first command should show the skill. The second starts a new model session. Expect Friday as the launch decision and Lee’s announcement due Thursday as the action.

Alternatively, ask Hermes in chat to use its `skill_manage` tool with `action="create"`, `name="meeting-brief"` and the full Markdown above as `content`. This profile requests approval for skill writes.

## Local evidence

The installed `get_hermes_home()` returned `/Users/yheng/.hermes`. Its `config.yaml` has no `skills.create_dir` override. The external search directories are separate from the creation directory. A different profile or `HERMES_HOME` can change the path.

Under `/Users/yheng/.hermes/hermes-agent/`, I checked `install-stamp.json`, `apps/docs/content/en/guides/work-with-skills.md`, `tools/skill_manager_tool.py` and `hermes_cli/subcommands/skills.py`. The installed parser accepted `skills list --enabled-only`. The launcher required a writable install lock even for help, so I did not run the creation or chat example.
