# Create a skill in Hermes Agent on this Mac

For the default Hermes CLI profile, create one file: **`/Users/yheng/.hermes/skills/meeting-actions/SKILL.md`**. Replace `meeting-actions` with your own skill name throughout. Choose **one** of the two methods below. The commands are for you to run; this read-only check did not create a skill.

## Write it yourself

In Terminal, run `hermes skills list` first and choose an unused name. The installed CLI has no `hermes skills create` command. To write the example directly, paste this block into zsh. `mkdir` stops the write if the directory or a link already exists.

```sh
mkdir /Users/yheng/.hermes/skills/meeting-actions &&
cat > /Users/yheng/.hermes/skills/meeting-actions/SKILL.md <<'SKILL'
---
name: meeting-actions
description: Extract assigned actions from meeting notes.
---

# Meeting actions

## When to Use

Use when the user wants a task list from meeting notes.

## Procedure

1. Extract each explicit commitment from the supplied notes.
2. Return a table with columns Task, Owner, and Due date.
3. Write "Not stated" for missing owners or dates.

## Verification

Check each row against the notes. Do not turn suggestions into commitments.
SKILL
```

Keep `name` identical to the directory name. Use lowercase letters, digits and hyphens, starting with a letter or digit (64 characters maximum). The YAML header needs `name` and `description`; follow it with nonempty Markdown instructions. Keep the description to one sentence ending in a period, at most 60 characters on this profile.

## Or ask Hermes to write it

Run `hermes --cli` in Terminal. At the **Hermes prompt**, enter:

```text
/learn Create a new skill named meeting-actions without a category. Extract explicit commitments from meeting notes into a Task, Owner, Due date table. Use "Not stated" for missing fields. Ignore suggestions.
```

`/learn` asks the agent to use `skill_manage` with a `create` operation, the name and the full `SKILL.md` content. This Mac has `skills.write_approval: true`. A proposal goes to `/Users/yheng/.hermes/pending/skills/<id>.json`, not the live skill directory. Your own Terminal edits do not enter this queue.

In Hermes, run these one at a time. Replace `<id>` with the ID for this skill from the first command. Check the name, target and contents before approving. If the proposal is wrong, use `/skills reject <id>` instead of the last command.

```text
/skills pending
/skills diff <id>
/skills approve <id>
```

## Verify and use it

After saving the file or approving the proposal, check the file and the enabled catalog in Terminal:

```sh
cat /Users/yheng/.hermes/skills/meeting-actions/SKILL.md
hermes skills list --source local --enabled-only
```

Look for `meeting-actions` with source `local`. In an open Hermes CLI session, refresh the slash commands and try the example below. In a fresh `hermes --cli` session, just enter the second line.

```text
/reload skills
/meeting-actions Maya will send the draft by Friday. We might redesign the cover.
```

Expect one row: `Send the draft | Maya | Friday`. The cover is a suggestion. To test from Terminal instead, run:

```sh
hermes chat --toolsets skills -q 'Use the meeting-actions skill on these notes: Maya will send the draft by Friday. We might redesign the cover.'
```

## Where the other files go

- The layout is `$HERMES_HOME/skills/<name>/SKILL.md`, optionally grouped as `$HERMES_HOME/skills/<category>/<name>/SKILL.md`. For example, choosing `productivity` instead gives `/Users/yheng/.hermes/skills/productivity/meeting-actions/SKILL.md`. Use one location, not both.
- Optional `references/`, `templates/`, `scripts/` and `assets/` directories sit beside `SKILL.md`, for example `/Users/yheng/.hermes/skills/meeting-actions/templates/table.md`. Reference them from the instructions. No supporting files or Hub install are needed for this example.
- `hermes config path` identifies the profile. Here it is `/Users/yheng/.hermes/config.yaml`, with no `skills.create_dir` override. Hermes also scans `/Users/yheng/.agents/skills/` and `/Users/yheng/.omh/skills/`; neither is the default creation target. A named profile normally uses `/Users/yheng/.hermes/profiles/<profile>/skills/`.

**Local evidence (2026-12-19):** `/Users/yheng/.local/bin/hermes` points into `/Users/yheng/.hermes/hermes-agent/` (installed CLI 1.0.6). The paths and commands were checked against the profile and the installed `tools/skill_manager_tool.py`, `hermes_cli/subcommands/skills.py`, `hermes_cli/write_approval_commands.py` and `apps/docs/content/en/user-guide/features/skills.md`. The checkout's `skills/` contains bundled sources, not the destination for this personal skill.
