"""Counts for the record: verdicts, named-skill passes, timeouts, durations, per harness."""
import json, glob, os, statistics, sys
sys.path.insert(0, '/tmp/l2-20261219')
import run
res = {}
for f in glob.glob('/tmp/l2-20261219/results/*.json'):
    r = json.load(open(f)); pkg, h = os.path.basename(f)[:-5].split('__'); res[(pkg, h)] = r
for h in ('claude_code', 'codex', 'hermes'):
    rows = run.rows_for(h)
    rs = [res.get((p, h)) for p in rows]
    got = [r for r in rs if r]
    first = sum(1 for r in got if r['verdict'] == 'passed')
    nosel = [r['package'] for r in got if not r['skill_loaded']]
    nacc = [r['package'] for r in got if not r['accept_ok']]
    tmo = [r['package'] for r in got if r.get('exit') == 'timeout']
    secs = [r['seconds'] for r in got if isinstance(r.get('seconds'), (int, float))]
    print(h, 'rows', len(rows), 'results', len(got), 'passed first try', first,
          'not selected', nosel, 'not accepted', nacc, 'timeouts', tmo,
          'median s', round(statistics.median(secs)) if secs else None, 'max s', max(secs) if secs else None)
for k in sorted(res):
    if k[1].endswith(('-explicit', '-owned', '-try1', '-pilot')):
        r = res[k]; print('rerun', k, r['verdict'], r['skill_loaded'], r['accept_ok'])
