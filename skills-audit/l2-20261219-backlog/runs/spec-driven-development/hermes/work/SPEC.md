# notes-sync: specification

Status: draft for implementation. No code exists yet; this document is the contract the implementation and its tests are written against.

## 1. Purpose

`notes-sync` is a command-line tool that keeps two folders of notes (for example a laptop folder and a synced-drive folder, or a folder shared with a tablet) identical. Either side may add, edit, delete or rename files between runs. The tool never loses a version: when both sides changed the same file, it keeps both, records the conflict, and tells the user.

Success is a sync that is safe to run repeatedly and unattended: after a clean run both folders have the same files with the same bytes, a second run changes nothing, and any content that could not be reconciled is still on disk and named in the output.

## 2. Terminology

- **Root A, Root B**: the two directories given on the command line, in that order. "Side" means one root.
- **Relative path**: a file's path inside a root, `/`-separated, Unicode NFC-normalized.
- **Base**: the content hash last agreed on by both sides for a relative path. Held in the state file, not in either root.
- **Tracked path**: a relative path that is in the base, or that exists on at least one side and is not ignored.
- **Conflict**: a tracked path whose two sides both changed since the base in ways that cannot be reconciled by copying one side to the other (section 5).

## 3. CLI

```
notes-sync [--dry-run] [--force a|b] <root-a> <root-b>
notes-sync --help
```

- Both roots must be existing directories and must not overlap (neither equal to, inside, or the parent of the other). Both arguments are resolved through symlinks before comparison.
- `--dry-run`: compute and print the plan described in section 5; change nothing in either root or the state; exit with the code the real run would produce.
- `--force a` or `--force b`: resolve modification conflicts in favour of the named side (section 5.3). It never suppresses a delete-versus-modify conflict.
- Output is plain text, one line per action, on stdout, followed by one summary line:
  - `copy a->b <path>`
  - `copy b->a <path>`
  - `delete a <path>`
  - `delete b <path>`
  - `conflict <path> kept-a <copy-path>` or `conflict <path> kept-b <copy-path>` or `conflict <path> kept-modified`
  - `skip <path> (<reason>)`
  - `error <path> (<reason>)`
  - `summary copied=<n> deleted=<n> conflicts=<n> skipped=<n> errors=<n>`
- Exit codes: `0` no conflicts and no errors; `2` the run completed but one or more conflicts were recorded; `1` a fatal error occurred (bad arguments, overlapping roots, lock held, case collision, state unreadable) or one or more per-path errors occurred. Conflicts and per-path errors together exit `1`. Error messages go to stderr.

## 4. State

- One state file per root pair, at `${XDG_STATE_HOME:-~/.local/state}/notes-sync/<id>/state.json`, where `<id>` is the first 16 hex characters of the SHA-256 of the two resolved root paths joined by a newline. The file records both resolved roots; if they do not match the current arguments the run fails with exit 1.
- Format (JSON, UTF-8):

```json
{
  "version": 1,
  "roots": ["/abs/a", "/abs/b"],
  "base": { "rel/path.md": "<sha256 hex>" }
}
```

- A path exists in `base` only if both sides held the same bytes at the end of the last run. A path absent from the base is new on whichever side it exists.
- The state is saved once at the end of a run, by writing a temporary file in the state directory and renaming it over the old one. Every file operation in section 5 is idempotent and every conflict copy name is deterministic (section 5.3), so a run interrupted at any point can be repeated without duplicating files or losing content; only the base is rolled back to the previous run.
- A lock file `<state dir>/lock` containing the process id prevents two concurrent runs on the same pair. A lock whose process id is no longer alive is taken over.

## 5. Sync algorithm

### 5.1 Reading a side

For each root, walk it and build a map of relative path to `(sha256, size, mode)` for every regular file, excluding:

- `.DS_Store`, `Thumbs.db`, and anything under `.git/`;
- paths matched by patterns in a `.notes-syncignore` file at that root (section 6).

Symlinks, sockets, FIFOs and device files are not followed and not tracked; each is reported once per run as `skip <path> (not a regular file)`. Symbolic links to directories are not descended into.

Content hashes are always computed from the file's current bytes; size and mtime are not trusted as a change signal.

### 5.2 Decision table

Let `h` be the base hash for a path (`none` if absent), `a` the hash on side A (`none` if the file is absent), `b` the hash on side B. "Changed" on a side means its hash differs from `h` (or the path has no base and the side has the file).

