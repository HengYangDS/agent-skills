# `sql-formatter` admission decision — 2026-12-19

**Defer. Keep it out of the always-on set.** The only candidate evidence is the reported README promise, “smarter SQL everywhere.” It documents an intention, not a demonstrated shortcoming in our workflow or a reason to change every session. No candidate package was supplied, installed or tested.

**Baseline:** On this host, SQLFluff 4.6.1 reformatted `select id,name from users where active=true;` from standard input in PostgreSQL mode. That proves one local command works, not that the agent selects it or that it meets a particular project's rules. Start with the project's configured formatter and current agent. If they already meet the need, stop there.

## What would count as evidence?

| Claim                       | Evidence needed                                                                                                                                                                                                                                                         |
| --------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| We know what would run.     | Pin the publisher's repository and revision. Check the license, notices, maintenance, full instructions, references, helpers and dependencies. Inspect downloads, telemetry, permissions and writes before execution. A matching name is not provenance.                |
| It formats SQL correctly.   | Invoke it directly on real, sanitized examples. Check project style, equivalent dialect-specific parse trees, preserved literals, identifiers, parameters, comments and hints, and an identical second pass. Formatting is not evidence of better query logic or speed. |
| It is “smarter.”            | Show a reproducible gain over the current agent with its existing tools, such as fixing a recurring style failure without manual repair. Judge correctness before appearance.                                                                                           |
| It works “everywhere.”      | Name the supported hosts, profiles and dialects. In each, verify discovery, actual loading and a successful task separately. Test natural selection without naming the skill. A forced invocation proves neither routing nor coverage elsewhere.                        |
| It earns a permanent place. | Compare with explicit use as well as the baseline. Measure missed and unwanted activations, added context tokens, tool calls, latency and cost, including on unrelated requests. Show that automatic selection saves enough work to justify that overhead.              |

## Proposed admission test

1. Have the proposer supply the pinned bundle and a recurring failure. Stage it outside live discovery roots. In fresh, separate sessions compare the unchanged agent, explicit invocation and automatic discovery. Verify only the latter two can see the complete bundle. Match provider, model, effort, tools, permissions, project settings and inputs; only the explicit arm names the skill.
2. Ask for project-style formatting of a nested join, a parameterized query containing `'a  b'` and a line comment, and a dialect-specific window query. Reserve an unseen fourth case for after any tuning. For “Explain this query without editing it” and an unrelated prose edit, expect no activation. For ambiguous dialect syntax, require clarification with the input intact. Never execute the SQL or send it to a new service.
3. Set trial counts, deadlines and overhead limits before running. Blind the output labels. Retain bundle, suite and harness hashes, final diffs, load and tool events, timings, usage and failures. Report counts and uncertainty. A missing fixture or broken runner invalidates the comparison; a visible but unselected skill is a routing miss, not a formatter failure.

**Promotion rule:** Require source and safety clearance, every hard check and the fresh holdout passing, no critical regression, and a repeatable net win from automatic use within budget. Ties favor the baseline. If only explicit use helps, consider on-demand use instead. Before promotion, resolve overlap with existing tools and rehearse withdrawal and restoration through Skills Manager. Verify the real task and non-trigger controls again in each approved host.
