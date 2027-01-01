# Create a local Hermes skill on this Mac

For the current default profile, put the instructions in `/Users/yheng/.hermes/skills/local/brief-notes/SKILL.md`. Here `local` is an optional category and `brief-notes` is the skill name. Hermes discovers the file in a new session without an install or registration step.

## Create the file

Run this in Terminal. The parent directory already exists. If the skill directory exists, `mkdir` fails and the existing file stays untouched.

```sh
dir=/Users/yheng/.hermes/skills/local/brief-notes
mkdir "$dir" && cat > "$dir/SKILL.md" <<'SKILL'
---
name: brief-notes
description: Turn meeting notes into decisions and assigned actions.
---

# Brief notes

When given meeting notes, group the results under Decisions and Actions.
For each action, include the owner and due date. Mark missing values as unknown.
Check every decision and assignment against the supplied notes.
SKILL
```

To make your own version, change `brief-notes` consistently in the directory, YAML name and test commands. Keep the YAML `name` and `description` between the two `---` lines, followed by Markdown instructions. Optional `references/`, `templates/`, `scripts/` and `assets/` go beside `SKILL.md` inside the skill directory.

## Verify discovery and behavior

```sh
hermes skills list --enabled-only | grep -F brief-notes
hermes chat -q "/brief-notes We chose Friday for launch. Jo will send the announcement."
```

Look for the skill name in the listing. The chat should identify Friday as the launch decision and Jo as the action owner, with the announcement deadline unknown. The chat uses your configured model.

## Local evidence

On 2027-01-01, `HERMES_HOME` was unset, there was no `/Users/yheng/.hermes/active_profile` selector, and `/Users/yheng/.hermes/config.yaml` had no `skills.create_dir` override. For a different profile, use its own skills directory. If you ask Hermes to create the skill with its `skill_manage` tool instead, this machine has `skills.write_approval: true`.

The launcher `/Users/yheng/.local/bin/hermes` points into `/Users/yheng/.hermes/hermes-agent/`. I checked the following files under that installation at revision `a6a705983d`.

- `apps/docs/content/en/guides/work-with-skills.md` — “Creating Your Own Skill”, including the chat test.
- `hermes_constants.py` and `tools/skill_manager_tool.py` — profile path and required fields.
- `hermes_cli/subcommands/skills.py` — listing options. This parser has no `hermes skills create` subcommand.

The read-only environment blocked the launcher's install lock even for help. I did not create the example or run the discovery and chat tests.
