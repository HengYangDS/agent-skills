# Configuration reference

Every input the tool reads, with its default, binding evidence, and usage, for `legacy/report.py` and `legacy/run.sh`. The tool reads no configuration files.

Status: drafted. Claims are Measured against the code in this working tree on 2026-12-19; second-reader review is pending.

| Name | Kind | Default | Binding evidence | Usage |
| --- | --- | --- | --- | --- |
| First positional argument | Command-line input path | `orders.csv` | The only argument the Python script inspects, read as the input path | Pass a different CSV path; resolved relative to the current directory |
| `OUT_DIR` | Environment variable | `.` (current directory) | Read from the process environment to build the output path | Set to an existing directory; joined as `OUT_DIR` + `/summary.txt`; an empty value becomes `/summary.txt`; a trailing slash is harmless |
| `python3` | Executable on `PATH` | none | Invoked by the wrapper | Must resolve to a Python 3 interpreter |
| `legacy/orders.csv` | Fixed input path in the wrapper | none | Hard-coded as the wrapper's argument to the script | The wrapper offers no override; run the Python script directly to use another input |

No configuration key is read without effect, and no environment variable other than `OUT_DIR` is read. The wrapper inherits the caller's environment, so an `OUT_DIR` set by the caller reaches the Python script; the wrapper passes no command-line arguments from the caller.
