import json,os,re,hashlib,subprocess
W=os.path.dirname(os.path.abspath(__file__))
OUT='/tmp/skills-audit-upstream'; os.makedirs(OUT,exist_ok=True)
rows=json.load(open(os.path.join(W,'final-table.json')))
cand=json.load(open(os.path.join(W,'candidates.json')))
skills={}
for s in json.load(open(os.path.join(W,'skills-list.json'))): skills.setdefault(s['name'],s)
done={n:(k,x) for n,k,x in json.load(open(os.path.join(W,'diffcheck.json')))}
def sh(c):
    return subprocess.run(c,shell=True,capture_output=True,text=True)
res=[]
for r in rows:
    if r['cls']!='B': continue
    n=r['name']
    if n in done: res.append((n,)+done[n]); continue
    c=(cand.get(n) or [None])
    c=[x for x in c if x and x.get('repo') and x.get('sub')]
    if not c: res.append((n,'no-source','')); continue
    c=c[0]; m=re.search(r'([\w.\-]+/[\w.\-]+)',c['repo'])
    if not m: res.append((n,'no-source','')); continue
    repo=m.group(1).replace('.git',''); sub=c['sub']
    url=f'https://github.com/{repo}.git'
    p=os.path.join(OUT,hashlib.sha1(url.encode()).hexdigest()[:12])
    if not os.path.isdir(os.path.join(p,'.git')): sh(f'git clone -q --depth 1 --filter=blob:none --sparse {url} {p}')
    if not os.path.isdir(os.path.join(p,'.git')): res.append((n,'clonefail',repo)); continue
    sh(f'git -C {p} sparse-checkout set {sub}')
    up=os.path.join(p,sub)
    if not os.path.isdir(up): res.append((n,'nosub',sub)); continue
    lib=skills[n]['path']
    q=sh(f'diff -rq {up} {lib}').stdout.splitlines()
    up_only=[l.split(':',1)[1].strip() for l in q if l.startswith('Only in '+up)]
    lib_only=[l.split(':',1)[1].strip() for l in q if l.startswith('Only in '+lib)]
    diffd=[os.path.basename(l.split()[1]) for l in q if l.startswith('Files ')]
    lic=[f for f in lib_only if f.upper().startswith('LICENSE') or f.upper().startswith('NOTICE')]
    owner=repo.split('/')[0]
    third=[f for f in lic if '.' in f and f.split('.',1)[1].lower()!=owner.lower()]
    if diffd or up_only or (lib_only and len(lic)!=len(lib_only)):
        kind='content-differs'
    elif third: kind='third-party-notice'
    elif lic: kind='license-only'
    else: kind='identical'
    extra=','.join(sorted(set(lic)))[:80]
    res.append((n,kind,extra))
json.dump(res,open(os.path.join(W,'diffcheck2.json'),'w'),ensure_ascii=False,indent=1)
from collections import Counter
print(Counter(k for _,k,_ in res))
