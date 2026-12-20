"""Fetch each target's subpath at its installed and remote revisions (sparse, blobless)."""
import subprocess, os, sys
root = '/tmp/skupd-20261220'
rows = [l.rstrip('\n').split('\t') for l in open(f'{root}/targets.tsv')]
env = dict(os.environ, GIT_TERMINAL_PROMPT='0')
def git(d, *a, timeout=300):
    return subprocess.run(['git', '-C', d, *a], capture_output=True, text=True, timeout=timeout, env=env, stdin=subprocess.DEVNULL)
for name, url, sub, old, new, central in rows:
    repo = f"{root}/repos/{url.rstrip('/').removesuffix('.git').split('/')[-2]}-{url.rstrip('/').removesuffix('.git').split('/')[-1]}"
    if not os.path.isdir(repo):
        os.makedirs(repo); git(repo, 'init', '-q'); git(repo, 'remote', 'add', 'origin', url)
        git(repo, 'config', 'core.sparseCheckout', 'false')
    for rev in (old, new):
        r = git(repo, 'fetch', '-q', '--depth', '1', '--filter=blob:none', 'origin', rev, timeout=600)
        if r.returncode: print(name, 'fetch failed', rev[:12], r.stderr.strip()[:200]); continue
    for tag, rev in (('old', old), ('new', new)):
        out = f'{root}/trees/{name}/{tag}'
        if os.path.isdir(out): continue
        os.makedirs(out)
        a = subprocess.run(f"git -C '{repo}' archive {rev} '{sub}' | tar -x -C '{out}' --strip-components={len(sub.split('/'))}",
                           shell=True, capture_output=True, text=True, env=env, timeout=600)
        if a.returncode: print(name, tag, 'archive failed', a.stderr.strip()[:200])
    d = git(repo, 'log', '-1', '--format=%cI %s', new)
    print(name, 'new commit', d.stdout.strip()[:120])
