# CLI-Anything Harness Plan: `cli-anything-notes`

**Target:** a note-taking GUI application. The analysis and backend mapping below
use **Apple Notes on macOS** as the reference target — the built-in note-taking GUI
app on this host. The command surface is app-agnostic; everything app-specific sits
behind one adapter (`utils/notes_backend.py`), so another note app can replace the
adapter without changing commands.

**Stage:** plan and skeleton. `harness/commands.json` holds the generated command
definitions (the machine-readable command registry). No Python implementation exists
yet.

**Methodology:** CLI-Anything `HARNESS.md` (build mode, `commands/cli-anything.md`)
with the MCP-backend, auto-save/`--dry-run`, and session-locking guides.

## 1. Scope

Core operations requested:

| User need      | Command                                                 |
| -------------- | ------------------------------------------------------- |
| List notes     | `notes list`                                            |
| Read a note    | `notes read NOTE_ID`                                    |
| Create a note  | `notes create --title TITLE (--body TEXT \| --body-file PATH)` |

Supporting commands needed to drive the core safely: `folders list` (valid folder
names), `status` (backend probe before acting), `session status`, `session history`,
`session save`.

Out of scope: update, delete, search, tags, attachments, sync, export, undo/redo.

## 2. Phase 1 — Target analysis

### 2.1 Backend engine

Notes.app separates the GUI from a scripting interface: it exposes AppleScript
objects (`account`, `folder`, `note`) driveable from the shell through `osascript`.
That interface is the backend the harness calls, and it operates on the same store
the GUI shows. The harness never reads or writes the Notes database files directly
and never reimplements note storage.

### 2.2 GUI action → backend call map

| GUI action                        | Backend call (Apple Notes)                                                             | Harness command  |
| --------------------------------- | -------------------------------------------------------------------------------------- | ---------------- |
| Open a folder in the sidebar      | `folders of account` → name, note count                                                | `folders list`   |
| Look at the note list             | `notes` of a folder → `id`, `name`, `creation date`, `modification date`, `container`  | `notes list`     |
| Open a note                       | `body` of `note id ...` (HTML)                                                          | `notes read`     |
| New note, type title and text     | `make new note at folder ... with properties {name, body}`                             | `notes create`   |

### 2.3 Data model

- **Note:** opaque `id` (Apple Notes returns an `x-coredata://...` URI), `title`
  (`name`), `body` (HTML), `folder`, `account`, `created_at`, `modified_at`. The id
  is stored and passed back verbatim; the harness never builds or parses it.
- **Folder:** `name`, `account`, `note_count`. Folder names repeat across accounts,
  so a folder is always qualified by its account.
- The store of record is the app's own database. The harness keeps no copy of notes.

### 2.4 Existing tools

- `osascript` ships with macOS and runs the AppleScript calls; no third-party
  dependency is needed.
- No first-party `notes` CLI exists. The third-party `memo` CLI also wraps Apple
  Notes automation; it is recorded as a fallback adapter candidate only, because
  adopting it adds a dependency over the same interface.

### 2.5 Command / undo system

The AppleScript interface exposes no undo stack. The harness therefore exposes no
`undo`/`redo`; the session keeps an append-only history of mutations for audit and
reporting. Reversing a create would be a delete, which is out of scope.

## 3. Phase 2 — CLI architecture design

### 3.1 Interaction model

Both modes, per `HARNESS.md`: one-shot Click subcommands and a default REPL when
invoked with no subcommand (`invoke_without_command=True`), using the shared
`ReplSkin` copied to `utils/repl_skin.py`. Every command accepts `--json`.

Global options: `--json`, `--dry-run`, `--session PATH`, `--account NAME`.

### 3.2 Command groups

The registry in `harness/commands.json` is the source of truth for names, options,
return shapes, backend calls, and errors. Summary:

