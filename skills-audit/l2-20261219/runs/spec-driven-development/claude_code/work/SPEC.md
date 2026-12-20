# Spec: `notesync` — two-folder notes sync CLI — V1

## Objective

A command-line tool, `notesync`, that synchronizes a folder of notes between two
local directories so that after a successful run both folders hold the same
files. It is for one person keeping notes in sync between two machines' shared
folders, a backup drive, or two local workspaces, without a cloud service.

Success looks like: run `notesync sync <dirA> <dirB>`, and afterwards every note
that existed on either side exists identically on both; nothing is silently
overwritten or lost; a conflict between two edited versions is reported and both
versions are kept; running the same command again changes nothing.

### Assumptions (confirm or correct before implementation)

1. Sync is bidirectional by default (changes flow both ways).
2. Target runtime is Python 3.12+ using the standard library only; tests use
   pytest. No third-party runtime dependencies.
3. Notes are ordinary files of any type (Markdown, text, attachments); the tool
   does not parse note content.
4. Sync state is stored outside both folders, under the user's state directory
   (e.g. `~/.local/state/notesync/<pair-id>.json`), keyed by a hash of the two
   resolved folder paths, so neither notes folder gets tool metadata in it.
5. Deletions propagate only when `--delete` is passed; without it, a file
   deleted on one side is restored from the other and reported as skipped.
6. Ignore rules are read from an optional `.notesyncignore` file at either
   folder root (gitignore-style patterns, one per line, `#` comments).
7. Hidden entries and `.git/` directories are skipped by default.

## Requirements

### Functional

- **R1 — Invocation.** `notesync sync <dirA> <dirB> [options]`. Both folders
  must exist and be readable; the tool never creates them.
- **R2 — Options.**
  - `--dry-run` — print the plan, change nothing on disk or in state.
  - `--delete` — propagate deletions from one side to the other.
  - `--json` — emit the report as JSON instead of human-readable text.
  - `--ignore-file <path>` — use this ignore file in addition to any
    `.notesyncignore` in the folder roots.
  - `--quiet` — suppress progress output; errors still go to stderr.
- **R3 — Scan.** Walk both trees recursively. Include regular files only. Skip
  hidden files/directories (leading `.`), `.git/`, symlinks, sockets, FIFOs,
  device nodes, and paths matched by ignore rules. Report skipped special files
  once per run.
- **R4 — Change detection.** Compare files by content hash (SHA-256), not by
  size or mtime alone. Track the last-synced hash per relative path in the state
  file.
- **R5 — Actions per path.** For each relative path present on at least one
  side:
  - Present on one side only, no state entry: copy to the other side.
  - Present on both, identical content: record as synced, no copy.
  - Present on both, different content, one side unchanged since last sync:
    copy the changed side over the other.
  - Present on both, different content, both sides changed since last sync (or
    no state entry exists): **conflict**. Keep both versions. The version with
    the newer mtime keeps the original path (on equal mtime, `<dirA>`'s version
    does); the other is written as `<name>.conflict-<dirA|dirB>-<UTC
    timestamp><ext>`, naming the side it came from. After the run both folders
    hold both files. Record the conflict in the report.
  - Deleted on one side, unchanged on the other since last sync: with
    `--delete`, delete on the other side; without it, restore the deleted side
    from the surviving copy and report `delete-skipped`.
  - Deleted on one side, modified on the other since last sync: treat the
    modification as the winner and copy it to the side where the file was
    deleted; never delete modified content.
- **R6 — Writes are atomic.** Every copy or move writes to a temporary file in
  the destination directory, flushes and fsyncs it, then renames it over the
  destination. Temporary files are cleaned up on failure. File mtime is
  preserved from the source; permissions are copied where the OS allows.
- **R7 — State update.** Update the state file only after a file operation
  succeeds. The state file is written atomically and is self-validating
  (version field, checksum or valid JSON parse); a missing or corrupt state file
  is treated as an empty state, never as an error.
- **R8 — Interruption safety.** A run interrupted at any point leaves no
  partial destination files and no state claiming unsynced work is synced. A
  rerun converges to the same result as an uninterrupted run.
- **R9 — Report and exit codes.**
  - Exit `0`: sync completed, no conflicts and no failures.
  - Exit `1`: usage error, invalid path, or fatal operational error.
  - Exit `2`: sync completed but conflicts were written.
  - Exit `3`: sync completed with one or more per-file failures (e.g.
    permission denied, disk full); other files still processed.
  - The report lists counts and paths for copied, deleted, restored, skipped,
    conflicted, and failed items.
- **R10 — Path safety.** Never write outside the two given folders. Reject or
  refuse any relative path that resolves outside its root (e.g. via symlinked
  parent, `..`, or case-folding collisions). Validate all source paths before
  writing.

### Non-functional

- **N1 — Determinism.** Given identical inputs and state, two runs produce the
  same plan, in sorted path order.
