#!/usr/bin/env python3
"""Named-skill reruns for backlog rows whose plain run did not select the skill."""
import json, os, sys, time
sys.path.insert(0, '/tmp/l2-20261219')
import run, backlog

BASE = '/tmp/l2-20261219'


def todo(harness):
    out = []
    for p in backlog.rows_for(harness):
        rp = f'{BASE}/results/{p}__{harness}.json'
        if not os.path.exists(rp):
            continue
        r = json.load(open(rp))
        if not r.get('skill_loaded') and not os.path.exists(f'{BASE}/results/{p}__{harness}-explicit.json'):
            out.append(p)
    return out


def claim(harness, p):
    try:
        fd = os.open(f'{BASE}/claims/{harness}-{p}-explicit', os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        return False
    os.write(fd, f'{os.getpid()} {run.now()}\n'.encode())
    os.close(fd)
    return True


if __name__ == '__main__':
    if sys.argv[1] == 'list':
        for h in ('claude_code', 'codex', 'hermes'):
            print(h, todo(h))
        sys.exit(0)
    harness, i, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    fn = run.run_codex if harness == 'codex' else run.run_hermes
    print(f'explicit worker {harness} {i}/{n} start {run.now()}', flush=True)
    while True:
        items = todo(harness)
        if not items:
            # plain workers may still be running; keep polling while any plain result can still arrive
            if os.path.exists(f'{BASE}/.explicit-{harness}-stop'):
                break
            time.sleep(20)
            continue
        p = items[i % len(items)]
        if not claim(harness, p):
            time.sleep(3)
            continue
        try:
            r = fn(p, explicit=True)
            print(f"[{run.now()}] {p} {harness}-explicit: {r['verdict']} skill={r['skill_loaded']} ok={r['accept_ok']} {r['seconds']}s", flush=True)
        except Exception as e:
            print(f"[{run.now()}] {p} {harness}-explicit: ERROR {e!r}", flush=True)
    print(f'explicit worker {harness} {i}/{n} done {run.now()}', flush=True)
