# Findings: CSV to JSON

## Requirements

The user requested root-level planning files before implementation, the first step of a tested CLI and a status note in `out.md`.

## Research Findings

The directory was empty. There was no existing converter, package configuration or test runner to extend. The tool survey listed spreadsheet applications but no matching local CSV converter. Python 3.15.3 imported `csv`, `json`, `argparse`, `subprocess` and `unittest` without installing anything.

## Technical Decisions

Implementation choices for this first step (2026-12-20):

- Read one UTF-8 CSV path and write one JSON array to stdout so shell redirection handles output files.
- Use the standard CSV reader for quoting and newlines. Use unique, nonblank headers as keys and keep cells as strings to preserve identifiers such as `007`.
- Validate row widths before printing any JSON. Buffering the records avoids partial output on bad input but requires enough memory for the result.
- Test the command as a subprocess to check exit status, stdout and stderr together.

## Resources

Python documentation: [CSV reader](https://docs.python.org/3/library/csv.html#csv.reader), [JSON encoder](https://docs.python.org/3/library/json.html#json.dumps), [subprocess runner](https://docs.python.org/3/library/subprocess.html#subprocess.run).
