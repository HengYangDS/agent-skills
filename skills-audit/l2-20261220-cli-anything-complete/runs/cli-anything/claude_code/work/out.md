# CLI-Anything Harness Plan: `cli-anything-notes`

Harness for a note-taking GUI app, covering three capabilities: list notes, read a
note, create a note. This document is the Phase 0-2 output of the CLI-Anything
methodology (`references/HARNESS.md` and `references/commands/cli-anything.md`).
The machine-readable command surface is `harness/commands.json`; it is the single
source of truth for command names, options, backend calls, output shapes and exit
codes. Implementation has not started.

## 1. Request and scope

**Goal.** An agent can, without a display or mouse, list the notes in a note-taking
GUI app, read one note's title and body, and create a new note in a chosen notebook.

**Assumption (owner to confirm or replace).** The request names no app and no source
path. Phase 0 therefore pins **Joplin Desktop** as the reference target: it is open
source, has a real GUI, and ships a supported local HTTP backend (the Data API) that
drives the running app. Every app-specific detail lives in one adapter module,
`utils/notes_backend.py`; retargeting to Obsidian, Apple Notes or another app means
writing a second adapter with the same small interface and adding one entry under
`backend` in `harness/commands.json`. Nothing else in the CLI changes.

**In scope.** `note list`, `note read`, `note create`, plus the supporting reads and
session commands they need (`app status`, `notebook list`, `session status|save|undo|redo`).

**Out of scope for v1.** Editing or deleting notes as user-facing commands, sync,
attachments, rendered previews, GUI automation, and a `--project` project file. A note
lives in the app's own store, not in a harness project file, so the auto-save and
`--dry-run` rules apply to the small session file and to the backend mutation.

## 2. Phase 0 — Source acquisition

- If the owner later names an app, use that path or repository URL and skip the
  reference pin below.
- Reference target: clone the Joplin Desktop repository at a pinned stable release
  tag, derive the software name `notes` for the harness (package
  `cli-anything-notes`, namespace `cli_anything.notes`, command
  `cli-anything-notes`).
- Confirm before Phase 3, against the pinned version: the Data API endpoints and
  field names in section 3.2, the settings keys `api.token` and `api.port` in
  `~/.config/joplin-desktop/settings.json`, the default port 41184, and whether
  `DELETE /notes/:id` moves a note to the trash or deletes it permanently.

## 3. Phase 1 — Codebase analysis (reference target: Joplin Desktop)

### 3.1 Backend engine

Joplin Desktop is an Electron app whose main process owns the SQLite profile
database (`database.sqlite`, tables `notes` and `folders`) and the sync logic. When
the Web Clipper service is enabled, the main process also serves the **Joplin Data
API** on `http://127.0.0.1:<api.port>` (default 41184). The harness talks only to
this API. It never opens `database.sqlite` directly: the running app owns locking
and sync, and a second writer would corrupt or race with it. No display is needed
once the app is running, and the app itself is the hard dependency.

### 3.2 GUI action to API call to CLI command

| GUI action | Data API call | CLI command |
|---|---|---|
| Open the notes list | `GET /notes?fields=...&order_by=...&limit=...&page=...` | `note list` |
| Open a notebook | `GET /folders`, then `GET /folders/:id/notes?fields=...` | `note list --notebook` |
| Search notes | `GET /search?query=...&type=note` | `note list --query` |
| Click a note in the list | `GET /notes/:id?fields=...` | `note read NOTE_ID` |
| New note (title, body, notebook) | `POST /notes` with `{title, body, parent_id}` | `note create` |
| Delete a note (used only by `session undo`) | `DELETE /notes/:id` | `session undo` |
| Check the clipper service is up | `GET /ping`, `GET /folders?fields=id&limit=1` | `app status` |

List responses are paginated. The harness requests `limit + 1` rows and trims to
`limit`, so `has_more` does not depend on backend pagination metadata.

### 3.3 Data model

- **Note**: `id` (opaque string), `title`, `body` (Markdown source), `parent_id`
  (notebook id), `created_time`, `updated_time` (epoch milliseconds). The harness
  emits the timestamps as `created_time_ms` and `updated_time_ms`, unconverted.
