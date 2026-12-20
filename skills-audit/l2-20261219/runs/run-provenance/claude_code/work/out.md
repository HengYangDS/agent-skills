# Run provenance for sim.py

Every `python sim.py` now writes `runs/<UTC timestamp with microseconds>/manifest.json` before `run()` starts, with
`status: "running"`. It finalizes that file when the run ends, and also when the run raises.

## What the manifest records

| Requirement                  | Where in the manifest                                                         | Source                                                          |
| ---------------------------- | ----------------------------------------------------------------------------- | --------------------------------------------------------------- |
| Git commit and dirty diff    | `git.commit`, `git.branch`, `git.dirty`, `git.diff`, `git.untracked`          | `git` run in the script's own directory, not the caller's cwd   |
| Resolved parameters          | `params`                                                                      | `run()`'s signature defaults, the values the call actually uses |
| RNG seeds                    | `seeds.random`                                                                | The `seed` passed to `random.seed`                              |
| Dependency versions          | `env.python`, `env.packages`                                                  | The helper's list of numerics packages that are installed       |
| Compiler                     | `env.compiler`                                                                | `platform.python_compiler()`, added by `sim.py`                 |
| Hardware                     | `env.platform`, `env.processor`, `env.cpu_count`, `env.hostname`, `env.threads` | The helper                                                    |
| Wall time and outcome        | `wall_time_s`, `status`, `exit_code`, `error`                                 | The helper, on exit                                             |
| Input hashes                 | `inputs`                                                                      | SHA-256 of `sim.py`                                             |
| Output hashes                | `outputs`                                                                     | SHA-256 of `artifacts/result.json`                              |

## Files

- `manifest.py` is copied unchanged from the run-provenance skill's `scripts/manifest.py`. It uses only the standard
  library.
- `sim.py` keeps `run(n, seed)` as before. A new `main()` wraps the run in `RunManifest`, writes the result to
  `artifacts/result.json` and prints it as before.

## Choices and limits

- The simulation reads no input files, so the only input recorded is `sim.py` itself. Its hash identifies the code
  that ran even where there is no git repository, as is the case in this directory (`git.available` is `false`).
- The helper records no compiler. `sim.py` adds the compiler that built the Python interpreter, which is the one that
  matters for pure-Python code. A C extension built separately would need its own entry.
- Dirty trees are allowed, and their diff is embedded. The task asks for the dirty diff to be recorded, and this
  project has no `CONVENTIONS.md`. For production runs, the skill recommends `RunManifest(..., require_clean=True)`,
  which refuses to start from a dirty tree.
- stdout and stderr are not captured into the run directory. The result is printed and also saved as a hashed
  artifact.

## Verification

- A run in this directory wrote a `complete` manifest. It held `params {"n": 1000, "seed": 42}`, `seeds {"random":
  42}`, compiler `Clang 21.0.0`, 18 CPUs, and the hashes of the input and the output. The output hash matched a fresh
  SHA-256 of `result.json`. The printed result, `0.5125619702436155`, is the same as before the change.
- A throwaway git copy with one uncommitted edit wrote `git.dirty: true`, and its `git.diff` contained the edit.
- Both test runs were deleted afterwards, so `runs/` does not exist until the next run.
