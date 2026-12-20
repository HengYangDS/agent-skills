# Evidence in the repository (2026-12-20)

The L2 evidence cited by `evals/evidence.json` and the dated records lived in
the shared notes folder of the side-session family
(`~/Library/Application Support/Claude-3p/side-session-notes/local_d58e8b77-2430-4bb8-8443-8cbfed4d968d/`),
keyed to the parent session, which was about to be deleted. The parent session
warned at 15:52 CST that the folder might go with it. The whole folder (197 MB,
5,931 entries) was copied with `ditto` to
`~/Library/Application Support/agent-skills-evidence/` at 15:54:30–15:54:33 and
checked file by file: relative paths, types, sizes and modification times
equal, 5,930 regular files with equal SHA-256, the one symlink with the same
target. The owner chose the repository as the long-term home of
`skills-audit/`.

## What was committed

`skills-audit/` now sits at the repository root, so the `skills-audit/...`
paths in `evals/evidence.json` and in records resolve from the repository root.
It holds 5,145 files (161.4 MB), copied from the Application Support copy with
`rsync -a`; every relative path and SHA-256 equals the source.

Left out of the repository copy:

| Left out                                         | Size         | Files | Why                                                                                                           |
| ------------------------------------------------ | ------------ | ----- | ------------------------------------------------------------------------------------------------------------- |
| `node_modules/` inside run `work/` folders       | 6.9 MB       | 351   | installed packages, regenerable                                                                               |
| `skills-audit/backups/`                          | 1.9 MB       | 8     | rollback preimages; `manager-db-20261218-before.sqlite` holds 11 `sk-…` strings in free pages, not for GitHub |
| `skills-audit/rollback-*.tgz`                    | 18.1 MB      | 8     | recovery archives of the 12-15 batches, whose transitions have finished                                       |
| nested `.git` folders in run `work/` directories | not measured | 24    | repositories the task runs created; Git would record them as embedded repositories without their contents     |

A secret scan of the committed files found only case fixtures: the example key
starting `sk-liv` in the case prompts and in task outputs, and variable names
such as `api_key = os.environ[...]` in run outputs.

`.gitignore` keeps the first three patterns out of later commits;
`evals/README.md` names the folder and says to remove `node_modules/` and
`.git` folders before committing a new run archive; `AGENTS.md` lists
`skills-audit/` under what lives here.

## Not proved

- The push and a fresh clone; a temporary repository holding the same files
  packed to about 97 MB.
- Whether the old notes folder survives the parent session's deletion. The
  Application Support copy stays until the owner says it can go.
