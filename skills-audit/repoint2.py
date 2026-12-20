import json,os,subprocess,sys
W=os.path.dirname(os.path.abspath(__file__))
C=os.path.expanduser('~/.skills-manager/bin/skills-manager-cli')
lst=sys.argv[1]; tag=sys.argv[2]
rows=json.load(open(os.path.join(W,lst)))
log=open(os.path.join(W,f'repoint-{tag}.log'),'w')
def run(args):
    p=subprocess.run([C]+args,capture_output=True,text=True,timeout=900)
    return p.returncode,p.stdout.strip(),p.stderr.strip()
for row in rows:
    name=row[0]
    d=json.load(open(os.path.join(W,'dry',name+'.json')))
    url=d['clone_url']; sub=d.get('subpath') or ''
    rc,out,err=run(['skills','set-source',name,'--git-url',url,'--subpath',sub,'--dry-run','--json'])
    try: changed=json.loads(out).get('content_changed')
    except Exception: changed='?'
    line=f"{name}\tdry={changed}"
    if rc!=0:
        log.write(line+f"\tDRYFAIL {err[:140]}\n"); print(line,'DRYFAIL',flush=True); continue
    rc2,out2,err2=run(['skills','set-source',name,'--git-url',url,'--subpath',sub,'--force','--json'])
    line += f"\tapply={'ok' if rc2==0 else 'FAIL:'+err2[:120]}"
    rc3,out3,_=run(['skills','check',name,'--json'])
    try:
        c=json.loads(out3); c=c[0] if isinstance(c,list) else c; chk=c.get('update_status')
    except Exception: chk='?'
    line += f"\tcheck={chk}"
    log.write(line+"\n"); print(line,flush=True)
log.close()
