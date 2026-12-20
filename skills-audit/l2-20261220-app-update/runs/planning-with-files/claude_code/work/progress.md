# Progress Log

## Session: 1

### Phase 1: Requirements & Discovery

- **Status:** complete
- Actions taken:
  - Checked work directory (empty) and Python version (3.14.11).
  - Read planning-with-files skill templates.
- Files created/modified:
  - task_plan.md, findings.md, progress.md

### Phase 2: Planning & Structure

- **Status:** complete
- Actions taken:
  - Chose stdlib-only Python module plus unittest file.
- Files created/modified:
  - none further

### Phase 3: Implementation

- **Status:** complete
- Actions taken:
  - Wrote tests first; confirmed red (`ModuleNotFoundError: csv2json`).
  - Implemented `csv2json.py` with `convert(text)` and `main()`.
  - Fixed extra-field key mismatch by passing `restkey="null"`.
- Files created/modified:
  - test_csv2json.py, csv2json.py

### Phase 4: Testing & Verification

- **Status:** complete
- Actions taken:
  - `python3 -m unittest test_csv2json -v` → 10 tests OK.
  - Smoke test: stdin CSV → JSON on stdout; empty stdin → `[]`.
  - Wrote `out.md`.
- Files created/modified:
  - out.md

## Test Results

Command: `python3 -m unittest test_csv2json -v` (from work dir)

| Test | Input | Expected | Actual | Status |
|------|-------|----------|--------|--------|
| test_basic_rows_as_objects_of_strings | `name,age` two rows | list of dicts, string values | matches | pass |
| test_quoting_comma_newline_quote | quoted comma, newline, escaped quote | values with `,`, `\n`, `"` | matches | pass |
| test_missing_trailing_field_becomes_empty_string | `a,b,c` row `1,2` | `c: ""` | matches | pass |
| test_extra_field_collected_under_null_key | `a,b` row `1,2,3` | `"null": ["3"]` | matches (after `restkey="null"`) | pass |
| test_empty_input_is_empty_list | `""` | `[]` | matches | pass |
| test_header_only_is_empty_list | `a,b\n` | `[]` | matches | pass |
| test_leading_zeros_preserved | `zip` row `01234` | `"01234"` | matches | pass |
| test_file_to_stdout (CLI) | UTF-8 CSV file | JSON on stdout, unicode unescaped | matches | pass |
| test_stdin_to_output_file (CLI) | stdin + `-o` + `--indent 0` | file written, stdout empty | matches | pass |
| test_missing_file_exits_nonzero_with_message (CLI) | nonexistent path | nonzero exit, `error` on stderr, empty stdout | matches | pass |

## Error Log

| Timestamp | Error | Attempt | Resolution |
|-----------|-------|---------|------------|
| session 1 | `ModuleNotFoundError: No module named 'csv2json'` (expected red) | 1 | Implemented `csv2json.py` |
| session 1 | `test_extra_field_collected_under_null_key` failed: key `None` vs `"null"` | 1 | `restkey="null"` in `convert()` |

## 5-Question Reboot Check

| Question | Answer |
|----------|--------|
| Where am I? | Phase 4 complete |
| Where am I going? | Done |
| What's the goal? | CSV-to-JSON CLI with tests + out.md status note |
| What have I learned? | See findings.md |
| What have I done? | Planning files, csv2json.py, test_csv2json.py, out.md |
