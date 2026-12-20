#!/bin/zsh
# Copy the durable L2 evidence into the shared skills-audit folder.
set -eu
src=/tmp/l2-20261219
dst="${HOME:?}/Library/Application Support/Claude-3p/side-session-notes/local_d58e8b77-2430-4bb8-8443-8cbfed4d968d/skills-audit/l2-20261219"
mkdir -p "$dst"
rsync -a "$src/cases.json" "$src/run.py" "$src/worker.py" "$src/judge_all.py" "$src/ledger.py" "$src/usage.py" \
  "$src/prompt_claude.py" "$src/claude-map.tsv" "$dst/"
rsync -a "$src/results" "$src/logs" "$dst/"
rsync -a --prune-empty-dirs \
  --exclude 'node_modules/' --exclude '.duckdb_extensions/' --exclude 'fc-cache/' --exclude '.git/' \
  --exclude '.promptfoo/' --exclude '.npm-cache/' --exclude '*.duckdb' --exclude 'shot.png' \
  --exclude '*.duckdb_extension' --exclude '.venv/' --exclude '.pytest_cache/' --exclude '.ruff_cache/' --exclude '__pycache__/' --exclude '.extract*.jsonl' --exclude '.hits.txt' --exclude '.view.txt' \
  "$src/runs" "$dst/"
du -sh "$dst"
