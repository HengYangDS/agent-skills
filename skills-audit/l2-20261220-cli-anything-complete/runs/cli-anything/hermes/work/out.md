# CLI-Anything Harness Plan: Note-Taking GUI App

Software name: `notes` (placeholder). Installable command: `cli-anything-notes`.

Status: plan and skeleton only. No source path was supplied, so Phase 1 findings
below are hypotheses to confirm, not measured facts.

## Phase 1 — Codebase Analysis (planned)

1. Acquire source: copy the app source to a local checkout; record path and version/commit.
2. Identify the backend engine: find the core library that owns notes (store,
   index, search), separate from the window/UI layer.
3. Identify the data model: note file format or local database, note id scheme,
   title/body/tags/created/modified fields, attachment handling.
4. Find existing CLI or scripting interfaces shipped with the app; if one exists,
   it is the preferred backend. If none, use the data model directly.
5. Map the three requested GUI actions to backend calls:
   - list notes -> store list/index query
   - read a note -> store load by id
   - create a note -> store create/insert
6. Record undo/redo support and locking behaviour if the app exposes them.

Rule from HARNESS.md: the real app is a hard dependency. Do not reimplement note
storage as a parallel format; do not screen-scrape windows. If the app exposes no
usable backend interface at all, stop and report the gap before building.

## Phase 2 — CLI Architecture Design

Interaction model: both. One-shot subcommands for scripting; default REPL when
run with no subcommand (`invoke_without_command=True`).

Command groups (v1 scope, nothing beyond what was asked):

| Command | Purpose | Mutating |
|---|---|---|
| `notes list` | List notes (id, title, modified, tags) | no |
| `notes read <note_id>` | Return one note's title, body, metadata | no |
| `notes create --title ... --body ...` | Create a note via the backend | yes |
| `notes repl` | Interactive session wrapping the above | no |

Cross-cutting behaviour required by the methodology:
- `--json` on every command; machine output is one JSON object on stdout.
- Human-readable table/text output by default.
- `--dry-run` on `create`: show the planned write, change nothing.
- Session state in `session.json` (last selected note, recent ids); one-shot
  mutations auto-save; session writes use the locked-save pattern
  (`guides/session-locking.md`).
- Errors: non-zero exit, one-line message + install hint when backend missing.
- Idempotency: `create` accepts `--dedupe-key` so a retried call returns the
  existing note instead of a duplicate.
- REPL uses the unified `ReplSkin` (`utils/repl_skin.py`).

### State model

- Durable state: the app's own store (source of truth).
- CLI state: `~/.config/cli-anything-notes/session.json` — key/values such as
  `last_note_id`, `last_create_dedupe_key`.
- No project file: the app is a single library of notes.

### Output contract

- stdout: result only. Errors and diagnostics to stderr.
- `--json` list: `{"ok": true, "notes": [{id, title, modified, tags}], "count": N}`
- `--json` read: `{"ok": true, "note": {id, title, body, created, modified, tags}}`
- `--json` create: `{"ok": true, "note_id": "...", "created": true|false, "dry_run": bool}`
- Error: `{"ok": false, "error": {"code": "...", "message": "..."}}`, exit != 0.

## Phase 3 — Implementation (planned layout)

```
notes/agent-harness/
  NOTES.md
  setup.py
  cli_anything/notes/
    __init__.py  __main__.py  notes_cli.py  README.md
    core/   notes.py  session.py
    utils/  notes_backend.py  repl_skin.py
    tests/  TEST.md  test_core.py  test_full_e2e.py
    skills/ SKILL.md
```

- `core/notes.py`: list/read/create logic over the chosen backend.
- `utils/notes_backend.py`: locates the app backend, invokes it, raises a clear
  error with install instructions when absent.
- `core/session.py`: locked session JSON, undo/redo where the backend supports it.
- `notes_cli.py`: Click group, REPL default, `--json`, `--dry-run`, auto-save.

## Phase 4–6 — Testing (planned)

TEST.md written before test code. `test_core.py` for units; `test_full_e2e.py`
runs the real backend and the installed `cli-anything-notes` via `_resolve_cli()`
with `CLI_ANYTHING_FORCE_INSTALLED=1`. E2E verifies the created note exists in the
app's store and re-reads it through the app. Missing backend fails, never skips.

## Phase 6.5–7 — Packaging (planned)

Canonical `skills/cli-anything-notes/SKILL.md`, packaged copy under
`cli_anything/notes/skills/SKILL.md`, `setup.py` with `console_scripts` entry
point `cli-anything-notes` and `find_namespace_packages(include=["cli_anything.*"])`.

## Open items

- Target app and source path not given; `notes` is a placeholder name.
- Backend interface unknown: existing CLI, scripting API, or direct store access.
- Preview: not planned. The notes list/read output is the inspection surface.