| Base | A | B | Action |
| --- | --- | --- | --- |
| none | none | none | nothing |
| none | `a` | none | copy A to B, record base `a` |
| none | none | `b` | copy B to A, record base `b` |
| none | `a` | `a` | record base `a` |
| none | `a` | `b`, `a != b` | conflict, both changed |
| `h` | `h` | `h` | nothing |
| `h` | `a != h` | `h` | copy A to B, record base `a` |
| `h` | `h` | `b != h` | copy B to A, record base `b` |
| `h` | `a != h` | `b != h`, `a == b` | record base `a` |
| `h` | `a != h` | `b != h`, `a != b`, both present | conflict, both modified |
| `h` | none | `h` | delete B, drop base |
| `h` | `h` | none | delete A, drop base |
| `h` | none | none | drop base |
| `h` | none | `b != h` | conflict, delete versus modify |
| `h` | `a != h` | none | conflict, delete versus modify |

Actions for different paths are independent.

### 5.3 Conflict rules

These rules are fixed so that repeated runs are deterministic:

- **Both modified** (or new on both sides with different content): the version from side A keeps the original path on both sides. The version from side B is written to both sides as a conflict copy named `<stem> (conflict b <hash8>)<ext>`, where `<hash8>` is the first 8 hex characters of B's content hash and `<ext>` includes the dot (for `note.md` → `note (conflict b 1a2b3c4d).md`; for a file with no extension, just the suffix is appended). The conflict copy is written on both sides before the original path is overwritten on B. The base becomes A's hash for the original path and the copied hash for the conflict copy.
- **`--force b`** reverses the choice above: B's version keeps the original path, A's version becomes the conflict copy `<stem> (conflict a <hash8>)<ext>`. No conflict is recorded, and the exit code is not 2 for these paths.
- **Delete versus modify**: the modified version stays at the original path on both sides, is written to the side that deleted it, the base becomes the modified hash, and the run records `conflict <path> kept-modified`. The deletion is not carried out; the user can delete the file again on either side. `--force` does not change this.
- A conflict copy that already exists with the same name and identical bytes is reused, not rewritten.
- Conflicts are reported as `conflict` lines and counted in the summary. They do not stop other paths from syncing.

### 5.4 Writing and safety

- Copies write to a temporary file in the destination directory, set the source file's permission bits (read/write/execute for owner, group, other as on the source), then rename over the destination. Deletion removes the file only; directories are not removed.
- A file is copied only if its destination hash differs from the source; this keeps reruns cheap and avoids rewriting unchanged files.
- Parent directories are created as needed for a copy. Empty directories are not created, synced or deleted.
- Each path is handled in isolation: a read or write failure on one path is reported as `error <path> (<reason>)`, leaves that path's base unchanged, and the run continues. Exit code becomes 1.
- The tool never modifies a file on the side it is reading from. It never touches ignored paths or paths under the state directory.

## 6. Ignore file

