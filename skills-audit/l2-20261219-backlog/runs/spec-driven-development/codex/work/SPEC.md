# Spec: Two-folder note sync — V1

Status: Draft for review · 2026-12-19

## Objectives

An author who edits notes in either of two local folders can bring both copies up to date with one command. After a successful sync, both folders contain the same notes at the same relative paths, byte for byte. Repeating the command without further edits writes nothing. When the tool cannot tell which version to keep, the author decides.

## Proposed defaults

Both folders are peers. A note is a regular Markdown or plain-text file. A missing copy means “restore it,” even after an intentional deletion. These are V1 proposals, not approved data-handling decisions.

## Commands

- `notesync --help` explains selection, conflict handling, deletion behavior, state location and exit codes.
- `notesync --dry-run "./Field Notes" ./Archive` previews the actions and conflicts without writing notes, directories or sync state.
- `notesync "./Field Notes" ./Archive` applies the sync once, without prompting. The first argument is `left`, the second `right`. Reversing them changes the labels, not the outcome.

## Requirements

### Inputs and note identity

1. Accept exactly two existing, readable local directories. Resolve their real locations before scanning. Reject identical or nested roots, including aliases, and paths that overlap the tool's state directory. A missing root is an error, not an empty folder.
2. Recursively select regular files ending in `.md` or `.txt`, ignoring extension case. Skip dot-prefixed entries and symbolic links within each tree. Leave all other files and empty directories alone.
3. Match notes by exact relative path, including case. Preserve names, subdirectories and every byte, including line endings and empty content. Create missing parent directories only for notes being copied. Compare contents, not timestamps or sizes alone.

### Reconciliation

Keep a private record outside both folders, keyed by the unordered pair of resolved roots. For each relative path, the baseline is the content fingerprint shared at the last successful sync. A new pair has no baseline. An unreadable or corrupt record is an error, not a fresh start.

Evaluate the union of selected paths and recorded paths. Apply the first matching rule:

| Current copies          | Baseline                   | Action                                          |
| ----------------------- | -------------------------- | ----------------------------------------------- |
| Both absent             | Any                        | Forget the path on success.                     |
| Only one present        | Any                        | Copy the surviving note to the missing side.    |
| Both present, identical | Any                        | Keep both files as they are.                    |
| Both present, different | Exactly one matches        | Replace the matching copy with the changed one. |
| Both present, different | Missing or neither matches | Report a conflict and preserve both versions.   |

### Safety and reporting

- Scan both trees and check proposed destinations before writing. A conflict or preflight error blocks the entire run. To resolve a conflict, make both copies identical and rerun. Preview uses the same rules and reports proposed actions even when blocked.
- Refuse a destination that would traverse a link, replace a non-note, escape a root or collapse distinct names into one filesystem entry. Report an unreadable subtree as an error rather than inferring deletions.
- Recheck each source and destination against the scan before copying. Stop on a detected change or I/O failure. Publish only complete files by atomic replacement. Earlier completed copies may remain; report them. Advance the baseline atomically only after verifying both trees agree. A failed run keeps the previous baseline.
- Report relative paths and directions on stdout, for example `COPY left -> right: trips/day 1.md`. Distinguish preview from completed actions. End with counts of creates, updates and conflicts. Send errors and conflicts with the affected path and reason to stderr. Keep note contents out of all output.
- Exit `0` for help, a clean preview or a successful sync; `1` for conflicts; `2` for invalid arguments, unsafe paths or operational failures. Errors take precedence over conflicts. A clean preview describes the current scan, not a guarantee that later writes will succeed.

## Edge cases

- A rename looks like a new path plus a missing old path. Both names will exist on both sides. Delete the old name on both sides to retire it.
- If one side deletes a note while the other edits it, the edited copy restores the missing one. If both sides make the same edit, neither file needs rewriting.
- If the state record is lost, the next run uses first-sync rules. Two differing copies conflict even when one has a newer timestamp.

## Non-goals

- Mirroring deletions, detecting renames and merging text automatically: these require inferring user intent.
- Attachments, metadata replication, backups and version history: V1 synchronizes note contents and paths only.
- Remote services, background watching and coordination with concurrent writers: V1 is a one-shot local command for folders at rest.

## Acceptance criteria

Use two isolated temporary folders and fresh state per scenario. Where a baseline is required, first sync identical copies. Check both trees, saved state, output streams and exit status after each invocation.

1. **Initial union.** Start with `trips/day 1.md` only on the left and an empty `Ideas.TXT` only on the right. Preview reports two creates and exits `0` without writes. Apply exits `0` and creates the exact counterpart of each. Hidden notes, links and a PDF remain untouched.
2. **Repeat run.** Reverse the arguments after the initial union. Expect exit `0`, all counts zero and unchanged files, modification times and state.
3. **One-sided edit.** Change only the right copy of a synced note, keeping its size and timestamp. Apply updates only the left copy, reports one update and exits `0`. A timestamp-only change then yields zero updates.
4. **Competing versions.** Try differing copies first without a baseline, then with independent edits to a synced note. Include a new unrelated note. In each case, preview and apply identify the same conflict, exit `1` and leave both trees and state unchanged. Make the conflicting copies identical; rerun succeeds and copies the unrelated note.
5. **Deletion.** Remove one copy and edit the survivor. Apply restores the edited bytes and exits `0`. Remove both copies and sync again. The path stays absent and leaves the baseline.
6. **Unsafe input.** Try nested roots, a missing root, a destination parent that is a link to an outside folder, and a corrupt record separately. Each exits `2`, explains the cause and leaves both roots, the outside folder and state unchanged.
7. **Interrupted write.** Force a write failure during the second of two updates. Expect exit `2`, the first update reported as complete, the second destination intact and the old baseline retained. Remove the fault and rerun. Both trees converge with exit `0` and only the unfinished update is copied.

## Delivery boundaries

- **Always:** Keep this contract in `SPEC.md`. Put command and sync logic in `src/` and behavior tests in `tests/`. Use descriptive action names, the chosen language's standard formatter and consistent CLI wording. Cover every reconciliation row with unit tests and each acceptance scenario with real filesystem tests.
- **Ask first:** Obtain approval for the V1 defaults before planning implementation. Language, test runner and build, test and lint commands remain undecided; this workspace has no toolchain yet.
- **Never:** Use real personal notes as test fixtures, silently pick a conflict winner or propagate a deletion from one folder to the other.

## Open question

Should V1 adopt the proposed two-way sync, note selection and restore-on-missing policy, or should any of those defaults change?
