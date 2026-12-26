# rust-anything: from the skills.sh registry to the official repository (2026-12-20)

The owner installed `rust-anything` through Skills Manager at 16:20:52 CST and
deployed it to `claude_code`, `codex` and `hermes` at 16:21:41–16:21:42. Then
the owner asked whether it could come from its official upstream instead of
the registry.

The skills.sh entry already pointed at the project's own repository: the
`rust-anything` GitHub repository `erkamyaman/rust-anything` (MIT, 17,657
stars, homepage rustanything.ai, read from the GitHub API at about 16:25),
subpath `skills/rust-anything`, at the repository head `f78a9d9f1268`. What
was not the project's own was the indirection: the Manager row had
`source_type` `skillssh` and `source_ref` `erkamyaman/rust-anything/rust-anything`.
`skills-manager-cli skills set-source` re-points a package in place, keeping
its id, tags, presets and deployments.

## rust-anything

A `--dry-run` at 16:29 reported `content_changed: false`. The applied
`set-source rust-anything --git-url https://github.com/erkamyaman/rust-anything/tree/main/skills/rust-anything`
finished at 16:29:46 (row `updated_at`):

| Field          | Before                                   | After                                                                        |
| -------------- | ---------------------------------------- | ---------------------------------------------------------------------------- |
| source_type    | `skillssh`                               | `git`                                                                        |
| source_ref     | `erkamyaman/rust-anything/rust-anything` | `https://github.com/erkamyaman/rust-anything/tree/main/skills/rust-anything` |
| source_subpath | `skills/rust-anything`                   | `skills/rust-anything`                                                       |
| source_branch  | `main`                                   | `main`                                                                       |
| revision       | `f78a9d9f1268`                           | `f78a9d9f1268`                                                               |
| content_hash   | `a967a9c5166a…`                          | `a967a9c5166a…`                                                              |
| update_status  | `up_to_date`                             | `up_to_date`                                                                 |

The library links on the three harnesses still resolve to the library copy,
and `audit_log` is unchanged (max id 6420; the CLI writes no audit row).
`/opt/homebrew/bin/rust-anything` is installed.

## The other 16 skillssh packages

The same kind was fixed in the same batch: the remaining 16 packages with
`source_type` `skillssh` were dry-run first, then re-pointed to the
repository URL each registry entry named. Fifteen had `content_changed: false`
and were applied between 16:34:18 and 16:35:34; their content hashes did not
change.

| Package                 | Official repository URL                                                                             | revision       |
| ----------------------- | --------------------------------------------------------------------------------------------------- | -------------- |
| archify                 | <https://github.com/tt-a1i/archify/tree/main/archify>                                               | `7b8bf79125ce` |
| archify-pr              | <https://github.com/tt-a1i/archify/tree/main/archify-pr>                                            | `7b8bf79125ce` |
| archify-review          | <https://github.com/tt-a1i/archify/tree/main/.agents/skills/archify-review>                         | `7b8bf79125ce` |
| architecture-designer   | <https://github.com/jeffallan/claude-skills/tree/main/plugin/skills/architecture-designer>          | `3ec73623cbee` |
| figma                   | <https://github.com/heygen-com/hyperframes/tree/main/skills/figma>                                  | `c28af4456f7b` |
| hyperframes             | <https://github.com/heygen-com/hyperframes/tree/main/skills/hyperframes>                            | `c28af4456f7b` |
| hyperframes-registry    | <https://github.com/heygen-com/hyperframes/tree/main/skills/hyperframes-registry>                   | `c28af4456f7b` |
| media-use               | <https://github.com/heygen-com/hyperframes/tree/main/skills/media-use>                              | `c28af4456f7b` |
| obsidian-bases          | <https://github.com/obsidianmd/obsidian-skills/tree/main/plugins/obsidian/skills/obsidian-bases>    | `43d0e1faa2c6` |
| obsidian-cli            | <https://github.com/obsidianmd/obsidian-skills/tree/main/plugins/obsidian/skills/obsidian-cli>      | `43d0e1faa2c6` |
| obsidian-markdown       | <https://github.com/obsidianmd/obsidian-skills/tree/main/plugins/obsidian/skills/obsidian-markdown> | `43d0e1faa2c6` |
| remotion-to-hyperframes | <https://github.com/heygen-com/hyperframes/tree/main/skills/remotion-to-hyperframes>                | `c28af4456f7b` |
| reverse-any-video       | <https://github.com/heygen-com/hyperframes/tree/main/skills/reverse-any-video>                      | `c28af4456f7b` |
| slideshow               | <https://github.com/heygen-com/hyperframes/tree/main/skills/slideshow>                              | `c28af4456f7b` |
| style-sampling          | <https://github.com/heygen-com/hyperframes/tree/main/skills/style-sampling>                         | `c28af4456f7b` |

