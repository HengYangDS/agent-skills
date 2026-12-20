# CSV to JSON CLI — 2026-12-20

**Step 1 complete.** I created `task_plan.md`, `findings.md` and `progress.md` in the working directory before implementing the converter and its tests.

Run `python3 csv_to_json.py input.csv` to print a JSON array. The first row supplies the keys. Values stay strings, so `007` keeps its leading zeros.

**Verified:** `python3 -B -m unittest -v test_csv_to_json` passed both tests on Python 3.14.11 and 3.15.3. The first checked row order, a quoted comma, leading zeros and an empty field. The second checked that a short third line produced a diagnostic, exit code 2 and no partial JSON.

**Next:** Add tests for header-only input and quoted multiline fields. The remaining boundary cases are listed in phase 2 of `task_plan.md`. The converter buffers all rows in memory; large files have not been tested.
