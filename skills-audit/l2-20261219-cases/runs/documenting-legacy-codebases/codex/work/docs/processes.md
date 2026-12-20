# From orders to a report

The [reporting program](../legacy/report.py) reads the entire CSV into memory before it calculates a total. A successful run can omit orders without telling you. The [command reference](reference.md) explains which files each entry point selects.

```text
CSV with header -> rows in memory -> convert each amount
                                     | conversion or lookup fails: skip row
                                     | accepted: multiply by 100 and add
                                     v
                            open and truncate summary.txt
                                     |
                            format total as an integer -> write one line
```

## Try a report

Run this example from the project root in a POSIX shell with Python 3 and `mktemp`. It uses a fresh directory for both files and removes them after displaying the result. The [local checks](coverage.md#local-checks) identify the tested interpreter.

```sh
(
  set -eu
  sample=$(mktemp -d)
  printf 'id,amount\nA,1.25\nB,bad\nC,-0.50\nD,0.125\nE,0.125\n' > "$sample/input.csv"
  OUT_DIR="$sample" python3 legacy/report.py "$sample/input.csv"
  cat "$sample/summary.txt"
  rm "$sample/input.csv" "$sample/summary.txt"
  rmdir "$sample"
)
```

Measured output: `total=100`. Row B drops out because `bad` cannot convert to a number. The other rows contribute `125 - 50 + 12.5 + 12.5 = 100`. Truncating each row separately would give `99`.

## Calculation

The report starts at zero. It converts each `amount` to a binary floating-point number, multiplies it by 100 and adds the result in file order. Negative amounts reduce the total. Repeated orders count each time.

The program discards the fractional part of the final sum toward zero. In separate local runs, `-0.125` gave `total=-12` and `0.29` gave `total=28`. The latter scaled to `28.999999999999996` before truncation. The [intended rounding rule](unknowns.md) is unknown.

The program silently skips any row that raises an exception during lookup, conversion or accumulation. Missing cells, empty amounts and nonnumeric text all take this path. A header such as `Amount` makes every lookup fail. See the [row handling finding](findings.md#row-handling).

## Reading a suspicious report

Check the command's exit status before relying on the file. Input and output errors escape the row handler. The program keeps no backup and reports no skipped-row count.

| What you see                  | What can explain it                                                                                                                                                                                             |
| ----------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `total=0` after success       | The file was empty, contained only a header or had no usable rows. Valid amounts can also cancel out or sum to less than one scaled unit in magnitude.                                                          |
| An older result after failure | Opening, decoding or reading the input failed before the program touched the output.                                                                                                                            |
| No new file                   | The output directory was missing or the program could not open the destination for writing.                                                                                                                     |
| An empty file after failure   | `nan` and `inf` pass conversion. Each caused integer formatting to fail after the program cleared the file in [local checks](coverage.md#local-checks). See the [write order finding](findings.md#write-order). |
