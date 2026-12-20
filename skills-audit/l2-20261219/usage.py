"""Token use per harness from native records (Codex events, Hermes usage files, Claude subagent transcripts)."""
import json, glob, os
out = {}
c = dict(runs=0, input=0, cached=0, output=0)
for f in glob.glob('/tmp/l2-20261219/runs/*/codex*/events.jsonl') + ['/tmp/l2-20261219/cases/architecture-designer/codex-events.jsonl']:
    if not os.path.exists(f): continue
    c['runs'] += 1
    for l in open(f):
        try: e = json.loads(l)
        except Exception: continue
        if e.get('type') == 'turn.completed':
            u = e.get('usage', {})
            c['input'] += u.get('input_tokens', 0); c['cached'] += u.get('cached_input_tokens', 0); c['output'] += u.get('output_tokens', 0)
out['codex'] = c
h = dict(runs=0, input=0, cache_read=0, cache_write=0, output=0, usd=0.0)
for f in glob.glob('/tmp/l2-20261219/runs/*/hermes*/usage.json'):
    try: u = json.load(open(f))
    except Exception: continue
    h['runs'] += 1
    h['input'] += u.get('input_tokens') or 0; h['cache_read'] += u.get('cache_read_tokens') or 0
    h['cache_write'] += u.get('cache_write_tokens') or 0; h['output'] += u.get('output_tokens') or 0
    h['usd'] += u.get('estimated_cost_usd') or 0
out['hermes'] = h
T = '/private/tmp/claude-501/-Users-yheng/e05850fe-fd5f-40b1-acb1-e947403739c8/tasks'
k = dict(runs=0, input=0, cache_read=0, cache_write=0, output=0)
for line in open('/tmp/l2-20261219/claude-map.tsv'):
    pkg, aid = line.split(); t = f'{T}/{aid}.output'
    if not os.path.exists(t): continue
    k['runs'] += 1; seen = set()
    for l in open(t):
        try: m = json.loads(l)
        except Exception: continue
        msg = m.get('message', {})
        if m.get('type') != 'assistant' or msg.get('id') in seen: continue
        seen.add(msg.get('id')); u = msg.get('usage', {}) or {}
        k['input'] += u.get('input_tokens', 0); k['cache_read'] += u.get('cache_read_input_tokens', 0)
        k['cache_write'] += u.get('cache_creation_input_tokens', 0); k['output'] += u.get('output_tokens', 0)
out['claude_code'] = k
print(json.dumps(out, indent=1))
