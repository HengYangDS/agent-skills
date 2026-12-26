import importlib.util, os, sys
B = os.path.dirname(os.path.abspath(__file__))
os.environ['L2_BASE'] = B
spec = importlib.util.spec_from_file_location('l2_runner', os.path.join(os.path.dirname(B), 'l2_runner.py'))
run = importlib.util.module_from_spec(spec); spec.loader.exec_module(run)
pkg = sys.argv[1]
c = run.CASES[pkg]
w = run.workdir(pkg, 'claude_code')
print(f"Your working directory for this task is {w}. Create and edit all files there (use absolute paths or cd there); do not write anywhere else.\n\n{c['prompt']}\n\nIn your final reply, list the names of any skills you loaded and the files you wrote.")
