# Apple Notes agent harness: plan (CLI-Anything build mode)

Status: plan and command contract only. No harness code exists yet, and nothing
here has been run against Notes. The command contract is
[`harness/commands.json`](harness/commands.json); this file explains it and plans
the build.

## 1. Scope

An agent drives a note-taking GUI app without a screen through three commands:

| Command                                               | Purpose                                   | Mutates |
| ----------------------------------------------------- | ----------------------------------------- | ------- |
| `notes list [--folder F] [--limit N]`                 | Notes, newest first, with stable ids      | no      |
| `notes read NOTE_ID`                                  | One note: metadata, plain text, HTML body | no      |
| `notes create --title T [--body B or -] [--folder F]` | New note; returns its id                  | yes     |

The other required parts are global `--json`, a default REPL, fail-loud errors
with stable codes, and CLI-Anything packaging. Edit, delete, move, search,
attachments, folders and sync are not part of this harness. A new command would
go into the `notes` group in `notes.py` and into `commands.json`.

## 2. Target choice and prior-art survey

The request names no app. Apple Notes is the target for these reasons, all read
on 2026-12-19:

- `/System/Applications/Notes.app` ships with macOS 27.2.1 on this host and has a
  scripting dictionary (`sdef`, "Notes Suite"). The dictionary gives `note.id`,
  `name`, `body` (HTML), `plaintext`, `creation date`, `modification date`,
  `password protected`, `shared`, `container`, and `folder` and `account`
  elements, and `make new note` works through the standard suite.
- CLI-Anything's registry (`registry.json` on `main`, 79 CLIs) has harnesses for
  Obsidian (Local REST API plugin), Joplin (Joplin CLI) and SiYuan (HTTP API).
  It has none for Apple Notes. **If the intended app is Obsidian, Joplin or
  SiYuan, install that harness. Do not build this one.**
- `tool-survey` found the deployed `obsidian-cli` and `apple-notes` Skills, and
  no agent-native Apple Notes CLI on cli-hub.
- `memo` 0.7.0 (Homebrew tap `antoniorodr/memo`) is installed and drives Notes
  through `osascript`. It does not fit as the backend: it has no JSON output, it
  refers to notes by list index (`-v N`) and not by a stable id, and its add and
  edit commands open interactive prompts. From it we take only its method,
  `osascript`.
- Microsoft OneNote is installed but has no scripting dictionary (`sdef` exits 1),
  so there is no backend to wrap.
- Obsidian is installed, but its upstream harness needs a third-party plugin
  installed in a vault plus an API key, so it is not a zero-setup choice.

## 3. Phase 1: analysis

- **Backend engine.** Notes.app over Apple Events, scripted with JXA:
  `osascript -l JavaScript`. This is the real software. The harness
  reimplements no storage.
- **Data model.** Notes keeps its data in a private SQLite and protobuf store
  under `~/Library/Group Containers`, which TCC protects. The harness never reads
  that store. Through the dictionary, a note is HTML in `body`, its derived
  `plaintext`, and its `name`; Notes takes `name` from the body's first line.
  Ids are opaque `x-coredata://…` strings.
- **GUI action → API.**
  - Sidebar note list → `folder.notes` property arrays (one Apple Event per
    property for each folder).
  - Opening a note → `notes.byId(id)` and its properties.
  - New Note → `Notes.make({new: 'note', at: folder, withProperties: {body}})`.
- **Existing CLIs.** `memo`, discussed above. Notes ships no CLI of its own.
- **Undo system.** Notes exposes no undo or redo to scripting.

## 4. Phase 2: architecture

- **Interaction model.** One-shot Click subcommands plus a REPL as the default
  (`invoke_without_command=True`), with the REPL built on the shared `ReplSkin`.
- **State model.** Stateless. Notes itself holds all state and every command
  reads it fresh. With no session file there is no locking, auto-save,
  `--dry-run` or undo/redo. The methodology requires those only for
  session-based CLIs, and Notes offers no undo to wrap.
- **Preview.** None. A note is text, `notes read` is the truthful inspection, and
  screen capture is forbidden.
- **Output.** Human text by default. `--json` prints one envelope,
  `{ok, command, data, error:{code, message}}`, the same shape as the upstream
  Joplin harness. Exit codes are 0 for success, 1 for a runtime error and 2 for a
  usage error.
- **Errors.** There are ten stable codes; `commands.json` lists them under
  `errors`. `automation_denied`, osascript error -1743, tells the user where to
  grant the permission. `note_locked` stops a read of a password-protected note
  and returns no partial body.
- **Trust boundary.** Each command runs a fixed JXA script, and user values reach
  it only as argv items after `--`. No user text is ever spliced into script
  source, and no shell runs. Checked on 2026-12-19:
  - argv `a "b"` and `c'd; $(x)` arrived byte-for-byte.
  - A value such as `-x` fails as an osascript option unless it comes after
    `--`.
  - `--title` and `--body` are HTML-escaped in Python before they become the
    body.
- **Size limit.** ARG_MAX is 1,048,576 bytes on this host. Half of that,
  524,288 bytes, caps the body HTML, which leaves room for the script and the
  environment. Larger bodies fail with `body_too_large`.

## 5. Phase 3: skeleton

```text
applenotes/agent-harness/
├── APPLENOTES.md                 # this analysis, condensed into the harness SOP
├── setup.py                      # find_namespace_packages(include=["cli_anything.*"])
└── cli_anything/                 # namespace package, no __init__.py
    └── applenotes/
        ├── __init__.py
        ├── __main__.py
        ├── README.md
        ├── applenotes_cli.py     # Click group, --json, envelope, REPL default
        ├── core/
        │   ├── __init__.py
        │   └── notes.py          # list_notes / read_note / create_note, folder resolution, HTML building
        ├── utils/
        │   ├── __init__.py
        │   ├── applenotes_backend.py  # run_jxa(script, *args) -> parsed JSON; error mapping
        │   └── repl_skin.py      # copied verbatim from cli-anything-plugin
        ├── skills/SKILL.md       # packaged copy
        └── tests/
            ├── TEST.md
            ├── test_core.py
            └── test_full_e2e.py
skills/cli-anything-applenotes/SKILL.md   # canonical copy
```

