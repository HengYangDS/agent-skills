import argparse
import platform
import random
from pathlib import Path
from time import perf_counter_ns
from uuid import uuid4

from manifest import RunManifest


def run(n=1000, seed=42, *, allow_dirty=False):
    if seed is None:
        seed = random.SystemRandom().getrandbits(128)
    source = Path(__file__).resolve()
    outdir = source.parent / "runs" / uuid4().hex
    record = RunManifest(
        outdir,
        run_id=outdir.name,
        repo=source.parent,
        require_clean=not allow_dirty,
        params={"n": n, "seed": seed},
        seeds={"random": seed},
        inputs=[source, source.with_name("manifest.py")],
        extra={"allow_dirty": allow_dirty},
    )
    record.data["env"].update(
        compiler=platform.python_compiler(), machine=platform.machine()
    )
    with record:
        rng = random.Random(seed)
        start = perf_counter_ns()
        try:
            result = sum(rng.random() for _ in range(n)) / n
        finally:
            record.note("sampling_wall_time_ns", perf_counter_ns() - start)
        output = outdir / "artifacts" / "result.txt"
        record.add_output(output)
        output.write_text(f"{result}\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(argument_default=argparse.SUPPRESS)
    parser.add_argument("--n", type=int)
    parser.add_argument("--seed", type=int)
    parser.add_argument(
        "--allow-dirty", action="store_true", help="Record and run uncommitted changes"
    )
    print(run(**vars(parser.parse_args())))