- **N2 — Idempotence.** A second run immediately after a successful run makes
  no changes and exits `0` (or `2` if unresolved conflicts remain; conflicts are
  left in place and not re-reported as new after being recorded).
- **N3 — Scale.** Handle at least 10,000 files and 5 GB total per folder without
  loading file contents into memory; stream hashing and copying.
- **N4 — No data loss.** No file is overwritten or deleted unless its content
  exists in the state history or on the other side; conflicts always preserve
  both versions.
- **N5 — No network.** No network access, telemetry, or cloud APIs.

## Non-goals (Out of Scope — Deferred to V2)

- Three-way text merge of conflicting note content — deferred; keeping both
  versions is sufficient for V1.
- Rename detection — a rename is treated as delete plus add in V1.
- Cloud or remote sync (S3, WebDAV, git remotes) — local folders only in V1.
- File watching or a background daemon — one-shot runs only in V1.
- Syncing symlinks, hard-link structure, extended attributes, ACLs, or macOS
  resource forks — skipped or not preserved in V1.
- Encryption, compression, or a GUI — deferred.
- Partial/selective path filters beyond the ignore file — deferred.
- Multiple pairs in one invocation — one pair per run in V1.
- Conflict resolution UI or automatic conflict resolution — deferred.

## Edge cases

- **Same folder passed twice** (or one is a symlink to the other): refuse with
  exit `1`; no changes.
- **One folder nested inside the other:** refuse with exit `1`; no changes.
- **Missing or unreadable folder:** exit `1` with a clear message.
- **Empty folders / empty files:** valid; empty files sync as content with a
  well-defined hash.
- **File appears on one side only after a prior deletion:** treated as a new
  file (copy), not a conflict.
- **Both sides edited to identical content:** not a conflict; record as synced.
- **Content identical, mtimes differ:** no copy; mtime is not treated as a
  change.
- **mtime equal, content differs:** content hash decides; conflict rule still
  applies if both changed.
- **File changed during the run (between scan and copy):** re-hash the source
  immediately before copying; if it changed, restart that file's decision or
  record it as a failure, never copy stale content over newer content.
- **Filename with non-UTF-8 bytes, spaces, newlines, or leading/trailing
  spaces:** handled and reported without loss; JSON output escapes correctly.
- **Unicode normalization differences (NFC vs NFD on macOS):** detect two
  different byte names that collide on a case- or normalization-insensitive
  filesystem; refuse to write over each other and report a failure.
- **Case-only name collisions** (`Note.md` vs `note.md`): detected; report and
  skip rather than overwrite.
- **Path traversal attempt or symlink pointing outside a root:** refused,
  reported as failure; nothing written outside the roots.
- **Permission denied on a file or directory:** record failure for that item,
  continue with the rest, exit `3`.
- **Disk full or write error mid-file:** temporary file removed, destination
  untouched, state not updated for that file, exit `3`.
- **Crash or SIGINT mid-run:** no partial destination files; rerun converges.
- **State file missing (first run), corrupt, or from an unknown schema
  version:** treat as empty state; if both sides differ and no state exists,
  apply the conflict rule (keep both) rather than guessing a winner.
- **State file points to a path that no longer exists on either side:** drop
  the entry silently (or with a `forgotten` count).
- **Very large file:** streamed; memory use bounded regardless of file size.
- **Zero files changed:** report "already in sync" and exit `0`.
- **Conflicts left from a previous run:** conflict files are ordinary files and
  sync like any other file on later runs; the original conflict is not
  re-reported once recorded.

## Acceptance criteria

Each criterion is testable with temporary folders and a temporary state
directory.

1. **One-way copy:** A file in dirA, absent in dirB, is copied to dirB with
   identical bytes and mtime; rerun makes no changes and exits `0`.
2. **Bidirectional:** New files in each folder are both copied to the other in
   a single run.
3. **Unchanged propagation:** A file edited only in dirB after a sync is copied
   over dirA; dirB's copy is untouched.
4. **Conflict preserved:** The same file edited differently in dirA and dirB
   after a sync produces two files, one at the original path and one conflict
   copy containing the other version; exit code is `2`; both contents are
   recoverable byte-for-byte.
5. **First run with differing files:** With no state file and the same path
   differing on both sides, the conflict rule applies and both versions exist
   afterwards.
6. **Deletion skipped by default:** A file deleted in dirA after a sync is
   restored from dirB when `--delete` is not given; report shows `delete-skipped`;
   exit `0`.
7. **Deletion propagated with `--delete`:** The file is removed from both sides;
   exit `0`.
8. **Delete vs. modify:** File deleted in dirA and modified in dirB after a
   sync is copied from dirB to dirA even with `--delete`; nothing is deleted.
9. **Dry run:** `--dry-run` prints the same planned actions as a real run and
   leaves both folders and the state file byte-identical (verified by a
   before/after tree snapshot).
