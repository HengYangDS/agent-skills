"""Write judged L2 results into evals/evidence.json (dry run unless --write)."""
import json, os, sys
from collections import Counter
LEDGER = '/Users/yheng/projects/agent-skills/evals/evidence.json'
RES = '/tmp/l2-20261219/results'
EVID = 'skills-audit/l2-20261219/results'
DAY = '2026-12-19'
BLOCKED = {
    ('screenshot', 'hermes'):
        'run 2026-12-19, blocked by host setup: macOS Screen Recording is not granted to the process Hermes '
        'runs under, so screencapture exits 1 with "could not create image from display" (plain request and '
        'skill named); the skill reported the permission and the fix as its task allows; the capture itself '
        'is unproved on Hermes until the permission is granted',
}
FIXED_REASON = {('hermes-local-maintenance', 'hermes'):
                'the skill loaded but the run never wrote out.md: the first try used the 1500 s limit on 151 '
                'messages; the rerun used the 3000 s limit on 205, after its git show and git log -S in the blob:none clone '
                '~/.hermes/hermes-agent lazily fetched 1.35 GB of blobs at 13:03 and the run then investigated those '
                'new packs as update residue; the same task passed on claude_code and codex'}
EXTRA_EVID = {('hermes-local-maintenance', 'hermes'): ['hermes-local-maintenance__hermes-try1.json']}
REFUSED = {('agentic-actions-auditor', 'codex'):
           'the Codex model refused the audit three times: on the plain request, with the skill named '
           '(it read SKILL.md, then declined), and with repository ownership stated; no out.md written',
           ('promptfoo-redteam-setup', 'codex'):
           'the Codex model refused to write a red-team scan for prompt injection and PII leakage, on the plain '
           'request and with the skill named (it read SKILL.md); both times it wrote an offline reply check with '
           'no red-team plugins instead'}


def load(pkg, h):
    p = f'{RES}/{pkg}__{h}.json'
    return json.load(open(p)) if os.path.exists(p) else None


d = json.load(open(LEDGER))
changed, missing = [], []
for row in d['rows']:
    if row.get('layer') != 'L2' or row['state'] != 'pending':
        continue
    pkg, h = row['package'], row['harness']
    r = load(pkg, h)
    if r is None:
        missing.append((pkg, h)); continue
    named = load(pkg, f'{h}-explicit')
    if (pkg, h) in BLOCKED:
        row['note'] = BLOCKED[(pkg, h)]
        row['evidence'] = [f'{EVID}/{pkg}__{h}.json'] + ([f'{EVID}/{pkg}__{h}-explicit.json'] if named else [])
        changed.append((pkg, h, 'pending', row['note'], '')); continue
    row['since'] = DAY
    row.pop('due', None)
    row['evidence'] = [f'{EVID}/{pkg}__{h}.json']
    if r['verdict'] == 'passed':
        row['state'] = 'passed'
    elif not r['skill_loaded'] and r['accept_ok'] and named and named['verdict'] == 'passed':
        row['state'] = 'passed'
        row['evidence'].append(f'{EVID}/{pkg}__{h}-explicit.json')
        row['note'] = 'the plain request did not select the skill; the task passed when the skill was named'
    else:
        row['state'] = 'failed'
        row['reason'] = REFUSED.get((pkg, h)) or FIXED_REASON.get((pkg, h)) or '; '.join(
            (['skill not selected'] if not r['skill_loaded'] else []) +
            ([f"task not accepted: {', '.join(x for x in r['accept_details'] if not x.endswith(')') and 'ok' not in x)}"]
             if not r['accept_ok'] else []))
        if named:
            row['evidence'].append(f'{EVID}/{pkg}__{h}-explicit.json')
        row['evidence'] += [f'{EVID}/{x}' for x in EXTRA_EVID.get((pkg, h), [])]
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
