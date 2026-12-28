# Create a Hermes skill on this Mac

For the default profile, put each skill in its own directory under `/Users/yheng/.hermes/skills/`. The example below creates **`/Users/yheng/.hermes/skills/brief-notes/SKILL.md`**. Choose one of the two methods.

## Ask Hermes to create it

Run `/Users/yheng/.local/bin/hermes` in Terminal. At the Hermes prompt, enter this request.

> Use skill_manage with action="create", name="brief-notes" and no category. Set the description to "Extract decisions and action items from meeting notes." In the body, instruct Hermes to separate decisions from action items, include owners and deadlines only when stated, and ask for notes if none were supplied.

This Mac has `skills.write_approval: true` in `/Users/yheng/.hermes/config.yaml`. Hermes stages the proposed write under `/Users/yheng/.hermes/pending/skills/`. In Hermes, run the first command, substitute the returned ID for `<id>`, and approve only after reviewing the diff.

```text
/skills pending
/skills diff <id>
/skills approve <id>
```

## Or write the file yourself

Run this in Terminal. It writes directly and stops if the directory already exists. Keep the directory and YAML `name` identical. The description tells Hermes when to use the skill. The Markdown body tells it what to do.

```sh
dir=/Users/yheng/.hermes/skills/brief-notes
mkdir "$dir" && cat > "$dir/SKILL.md" <<'SKILL'
---
name: brief-notes
description: Extract decisions and action items from meeting notes.
---

# Brief notes

Ask for the meeting notes if none were supplied.
Summarize them under Decisions and Action items.
Include owners and deadlines only when the notes state them.
SKILL
```

Only `SKILL.md` is required. Optional `references/`, `templates/`, `scripts/` and `assets/` go beside it. A category adds one directory, for example `/Users/yheng/.hermes/skills/writing/brief-notes/SKILL.md`. Use only one location per name.

## Verify and use it

In Terminal, look for `brief-notes` in the enabled list.

```sh
/Users/yheng/.local/bin/hermes skills list --enabled-only
```

In an open Hermes chat, refresh the slash commands and try a sample.

```text
/reload skills
/brief-notes We agreed to ship Friday. Jo will draft the release notes by Thursday.
```

Expect the Friday release under Decisions and Jo’s Thursday draft under Action items.

## Local evidence

The shell had no `HERMES_HOME` override or active profile file. The default config sets no `skills.create_dir`. Its external directories, `/Users/yheng/.agents/skills` and `/Users/yheng/.omh/skills`, are additional discovery locations. For another profile, use its own `$HERMES_HOME/skills/` and check its `skills.create_dir` for agent-created skills.

I checked the installed files under `/Users/yheng/.hermes/hermes-agent/`, including `hermes_constants.py`, `tools/skill_manager_tool.py`, `hermes_cli/subcommands/skills.py` and `apps/docs/content/en/user-guide/features/skills.md`. The launcher required a writable install lock even for help. I verified the instructions from local source without creating or running the example.
