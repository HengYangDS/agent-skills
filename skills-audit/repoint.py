import json,os,subprocess,sys
W=os.path.dirname(os.path.abspath(__file__))
C=os.path.expanduser('~/.skills-manager/bin/skills-manager-cli')
group=sys.argv[1]  # safe | third
rows=json.load(open(os.path.join(W,''+('license-hop2.json' if group=='third2' else 'license-hop.json')')))
sel=[r for r in rows if (r[3]==[] if group=='safe' else r[3]!=[])]
log=open(os.path.join(W,f'repoint-{group}.log'),'w')
def run(args):
    p=subprocess.run([C]+args,capture_output=True,text=True,timeout=600)
    return p.returncode,p.stdout.strip(),p.stderr.strip()
for name,owner,extra,third in sel:
    d=json.load(open(os.path.join(W,'dry',name+'.json')))
    url=d['clone_url']; sub=d.get('subpath') or ''
    rc,out,err=run(['skills','set-source',name,'--git-url',url,'--subpath',sub,'--dry-run','--json'])
    try: dry=json.loads(out); changed=dry.get('content_changed')
    except Exception: changed='?'
    line=f"{name}\tdry_rc={rc}\tchanged={changed}"
    if rc!=0:
        log.write(line+f"\terr={err[:160]}\n"); print(line,'FAIL'); continue
    rc2,out2,err2=run(['skills','set-source',name,'--git-url',url,'--subpath',sub,'--force','--json'])
    ok = rc2==0
    line += f"\tapply_rc={rc2}\t{'ok' if ok else 'FAIL:'+err2[:120]}"
    rc3,out3,_=run(['skills','check',name,'--json'])
    try: chk=json.loads(out3); chk=chk[0].get('update_status') if isinstance(chk,list) else chk.get('update_status')
    except Exception: chk='?'
    line += f"\tcheck={chk}"
    log.write(line+"\n"); print(line,flush=True)
log.close()
