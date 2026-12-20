# todo-cli

From the project root, run this once per shell with Python 3.8 or later on `PATH`:

```sh
export PATH="$PWD/tools/todo-cli/bin:$PATH"
command -v todo-cli
todo-cli --help
todo-cli --json doctor
```

You can now change directories. The first write creates `tools/todo-cli/.todos.json` in this project. The original `~/.todos.json` stays separate. No network, account, or third-party package is needed. If a copy lost the executable bit, run `make -C tools/todo-cli install-local` from the project root.

## Everyday commands

```sh
todo-cli add "Buy milk"
todo-cli list
todo-cli done 0
todo-cli list
```

`todo-cli` alone also lists todos. IDs start at 0; use the ID shown by `list` for the item you want. The example assumes an empty list. Completed items stay in place. To preview a change without saving, use `todo-cli add --dry-run "Buy milk"` or `todo-cli done --dry-run 0`.

## For scripts

`--json` writes one JSON value to stdout. Errors go to stderr as `{"error":"..."}` with a nonzero exit code. Examples for a new list:

```sh
todo-cli --json add "Buy milk"  # {"id":0,"title":"Buy milk","done":false,"dry_run":false}
todo-cli --json list            # [{"id":0,"title":"Buy milk","done":false}]
todo-cli --json done 0          # {"id":0,"title":"Buy milk","done":true,"dry_run":false}
todo-cli raw                    # [{"title":"Buy milk","done":true}]
```

`doctor` checks the file and reports its path, presence, item count, and offline status. A missing file means an empty list. `raw` prints the stored array without adding IDs. Run writes one at a time; concurrent edits can overwrite each other.

This self-check previews an addition without changing the list:

```sh
todo-cli --json add --dry-run "Check" | python3 -c 'import json, sys; item = json.load(sys.stdin); assert item == {"id": item["id"], "title": "Check", "done": False, "dry_run": True}'
```

## Storage choice

The CLI keeps the `todo.py` array format and positional IDs. Apple Reminders uses a separate store, and a generic CLI generator would still need the script’s JSON logic. Python’s standard library handles the file directly.
