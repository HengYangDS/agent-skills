"""Every Hermes result must name the session whose first user message is its own prompt."""
import json, glob, sqlite3, sys
sys.path.insert(0, '/tmp/l2-20261219u')
import run
db = sqlite3.connect('file:/Users/yheng/.hermes/state.db?mode=ro', uri=True)
bad = 0
for f in sorted(glob.glob('/tmp/l2-20261219u/results/*__hermes*.json')):
    r = json.load(open(f)); sid = r.get('session_id')
    first = db.execute("select content from messages where session_id=? and role='user' order by id limit 1", (sid,)).fetchone()
    want = run.CASES[r['package']]['prompt']
    if not first or want not in first[0]:
        bad += 1; print('MISMATCH', f)
print('hermes results checked, mismatches', bad)
