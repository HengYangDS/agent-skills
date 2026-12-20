# CI pipeline proposal

The workflow is `.github/workflows/ci.yml`. It has three jobs: `lint`, `test`, and `publish`.

## Triggers and concurrency

`on: push` (all branches and tags) and `on: pull_request` run the checks on every push and every pull request. A `concurrency` group per workflow and ref cancels an older run when a new pull request commit arrives, so superseded pushes are not tested; branch and tag pushes are not cancelled, so a release run cannot be interrupted by another push.

## Checks

- `lint` installs the project with its `dev` extras and runs `ruff check .` against the configuration already in `pyproject.toml`.
- `test` runs `pytest -q` on Python 3.12 and 3.14. 3.12 is the declared minimum (`requires-python = ">=3.12"`); 3.14 is the current stable release. `fail-fast: false` shows both results in one run.
- The two jobs are separate so a lint failure reports beside the test result instead of hiding it.

## Dependency caching

`actions/setup-python` caches the pip download cache, keyed on a hash of `pyproject.toml` (`cache-dependency-path`). There is no lockfile or `requirements.txt`, so `pyproject.toml` is the only declared dependency input; the cache is invalidated whenever the version constraints change. The project has no runtime dependencies, so the cached content is `pytest`, `ruff`, and `hatchling` wheels; the cache will matter once runtime dependencies are added.

## Gating merges

The workflow produces three required check names: `lint`, `test (3.12)`, and `test (3.14)`. Requiring them is a repository setting, not something a workflow file can enforce: in branch protection or a ruleset for `main`, mark those three checks as required status checks. Without that setting the checks still run but a merge is not blocked. `publish` needs `lint` and `test`, so a release cannot publish from a failing commit.

## Publishing on tags

`publish` runs only for tags beginning with `v`, after `lint` and `test` pass. It authenticates with PyPI trusted publishing (GitHub OIDC, `id-token: write`), so no API token is stored in the repository. Before building, a step checks that the tag equals `v` plus `project.version`; a mismatched tag fails instead of publishing a wrong version. Build output goes to `dist/` and `pypa/gh-action-pypi-publish` uploads it.

Two one-time setup steps are needed outside the repository:

1. On PyPI, add a pending trusted publisher for project `shop` with owner/repository, workflow `ci.yml`, and environment `pypi`.
2. On GitHub, create the environment named `pypi` (optionally with required reviewers to make release publishing manual approval).

Release flow: bump `version` in `pyproject.toml`, commit, tag `vX.Y.Z`, push the tag.

## Changes made to the project

- `pyproject.toml`: added a `hatchling` build backend with `packages = ["shop"]`, and a `dev` optional-dependency group (`pytest`, `ruff`). Without a build backend the project could not be built or installed, so neither editable installs for tests nor `python -m build` for publishing would work; setuptools auto-discovery would also fail because `shop/` and `tests/` are both top-level packages.
- `tests/test_orders.py`: added the second blank line after the import that `ruff check` requires (rule I001). Lint failed on the file as provided.
- `shop/orders.py`: unchanged.

## Known limits

- Dependency versions are not pinned; each run installs the latest `pytest`, `ruff`, and `hatchling` allowed. A newly released tool version can break CI without a change to the repository. Add a lockfile (for example `uv lock`) and install from it if that becomes a problem.
- No type check or coverage gate; none was configured in the project.
- The final validation of the workflow itself is a real GitHub run; everything above was checked locally (ruff, pytest on 3.12 and 3.14, `python -m build`, the version-matching check, and YAML parsing).
