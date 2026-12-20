# Migrate CI from GitHub Actions to Buildkite

**Do this now (2 min):** run `ls .github/workflows/` in your repo and count the files. Write the number at the top of a scratch note. That count is the size of this job.

**Total time:** about 2 days of focused work for a small repo (1–5 workflow files), or 4–5 days part-time. Do it one workflow at a time. Do not delete GitHub Actions until the last phase.

## The plan at a glance

| Phase | What you finish with | Time |
| --- | --- | --- |
| 1. Set up | One agent connected, one green "hello" build | 45–60 min |
| 2. Port one workflow | The simplest workflow runs on Buildkite | 3–4 hours |
| 3. Port the rest | Every workflow running on Buildkite, both systems running side by side | 1–2 days |
| 4. Cut over | Buildkite is the required check; Actions turned off | 1 hour plus 2 weeks of waiting |

Done has one definition: a PR with a failing Buildkite build is blocked by branch protection, and no PR runs Actions anymore.

---

## Phase 1: Set up (45–60 min)

1. **Create a Buildkite organization and a pipeline** (10 min). In Buildkite: *Pipelines → New pipeline*, connect your GitHub repo, pick the webhook option. Done when the pipeline page is visible and says it is waiting for an agent.
2. **Install one agent** (15 min). Easiest start is Docker on any machine you control:
   ```sh
   docker run -d --name buildkite-agent --restart unless-stopped \
     -e BUILDKITE_AGENT_TOKEN=<token from the Agents tab> \
     buildkite/agent:latest start
   ```
   Done when the pipeline's *Agents* tab lists one connected agent.
3. **Add a hello-world pipeline file** (10 min). Create `buildkite/pipeline.yml`:
   ```yaml
   steps:
     - label: ":wave: hello"
       command: "echo hello from Buildkite"
   ```
   Buildkite's GitHub integration uploads and runs this file on every push or PR. Done when one build turns green.
4. **Confirm the GitHub check appears** (10 min). Open a PR that touches the repo. Done when the PR's checks list shows the Buildkite pipeline name and it passes.

Checkpoint: you have a working Buildkite build and a GitHub check. Everything after this is copying commands.

---

## Phase 2: Port one workflow (3–4 hours)

Pick the **simplest** workflow first: fewest jobs, no secrets, no matrix, no services. Leave deploy and release workflows for last.

5. **Copy its steps** (1 hour). Each GitHub Actions job becomes a Buildkite step in `pipeline.yml`. Delete the checkout and setup actions — Buildkite checks out the repo by default, and run your tool's own install (`nvm install`, `setup-uv`, etc.). Done when the same test command passes on Buildkite.
6. **Match the triggers** (30 min). `on: push` / `pull_request` map to `branches:` or a step `if:` (e.g. `build.branch == "main"`). `paths:` filters have no direct field; guard inside the command with `git diff --name-only` or run the step only when needed. Done when a build starts on the same events as the old workflow.
7. **Port job conditions and matrix** (30 min). `if:` on a job becomes `if:` on the step. A `matrix:` becomes Buildkite's `matrix:` block, one job per combination. Done when every combination runs.
8. **Move secrets** (45 min). `secrets.*` in Actions has no direct match. Put secret values in Buildkite (pipeline's *Environment* for non-sensitive config, the *Secrets* plugin or your secrets manager for credentials) and read them in the agent env hook. Never write secrets into `pipeline.yml`. Done when the job reads one secret and does not print it.
9. **Add caching** (30 min). Replace `actions/cache` with a cache plugin (e.g. `docker-compose`, `cache`) or let the agent keep the cache directory on the host. Done when the second build is faster than the first.

---

## Phase 3: Port the rest (1–2 days)

10. **One workflow, one PR.** Repeat steps 5–9 for each remaining workflow, simplest to hardest. Done when each new pipeline has a green build on a real PR.
11. **Move scheduled and release jobs last** (half a day). `schedule:` becomes a Buildkite *Schedule*. Release and deploy jobs are the ones most likely to depend on GitHub-hosted-runner features (below), so give them their own sit-down.
12. **Run both systems side by side for 3–5 working days.** Keep Actions running on every PR. Done when 5 consecutive PRs show the same pass/fail from both.

### Things that do not move 1:1

| GitHub Actions | On Buildkite |
| --- | --- |
| `actions/checkout` | Free, built in |
| `actions/setup-*` | Install the tool from the agent's image or a script |
| `actions/cache` | Cache plugin or a persistent directory on the agent host |
| `secrets.*` | Buildkite environment / Secrets plugin / your vault |
| Cloud OIDC (AWS/GCP login) | Configure on the agent yourself (e.g. OIDC plugin or an instance role); GitHub-hosted runners do not carry over |

---

## Phase 4: Cut over (1 hour, then wait)

13. **Make Buildkite the required check** (20 min). In GitHub: *Settings → Branches → branch protection* for `main`, add the Buildkite check as required, remove the Actions checks. Done when a PR with a broken Buildkite build is blocked.
14. **Turn off Actions** (10 min). Remove or disable `.github/workflows/` once step 12 is green and you have not reverted for a few days. Git history keeps the old files; recover with `git checkout <old-sha> -- .github/workflows/`. Done when pushing to a branch triggers no Actions run.
15. **Retire the old pipeline settings** (10 min). Delete Actions secrets and unused workflows. Done when the repo's *Actions* tab has nothing left enabled.

---

## If you get stuck

- **Build never starts:** check the pipeline's *Agents* tab has a connected agent, then the GitHub webhook in repo settings.
- **Step cannot find a tool:** the agent image lacks it. Install it in the step or use a Docker image that has it.
- **A secret is empty:** in Actions it came from `secrets.*`; on Buildkite you must add it to the pipeline or plugin first.
- **A job behaves differently:** compare the runner OS and tool versions. Agents run whatever is installed, not GitHub's preinstalled set.

**Next action (under 2 min):** open `buildkite/pipeline.yml` or, if it does not exist yet, create it with the three-line hello-world step from Phase 1 and push.