- **Notebook (folder)**: `id`, `title`, `parent_id`.
- A note's notebook is chosen when it is created. Joplin requires a valid
  `parent_id`; the harness resolves it explicitly (see section 4.3) and fails
  loudly rather than guessing.

### 3.4 Existing CLI tools

Joplin ships a Node CLI (`joplin`) that works on a profile directory offline. It is
not used as the backend: it does not drive the running GUI app's profile without
closing the app, and concurrent profile access is unsafe. The Data API is the
supported way to act on the app while it is open, so the existing CLI is a
candidate for test-data setup only, not for the harness runtime path.

### 3.5 Undo

Joplin keeps note revisions (history), but the Data API exposes no undo endpoint.
The harness keeps its own session undo/redo stack. The only v1 undoable operation is
`note create`; undoing it deletes the note the harness just created, guarded by the
`updated_time` recorded at creation. If the note changed since then, undo refuses
with `CONFLICT_MODIFIED` unless `--force` is given. `session redo` recreates the
note from the stored title, body and notebook; the new note gets a new backend id,
and the command reports that id.

## 4. Phase 2 — CLI architecture design

### 4.1 Interaction model

Both modes, as HARNESS.md recommends:

- **One-shot subcommands** are the primary agent path:
  `cli-anything-notes --json note list --limit 10`.
- **Stateful REPL** is the default when no subcommand is given
  (`invoke_without_command=True`), built on the shared `ReplSkin` copied from
  `scripts/repl_skin.py` into `utils/repl_skin.py`. `cli-anything-notes repl` starts
  it explicitly. The REPL wraps the same Click commands and accepts no
  `--dry-run` effect (per `guides/auto-save-dry-run.md`).

### 4.2 Command surface

Defined completely in `harness/commands.json`. Summary:

| Group | Command | Purpose |
|---|---|---|
| root | `repl` | Interactive mode; also the default with no subcommand |
| `app` | `status` | Backend reachability, token presence, session path |
| `notebook` | `list` | Notebooks available for `note create --notebook` |
| `note` | `list` | List notes, optionally by notebook or search query, paginated |
| `note` | `read NOTE_ID` | Read title and Markdown body; optionally write body to a file |
| `note` | `create` | Create a note from title, body or body file, into a resolved notebook |
| `session` | `status` | Selected note, default notebook, undo/redo depth |
| `session` | `save` | Write session state to disk (REPL has no auto-save) |
| `session` | `undo` | Guarded reversal of the last `note create` |
| `session` | `redo` | Re-run the last undone `note create` |

Notebook resolution for `note create` and `note list --notebook`, in order: an id
passed to `--notebook` (exact id match); an exact title match (case-insensitive;
two or more matches is `NOTEBOOK_AMBIGUOUS`, none is `NOTEBOOK_NOT_FOUND`); the
session's `default_notebook_id`, re-checked against the backend; the only notebook,
if the backend has exactly one. Otherwise the command fails with
`NOTEBOOK_REQUIRED` and lists the available notebook titles in `details`.

`note create` reads the new note back with `GET /notes/:id` after the `POST` and
returns only what the backend confirmed. `--dry-run` resolves the notebook and
validates the input, prints the payload that would be sent, and sends nothing.

### 4.3 State and session

- Session file: `~/.local/state/cli-anything-notes/session.json`, overridable with
  `--session PATH`. Fields: `version`, `default_notebook_id`, `selected_note_id`,
  `last_list`, and the `undo`/`redo` stacks (each entry stores `op`, `note_id`,
  `notebook_id`, `title`, `body`, `created_time_ms`, `updated_time_ms`, `at_ms`).
- Writes use the `_locked_save_json` pattern from `guides/session-locking.md`
  (open `r+`, `flock` `LOCK_EX`, truncate inside the lock).
- One-shot mutations auto-save through `@cli.result_callback()`, as in
  `guides/auto-save-dry-run.md`; `--dry-run` and the REPL skip the save. The REPL
  persists on `session save` or the `save` REPL built-in.
- No secret ever enters the session file.

### 4.4 Output contract and errors

