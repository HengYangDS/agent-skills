import sys, subprocess
sys.path.insert(0, '/tmp/l2-20261219')
import run
harness, worker, n, take = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
fn = run.run_codex if harness == 'codex' else run.run_hermes
left = [p for p in run.rows_for(harness)[worker::n] if not run.done(p, harness)]
for p in reversed(left[-take:]):
    busy = subprocess.run(['pgrep', '-f', f'/runs/{p}/{harness}/'], capture_output=True).stdout.strip()
    if run.done(p, harness) or busy:
        print('skip', p, flush=True); break
    r = fn(p)
    print(f"[{run.now()}] {p} {harness}: {r['verdict']} skill={r['skill_loaded']} ok={r['accept_ok']} {r['seconds']}s", flush=True)
