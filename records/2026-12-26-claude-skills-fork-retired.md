# 2026-12-26: claude-skills fork closed and deleted

The owner said 「关并删」 at 06:16 CST on 2026-12-26, after the repository
review found the fork `HengYangDS/claude-skills` only carried PR #6 on a
dormant upstream (`xcrrr/claude-skills`, last push 2026-03-19).

## Done (06:17–06:19 CST)

- `gh pr close 6 --repo xcrrr/claude-skills`: PR #6 "Fix data-cleaner examples
  that lose raw values or fail in pandas" is CLOSED (was opened 2026-10-08,
  last updated 2026-11-17).
- `gh repo delete HengYangDS/claude-skills --yes`: the GitHub fork is gone
  (`gh api repos/HengYangDS/claude-skills` returns 404).
- `rm -rf ~/projects/claude-skills`: the local checkout (1.7 MB, a `blob:none`
  partial clone, with its ignored `build/` holding the PR #6 qualification
  evidence, 28 files, 172 KB) is gone; no worktrees existed.
- No governance file named the fork: `tools/`, `intent.toml`, `STANDARD.md`
  and the `personal-agent-skills` provenance lineages contain no reference to
  `HengYangDS/claude-skills`.

## What stays

The library package `xcrrr--data-cleaner` still takes its source from the
upstream `https://github.com/xcrrr/claude-skills.git`, subpath
`skills/data/data-cleaner`, revision `145342ceff` (upstream main, the version
before the PR's fix). It is deployed to claude_code, codex and hermes and
keeps its three passed L2 rows; closing the PR and deleting the fork changed
nothing in the library. The fix in the closed PR's branch is not applied
anywhere.
