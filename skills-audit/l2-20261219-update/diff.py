"""Per package: does the library equal the installed revision, and what changes at the remote revision."""
import os, hashlib, subprocess
root = '/tmp/skupd-20261219'
def tree(d):
    out = {}
    for b, ds, fs in os.walk(d):
        ds[:] = [x for x in ds if x != '.git']
        for f in fs:
            p = os.path.join(b, f); out[os.path.relpath(p, d)] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    return out
for l in open(f'{root}/targets.tsv'):
    name, url, sub, old, new, central = l.rstrip('\n').split('\t')
    lib, o, n = tree(central), tree(f'{root}/trees/{name}/old'), tree(f'{root}/trees/{name}/new')
    lib_only = sorted(set(lib) - set(o)); o_only = sorted(set(o) - set(lib)); lib_diff = sorted(k for k in set(lib) & set(o) if lib[k] != o[k])
    add = sorted(set(n) - set(o)); rm = sorted(set(o) - set(n)); mod = sorted(k for k in set(n) & set(o) if n[k] != o[k])
    print(f'{name}: files lib {len(lib)} old {len(o)} new {len(n)} | lib vs old: +{len(lib_only)} -{len(o_only)} ~{len(lib_diff)} | old->new: +{len(add)} -{len(rm)} ~{len(mod)}')
    for tag, xs in (('lib_only', lib_only), ('old_only', o_only), ('lib_diff', lib_diff), ('add', add), ('rm', rm), ('mod', mod)):
        if xs: print(f'   {tag}: {xs[:8]}{" ..." if len(xs) > 8 else ""}')
