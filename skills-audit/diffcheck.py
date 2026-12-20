import json,os,glob,subprocess,hashlib,re
W=os.path.dirname(os.path.abspath(__file__))
OUT='/tmp/skills-audit-upstream'
os.makedirs(OUT,exist_ok=True)
skills={s['name']:s for s in json.load(open(os.path.join(W,'skills-list.json')))}
# name->path 需要保留重名，这里用 dry 文件名匹配
rows=[]
for f in glob.glob(os.path.join(W,'dry','*.json')):
    t=open(f).read().strip()
    if not t: continue
    d=json.loads(t)
    name=d.get('name') or os.path.basename(f)[:-5]
    url=d.get('clone_url'); sub=d.get('subpath') or ''
    if not url: continue
    rows.append((name,url,sub))
def sh(cmd,**kw):
    return subprocess.run(cmd,shell=True,capture_output=True,text=True,**kw)
def repo_dir(url):
    k=hashlib.sha1(url.encode()).hexdigest()[:12]
    p=os.path.join(OUT,k)
    if not os.path.isdir(os.path.join(p,'.git')):
        sh(f'git clone -q --depth 1 --filter=blob:none --sparse {url} {p}')
    return p
res=[]
for name,url,sub in rows:
    lib=[s['path'] for s in skills.values() if s['name']==name]
    if not lib: res.append((name,'nolib','')); continue
    lib=lib[0]
    p=repo_dir(url)
    if not os.path.isdir(os.path.join(p,'.git')): res.append((name,'clonefail',url)); continue
    if sub: sh(f'git -C {p} sparse-checkout set {sub}')
    up=os.path.join(p,sub) if sub else p
    if not os.path.isdir(up): res.append((name,'nosub',sub)); continue
    r=sh(f'diff -rq {up} {lib}')
    only_lib=[l for l in r.stdout.splitlines() if l.startswith('Only in '+lib)]
    other=[l for l in r.stdout.splitlines() if not l.startswith('Only in '+lib)]
    files_only_lib=[os.path.basename(l.split(':')[-1].strip()) for l in only_lib]
    kind='identical' if not r.stdout.strip() else ('license-only' if files_only_lib and set(files_only_lib)<={'LICENSE','LICENSE.md','LICENSE.txt','THIRD_PARTY_LICENSES.md'} and not other else ('extra-files' if not other else 'content-differs'))
    res.append((name,kind,';'.join(sorted(set(files_only_lib)))[:60]))
json.dump(res,open(os.path.join(W,'diffcheck.json'),'w'),ensure_ascii=False,indent=1)
from collections import Counter
print(Counter(k for _,k,_ in res))
for n,k,x in res:
    if k!='license-only': print(f'{n:34s} {k:16s} {x}')
