# CI and tagged releases for shop

## Make the checks mandatory

The workflow reports two independent checks. GitHub repository rules enforce them; committing the YAML alone does not block a merge.

1. Run `CI` once on a passing pull request so GitHub knows the check names.
2. In **Settings → Rules → Rulesets**, create or update an **Active** branch ruleset for the default branch and any other protected merge targets. Require a pull request, block force pushes and keep the bypass list empty.
3. Enable **Require status checks to pass before merging**. Select **Shop lint** and **Shop tests** from GitHub Actions. Require branches to be up to date or use the merge queue. Keep **Publish GitHub Release** out of the required checks: it runs only for new tags.

## What runs and why

- Unfiltered `push` covers branches and tags. `pull_request` checks the proposed merge on open, update and reopen. A branch with an open PR can therefore run twice, once for each revision. `merge_group` supplies the same checks to a merge queue.
- **Shop lint** runs `ruff check` with the repository's `pyproject.toml` and annotates findings on GitHub. It runs alongside **Shop tests** so a lint failure does not hide test failures.
- **Shop tests** uses Python 3.12, the declared minimum. `python -m build` uses the default setuptools backend to make a source archive and build a wheel from it. Installing that wheel and running `python -I -m pytest -q tests` keeps the checkout off Python's initial import path, so a missing `shop.orders` in the wheel fails CI.
- `setup-python` caches pip downloads, not an installed environment. The cache key includes `pyproject.toml` and the workflow because the project has no lockfile or development dependency group and the workflow pins the CI tools. Installation runs even on a cache hit. The pins do not lock transitive dependencies.

## Release contract

Publish to **GitHub Releases** in this repository. No package registry is configured, and the PyPI name `shop` already resolves to a different project, `SHop`. GitHub's artifact actions and `gh release create` cover the handoff without a custom deploy script or registry credentials.

Treat **every new tag** as a release. Before enabling releases, restrict tag creation to release maintainers and protect tags from updates and deletion with active tag rulesets. Tag a reviewed commit and push one tag at a time. Use `v` plus the version in `pyproject.toml` (for example, `v0.1.0`); the tag does not set or validate the package version.

Only a tag-creation push saves the distributions. `publish` needs both checks to pass, downloads the same run's files and verifies the remote tag exists before creating the release. Only this job gets `contents: write` via the short-lived GitHub token. It never checks out or executes project code. All actions are pinned to full commit IDs.

## Verify and recover

In a trial PR, introduce a Ruff violation and a failing assertion in turn. Confirm each blocks merging, then fix both and check that merging is allowed. Check the next unchanged dependency run for a pip cache hit. On a test repository, confirm a failing tag produces no release and a passing new tag produces one release with a wheel and a `.tar.gz` source archive.

If an upload fails, inspect the release for a partial draft before retrying. For a faulty published version, direct users to the last good release, fix the code through a PR, bump the version and push a new tag. Preserve the original tag and release history.
