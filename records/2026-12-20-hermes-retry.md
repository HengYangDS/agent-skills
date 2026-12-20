# hermes retry of two failed L2 rows (2026-12-20, 14:27–14:53 CST)

After the 14:00 upstream check found nothing to update (cua-driver 0.79.3
waits until 2026-12-21 13:42:50 CST; `records/2026-12-20-update-batch.md`),
the two L2 rows that were `failed` on hermes were run again at the same
content. The runner was restored from `skills-audit/l2-20261220-archify-update/`
with the same 204 cases and checks; both runs ran alone, one after the other
started within two seconds, with the 3000 s limit.

| Package             | Revision   | Result | Time, exit        | Output                                                                                                               |
| ------------------- | ---------- | ------ | ----------------- | -------------------------------------------------------------------------------------------------------------------- |
| `creative-ideation` | `4b7cab7b` | passed | 380.7 s, exit 0   | skill loaded; `out.md` 14,646 bytes                                                                                  |
| `slideshow`         | `323e2e8f` | failed | 1,560.7 s, exit 2 | skill loaded; `out.md` missing; `index.html` 5,941 bytes and `exp/index.html` 6,435 bytes; glob `**/*.html` 2/2 good |

`creative-ideation` had failed on 2026-12-19 in two attempts (1,173 s and
1,893 s, exit 2) after the provider stopped responding ("Provider has been
unresponsive (no response received) for 6 consecutive stale attempts"). The
2026-12-20 run finished in 380.7 s and wrote `out.md`. Its ledger row moved
from `failed` (since 2026-12-19) to `passed` (since 2026-12-20), with the
2026-12-19 result kept as evidence.

`slideshow` reached hermes's tool-call iteration limit again (the session
records "You've reached the maximum number of tool-calling iterations
allowed"; hermes's `agent.max_turns` is 100). Its reply said `hyperframes
check --json` passed (ok = true) after the GSAP script was added, and that
its write call returned ok/written but it could not confirm the path; `out.md`
was not written. The reply also left the `present` page-switching fix in the
`exp/` experiment and did not move it into `index.html`. Two `hyperframes
present` servers on ports 3014 and 3015 were left running from the run and
were stopped after it. The row stays `failed` (since 2026-12-20) with the
third result added as evidence.

The ledger now has 566 rows: 559 passed, 6 pending, 1 failed. The archive is
`skills-audit/l2-20261220-hermes-retry/` (1.9 MB: runner, cases, logs, both
results and the run folders).

## Not proved

- `slideshow` was not checked beyond the `out.md` check and the HTML glob; the
  reply's claim that `hyperframes check` passes was not re-run.
- Whether a fourth `slideshow` attempt would write `out.md` is unknown; the
  last two attempts both ended at the same iteration limit.
