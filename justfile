test:
    python3 -I -B -m unittest discover -s tools -p 'test_*.py'

intent:
    python3 -I -B tools/intent.py

allowlist:
    python3 -I -B tools/derive-opencode-allowlist.py
