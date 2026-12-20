# CLI-Anything plan: Notes

An agent can list note titles, read a note by ID, and create a note that appears in the GUI. `harness/commands.json` defines the proposed interface, not an installed program. `notes` is a working name: no target application or source checkout was supplied.

## 0–1. Identify the real backend

Start the build with the app's local source directory or repository URL. Trace the GUI's note list, open and save actions to the native CLI, scripting interface or API. Record the version, profile, destination notebook, ID rules, body format, permissions and save behavior in `agent-harness/<SOFTWARE>.md`. Confirm the destination before enabling writes.

The tool survey found app-specific options for Apple Notes, Obsidian and Joplin. Reuse the selected app's interface rather than building a second note store. For example, the **Joplin Data API** reference (Notes, Filtering data and Pagination) gives this mapping for a running, authorized desktop clipper service:

- `list` → `GET /notes?fields=id,title`, following pages while `has_more` is true. Return `[]` for an empty collection; fail if a page cannot be read.
- `read` → `GET /notes/:id?fields=id,title,body`. Use the exact ID as one encoded path segment, never a title or row number.
- `create` → `POST /notes` with the title, Markdown body and agreed notebook as `parent_id`. Read back the assigned ID and compare the stored title and body before reporting success.

This mapping is illustrative. The selected app must support the same observable operations. If it is unavailable, report how to enable it instead of simulating success.

## 2–3. Build one command surface

Use the manifest for command names, inputs, write effects and result shapes. In `agent-harness/cli_anything/<software>/`, route the Click entry point and `__main__.py` to `core/notes.py`. Keep native calls, timeouts and error translation in `utils/<software>_backend.py`. Implement the two reads first. The app owns persistence and undo history; the harness needs no session file or cached note bodies.

With no arguments, enter the interactive REPL using the supplied `utils/repl_skin.py` and `ReplSkin`. Dispatch the same commands there. Default to human-readable output. For unattended use, put `--json` before the verb: success writes one JSON value to stdout and exits 0. Failure leaves stdout empty, writes one error object to stderr and uses the manifest's exit code. Keep credentials and note contents out of diagnostics and persistent history.

### Example agent workflow (proposed)

```sh
cli-anything-notes --json list
cli-anything-notes --json create --dry-run --title 'Field log' --body 'First frost'
created=$(cli-anything-notes --json create --title 'Field log' --body 'First frost') &&
  note_id=$(printf '%s' "$created" | jq -er '.id') &&
  cli-anything-notes --json read -- "$note_id"
```

The example uses `jq` to take the ID from the create result. An agent can also read any ID from `list`. Pass arguments as data, not shell code. Use only sample text in shell history; inline titles and bodies may also appear in process listings.

A dry run validates input locally without allocating an ID. A real create saves immediately and is not idempotent. If the write outcome is uncertain, return `write_unconfirmed` and inspect `list` and `read` before considering another create. Never retry the write automatically.

## 4–6. Prove the workflow

Write `tests/TEST.md` before test code, with planned counts, fixtures and expected results. Then implement:

- `test_core.py`: check empty lists, duplicate titles with distinct IDs, missing or blank inputs, multiline Unicode, JSON streams, error codes and zero writes on dry run.
- `test_full_e2e.py`: use an isolated real app profile. Record the initial IDs, dry-run and confirm the set is unchanged. Create from a UTF-8 fixture, list in a fresh process and require exactly the original IDs plus the returned ID. Read that ID, compare the title and body with the fixture, and open the same note in the GUI. Missing backend means failure, not a skip.
- `TestCLISubprocess`: resolve the installed executable with `_resolve_cli()` without overriding the working directory. Test `--help`, the default REPL and the JSON workflow. Have an agent repeat the task using only the CLI.

Run `pytest -v --tb=no`. After a passing run, append its output, totals, duration and remaining coverage gaps to `TEST.md`.

## 6.5–7. Package and verify

Document prerequisites and examples in `README.md`. Use `skill_generator.py` for `skills/cli-anything-<software>/SKILL.md` and its packaged copy. In `setup.py`, use `find_namespace_packages(include=["cli_anything.*"])`, keep `cli_anything/` a namespace, include `skills/*.md` and register the `cli-anything-<software>` console script. Install locally with `pip install -e .` in an isolated environment and rerun with `CLI_ANYTHING_FORCE_INSTALLED=1 pytest -v -s --tb=no`. Require the installed executable and the real note round trip before calling the harness ready.
