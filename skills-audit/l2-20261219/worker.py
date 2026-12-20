import sys
sys.path.insert(0, '/tmp/l2-20261219')
import run

harness, i, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
fn = run.run_codex if harness == 'codex' else run.run_hermes
todo = run.rows_for(harness)
mine = todo[i::n]
print(f"worker {harness} {i}/{n}: {len(mine)} packages", flush=True)
for p in mine:
    if run.done(p, harness):
        continue
    try:
        r = fn(p)
        print(f"[{run.now()}] {p} {harness}: {r['verdict']} skill={r['skill_loaded']} ok={r['accept_ok']} {r['seconds']}s", flush=True)
    except Exception as e:
        print(f"[{run.now()}] {p} {harness}: ERROR {e!r}", flush=True)
