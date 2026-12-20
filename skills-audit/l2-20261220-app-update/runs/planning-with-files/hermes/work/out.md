# Status: csv2json CLI

- Planning files created: task_plan.md, findings.md, progress.md (plan format validated).
- csv2json.py: converts CSV to a JSON array of row objects (values stay strings; short rows get ""; rows with extra fields fail with a non-zero exit). Output to stdout or an optional second path argument; `-` reads stdin.
- test_csv2json.py: 9 unittest cases, all passing (`python3 -m unittest -v test_csv2json`).
- First step done: CLI implemented and tested. Next: nothing pending.
