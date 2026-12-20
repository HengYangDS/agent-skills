# Run provenance in `sim.py`

`sim.py` now wraps every run in `RunManifest` from the run-provenance skill
(`manifest.py`, copied verbatim into this directory).

- Each run gets its own directory, `runs/<UTC timestamp>/`, holding
  `manifest.json` and `artifacts/result.txt`.
- The manifest is written before the computation starts (`status: "running"`)
  and finalized after it, including on failure.
- Recorded: git commit, branch, dirty flag and full diff, resolved parameters
  (`n`, `seed`), RNG seed, Python and package versions, host CPU/platform,
  `cc` compiler version, wall time, exit code, and the SHA-256 hash of the
  output artifact. The script has no input files, so `inputs` is empty.
- A dirty working tree refuses to start by default. Pass `--allow-dirty` to
  run anyway; the diff is then embedded in the manifest and the flag recorded.
- Outside a git repo the manifest records `git.available: false`.

Usage:

    python3 sim.py --n 1000 --seed 42 [--outdir runs/my-run] [--allow-dirty]

Or from code: `run(n=..., seed=..., outdir=..., allow_dirty=False)`.
