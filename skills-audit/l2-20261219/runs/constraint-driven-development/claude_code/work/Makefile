# Commands behind CONSTRAINTS.md. CONSTRAINTS.md is the contract and wins if the two disagree.
# make check-fast: after every edit. make check: before handing work back. make ci: in CI.
.PHONY: check-fast check ci
BASE ?= origin/main
RUN = uv run --frozen --quiet

check-fast:
	$(RUN) python scripts/floor_guard.py --base $(BASE)
	$(RUN) ruff check .
	$(RUN) ruff format --check .
	pyright
	gitleaks dir . --redact --no-banner

check: check-fast
	$(RUN) coverage run -m pytest -q
	$(RUN) coverage report

ci: check
	semgrep scan --config p/default --strict --metrics off --quiet --json --output semgrep.json .
	node scripts/quality-gate.mjs semgrep semgrep.json