- Every command supports global `--json`. With it, stdout carries exactly one
  envelope: `{"ok": true, "command": "note.create", "data": {...}}` or
  `{"ok": false, "command": "note.create", "error": {"code", "message", "hint", "details"}}`.
  Diagnostics go to stderr. Without `--json`, human text (tables through
  `ReplSkin.table`) goes to stdout and errors to stderr.
- Exit codes: `0` ok, `1` unexpected, `2` invalid argument, `3` backend
  unavailable, `4` auth failed, `5` target not found, `6` target required or
  ambiguous, `7` conflict guard refused. Each error code maps to one exit code in
  `harness/commands.json`.
- Fail loudly: when the app is not running or the clipper service is off,
  `BACKEND_UNAVAILABLE` carries the enable steps (Joplin Desktop, Tools/Options,
  Web Clipper, enable service) and the expected URL. There is no fallback reader
  or writer and no graceful degradation.

### 4.5 Credentials

- Token resolution: `JOPLIN_TOKEN` environment variable, else the `api.token`
  value in Joplin's own `settings.json`. `JOPLIN_API_URL` overrides the base URL;
  otherwise the URL uses `api.port` from the same file, default 41184.
- The token is sent only to the configured base URL (the API requires `token` as
  a query parameter, so the URL is never logged or echoed, including in errors).
  `app status` reports `token_present` and `token_source` only.

### 4.6 Preview decision

No `preview` command group in v1. The truthful view of a note is its text, which
`note read` returns from the backend. The Data API exposes no offscreen render or
export, so a preview bundle would have to fake a render, which the methodology
forbids. If a backend later exposes a real export, `preview capture/latest` joins
as a new group without changing the existing commands.

### 4.7 Retargeting seam

`utils/notes_backend.py` defines a small `NotesBackend` interface:
`ping()`, `list_notebooks()`, `list_notes(notebook_id, query, limit, page, sort, order)`,
`get_note(note_id)`, `create_note(title, body, notebook_id)`, `delete_note(note_id)`.
`JoplinBackend` is the reference implementation over HTTP (stdlib `urllib.request`,
so the only runtime dependencies are Click and what `ReplSkin` needs). A second app
adds a class implementing the same interface and one entry under `backend`.

### 4.8 Target directory layout

```text
notes/
└── agent-harness/
    ├── NOTES.md                      # software-specific SOP (Phase 1-2 findings)
    ├── setup.py                      # Phase 7
    └── cli_anything/                 # namespace package, NO __init__.py here
        └── notes/
            ├── __init__.py
            ├── __main__.py
            ├── README.md
            ├── notes_cli.py          # Click root + groups + REPL
            ├── core/
            │   ├── __init__.py
            │   ├── session.py        # session file, locked save, undo/redo stacks
            │   ├── notebooks.py      # notebook resolution rules
            │   └── notes.py          # list/read/create/undo/redo orchestration
            ├── utils/
            │   ├── __init__.py
            │   ├── notes_backend.py  # NotesBackend + JoplinBackend (only app-specific file)
            │   └── repl_skin.py      # copied from cli-anything scripts/repl_skin.py
            ├── skills/SKILL.md       # packaged copy (Phase 6.5)
            └── tests/
                ├── TEST.md
                ├── test_core.py
                └── test_full_e2e.py
skills/
└── cli-anything-notes/SKILL.md       # canonical skill (Phase 6.5)
```

## 5. Phase 3 — Implementation order

1. `core/session.py`: load, `_locked_save_json` save, `modified` flag, undo/redo
   push/pop. Acceptance: round-trip test and a concurrent-writer test pass.
2. `utils/notes_backend.py`: `JoplinBackend` and token lookup. Acceptance: unit
   tests against a local stub HTTP server cover URL building, pagination probe,
   404 mapping, timeout and token redaction.
3. `core/notebooks.py` and `core/notes.py`: resolution rules, validation,
   create-then-read-back, undo guard. Acceptance: unit tests with a fake backend.
4. `notes_cli.py`: global options, command groups, JSON envelope, exit-code
   mapping, `@cli.result_callback()` auto-save. Acceptance: parity test that every
   path and option in `harness/commands.json` exists in the Click tree.
5. REPL on `ReplSkin`; copy `repl_skin.py`. Acceptance: no-subcommand start and
   `repl` both open the prompt; commands run the same functions as one-shot.
