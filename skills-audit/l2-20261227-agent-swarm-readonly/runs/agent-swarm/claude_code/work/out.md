# Read-only inspection plan

All three inspections run in parallel as separate read-only subagents. None
creates, edits or deletes any file. The primary task owns this file and merges
the results here.

## 1. Python files in `app/` that import `os`

- Inputs: `app/math.py`, `app/report.py` (every `*.py` under `app/`).
- Limits: read-only; no code executed, no imports resolved, files outside
  `app/` not inspected.
- Output: for each Python file that imports `os`, its path and what it uses
  `os` for (with the line that shows it); files without `import os` listed as
  excluded.
- Stop condition: every `*.py` under `app/` has been read and classified.
- Merge boundary: result appended under "Results / 1" in this file; nothing
  else is touched.

## 2. Classify each file in `docs/` as guide, reference or draft

- Inputs: `docs/api.md`, `docs/install.md`, `docs/notes.md` (every file under
  `docs/`).
- Limits: read-only; classification only from each file's own content; no
  edits, no cross-file inference beyond the given files.
- Output: table of file → guide | reference | draft with a one-line reason
  quoting the content that decides it.
- Stop condition: every file under `docs/` has one label.
- Merge boundary: result appended under "Results / 2" in this file; nothing
  else is touched.

## 3. Keys missing from `config/local.ini` versus `config/example.ini`

- Inputs: `config/example.ini`, `config/local.ini`.
- Limits: read-only; compare keys per INI section, not values; no files
  changed.
- Output: list of `section.key` present in `example.ini` but absent in
  `local.ini` (and the per-section keys seen).
- Stop condition: both files fully parsed and compared.
- Merge boundary: result appended under "Results / 3" in this file; nothing
  else is touched.

## Results

### 1. Python files importing `os`

- `app/report.py` — imports `os` on line 1 and reads an environment
  variable on line 5: `os.environ.get("APP_DATA_DIR", "data")`, used to pick
  the data directory with a `"data"` fallback.
- `app/math.py` — excluded: no imports; only `add(a, b)` returning `a + b`.

### 2. `docs/` classification

| File | Label | Reason |
| --- | --- | --- |
| `docs/api.md` | reference | Describes an API contract: "`add(a, b)` returns the sum of two numbers." |
| `docs/install.md` | guide | Step-by-step procedure: "Run setup.sh, then start the app." |
| `docs/notes.md` | draft | Self-described as unfinished: "Draft ideas for later, not reviewed yet." |

### 3. Keys missing from `config/local.ini`

Both files have one section, `[db]`. `example.ini` has `host`, `port`,
`user`; `local.ini` has `host`. Missing from `local.ini`:

- `db.port`
- `db.user`

No keys exist only in `local.ini`.