`hyperframes-cli` was not re-pointed. Its installed copy is
`14c2fe8afdcc`, the upstream head `c28af4456f7b` differs (commit of
2026-12-20T06:13:46Z, "docs: state the 2 GB cloud project limit (#10542)"),
so `set-source` without `--force` refuses and `--force` would replace the
content. It stays on `skillssh` with `update_status` `update_available` until
it is updated; the re-point follows the update. The library now has 215 `git`,
9 `local` and 1 `skillssh` packages (225 in all).

## Ledger and consistency

`tools/skills-consistency.py` at 16:23 reported `evidence_missing` for
`rust-anything` on the three harnesses: the package was deployed with no
ledger row. `evals/evidence.json` carries three rows for it at revision
`a967a9c5166a7a3452f6a69cab0ef32b3ef6e574a3a864c48c8881ae20c20c34`
(`layer` `L2`, `since` 2026-12-20); they passed the L2 real task the same
evening (below). The same run also reported `unmanaged codex:playwright`:
`~/.codex/skills/playwright` is a real directory created at 15:50:31 CST on
2026-12-20, not by this session, and it was left untouched.

## L2 real task

The case asks for the ranked migration plan of a small Python project
(`src/pricing.py` with two functions, 11 lines): run `rust-anything analyze`
and write the plan to `out.md`, then name the first unit and its first step.

| Row                           | Result               | Time                      | Output checked       |
| ----------------------------- | -------------------- | ------------------------- | -------------------- |
| `rust-anything` / claude_code | passed, skill loaded | ended 18:18:50            | `out.md` 1,871 bytes |
| `rust-anything` / hermes      | passed, skill loaded | 31.6 s, 18:17:47–18:18:18 | `out.md` 1,995 bytes |
| `rust-anything` / codex       | passed, skill loaded | 94.5 s, 18:23:36–18:25:11 | `out.md` 1,854 bytes |

The first two codex attempts (6.7 s at 18:17:53 and 6.3 s at 18:19:34) exited 1
in 6–7 s with `429 Too Many Requests` from the codex provider and no skill
loaded; the third attempt after three minutes passed. The codex row carries
that note. The plan in each run names `src/pricing.py` as the only unit, ready,
bridge PyO3, first step record. Results, runner, cases and work folders are in
`skills-audit/l2-20261220-rust-anything/`.

## `playwright` on codex

The owner first chose to adopt that directory, then stopped the adoption:
`~/.codex/skills/playwright` is the same capability as the managed
`playwright-cli`. Manager's `playwright-cli` (from `microsoft/playwright`,
deployed on all three harnesses) has an 18 KB `SKILL.md` and 10 references.
The unmanaged folder's `NOTICE.txt` says its material is derived from
`microsoft/playwright-cli`'s `skills/playwright-cli/SKILL.md`, adapted for
the Codex skill collection with a wrapper script and two reference files;
it has a 3.8 KB `SKILL.md` and drives the same `playwright-cli`. Both were
present on codex, so the owner decided to delete the unmanaged folder. It
was a real directory of 9 files (22,850 bytes) and was removed at 17:29:18
CST; `~/.codex/skills/playwright-cli` still resolves to the library and the
consistency check no longer reports it. Who wrote the folder at 15:50:31 is
not known; the Homebrew `playwright-cli 0.1.27` was installed on 2026-12-19
at 14:54 and its package does not carry this adapted copy.

## Version check

`rust-anything doctor --json` at 22:21 CST reported the Claude Code and
Codex skills as matching CLI 6.3.0 (`matches this version`); the mismatch
raised by the toolchain session at 18:2x is gone after the pin to
`v6.3.0` (commit `617b5a3`). The doctor's remaining findings are language
runtimes not installed here (`kotlinc`, `php`, `dotnet`, `pwsh`, Android
NDK, Rust targets, adb, build-tools), MCP and skill entries for Cursor,
Gemini CLI and OpenCode (harnesses outside the managed set), and a
warning that `rust-anything` on PATH is the npm launcher
`/opt/homebrew/bin/rust-anything` rather than the platform binary the
doctor names. Hermes is not among the doctor's checks.

## Not proved

- Whether every skills.sh entry names an official repository; only the 17
  installed `skillssh` packages were checked, by comparing dry-run content
  with the installed copy.
- When `hyperframes-cli` updates; the running app applies its own updates,
  and this session's updates hold a 24-hour release age.
