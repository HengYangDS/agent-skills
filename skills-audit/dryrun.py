import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
W=os.path.dirname(os.path.abspath(__file__))
C=os.path.expanduser('~/.skills-manager/bin/skills-manager-cli')
rows=[]
for line in open(os.path.join(W,'dryrun.tsv')):
    p=line.rstrip('\n').split('\t')
    if len(p)!=3: continue
    name,repo,sub=p
    if not repo or repo.startswith('github.com/'): continue
    rows.append((name,repo,sub))
os.makedirs(os.path.join(W,'dry'),exist_ok=True)
def one(r):
    name,repo,sub=r
    out=os.path.join(W,'dry',name+'.json')
    if os.path.exists(out) and os.path.getsize(out)>0: return name,'cached'
    try:
        p=subprocess.run([C,'skills','set-source',name,'--git-url',f'https://github.com/{repo}.git','--subpath',sub,'--dry-run','--json'],
                         capture_output=True,text=True,timeout=240)
        open(out,'w').write(p.stdout)
        if p.returncode!=0: open(out+'.err','w').write(p.stderr[-800:])
        return name,p.returncode
    except Exception as e:
        open(out+'.err','w').write(str(e)); return name,'exc'
with ThreadPoolExecutor(max_workers=3) as ex:
    for name,rc in ex.map(one,rows): print(name,rc,flush=True)