`.notes-syncignore` lives at the root of either side and is local configuration: it is never synced, never tracked and never reported. It is a UTF-8 text file with one pattern per line; blank lines and lines starting with `#` are ignored. Patterns use `fnmatch` semantics against the full relative path (`*` crosses `/`, `?` matches one character, `[seq]` a character class); a pattern ending in `/` matches every path under a directory of that name. Patterns are anchored to the root (no implicit "anywhere"). Negation (`!`) is not supported. Malformed lines (only whitespace, or a trailing `\`) are reported as `error .notes-syncignore (line N)`, ignored, and exit code becomes 1.

If a path in the base becomes ignored, its base entry is dropped and both files are left untouched; if it is later un-ignored, it is treated as new on both sides.

## 7. Edge cases (required behaviour)

| Case | Behaviour |
| --- | --- |
| Roots do not exist, are files, or overlap | exit 1, message on stderr, nothing changed |
| Same root passed twice | exit 1 (overlapping) |
| One root empty, the other populated, first run | every file copied to the empty root; base recorded |
| Both roots populated, different content at the same path, first run | conflict per section 5.3, nothing lost |
| File changed on one side and renamed to a new path | old path deleted on the other side, new path copied; no rename detection and no history |
| Same file created on both sides with identical content | recorded in base, no write |
| File deleted on one side, untouched on the other | deleted on the other side |
| File deleted on one side, modified on the other | conflict, modified version kept on both |
| Both sides deleted the same path | base entry dropped, nothing done |
| Edit followed by an exact revert to the base content | treated as unchanged; nothing copied |
| Edit only to permissions, same bytes | not a change; permission changes are not synced |
| Two paths that differ only by case or Unicode normalization form (e.g. `Note.md` / `note.md`, NFC / NFD) exist in one side's walk | exit 1 before any change, listing the colliding paths |
| File names with spaces, non-ASCII characters, newlines, or leading dots | handled as ordinary paths; output escaping keeps each action on one line (newlines and backslashes escaped) |
| Path that is a directory on one side and a file on the other | `error <path> (type mismatch)`, base unchanged, exit 1 |
| Destination directory not writable | `error` for that path, base unchanged, exit 1 |
| Symlink anywhere in either root | skipped and reported, never followed |
| File modified by another program while the run is in progress | the bytes read in that run are what gets copied and hashed; the next run sees any later edit as a change |
| Destination already has the same bytes but different permissions | permissions are not overwritten; re-run changes nothing |
| State file missing or corrupt | missing: start from an empty base (equivalent to a first run). Corrupt or version unknown: exit 1, no changes |
| Interrupted run (crash or SIGKILL at any point) | repeating the command converges to the same final state; no conflict copy is duplicated and no content is lost |
| Second run with nothing changed | no actions, `summary copied=0 deleted=0 conflicts=0 skipped=0 errors=0`, exit 0 |

## 8. Non-goals

- Three or more folders, one-way mirror mode, or syncing over a network or cloud API.
- Rename or move detection, file history, versioning, undo, or a trash folder.
- Merging text content. Line-level merge, Markdown parsing, note metadata or links are out of scope; conflicts keep whole files.
- Watching folders, running as a daemon, scheduling, hooks or automatic execution.
- Syncing empty directories, permissions, ownership, timestamps, extended attributes, resource forks or symlinks.
- Resolving conflicts interactively.
- Encryption, authentication, transport, or conflict resolution across machines that edit while offline beyond what the state file on the local machine can see.
- Preserving or converting encodings; files are opaque bytes.

## 9. Acceptance criteria

Each criterion is a scenario the test suite runs against real temporary directories. `base` setup is done by running the tool once, then making the listed changes, then running it again.

**Basics**

1. With root A holding `a.md`, `dir/b.md`, `c d.txt` and root B empty, a run exits 0, `summary copied=3 ...`, both roots contain identical bytes at all three paths, and the state base records their hashes.
2. Running again immediately prints `summary copied=0 deleted=0 conflicts=0 skipped=0 errors=0` and exits 0.
3. After both roots are in sync, editing `a.md` on B and running copies it only to A, prints `copy b->a a.md`, exits 0, and the next run is a no-op.
4. Deleting a synced file on A and running deletes it on B (`delete b <path>`), exits 0, and drops the base entry.
5. A file deleted on both sides before a run produces no action and exits 0.
6. A new file present only on B is copied to A on the first run, with no base needed.

**Conflicts**

7. With a synced `note.md`, edits on both sides produce exit 2, one `conflict note.md kept-a ...` line, A's version at `note.md` on both sides, B's version at `note (conflict b <hash8>).md` on both sides, and a third run exits 0 with no actions.
8. Repeating the run after deleting the state but leaving the files from criterion 7 in place converges to no actions or conflicts with no content lost.
9. With `--force b`, criterion 7 instead keeps B's version at `note.md`, writes A's to `note (conflict a <hash8>).md`, records no conflict and exits 0.
10. Deleting `note.md` on A while editing it on B yields `conflict note.md kept-modified`, the edited content on both sides, exit 2, and base set to the edited hash; a rerun is a no-op.
11. Two files created independently on both sides at the same path with different bytes yield the same treatment as criterion 7, including the first run when no state exists.
12. A conflict on one path does not prevent a plain copy or delete on another path in the same run.
13. A crash simulated after writing the conflict copy and before the state save (state left at the previous base) followed by a rerun produces exactly one conflict copy with the same name and the same final tree as an uninterrupted run.

**Safety and isolation**

14. A path that is a directory on A and a file on B is reported as `error <path> (type mismatch)`, neither side is modified, and the run exits 1.
15. Two names in one root that differ only by case (`Note.md`, `note.md`) cause exit 1 before any file is written.
16. A symlink in A is reported as `skip <path> (not a regular file)` and its target is not copied.
17. `.DS_Store`, `Thumbs.db`, files under `.git/`, and paths matching `.notes-syncignore` are not copied, deleted or tracked; `.notes-syncignore` itself is not copied.
18. A path ignored after it was synced keeps both files and loses its base entry.
19. Overlapping roots (`a` and `a/b`), a missing directory, and a root that is a file each exit 1 with a message and make no change.
20. A second invocation while the first holds the lock exits 1 without changes; a lock left by a dead process is taken over.
21. An unreadable file on A (permission removed) is reported as `error`, other paths still sync, and the run exits 1; the base entry for the unreadable path is unchanged.
22. `--dry-run` prints the lines a real run would print, leaves both roots and the state byte-for-byte unchanged, and returns the same exit code.

**Cross-platform and scale**

23. File names containing spaces, `é` in NFC and NFD, a leading dot, and a literal newline in the name round-trip through a copy and an action line kept on one line.
24. On a temporary SSD-backed pair with 10,000 files totalling about 1 GiB, a run with no changes exits 0 in at most 60 seconds on an Apple M-series Mac; a run that copies all of them to an empty root completes in at most 120 seconds.

## 10. Open decisions

None blocking. Two choices are deliberately fixed here and may be revisited after the first implementation: conflict copies use a content-hash suffix rather than a timestamp (chosen for idempotent reruns), and the ignore file uses full-path `fnmatch` patterns rather than gitignore syntax (chosen to keep one rule and no negation).