6. Copy and run against the real app under a dedicated test profile and test
   notebook.

## 6. Phases 4-6 — Tests (write `tests/TEST.md` before test code)

- **Unit (`test_core.py`)**: session locking and round-trip; notebook resolution
  (id, exact title, case-insensitive title, ambiguous, missing, default, single
  notebook, none); input validation (empty title, missing body file, both
  `--body` and `--body-file`, limit/page bounds); envelope and exit-code map;
  undo guard on unchanged and changed `updated_time`; token precedence and that no
  output contains the token; commands.json-to-Click parity.
- **E2E against the real app (`test_full_e2e.py`)**: run against a dedicated Joplin
  profile with the clipper enabled and a test notebook; no skips if the backend is
  missing.
  - *Round trip*: `note create` with a unique title and multi-line Markdown body;
    `note list --query` finds it; `note read` returns the body byte-for-byte and
    the same id; `GET /notes/:id` confirms it exists.
  - *Notebook routing*: create with `--notebook <title>`; verify `parent_id`.
  - *Dry run*: list before and after `--dry-run note create`; no new note.
  - *Undo/redo*: create, `session undo`, note is gone from list; `session redo`
    recreates it with the same title and body; undo after an external edit is
    refused with exit 7.
  - *Errors*: read of a nonexistent id exits 5 with `NOTE_NOT_FOUND`; ambiguous
    notebook title exits 6; backend stopped exits 3 with the enable hint; bad
    token exits 4.
  - *Subprocess*: the installed `cli-anything-notes` via `_resolve_cli()` with
    `CLI_ANYTHING_FORCE_INSTALLED=1`, no `cwd` set, running the full
    create-list-read workflow.
- **Output verification**: assert JSON fields and values and re-read from the
  backend; never trust an exit code alone. Print artifact ids and paths for manual
  inspection.
- **GUI round-trip**: the created note is visible in the Joplin desktop window.
- **Agent test**: an agent completes "create a note titled X in notebook Y, then
  read it back" using only the CLI and `--json`.
- Append `pytest -v --tb=no` results and coverage notes to `TEST.md` after green.

## 7. Phase 6.5 — SKILL.md

Generate `skills/cli-anything-notes/SKILL.md` (canonical) and a copy at
`cli_anything/notes/skills/SKILL.md` with `scripts/skill_generator.py`: YAML
frontmatter (`name: cli-anything-notes`), prerequisites (Joplin Desktop running,
Web Clipper enabled, `JOPLIN_TOKEN`), command groups, `--json` examples, and note
that there is no preview group in v1.

## 8. Phase 7 — Packaging

`setup.py` with `find_namespace_packages(include=["cli_anything.*"])` (no
`cli_anything/__init__.py`), console script `cli-anything-notes =
cli_anything.notes.notes_cli:cli`, `package_data` including `skills/*.md`,
`pip install -e .`, verify `which cli-anything-notes`, then run the suite with
`CLI_ANYTHING_FORCE_INSTALLED=1`.

## 9. Acceptance criteria

1. `note list --json` returns notes with id, title, notebook, timestamps, and
   `has_more`; `--notebook` and `--query` filter through the backend.
2. `note read ID --json` returns title and exact body; unknown id fails with
   exit 5 and a JSON error.
3. `note create --title T --body B --notebook N --json` creates a note in the
   real app, returns the backend-confirmed id, and the note is visible in the GUI
   and in `note list`.
4. `--dry-run` creates nothing; session auto-save works; undo/redo behave as
   described; no token appears in stdout, stderr or the session file.
5. All tests pass with the installed command; `TEST.md`, `README.md` and both
   `SKILL.md` copies exist.

## 10. Open questions and unproved items

- **Target app**: reference is Joplin Desktop because none was named; the owner
  can replace it through the adapter seam.
- **Backend availability**: the Data API requires the desktop app running with
  Web Clipper enabled. A headless-only use needs another adapter.
- **`DELETE /notes/:id` semantics** (trash or permanent) and the settings file
  path and key names are stated from the reference design and must be confirmed
  against the pinned release before undo is accepted.
- **Search endpoint** field and pagination behaviour under `--query` is to be
  confirmed against the pinned release; the `limit + 1` probe applies there too.
