# Spec: notesync — folder-to-folder note sync CLI — V1

Status: draft, awaiting approval

## Objective

Give one person a single command, `notesync <dirA> <dirB>`, that makes two
folders of Markdown/plain-text notes hold the same content, on macOS and Linux,
without a server, account, or network.

The user has notes on two machines (or two locations: e.g. a laptop folder and
a USB drive) and wants to know that both copies match, and to see what would
change before anything is touched.

**Success looks like:** running `notesync` twice in a row makes no changes the
second time; a file edited on either side reaches the other; a file edited on
both sides is never silently overwritten; a deleted file is removed on the
other side only when it has not been changed there.

## Non-goals (V1 excluded)

- No cloud service, daemon, file watcher, or scheduled sync. One-shot command only.
- No three-way merge of file contents. Conflicts are reported and preserved, not merged.
- No history/versioning. This is not a backup tool; the sync state is a small
  manifest, not a copy of past versions.
- No syncing of permissions, extended attributes, tags, symlinks, or empty
  directories. Regular files and directory structure only.
- No rename detection. A rename appears as a delete plus a create.
- No encryption, authentication, or transport. Both folders are local paths
  (a mounted network/USB volume is just a path).
- No Windows support in V1.

## Requirements

### R1 Invocation

```
notesync [--dry-run] [--json] [--state PATH] [--no-delete] <A> <B>
```

- `--dry-run` prints the plan and exits without writing anything.
- `--json` prints the plan/result as JSON on stdout instead of human text.
- `--state PATH` overrides where the sync state is stored (default:
  `<A>/.notesync-state.json`, excluded from sync itself).
- `--no-delete` treats deletions on either side as "do nothing" (never propagate).
- Exit codes: `0` all applied (or nothing to do); `1` conflicts present, other
  changes still applied; `2` usage or I/O error; `3` another `notesync` is
  running on either folder (lock held).

### R2 What is synced

- Every regular file under `A` and `B`, recursively, at the same relative path.
- Symlinks, sockets, devices, and FIFOs are skipped and reported as warnings.
- The state file, lock file, and a reserved `.notesync/` directory at a root
  are excluded from comparison and never propagated.
- Dotfiles and hidden directories other than the exclusions above are synced
  normally (note folders commonly contain `.obsidian/` etc.).

### R3 Change detection

- A manifest records, per relative path: content SHA-256, size, and mtime of
  the last synced version; plus the last synced state of each root.
- A file is **changed** when its hash differs from the manifest (not merely
  its mtime). mtime alone never triggers a copy.
- **Added**: path exists on one side, absent from manifest, absent on the other.
- **Deleted**: path in manifest, absent on one side, unchanged on the other.

### R4 Apply rules

Per path, compare (manifest base, side A, side B):

| Base | A | B | Action |
|---|---|---|---|
| none | present | none | copy to B |
| none | none | present | copy to A |
| none | present | present, equal | record, no copy |
| none | present | present, differ | **conflict** (both kept, see R5) |
| present, hash H | H | H | nothing |
| present, hash H | changed | H | copy A → B |
| present, hash H | H | changed | copy B → A |
| present, hash H | changed | changed, equal | record, no copy |
| present, hash H | changed | changed, differ | **conflict** |
| present, hash H | deleted | H | delete B (unless `--no-delete`) |
| present, hash H | H | deleted | delete A (unless `--no-delete`) |
| present, hash H | deleted | changed | **conflict**: keep changed side, report |
| present, hash H | changed | deleted | **conflict**: keep changed side, report |
| present, hash H | deleted | deleted | drop from manifest |

- Copies are atomic: write to a temp file in the destination directory, fsync,
  then rename over the target. A partially written file must never be visible.
- Directory structure is created as needed; directories that become empty
  after deletes are removed up to (not including) the root.
- Applying one path does not stop on another path's conflict.

### R5 Conflict handling

- A conflict never overwrites either version.
- The A-side file stays at its path. The B-side version is written next to it
  as `<name>.conflict-B-<timestamp><ext>` (and symlinked whoever survives is
  untouched). Both are reported with their paths.
- If the two versions are byte-identical, it is not a conflict (R4 rows 3, 8).
- Conflict files created by this tool are ordinary files on the next run;
  they sync to the other side like any other note unless the user removes them.
- Exit code is `1` while any conflict exists in the plan.

### R6 State and safety

- State is updated only after the corresponding file operation succeeds.
- An advisory lock (`flock`/`fcntl`) on `<root>/.notesync.lock` prevents two
  runs from touching one folder; a second run exits `3` immediately.
- If state is missing or unreadable while both sides contain files, the tool
  treats it as first run (base = none) and therefore reports differing files
  as conflicts rather than guessing which side is newer.
- If either root does not exist or is not a directory, exit `2` before any write.
- If A and B resolve to the same directory, exit `2`.

### R7 Output

- Human output lists each planned/applied action as `ADD`, `UPDATE`, `DELETE`,
  `CONFLICT`, `SKIP`, one per line, with relative path and side.
- Summary line: counts per action and whether it was a dry run.
- `--json` schema: `{"dryRun": bool, "roots": {"a": ..., "b": ...},
  "actions": [{"op": "add|update|delete|conflict|skip", "path": ...,
  "from": "a|b|null", "to": "a|b|null"}], "conflicts": [paths], "errors": [...]}`.

## Edge Cases (must be handled and tested)

