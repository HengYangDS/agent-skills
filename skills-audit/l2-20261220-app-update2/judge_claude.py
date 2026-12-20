import sys, os, json
sys.path.insert(0, '/tmp/l2-20261220e')
import run
T = '/private/tmp/claude-501/-Users-yheng/e05850fe-fd5f-40b1-acb1-e947403739c8/tasks'
for line in open('/tmp/l2-20261220e/claude-map.tsv'):
    pkg, aid = line.split()
    if run.done(pkg, 'claude_code'):
        continue
    t = f'{T}/{aid}.output'
    if not os.path.exists(t):
        print('no transcript', pkg); continue
    last = None
    for l in open(t):
        try: m = json.loads(l)
        except Exception: continue
        if m.get('type') == 'assistant':
            last = m.get('message', {}).get('stop_reason')
    if last != 'end_turn':
        print('running', pkg, last); continue
    os.system(f"python3 -I /tmp/l2-20261220e/run.py judge-claude {pkg} {t}")
