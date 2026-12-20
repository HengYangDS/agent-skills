# CSV to JSON: first step complete

`python3 csv2json.py input.csv` reads a UTF-8 CSV file with a header and prints a JSON array. Each record becomes an object, and all field values stay strings. The records must fit in memory.

**Verified:** `python3 -B -m unittest -v test_csv2json` passed one end-to-end test. It checked the complete output for two records, including a quoted comma, Chinese text, an empty cell and a leading-zero ID.

**Next:** Phase 2 starts with a header-only file, then covers multiline fields and invalid input. Those cases and final verification remain pending. See `task_plan.md` for the checklist, `findings.md` for the conversion rules and `progress.md` for the run history.