10. **Ignored and hidden paths:** Files matching `.notesyncignore`, hidden
    files, and `.git/` contents are never copied.
11. **Atomic write / failure:** When a write fails (simulated by a read-only
    destination directory), no partial or temporary file remains in the
    destination and the state file is not updated for that path; exit `3`.
12. **Interruption:** Killing the process during a copy leaves no partial
    destination file; a subsequent run produces the same final tree as an
    uninterrupted run.
13. **Guard rails:** Passing the same folder twice, nested folders, a missing
    folder, or a path resolving outside a root exits `1` and changes nothing.
14. **Idempotence:** For every scenario above, a second run with no input
    changes performs zero writes and returns the same or a lower exit code
    (remaining conflicts exit `2`, not new conflict files).
15. **State isolation:** No metadata file is created inside either notes
    folder; state lives under the configured state directory.
16. **Report formats:** Human and `--json` outputs list every action with path
    and type; `--json` parses as valid JSON and matches the counts in the
    human report.
17. **Unicode/case collisions:** A case-only or normalization collision across
    the two folders is detected, reported, and does not overwrite either file.
18. **Large file:** A 100 MB file syncs with peak memory below 50 MB
    (measured by a test harness).
19. **Symlinks and special files:** Symlinks, FIFOs, and sockets are not
    followed or copied; they are reported as skipped.

## Tech Stack

- Python 3.12+ (standard library only for runtime).
- `pytest` for tests (dev dependency only).
- Packaging via `pyproject.toml` with a console script entry point `notesync`.

## Commands

```
Install (editable):  pip install -e .
Run:                 notesync sync <dirA> <dirB> [--dry-run] [--delete] [--json] [--ignore-file PATH] [--quiet]
Test:                pytest
Lint / format:       ruff check . && ruff format --check .
Type check:          mypy src/
```

## Project Structure

```
pyproject.toml        → package metadata and console script
SPEC.md               → this specification
src/notesync/
  __init__.py
  cli.py              → argument parsing, exit codes, report output
  scan.py             → tree walk, ignore rules, file classification
  sync.py             → per-path decisions, conflict handling
  state.py            → state file load/save/validation
  fsops.py            → atomic copy/delete, hashing, path safety
tests/
  test_cli.py
  test_scan.py
  test_sync.py
  test_state.py
  test_fsops.py
  test_acceptance.py  → one test per acceptance criterion above
```

## Code Style

- Standard library only; small modules with explicit inputs and outputs.
- Type hints on public functions; dataclasses for plan/report records.
- No global mutable state; the state directory and clock are passed in for
  testability.

```python
@dataclass(frozen=True)
class Action:
    kind: Literal["copy", "delete", "conflict", "skip", "fail"]
    rel_path: str
    source: Path | None
    target: Path | None
    reason: str
```

- Names describe the action taken (`copy_file`, `plan_sync`), not vague helpers.
- Errors carry the relative path and the OS error; nothing is swallowed silently.

## Testing Strategy

- `pytest`, all tests in `tests/` using `tmp_path` for both folders and the
  state directory; never touch real user folders.
- Unit tests per module for decisions, hashing, atomic writes, ignore matching,
  and path safety.
- Acceptance tests in `tests/test_acceptance.py`, one per criterion in this
  spec, exercising the CLI through its public entry point.
- Failure injection for atomic-write, disk-full (simulated), permission, and
  interruption cases.
- Coverage target: every decision branch in `sync.py` and `fsops.py` exercised.

## Boundaries

- **Always:** run tests before commits; validate paths before any write; write
  atomically; keep both sides of a conflict; report every action.
- **Ask first:** adding a runtime dependency; changing the state file schema;
  changing conflict naming or exit codes; changing the default deletion policy.
- **Never:** write outside the two given folders or the state directory; delete
  or overwrite content that exists nowhere else; follow symlinks out of a root;
  touch real user note folders from tests; access the network.

## Success Criteria

- All 19 acceptance criteria pass as automated tests.
- `notesync sync A B` on two real temporary trees converges them and a second
  run reports no changes.
- Conflicts never lose data; every conflict leaves both versions on disk and
  exits `2`.
- No operation can write outside the two folders or the state directory.
- All commands above run clean.

## Open Questions

1. Should sync be bidirectional by default, or should the tool default to
   one-way (`--one-way`) with two-way as an option? (Spec assumes two-way.)
2. Is propagating deletions with `--delete` the right default posture, or
   should deletion propagation be always-on with `--no-delete` instead?
3. Is Python 3.12+ stdlib the intended implementation language, or another
   language (e.g. Go/Rust for a single binary)?
4. Where should state live by default: XDG state dir, or a hidden folder in one
   of the two trees?
5. For conflicts, is "newer mtime keeps the original name, other gets a
   `.conflict-<side>-<timestamp>` copy" acceptable, or should conflicts always
   use a deterministic side preference (e.g. dirA keeps the name)?
