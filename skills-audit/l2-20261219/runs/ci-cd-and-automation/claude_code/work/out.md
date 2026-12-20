# CI pipeline proposal for `shop`

The workflow is `.github/workflows/ci.yml`. It is one file with five jobs:

```text
push / pull_request ──► lint ─────────┐
                    └─► test (3.12) ──┼─► ci-ok ──► build ──► publish
                        test (3.15) ──┘   (gate)   (tag v* only)
```

## Read this first: the current tree fails the lint gate

These were checked locally on 2026-12-19 against the project as it stands.

- **Lint fails today.** Ruff 0.17.8, the latest release, enables a wider default rule set than older ruff, which
  includes import sorting. It reports `I001` on `tests/test_orders.py:1` because only one blank line separates the
  import from the function. `ruff check --fix` adds the missing line, and that is the whole fix. I left the source
  alone because the task covers the workflow only; the first push will be red until that line is added.
- **A bare `pytest` cannot import `shop`.** `shop/` has no `__init__.py` and there is no pytest configuration, so
  pytest's default import mode puts `tests/` on `sys.path`, not the repository root. `python -m pytest` adds the
  working directory and the test passes. The workflow uses `python -m pytest` and needs no config change.
- **The package builds without a `[build-system]` table.** pip and `build` fall back to setuptools' legacy backend;
  a trial build produced `shop-0.1.0-py3-none-any.whl` containing `shop/orders.py`. It works, but the backend
  version is then whatever setuptools is current. Adding `[build-system] requires = ["setuptools>=80"]`,
  `build-backend = "setuptools.build_meta"` pins that choice in the project. This is recommended, not required.
- **The name `shop` is already taken on PyPI** (a project "SHop", 0.0.2). Publishing will be refused unless you own
  that project. Rename `[project].name` before the first release tag, and update the `url` of the `pypi`
  environment in the workflow to match.

## Decisions

**Triggers.** A bare `push:` fires for every branch and every tag, and `pull_request:` fires for every PR, as asked.
A branch that has an open PR therefore runs twice (once as a push, once as the PR merge commit). If that cost
matters, narrow `push` to `branches: [main]` and `tags: ["v*"]`; PRs still get checked.

**Lint and tests as separate jobs.** They run in parallel, and a lint failure doesn't hide a test failure. Tests
run on Python 3.12, the floor of `requires-python`, and on 3.15, the latest stable release (3.15.3 is on the
runners' manifest). `fail-fast: false` keeps one version's failure from cancelling the other. 3.13 and 3.14 are not
tested; add them to the matrix if you want every supported version covered.

**The test job installs the project** (`pip install .`). Today that adds nothing to import, but it installs any
dependencies that `pyproject.toml` declares later, and it proves on every push that the package still builds, well
before a release tag depends on it.

**Caching.** `actions/setup-python` with `cache: pip` caches pip's download cache, keyed on the runner OS, the
Python version and a hash of the files in `cache-dependency-path`. The project has no lockfile, so the key covers
`pyproject.toml` (declared dependencies) and the workflow file itself (where the ruff, pytest and build pins live);
changing either starts a fresh cache. When the project adopts a lockfile, key on that instead.

**Pinned tool versions.** `ruff==0.17.8`, `pytest==9.2.0` and `build==1.6.1` are the latest releases on PyPI on
2026-12-19. Pins keep a new ruff release from breaking an unrelated PR; Dependabot or Renovate can raise them.
Each pin appears exactly once in the workflow.

**Merge gate.** `ci-ok` depends on every check job and runs even when they fail (`if: always()`). It passes only if
every result is `success`. Branch protection then needs exactly one required check, `ci-ok`, and it does not have to
change when the matrix does. A plain `needs:` would not work: a job skipped because its dependencies failed reports
as skipped, and GitHub treats a skipped required check as passed.

**Publishing.** Only a tag starting with `v` reaches `build`, and only after `ci-ok` has passed in the same run.
`build` refuses a tag that differs from `v` plus `[project].version`, because PyPI never accepts a version number
twice and a mistagged release cannot be taken back. `publish` uses PyPI trusted publishing (OIDC): no API token is
stored, and the `id-token: write` permission exists only in that job, which runs no project code. The PyPA publish
action is pinned to a commit SHA because it is a third-party action holding that token; the GitHub-owned actions
use their major tags (`checkout@v7`, `setup-python@v7`, `upload-artifact@v7`, `download-artifact@v8`). The action
also uploads digital attestations by default under trusted publishing.

**Permissions.** The workflow default is `contents: read`. No job needs a secret, so PRs from forks run the same
checks.

## Settings outside the YAML (an admin must do these)

1. **Ruleset on `main`:** require a pull request and the status check `ci-ok`, block force pushes.
2. **PyPI trusted publisher:** on PyPI, register this repository, workflow file `ci.yml` and environment `pypi`.
   For a project that does not exist yet, use a "pending publisher".
3. **Environment `pypi`:** restrict deployments to tags matching `v*`, and add a required reviewer if a release
   should need a second person. Without this, anyone with write access who pushes a `v*` tag publishes.
4. **Tag ruleset (optional):** limit who can create `v*` tags.

## Checked, and not checked

- Checked locally: `actionlint` 1.7.12 reports no errors; the `ci-ok` loop passes only on all-`success` (tested
  under bash); the tag check accepts `v0.1.0` and rejects `v0.2.0` and `0.1.0`; the test passes under
  `python -m pytest`; the action versions and commit SHA were read from GitHub's API.
- Not checked: the workflow has not run on GitHub, so caching, the matrix and the publish step are unproven
  until the first push and the first tag. Pushing a tag to TestPyPI first (a second environment and publisher)
  is the cheap way to prove publishing.
- Left out on purpose: `ruff format --check` (it would also fail today, on the same blank line), a type checker
  (the code has no annotations), coverage thresholds, concurrency cancellation, Dependabot config, and
  `persist-credentials: false` on checkout. Each is a small addition when wanted.
