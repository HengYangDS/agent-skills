# Move CI from GitHub Actions to Buildkite

## Start here • 5 minutes

- [ ] **1. Open a recent passing pull request (PR) on GitHub.** Click **Checks**.
- [ ] **2. Pick one quick job** that needs no secrets and publishes nothing. Try lint first, then unit tests if there's no lint job.

First job: `________` · Link to passing run: `________`

**Once you've filled in that line, you can stop.** Next time, start at the first unchecked box. Keep GitHub Actions running and required throughout the trial.

## Get that one job running

- [ ] **3. Find the command.** Compare the run log with `.github/workflows/`. Note the OS, tool versions, setup (including `uses:` actions) and exact check command.
- [ ] **4. Ask your CI admin:** “Can you connect this repo to the Buildkite GitHub App and give me a queue of workers with these tools and no production access?”
- [ ] **5. Push a test branch.** In `.buildkite/pipeline.yml`, put setup and the check in one command step. Reuse existing scripts and target the approved queue.
- [ ] **6. Create a native pipeline.** In Buildkite, select **New pipeline** and your repo, then **Configure Buildkite pipeline** if prompted. Choose **Pipeline upload**. Turn off automatic triggers for now.
- [ ] **7. Select New Build** and choose your test branch. Check the log: did the worker run the actual command on the right commit and pass?

**Stop if only the upload passed.** Find the job's own log before moving on. Caching can wait.

## Test both outcomes

- [ ] **8. Run both systems.** Enable the GitHub webhook, PR builds for just your branch and **Update commit statuses**. Keep fork builds off. Open a test PR and find both results.
- [ ] **9. Make it fail.** Push a deliberate lint error or failing test. Confirm both jobs fail for that reason. Don't merge it.
- [ ] **10. Fix it.** Push the fix. Confirm both pass. Save the failing and passing run links in the PR.

**Check the logs:** Did both test the same code? If one tested the branch tip and the other a simulated merge, align the checkouts and repeat the comparison.

## Move the rest, one job at a time

- [ ] **11. List remaining jobs.** From workflows and branch rules, record triggers, filters, required checks, dependencies, services and secret names only. Leave publishing and deployments in Actions.
- [ ] **12. Port one job.** Reuse the pipeline. Use `depends_on` for ordering, `matrix` for version combinations and artifacts for shared files. Grant test secrets only to trusted jobs.
- [ ] **13. Compare results.** Repeat the fail/fix test for that job. Match test counts and reports. Repeat steps 12–13 for the next job.

**Before switching:** Merge reviewed pipeline changes under existing rules. Expand beyond the test branch. Verify each intended event runs once, including pushes, schedules and merge queues where used. Isolate fork builds from credentials before enabling them. Keep Actions for any unverified path.

## Switch safely

- [ ] **14. Add before removing.** Ask the repo admin to save the rules and require the exact Buildkite status and source alongside the old checks.
- [ ] **15. Test the rule.** On a test PR, verify that a Buildkite-only failure blocks merging and the fix clears it. Only then remove the equivalent Actions requirement.
- [ ] **16. Retire duplicates.** After a normal PR merges and the default-branch build passes, disable only fully replaced workflows. Keep their files. Show the team where to find logs and retry jobs.

**Rollback if a result is missing or wrong:** Pause merges. Re-enable the old workflow and verify it on the latest PR commit. Have the admin restore the old requirements before removing the faulty one. Confirm GitHub enforces the old check before resuming.

Reference: [Buildkite migration guide](https://buildkite.com/docs/pipelines/migration/from-githubactions) · [GitHub integration](https://buildkite.com/docs/pipelines/source-control/github) · [Required checks](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks)