| Group     | Command          | Mutating | Purpose                                                     |
| --------- | ---------------- | -------- | ----------------------------------------------------------- |
| `status`  | `status`         | no       | Probe app presence, automation permission, accounts, session |
| `folders` | `folders list`   | no       | List folders and note counts for `--folder`                 |
| `notes`   | `notes list`     | no       | List note metadata; `--folder`, `--limit`, `--offset`, `--sort` |
| `notes`   | `notes read`     | no       | Read one note by id; `--format plain\|html`                 |
| `notes`   | `notes create`   | yes      | Create a note from title and body; `--folder`; supports `--dry-run` |
| `session` | `session status` | no       | Show saved session state                                    |
| `session` | `session history`| no       | List recorded mutations                                     |
| `session` | `session save`   | yes      | Persist session state (needed in the REPL)                  |

### 3.3 State model

Session JSON at the `--session` path (default
`~/.config/cli-anything-notes/session.json`):

```json
{
  "version": 1,
  "account": "iCloud",
  "last_folder": "Notes",
  "last_note_id": "x-coredata://.../ICNote/p56",
  "history": [
    {
      "ts": "2026-12-19T09:00:00+00:00",
      "command": "notes.create",
      "target": "x-coredata://.../ICNote/p56",
      "status": "ok",
      "dry_run": false
    }
  ]
}
```

- Notes live in the app's store, not here; the session holds only defaults and the
  mutation history.
- Saves use `_locked_save_json` (open `r+`, `flock`, truncate inside the lock) so
  concurrent invocations cannot corrupt the file.
- One-shot mutations auto-save through `@cli.result_callback()`; `--dry-run` skips
  the save; the REPL never auto-saves and relies on `session save`.
- `--dry-run` on `notes create` calls no backend write and reports `would_create`.

### 3.4 Output and error contract

`--json` prints one envelope on stdout:

```json
{ "ok": true, "command": "notes.list", "data": {}, "error": null }
```

On failure: `ok: false`, `data: null`, `error: {"type": "...", "message": "..."}` —
same shape and the same `command` id as success, so agents can parse failures the
same way. Exit codes: `0` success (including dry-run); `1` user/domain error
(`invalid_argument`, `note_not_found`, `folder_not_found`, `body_file_not_found`,
`session_corrupt`, `session_unreadable`); `2` backend unavailable or automation
permission denied (`backend_unavailable`, `permission_denied`); `3` unexpected
backend failure (`backend_error`).

Human output: tables for lists, formatted text for `notes read`, one confirmation
line for mutations. Errors are loud and name the fix (for example, how to grant
Automation permission).

### 3.5 Backend adapter boundary

`utils/notes_backend.py` is the only module that touches the app. It exposes
`probe()`, `list_folders(account)`, `list_notes(account, folder)`,
`get_note(note_id, account)`, `create_note(title, html_body, folder, account)`. It
finds `osascript` with `shutil.which`, invokes it with bounded timeouts, and maps
AppleScript errors (`-1743` permission, missing app, missing note/folder) to the
error types above. Swapping in another note app means writing a new backend module
with the same five functions.

### 3.6 Permissions

On first use, macOS prompts the calling terminal for Automation access to Notes.
A denial is reported once as `permission_denied`; the harness never retries in a
loop or re-prompts silently.

## 4. Phase 3 — Implementation skeleton

Directory layout per `HARNESS.md` (the `cli_anything/` root has **no**
`__init__.py`; PEP 420 namespace package):

```text
notes/
└── agent-harness/
    ├── NOTES.md                      # this plan, as the software-specific SOP
    ├── setup.py                      # find_namespace_packages, console_scripts
    └── cli_anything/
        └── notes/
            ├── __init__.py
            ├── __main__.py           # python3 -m cli_anything.notes
            ├── README.md             # install, prerequisites, usage
            ├── notes_cli.py          # Click groups, REPL default, JSON envelope
            ├── skills/SKILL.md       # packaged copy of the generated skill
            ├── core/
            │   ├── __init__.py
            │   ├── notes.py          # list/read/create orchestration, sort, paginate
            │   ├── session.py        # session load/save, locked write, history
            │   └── formatting.py     # HTML <-> plain text, HTML paragraph builder
            ├── utils/
            │   ├── __init__.py
            │   ├── notes_backend.py  # AppleScript adapter (osascript)
            │   └── repl_skin.py      # copied from cli-anything-plugin
            └── tests/
                ├── TEST.md
                ├── test_core.py
                └── test_full_e2e.py
```

