#!/usr/bin/env python3
"""L2 backlog worker: pending ledger rows whose package already has a case."""
import json, os, sys
sys.path.insert(0, '/tmp/l2-20261219')
import run

LEDGER = '/Users/yheng/projects/agent-skills/evals/evidence.json'
BASE = '/tmp/l2-20261219'


def rows_for(harness):
    d = json.load(open(LEDGER))
    out = []
    for r in d['rows']:
        if r['state'] != 'pending' or r['harness'] != harness:
            continue
        if r['package'] not in run.CASES:
            continue
        if r.get('evidence'):
            continue  # blocked-by-host rows stay as the owner decided
        out.append(r['package'])
    return sorted(set(out))


if __name__ == '__main__':
    if sys.argv[1] == 'list':
        for h in ('claude_code', 'codex', 'hermes'):
            xs = rows_for(h)
            print(h, len(xs), ' '.join(xs))
        sys.exit(0)
    harness, n = sys.argv[1], int(sys.argv[2])
    fn = run.run_codex if harness == 'codex' else run.run_hermes
    todo = rows_for(harness)
    print(f"worker {harness} of {n}: {len(todo)} pending packages", flush=True)
    cdir = f'{BASE}/claims'
    for p in todo:
        if run.done(p, harness):
            continue
        try:
            fd = os.open(f'{cdir}/{harness}-{p}', os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            continue
        os.write(fd, f'{os.getpid()} {run.now()}\n'.encode())
        os.close(fd)
        try:
            r = fn(p)
            print(f"[{run.now()}] {p} {harness}: {r['verdict']} skill={r['skill_loaded']} ok={r['accept_ok']} {r['seconds']}s", flush=True)
        except Exception as e:
            print(f"[{run.now()}] {p} {harness}: ERROR {e!r}", flush=True)
    print(f"worker {harness} done {run.now()}", flush=True)
