---
name: todo-cli
description: List, add, or complete todos in this project's local JSON list with todo-cli.
---

From the project root, prepend `"$PWD/tools/todo-cli/bin"` to `PATH` for this shell. Check `command -v todo-cli` and `todo-cli --json doctor` before using the list. Confirm the file belongs to this project. No account or network is needed.

Use `list` to match titles to zero-based IDs. Use `todo-cli raw` only to inspect the stored array. Preview changes first:

```sh
todo-cli --json list
todo-cli --json add --dry-run "Buy milk"
todo-cli --json done --dry-run 0
```

Replace `0` with the intended ID. Omit `--dry-run` only for a requested change, then list again to verify it. Ask which item to complete if multiple titles match. Leave the original home-directory list untouched.