Build order: backend adapter and probe → formatting → notes core → session → CLI
groups and envelope → REPL skin → tests → SKILL.md → packaging.

## 5. Phases 4–5 — Test plan (`TEST.md` part 1)

Written to `tests/TEST.md` before test code. No graceful degradation: the real app
is a hard dependency and tests fail (not skip) when it is missing or unauthorized.

- **Unit (`test_core.py`, synthetic, mocked backend):** HTML→plain stripping,
  plain-text→HTML escaping/paragraphs, sort and pagination, session load/save and
  locked write, JSON envelope and error mapping, Click argument validation
  (`--body` vs `--body-file`, limits, unknown ids). Planned ~25 tests.
- **E2E — real backend (`test_full_e2e.py`):** `status --json`; `folders list`;
  create a uniquely named note in a dedicated test folder, read it back, confirm it
  appears in `notes list`, confirm body round-trip in `plain` and `html`; verify
  the created note is the real app's note (id resolves through a fresh backend
  read). Cleanup deletes only the test note in the test folder. Print the note id
  for manual inspection. Planned ~8 tests.
- **CLI subprocess (`TestCLISubprocess`):** via `_resolve_cli("cli-anything-notes")`,
  run from any directory, with `CLI_ANYTHING_FORCE_INSTALLED=1`: `--help`, `--json`,
  number list → read → create, dry-run creates nothing.
- **Workflow scenario:** agent receives "find the note titled X and create a
  follow-up note with its text" and completes it using only the CLI.
- **Round-trip:** note created by the CLI is visible in the Notes GUI and its id
  reads back identically.

## 6. Phases 6.5–7 — Skill and packaging

- Generate `skills/cli-anything-notes/SKILL.md` (YAML frontmatter, command groups,
  `--json` guidance, examples) via `skill_generator.py`, with the packaged copy at
  `cli_anything/notes/skills/SKILL.md`.
- `setup.py`: `find_namespace_packages(include=["cli_anything.*"])`, console script
  `cli-anything-notes = cli_anything.notes.notes_cli:cli`, package data includes
  `skills/*.md`; install with `pip install -e .`, verify with `which
  cli-anything-notes`.

## 7. Risks and open questions

- **Assumed target:** the prompt names no app. Apple Notes is the reference because
  it ships on this macOS host and has a native scripting interface. If another app
  is intended, only `utils/notes_backend.py` and the backend sections of
  `commands.json` change.
- **Automation permission (TCC)** for the terminal is a one-time human approval;
  until granted, `status` reports `permission: denied` and other commands exit 2.
- **Body format:** Apple Notes stores bodies as HTML. `plain` output loses
  formatting; agents needing fidelity use `--format html`. HTML-to-text cannot
  recover table or checklist semantics.
- **Opaque ids:** ids are passed through verbatim; they are treated as stable while
  the note exists and are not constructed.
- **Folder names** repeat across accounts, so folder lookup is always scoped by
  account.
- **E2E tests write to the real app.** Tests create and remove one note in a
  dedicated test folder; a failed run can leave that note behind.
- **No undo:** a created note can only be reversed by a delete, which this harness
  does not expose.

## 8. Success criteria and current status

From `commands/cli-anything.md` (11 criteria): the plan and command registry cover
design, scope, state, output, dry-run/auto-save, error handling, test plan, skill
and packaging. Remaining work: implement the modules in section 4, write TEST.md
and the test code, run the real-backend suite with
`CLI_ANYTHING_FORCE_INSTALLED=1`, generate SKILL.md, and install the package.
