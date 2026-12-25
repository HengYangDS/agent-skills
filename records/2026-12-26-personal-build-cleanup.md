# 2026-12-26: personal-agent-skills/build deleted

The owner said 「清理 build 目录」 at 06:09 CST on 2026-12-26, after the
repository review listed `~/projects/personal-agent-skills/build` as 14 GB of
leftover output.

## What was there (read before deleting)

`build/` was 15 GB, ignored by `/build/` in `.gitignore` (0 tracked files):

| Part              | Size      | Contents                                                                                                                                                                                                             |
| ----------------- | --------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `build/runtime`   | 16,055 MB | 158,530 files under `work/`: `skills-recovery-map-20261118` 7.4 GB, `skills-20261204` 5.0 GB, `answer-html-064-2h8ws_8k` 843 MB, `takeover-20261127` 28 MB, two Hermes viewer dirs; 164 symlinks of which 138 broken |
| `build/evidence`  | 1,838 MB  | 1,080 files, dated evidence JSON/logs (Oct–Dec)                                                                                                                                                                      |
| `build/artifacts` | 108 MB    | 206 files (wheels and sample artefacts)                                                                                                                                                                              |

No process held a file under `build/` (lsof). The repository's tests create
their own temporary folders under `build/runtime/work` and recreate the
parents (`tests/markdown-spacing_test.ts`,
`tests/codex_thread_messaging_test.py`).

## Deleted

`rm -rf ~/projects/personal-agent-skills/build`. The repository went from
16 GB to 1.1 GB. None of it was in Git, so the files cannot be restored.

Tracked pointers into the deleted tree now dangle: 19 mentions in
`AGENTS.md`, `README.md`, `deno.jsonc`, `tests/` and
`provenance/agents-installed-2026-09-30.md` (13 lines), and 77
`provenance/*/lineage.json` files that name a `build/` path.

After the deletion `deno task check` passes, `deno task test` passes (23
tests), `git status` is clean, and the tests did not recreate `build/`.

`~/projects/claude-skills/build` (172 KB, the PR #6 qualification evidence,
also ignored) was not touched.
