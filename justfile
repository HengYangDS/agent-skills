test:
    python3 -I -B -m unittest discover -s tools -p 'test_*.py'

intent *args:
    python3 -I -B tools/intent.py {{args}}

allowlist *args:
    python3 -I -B tools/derive-opencode-allowlist.py {{args}}

roster *args:
    python3 -I -B tools/roster.py {{args}}
