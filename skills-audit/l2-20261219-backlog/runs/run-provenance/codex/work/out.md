# Simulation provenance

Run `python3 sim.py` (defaults: `n=1000`, `seed=42`) or override them with `python3 sim.py --n 200 --seed 7`. Each call to `run()` returns the mean and saves it in a new `runs/<run_id>/artifacts/result.txt` relative to `sim.py`. The CLI prints the same value.

The bundled `run-provenance` helper writes `runs/<run_id>/manifest.json` with status `running` before sampling. It records Git state, resolved parameters, the Python RNG seed, Python and detected package versions, the compiler that built Python, and host hardware. This standard-library simulation reads no data files; its hashed inputs are `sim.py` and `manifest.py`.

On exit the helper records status, exit code, elapsed seconds and SHA-256 hashes of registered outputs. Exceptions are recorded and re-raised. `wall_time_s` rounds to milliseconds, so very short runs can show zero. `notes.sampling_wall_time_ns` measures the sampling and mean calculation separately in nanoseconds.

Use a clean commit for production. For exploration, `--allow-dirty` (`run(allow_dirty=True)`) records the override, tracked diff against `HEAD` and untracked filenames, not their contents. Keep manifests private if diffs contain sensitive data. Without a resolvable Git commit, `git.available` is `false`; source hashes still identify the files used.
