import argparse
import random
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from manifest import RunManifest


def _compiler_versions():
    try:
        r = subprocess.run(["cc", "--version"], capture_output=True, text=True, timeout=10)
        if r.returncode == 0 and r.stdout.strip():
            return {"cc": r.stdout.splitlines()[0]}
    except (OSError, subprocess.SubprocessError):
        pass
    return {}


def run(n=1000, seed=42, outdir=None, allow_dirty=False):
    params = {"n": n, "seed": seed}
    if outdir is None:
        outdir = Path("runs") / datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%SZ")
    with RunManifest(
        outdir,
        params=params,
        seeds={"main": seed},
        require_clean=not allow_dirty,
        extra={"compiler": _compiler_versions(), "allow_dirty": allow_dirty},
    ) as m:
        random.seed(seed)
        result = sum(random.random() for _ in range(n)) / n
        artifact = Path(outdir) / "artifacts" / "result.txt"
        artifact.write_text(f"{result!r}\n")
        m.add_output(artifact)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=1000)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--outdir", default=None)
    p.add_argument("--allow-dirty", action="store_true")
    a = p.parse_args()
    print(run(a.n, a.seed, a.outdir, a.allow_dirty))
