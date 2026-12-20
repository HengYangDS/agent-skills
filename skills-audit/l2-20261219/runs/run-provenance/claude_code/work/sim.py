import inspect
import json
import platform
import random
from datetime import datetime, timezone
from pathlib import Path

from manifest import RunManifest

HERE = Path(__file__).resolve().parent


def run(n=1000, seed=42):
    random.seed(seed)
    return sum(random.random() for _ in range(n)) / n


def main():
    # Resolved parameters come from run()'s own defaults, so the manifest cannot drift from the code.
    params = {k: p.default for k, p in inspect.signature(run).parameters.items()}
    # Microseconds keep two runs started in the same second from sharing a directory.
    run_id = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%S-%fZ")
    m = RunManifest(
        HERE / "runs" / run_id,
        params=params,
        seeds={"random": params["seed"]},
        inputs=[Path(__file__).resolve()],  # the script's hash identifies the code when git is unavailable
        run_id=run_id,
        repo=HERE,
    )
    # The helper records no compiler; for pure Python the relevant one is the compiler that built the interpreter.
    m.data["env"]["compiler"] = platform.python_compiler()
    with m:
        result = run(**params)
        out = m.outdir / "artifacts" / "result.json"
        out.write_text(json.dumps({"mean": result}) + "\n")
        m.add_output(out)
    print(result)
    return m.outdir


if __name__ == "__main__":
    main()
