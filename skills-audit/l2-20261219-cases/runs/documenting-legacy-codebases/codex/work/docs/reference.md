# Commands and files

Run [the Python program](../legacy/report.py) to choose a CSV. Use [the shell wrapper](../legacy/run.sh) for an `orders.csv` beside the scripts. Both commands replace an existing report. For a safe first run, use the [temporary example](processes.md#try-a-report).

## Entry points and configuration

These commands start at the project root. Both need `python3` on `PATH`. The wrapper also uses `sh` and `dirname`. Neither script has an executable bit in this snapshot. Supply your own input file.

| Usage                              | Default input               | Output with `OUT_DIR` unset | Output with `OUT_DIR=out` |
| ---------------------------------- | --------------------------- | --------------------------- | ------------------------- |
| `python3 legacy/report.py [INPUT]` | `orders.csv`                | `summary.txt`               | `out/summary.txt`         |
| `sh legacy/run.sh`                 | `legacy/orders.csv` (fixed) | `legacy/summary.txt`        | `legacy/out/summary.txt`  |

| Setting   | Default        | Usage                                                                                                                                                                        |
| --------- | -------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `INPUT`   | `orders.csv`   | The first Python argument names the input path. Python treats even `--help` as a filename and ignores later arguments. The wrapper forwards no arguments.                    |
| `OUT_DIR` | `.` when unset | Set this environment variable to an existing writable directory. The program appends `/summary.txt` literally. An empty value targets `/summary.txt` at the filesystem root. |

The Python command resolves relative paths from the caller's working directory, even when the input lives elsewhere. The wrapper changes to its own directory first. An absolute `OUT_DIR` selects the same destination for either entry point. See the [directory change finding](findings.md#working-directory) if that change fails.

## File formats

The input is comma-separated text. The first record supplies the column names. Double quotes can enclose a field containing a comma. Python uses its default text encoding for both files.

| Field               | Format                                               | Usage                                                                                                                          |
| ------------------- | ---------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| Input `amount`      | Numeric text accepted by Python's `float` conversion | Match the header exactly, including case and whitespace. If the header repeats, the last matching column supplies the value.   |
| Other input columns | CSV fields                                           | The calculation ignores them, including any order ID.                                                                          |
| Output `total`      | Signed decimal integer                               | The file contains `total=<integer>` followed by a newline. The [calculation](processes.md#calculation) determines the integer. |

A successful run writes the result to `summary.txt` and prints nothing to the terminal. The program opens the destination for writing in place. Keep it separate from the input and any report you need to preserve.
