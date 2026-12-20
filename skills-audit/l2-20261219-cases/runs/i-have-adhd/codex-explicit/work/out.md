**Open your repository on GitHub and click Actions.** Allow 30 seconds.

# GitHub Actions → Buildkite

## Today: pick one job (5 minutes)

1. [ ] Pick one lint or unit test job from a successful pull request run. Choose one that needs no secrets and never publishes or deploys.
2. [ ] Copy three details from the run into this line: **Job:** `___` · **Command:** `___` · **Passing run link:** `___`

**Stop here for today.** That one line gives you a working example to match. Nothing needs to change in GitHub yet.

## Next session: run that job in Buildkite

Estimates are hands-on time, excluding access approvals and build waits.

3. [ ] **Port one job (20 min).** Find it in `.github/workflows/`. On a test branch, put its setup and test commands in one step in `.buildkite/pipeline.yml`. Reuse existing scripts. Push the branch.
4. [ ] **Connect the repo (15 min).** Ask the admin to create a Buildkite pipeline using **Template → Pipeline upload** and a queue of agents with the same OS and tool versions. Keep existing merge rules.

   **Pilot settings:** Enable pull request builds only. Set **Limit pull request branches** to your test branch, keep fork builds off and enable **Update commit statuses**.

5. [ ] **Check that failures count (10 min).** Open a test pull request with a deliberately broken test or lint error. Confirm both systems flag the same error on the same code.
6. [ ] **Undo the error (5 min).** Check that both runs pass and report the same test count or lint scope. Save the run links.

**Ready to continue?** Both systems must catch the error and pass the fix. If they disagree, stop here and compare their setup logs.

## Later: move one workflow at a time

7. [ ] **Map the remaining jobs (10 min per workflow).** Note triggers, required checks, dependencies, test variants and files passed between jobs. Leave releases and deployments in Actions.
8. [ ] **Repeat the pilot (30–60 min per simple job).** Map `needs` to `depends_on`. Pass files as artifacts. Keep secrets in the approved store, away from untrusted code.
9. [ ] **Verify coverage (15 min per workflow).** After the team reviews and merges the pipeline file, match the original triggers, including the merge queue if used. Check that each event runs the right tests and produces the expected files. Keep Actions running if anything is missing.

## Switch only after the results match

10. [ ] **Test the merge rule (15 min).** For each required check, have the admin require its Buildkite replacement alongside Actions. Confirm a Buildkite-only failure blocks an otherwise mergeable pull request and a fix clears the block.
11. [ ] **Retire duplicate checks (10 min).** The admin removes only the replaced Actions requirements. Disable a workflow only if every job has moved. For mixed workflows, preserve jobs that releases still depend on.

**Rollback:** If a check stalls or misses a failure, pause merges. The admin re-enables the old workflow, verifies a fresh Actions run and restores its required checks before removing the Buildkite requirement.

**Start now (1 minute):** Open one successful pull request run in GitHub Actions.
