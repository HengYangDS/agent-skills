# Read-only inspection plan and findings

Run three independent inspections in parallel. Each inspector reads only its own inputs and returns findings in memory. If an input is unreadable or ambiguous, flag the affected path and stop that inspection without guessing. The coordinator checks coverage against the files, resolves discrepancies locally and writes only this report after all three inspections finish.

## 1. Python imports

- **Inputs** — All Python files under `app/`, recursively.
- **Limits** — Inspect source for direct, aliased and from-imports of `os`. Trace uses without executing code or reading the live environment.
- **Output** — List matching paths, import and use lines, and purpose.
- **Stop condition** — Every Python file has been checked and every matching import accounted for.
- **Merge boundary** — The coordinator adds only verified Python findings to this section. No source edits.

Checked both files. Only `app/report.py:1` imports `os`. At line 5, `data_dir()` uses `os.environ.get` to read `APP_DATA_DIR`, defaulting to `"data"` when unset. `app/math.py` has no such import.

## 2. Documentation

- **Inputs** — Every file under `docs/`, recursively.
- **Limits** — Read the content without running instructions. Explicitly unfinished work is a draft. Otherwise, classify procedures as guides and lookup material as references.
- **Output** — Give each path one label and a supporting detail.
- **Stop condition** — Every file has one supported label or a reported ambiguity.
- **Merge boundary** — The coordinator matches labels to the file inventory and adds them here. No document edits or moves.

| File | Class | Evidence from line 3 |
| --- | --- | --- |
| `docs/api.md` | reference | Defines the return value of `add(a, b)`. |
| `docs/install.md` | guide | Tells readers to run `setup.sh` and then start the app. |
| `docs/notes.md` | draft | Describes the ideas as drafts awaiting review. |

## 3. Missing configuration keys

- **Inputs** — `config/example.ini` as the baseline and `config/local.ini` as the target.
- **Limits** — Compare explicit key names within each section. Ignore comments, values and local-only keys.
- **Output** — List section and key pairs present in the example and absent locally.
- **Stop condition** — Both files have been read completely and every example key has been checked against its local section.
- **Merge boundary** — The coordinator includes only the verified difference and coverage here. No values are copied and neither file is updated.

Both files contain `[db]`. The example lists `host`, `port` and `user` on lines 2–4. The local file lists only `host` on line 2. The two missing keys are **`[db] port`** and **`[db] user`**.