1. One folder empty, other full → first run copies everything to the empty side.
2. Both folders identical, no state → records state, no copies, exit 0.
3. Same path, different content, no state → conflict, both preserved.
4. File edited on A, then the same bytes independently written on B → no conflict.
5. File deleted on A while edited on B → conflict, B's version kept, delete not done.
6. File deleted on both sides → only the manifest entry is removed.
7. `--no-delete` with a delete on one side and a change on the other → change
   still propagates to the unchanged side; delete is skipped.
8. Unicode and spaces in filenames (NFC vs NFD on macOS) → compared by
   Unicode-normalized form (NFC) to avoid duplicate ghost files.
9. Filenames that collide after normalization → conflict reported, not renamed silently.
10. Zero-byte files, binary files, very large files (streamed hashing; no
    whole-file read into memory).
11. A file is replaced by a directory (or vice versa) at the same path → reported
    as conflict; neither removed automatically.
12. Unreadable file or directory → reported as error for that path, other paths
    still processed, exit code 1 or 2 as appropriate.
13. Interrupted mid-run (Ctrl-C / crash): next run re-hashes and continues;
    no partial file is left at a target path; manifest entries for operations
    not completed are not marked synced.
14. Root is a relative path, a path with `~` (not expanded by the tool—shell
    does it), or has a trailing slash → normalized to an absolute real path first.
15. State file from a different/newer version → refuse with exit 2 and message;
    never silently discard.
16. Files modified during the run (mtime/hash changes between plan and apply) →
    that path is skipped with a warning, not overwritten.
17. Excluded names (`.notesync*`, `.notesync/`) inside subdirectories →
    excluded at any depth, reported once as skipped.

## Commands

```
Run:    notesync [flags] <A> <B>
Test:   pytest -q
Lint:   ruff check src tests
Format: ruff format src tests
Build:  (none; run from source via `pip install -e .` or `uv run notesync`)
```

## Tech Stack

Python 3.12+, standard library only (`hashlib`, `os`, `fcntl`, `argparse`,
`json`, `unicodedata`, `pathlib`). Packaged with `pyproject.toml`; tests use
`pytest`.

## Project Structure

```
src/notesync/cli.py      → argument parsing, exit codes
src/notesync/plan.py     → classify(manifest, A, B) → actions (pure function)
src/notesync/apply.py    → execute actions, atomic writes, locking
src/notesync/manifest.py → load/save/version state file
tests/                   → unit tests for plan.py and integration tests on temp dirs
SPEC.md                  → this file
```

## Code Style

Pure planning, side-effecting apply. No global state; paths passed explicitly.

```python
def classify(base: str | None, a: str | None, b: str | None) -> str:
    """Return action for one path given content hashes (None = absent)."""
    if base is None:
        if a and b:
            return "noop" if a == b else "conflict"
        return "copy_a_to_b" if a else ("copy_b_to_a" if b else "noop")
    ...
```

## Testing Strategy

- Unit tests for `classify` covering every row of the R4 table plus R5.
- Integration tests: each create a pair of temp directories, run the CLI via
  `subprocess`, assert on the filesystem, the JSON output, and the exit code.
- Every item in **Edge Cases** has at least one integration test.
- Required acceptance suite: the scenarios in **Acceptance Criteria** below.
- No coverage percentage target; untested branches are treated as bugs.

## Boundaries

- **Always:** run `pytest` before claiming done; keep planning logic pure; write
  atomically; never modify a file whose content is not being explicitly applied.
- **Ask first:** adding any dependency; changing the state file format or
  location default; changing conflict naming; adding a new CLI flag.
- **Never:** delete a file that changed since the manifest; overwrite a conflict;
  read the whole file into memory for hashing; touch anything outside the two roots
  and the state/lock files.

## Acceptance Criteria

1. `notesync --dry-run A B` on a fresh pair with one new file in A prints the
   add action and changes no file on disk.
2. `notesync A B` copies the file to B; running it again exits 0 and reports
   zero actions; B's copy is byte-identical (hash equal).
3. Editing a synced file in B and running again updates A to match B.
4. Editing the same path differently in A and B, then running, exits 1,
   leaves A's file unchanged, writes a conflict copy on the B side, and lists it.
5. Deleting a synced file in A, then running, removes it from B and from the manifest.
6. Deleting in A while editing in B leaves B's version intact, reports a
   conflict, and exits 1. With `--no-delete` it does the same for plain deletes.
7. Killing the process mid-copy leaves no partial file at any target path and
   the next run completes the sync.
8. A second concurrent invocation against the same folder exits 3 without
   writing anything.
9. `--json` output matches the R7 schema for a run that includes at least one
   add, one update, one delete, and one conflict.
10. Symlinks and the state/lock files never appear in the plan or on the other side.

## Open Questions

1. Default state location: I chose `<A>/.notesync-state.json`. An alternative is
   a per-user location keyed by the pair of absolute paths (keeps rooted note
   folders clean). Which do you prefer?
2. Conflict file naming: `<name>.conflict-B-<timestamp><ext>` — is a fixed
   suffix like `.conflict` acceptable, or should it match a convention you use
   (e.g. Syncthing's `.sync-conflict-…`)?
3. Should conflict files be excluded from syncing until resolved, or sync
   normally (my choice)? Excluding them avoids duplicating them but hides them.
4. Is deletion propagation wanted by default (my choice), or should the default
   be `--no-delete` with opt-in `--delete`?
