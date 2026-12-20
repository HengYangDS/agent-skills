"""Write judged backlog results for the 257-row cases batch into evals/evidence.json (dry run unless --write)."""
import json, os, sys, time
from collections import Counter
LEDGER = '/Users/yheng/projects/agent-skills/evals/evidence.json'
RES = '/tmp/l2-20261219/results'
EVID = 'skills-audit/l2-20261219-cases/results'

_SS = ("run 2026-12-19, blocked by host setup: the style-sampling skill's first gate is a HeyGen sign-in "
       "(`npx hyperframes auth status` printed \"Not signed in to HeyGen. Ask the person to run ! npx hyperframes "
       "auth login in this prompt, then wait until they say it is done\"), and pulling the collage-explainer "
       "template needs that Pro sign-in; the unattended run cannot sign in, so no template was pulled and no "
       "project was created")
BLOCKED = {
    ('style-sampling', 'claude_code'): _SS + "; out.md reports the gate and the template structure without a project",
    ('style-sampling', 'codex'): _SS + "; out.md says \"Setup paused at sign-in ... No template was pulled, no kit was run, and no video was rendered\"",
    ('style-sampling', 'hermes'): _SS + "; out.md says \"Status: blocked at the first gate. The style template could not be pulled\"",
}
REASON_EXTRA = {
    ('slideshow', 'hermes'):
        "; the run did not write out.md in two attempts (1500 s limit, exit timeout; 3000 s limit, exit 2 after 1345 s); "
        "it loaded the skill and wrote index.html (10 KB) and hyperframes.json, ran hyperframes check (ok = true, 5 craft "
        "warnings), and said the out.md content was only in its reply ('out.md 内容见聊天回复，未落盘')",
}


def load(pkg, h):
    p = f'{RES}/{pkg}__{h}.json'
    return json.load(open(p)) if os.path.exists(p) else None


def day_of(pkg, h):
    return time.strftime('%Y-%m-%d', time.localtime(os.path.getmtime(f'{RES}/{pkg}__{h}.json')))


d = json.load(open(LEDGER))
cases = {c['package'] for c in json.load(open('/tmp/l2-20261219/cases.json'))}
changed, missing = [], []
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
        changed.append((pkg, h, 'pending-blocked', '', '', row['since']))
        continue
    row.pop('due', None)
    row['layer'] = 'L2'
    row['evidence'] = [f'{EVID}/{pkg}__{h}.json']
    day = day_of(pkg, h)
    if r['verdict'] == 'passed':
        row['state'] = 'passed'
    elif not r['skill_loaded'] and r['accept_ok'] and named and named['verdict'] == 'passed':
        row['state'] = 'passed'
        row['evidence'].append(f'{EVID}/{pkg}__{h}-explicit.json')
        row['note'] = 'the plain request did not select the skill; the task passed when the skill was named'
        day = day_of(pkg, f'{h}-explicit')
    else:
        row['state'] = 'failed'
        row['reason'] = '; '.join(
            (['skill not selected'] if not r['skill_loaded'] else []) +
            ([f"task not accepted: {', '.join(x for x in r['accept_details'] if 'ok' not in x)}"]
             if not r['accept_ok'] else []))
        row['reason'] += REASON_EXTRA.get((pkg, h), '')
        if named:
            row['evidence'].append(f'{EVID}/{pkg}__{h}-explicit.json')
            day = day_of(pkg, f'{h}-explicit')
    row['since'] = day
    changed.append((pkg, h, row['state'], row.get('note', ''), row.get('reason', ''), day))
print('changed', len(changed), Counter(c[2] for c in changed), 'missing', len(missing))
print('since', Counter(c[5] for c in changed))
for m in missing:
    print('  missing', *m)
for c in changed:
    if c[2] in ('failed', 'pending-blocked'):
        print(' ', c[0], c[1], c[2], c[4][:200])
if '--write' in sys.argv:
    if missing:
        sys.exit('refusing to write: rows without a result')
    open(LEDGER, 'w').write(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
    print('written')
