"""Write judged backlog results into evals/evidence.json (dry run unless --write)."""
import json, os, sys
from collections import Counter
LEDGER = '/Users/yheng/projects/agent-skills/evals/evidence.json'
RES = '/tmp/l2-20261219/results'
EVID = 'skills-audit/l2-20261219-backlog/results'
DAY = '2026-12-19'
BLOCKED = {
    ('git-workflow-and-versioning', 'codex'):
        "run 2026-12-19, blocked by host setup: the codex sandbox could not create signed commits (host git config sets "
        "commit.gpgsign true and user.useconfigonly true; git commit failed with 'SSH signing credential is unavailable "
        "without interaction'); the agent drafted the commits in a temporary clone and left the worktree at the base commit",
    ('constraint-driven-development', 'hermes'):
        "run 2026-12-19, blocked by host setup: hermes's approval guard blocked writing AGENTS.md (a protected "
        "agent-instruction file; the skill adds a pointer line there and to CLAUDE.md) and the unattended run detached "
        "waiting for input before writing out.md; CONSTRAINTS.md and scripts/floor-guard.py were written",
}
REASON_EXTRA = {
    ('creative-ideation', 'hermes'):
        "; the turn did not complete (exit 2) and no out.md was written in two attempts (1173 s and 1893 s; "
        "the second stalled about 19 minutes after reading the skill's references)",
}


def load(pkg, h):
    p = f'{RES}/{pkg}__{h}.json'
    return json.load(open(p)) if os.path.exists(p) else None


def load_extra(pkg, h):
    return json.load(open(p)) if os.path.exists(p) else None


d = json.load(open(LEDGER))
cases = {c['package'] for c in json.load(open('/tmp/l2-20261219/cases.json'))}
changed, missing, skipped = [], [], []
for row in d['rows']:
    if row['state'] != 'pending' or row['package'] not in cases or row.get('evidence'):
        continue
    pkg, h = row['package'], row['harness']
    r = load(pkg, h)
    if r is None:
        missing.append((pkg, h)); continue
    named = load(pkg, f'{h}-explicit')
    if (pkg, h) in BLOCKED:
        row['note'] = BLOCKED[(pkg, h)]
        row['evidence'] = [f'{EVID}/{pkg}__{h}.json']
        changed.append((pkg, h, 'pending-blocked', '', ''))
        continue
    row.pop('due', None)
    row['since'] = DAY
    row['layer'] = 'L2'
    row['evidence'] = [f'{EVID}/{pkg}__{h}.json']
    if r['verdict'] == 'passed':
        row['state'] = 'passed'
    elif not r['skill_loaded'] and r['accept_ok'] and named and named['verdict'] == 'passed':
        row['state'] = 'passed'
        row['evidence'].append(f'{EVID}/{pkg}__{h}-explicit.json')
        row['note'] = 'the plain request did not select the skill; the task passed when the skill was named'
    else:
        row['state'] = 'failed'
        row['reason'] = '; '.join(
            (['skill not selected'] if not r['skill_loaded'] else []) +
            ([f"task not accepted: {', '.join(x for x in r['accept_details'] if 'ok' not in x)}"]
             if not r['accept_ok'] else []))
        row['reason'] += REASON_EXTRA.get((pkg, h), '')
        if named:
            row['evidence'].append(f'{EVID}/{pkg}__{h}-explicit.json')
    changed.append((pkg, h, row['state'], row.get('note', ''), row.get('reason', '')))
print('changed', len(changed), Counter(c[2] for c in changed), 'missing', len(missing))
for m in missing:
    print('  missing', *m)
for c in changed:
    if c[2] == 'failed' or c[3]:
        print(' ', *c)
if '--write' in sys.argv:
    if missing:
        sys.exit('refusing to write: rows without a result')
    open(LEDGER, 'w').write(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
    print('written')
