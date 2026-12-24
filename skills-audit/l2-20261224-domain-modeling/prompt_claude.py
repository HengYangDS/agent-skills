import sys, json
sys.path.insert(0, '/tmp/l2-20261224-domain-modeling')
import run
pkg = sys.argv[1]
c = run.CASES[pkg]
w = run.workdir(pkg, 'claude_code')
print(f"Your working directory for this task is {w}. Create and edit all files there (use absolute paths or cd there); do not write anywhere else.\n\n{c['prompt']}\n\nIn your final reply, list the names of any skills you loaded and the files you wrote.")
