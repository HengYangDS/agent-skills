# 2026-12-25: Skills Manager app auto-update turned off

The owner said 「关掉自动更新」 at 21:06 CST on 2026-12-25, after the
retrospective (`records/2026-12-25-retrospective.md`) recorded that the app
updates packages outside the 24-hour release-age rule. Read 21:15–21:22 CST
from the Manager database (`~/.skills-manager` is the CLI bridge only; the
store is `~/Library/Application Support/skills-manager/library/skills-manager.db`),
the app log `~/Library/Logs/com.agentskills.desktop/skills-manager.log`, and
the Skills Manager v1.49.0 source at tag `v1.49.0`.

## The two paths that update skills, and their switches

1. **Background scheduler** (`src-tauri/src/core/skill_auto_updater.rs`):
   reads `auto_update_check_interval` every 15 minutes after a 60-second
   initial delay. `off` (and `manual`, `disabled`, empty) parses to no
   interval, so no round runs. It applies updates only when
   `auto_update_apply == "on"`. Both settings were already non-on:
   `auto_update_check_interval = off`, `auto_update_apply` absent.
2. **Launch round** (`src/context/AppContext.tsx`, "Check skill updates on
   startup"): three seconds after the skill list loads, every launch calls
   `checkAllSkillUpdates` (read-only) and then reads `auto_update_apply`
   from settings; it applies available updates only when that string equals
   `"on"`. With `auto_update_apply` absent the comparison is false, so no
   update is applied.

## Change

- Wrote `auto_update_apply = off` into the `settings` table (it was absent).
  The Settings page's own control writes the same value `off`.
- `auto_update_check_interval` stays `off` (unchanged).
- Undo: delete the `auto_update_apply` row, or set it to `on`.
- Read back after the write: `auto_update_apply = off`,
  `auto_update_check_interval = off`, and `auto_update_last_run_at` still
  `2026-12-21T08:17:27.990Z`.

## What the 16:31 updates were not

`auto_update_last_run_at` is still `2026-12-21T08:17:27.990Z`, so neither the
scheduler (which writes it through `record_round_completion`) nor the launch
round (which writes it at the end) ran a round on 2026-12-25. The ten
`audit_log` update rows at 16:31:03–16:35:32 (six packages changed content,
two of them attempted twice) were therefore triggered from outside the app's
automatic paths: the UI's update action or a CLI `skills update` run by
another session. That cause is unproved; the log shows no `update` line at
that time and the CLI does not log its own calls.

## Limit

The launch round still runs its read-only check on every launch; no setting
turns that off. It changes no skill.

## Where this leaves the single updater

Updates now enter the library only through this session's `skills update`
under the release-age rule (`decisions/2026-12-19-update-release-age.md`), or
by a manual action in the app (the Settings button or the update prompt).