- `applenotes_backend.run_jxa`:
  - Checks that `/usr/bin/osascript` and Notes.app exist; if either is missing it
    fails with `backend_unavailable`.
  - Runs `[osascript, -l, JavaScript, -e, script, --, *args]` with a timeout of
    30 s.
  - Expects the script to return `JSON.stringify(...)` and parses that output.
  - Maps stderr to an error code: `-1743` → `automation_denied`, a timeout →
    `backend_timeout`, anything else → `backend_error`.
  - This is the only module that spawns a process.
- `core/notes.py` holds pure functions plus one JXA script string per command.
  Folder resolution matches `--folder` against folder ids first, then names. A
  name that matches more than one folder (for example "Notes" in both iCloud and
  On My Mac) fails with `folder_ambiguous` and lists the ids.
- `--body -` reads stdin. Each body line becomes `<div>…</div>`, an empty line
  becomes `<div><br></div>`, and the escaped title is the first div.
- Dependencies: `click` and `prompt-toolkit`, as in the upstream Joplin harness.
  Nothing is installed on the host itself.
- Single source of the command surface: `commands.json` is the design contract
  until code exists. After that the Click tree is the source, and `commands.json`
  is regenerated from it, so the two cannot drift.

## 6. Phases 4–6: test plan (becomes TEST.md part 1)

- **`test_core.py`, about 16 tests, mocked `subprocess.run`, no Notes needed.**
  - Exact argv construction, including `--` and values that start with `-`.
  - Error mapping for -1743, a timeout and a missing binary.
  - HTML escaping (`<`, `&`, quotes, empty lines, CJK).
  - The `body_too_large` boundary.
  - Folder resolution: by id, by name, not found, ambiguous.
  - `--limit` and `truncated`.
  - The envelope shape for success and failure, and exit codes 0, 1 and 2.
- **`test_full_e2e.py`, about 6 tests, against the real Notes.app.**
  - One workflow: create a note with a unique title in a dedicated test folder →
    `list --folder` contains its id → `read` returns a `plaintext` that contains
    the title and every body line → `read` of a fabricated id gives
    `note_not_found`.
  - The same workflow through the installed `cli-anything-applenotes` via
    `_resolve_cli`, run with `CLI_ANYTHING_FORCE_INSTALLED=1`.
  - The fixture deletes exactly the note ids the test created, through direct
    JXA, and verifies they are gone.
  - Tests fail, and are never skipped, when Notes or the permission is missing.
- **Workflow scenario, "agent journal".** Create three notes, list them newest
  first, read the second. Verified: the id order matches `modified`, and the
  read text round-trips.
- Phase 6 appends the `pytest -v --tb=no` output to TEST.md only after a passing
  run.

## 7. Phases 6.5–7: skill and packaging

- Generate both SKILL.md copies with upstream `skill_generator.py`. It reads the
  Click decorators by AST, so the commands must be declared with decorators.
  Document `--json`, the error codes and the permission prompt.
- `setup.py` names the package `cli-anything-applenotes` and gets the console
  script `cli-anything-applenotes=cli_anything.applenotes.applenotes_cli:main`.
  It ships `skills/*.md` as package data. Verify with `pip install -e .` and
  `which cli-anything-applenotes`.
- The software name has no hyphen because upstream `_resolve_cli` turns the last
  hyphen segment into the module name.

## 8. Deviations from the methodology

- **Phase 0 (source acquisition) does not apply.** Notes.app is closed source;
  the scripting dictionary from `sdef` takes the place of source analysis.
- **No session, undo, auto-save or `--dry-run`, and no preview group.** Section 4
  gives the reasons.
- **The methodology was read from upstream.** The installed `cli-anything` Skill
  has no `references/` directory in its Hermes, Codex or Claude Code copies.
  `HARNESS.md`, `commands/cli-anything.md` and `skill_generator.py` were
  therefore read from `HKUDS/CLI-Anything@main` on 2026-12-19.

## 9. Not yet verified

Every item below is untested. Each needs a live Notes call, which needs the
Automation permission:

- **`notes.byId(id)` resolves in Notes.** Proved by the e2e `read` test.
- **Notes names a created note from the first body div**, and setting only
  `body` is enough. Proved by the e2e create → list → read test.
- **Which notes and folders `Application('Notes').folders` returns.** Unknown
  whether it includes nested folders and "Recently Deleted". Proved by listing a
  test library that has a nested folder and a deleted note. If "Recently Deleted"
  appears, `list` has to exclude it in a way that does not depend on the folder's
  name, because that name is localized.
- **Bulk-read speed on a large library** (time per 1,000 notes), against the
  30 s timeout. Measured during the e2e run.
- **iCloud sync of test notes.** A test note made in an iCloud folder syncs to
  the user's other devices. Its deletion syncs too, but the note stays in Recently
  Deleted.

## 10. Next steps

1. **The owner decides whether the calling terminal may control Notes.** That
   permission is a one-time macOS dialog, and only the owner can click it. The
   owner also picks the test account: On My Mac, or a dedicated iCloud folder.
2. Implement section 5, starting with `test_core.py`, which needs no permission.
3. Run e2e, close the items in section 9, append the results to TEST.md,
   generate SKILL.md, install, and check with `CLI_ANYTHING_FORCE_INSTALLED=1`.
