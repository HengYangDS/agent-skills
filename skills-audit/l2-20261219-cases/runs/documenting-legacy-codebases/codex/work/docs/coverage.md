# Evidence and coverage

The inventory covers the supplied [reporting scripts](../legacy/) and [project note](../README.md) on 2026-12-19. Both `git rev-parse --verify HEAD` and `git log -1 --oneline` reported that this directory is not a Git repository. Counts describe this snapshot only. Recheck them when the files change.

## Source inventory

Run these checks from the project root. The letters identify the evidence for each count. Compare the file list and digests before applying these results to another copy.

| Check | Command                                                         |
| ----- | --------------------------------------------------------------- |
| A     | `rg --files --hidden --no-ignore -g '!docs/**' -g '!.git/**' .` |
| B     | `rg -n '^' README.md legacy`                                    |
| C     | `ls -l legacy`                                                  |
| D     | `shasum -a 256 README.md legacy/report.py legacy/run.sh`        |

| Surface                                                    | Documented / found | Evidence                                    | Where to check                     |
| ---------------------------------------------------------- | ------------------ | ------------------------------------------- | ---------------------------------- |
| Report processes                                           | 1/1                | A, B: Python runs the calculation           | [Flow](processes.md)               |
| Entry points                                               | 2/2                | B, C: direct command and shell wrapper      | [Commands](reference.md)           |
| Positional inputs, named flags                             | 1/1, 0/0           | B: first argument only                      | [Commands](reference.md)           |
| Application environment variables                          | 1/1                | B: `OUT_DIR`                                | [Configuration](reference.md)      |
| File formats, fields used                                  | 2/2, 2/2           | B: CSV `amount` in, text `total` out        | [Files](reference.md#file-formats) |
| Network integrations, databases                            | 0/0, 0/0           | A, B: local files only                      | [Boundary](README.md)              |
| Service endpoints, job schedules, queue consumers          | 0/0, 0/0, 0/0      | A, B: no registrations                      | [Unknowns](unknowns.md)            |
| Build definitions, deployment definitions, automated tests | 0/0, 0/0, 0/0      | A, B: no such files or embedded definitions | [Unknowns](unknowns.md)            |

Check D returned these SHA-256 digests:

```text
0973fd7835669eba92ad3641ca9dd54500584910af92cd9586bec9c51527671b  README.md
67b385b0ef5dc9bf3087446a7bb87fccb410d7ecbecbe41518ef69dab6095aec  legacy/report.py
4e2e4322451c774496914de0b8bc37802155833d4d1b4b4199c681dc911b708b  legacy/run.sh
```

## Local checks

Measured on 2026-12-19 with `python3 --version` reporting Python 3.14.11. The [worked example](processes.md#try-a-report) uses the supplied program. Checks that needed default filenames used temporary copies of both scripts. All orders were synthetic.

| Case                                                     | Observation                                                                                                                 |
| -------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| Direct default versus wrapper with an extra filename     | The direct command read the caller's CSV. The wrapper read the CSV beside the scripts. Each wrote beside its default input. |
| `OUT_DIR=out` with both directories present              | Each command wrote under its own working directory.                                                                         |
| Mixed rows, fractional amounts and negative totals       | See the [trace](processes.md).                                                                                              |
| Header `amount,amount` and row `1,2`                     | The report used the last column and wrote `total=200`.                                                                      |
| Empty input, header alone, `Amount` or only invalid rows | Each run wrote `total=0`.                                                                                                   |
| Missing input or failed decoding                         | The command failed and preserved the previous output.                                                                       |
| Missing destination directory                            | The command failed with `FileNotFoundError`.                                                                                |
| `nan` or `inf` as the only amount                        | Formatting failed after truncation. Each run left an empty file.                                                            |

## Review status

Independent readers checked the descriptions against the supplied files. Their review covers source agreement, not production behavior or independent reproduction of the local runs.

| Documents                                                                             | Static review                    |
| ------------------------------------------------------------------------------------- | -------------------------------- |
| [Index and overview](README.md), [open questions](unknowns.md), evidence and coverage | Reviewed by Tesla on 2026-12-19  |
| [Interface](reference.md), [report flow](processes.md), [findings](findings.md)       | Reviewed by Hubble on 2026-12-19 |
