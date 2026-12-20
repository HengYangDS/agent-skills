# Admission decision: `sql-formatter`

**Decision: `defer`. Not admitted to the always-on set.**

The only evidence so far is the skill's own README. A README tells us what the publisher claims and is a lead for finding the source. It cannot show that the skill does better than our current agent on our model and tools. Reading it can only bring a rejection sooner, for example if it declares a hidden download or an unusable license. It cannot lead to admission.

The next step is for the teammate to supply the canonical source URL, the exact commit or version, and the license. We then read the whole package and run the admission test below.

## What was examined

- The task statement: a teammate proposes `sql-formatter`, described as "smarter SQL everywhere", and its README is the only evidence.
- The README itself was not in the working directory, and neither were the package, its source URL, version or license. This decision does not depend on what the README says, for the reason above.
- Our current setup's SQL tooling was not inventoried: which skills already touch SQL and which formatter, if any, each project runs. The test below makes that inventory its first step.

## The claim, split into parts that can be tested

"Smarter SQL everywhere" is a slogan, not one claim. Each part below needs its own evidence.

| Claim                                              | Evidence it needs                                                                                                                                                                                                                                                  | What does not count                                                     |
| -------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------- |
| It formats SQL without changing what the SQL means | On a fixed corpus for each dialect, the formatted output parses to the same tree as the input (whitespace and keyword case aside), and formatting twice gives the same result as formatting once                                                                   | Before-and-after examples in the README                                 |
| It is "smarter": better than what we have now      | A matched trial: same model, same tools, same inputs, our current agent (with the project's formatter, if there is one) against the agent with the skill, judged blind; the skill must win at least one meaningful case and lose none                              | Upstream benchmarks, stars, downloads, marketplace rank, polished docs  |
| It works "everywhere"                              | Passing cases for each dialect and each place SQL lives that we care about: `.sql` files, SQL inside strings in Python or TypeScript, dbt models with Jinja, migrations. The claim is accepted only for the dialects and places that pass; the rest stay unclaimed | A list of supported dialects in the README                              |
| It is used when it should be, and not otherwise    | In fresh sessions, the rate at which it is picked up on SQL formatting requests, and the rate at which it fires on requests it should leave alone                                                                                                                  | The wording of its description; a run in which we forced the invocation |
| It is safe to install                              | A complete read of every file in the package: instructions, scripts, install steps, dependencies. No undeclared network access, telemetry or download, no writes outside the files it was asked to format, and a license we can use                                | A marketplace security scan or a "safe" badge                           |
| It is worth being always on                        | The extra context it adds to every session, its overlap with skills and formatters we already have, and no measurable harm on a set of unrelated tasks run with and without it                                                                                     | "It's small"                                                            |

## What a useful admission test looks like

1. **Identity.** Record the source URL, the exact commit, the license and a hash of the complete package that would be installed, together with the host, model, tool policy and date of the run.
2. **Baseline and existing owners.** Inventory what already covers SQL: our skills, and each project's formatter (for example sqlfluff, sqlfmt, pg_format or a Prettier SQL plugin, whichever the project actually runs). Where a project already has a deterministic formatter, the smallest native path is to run it. The skill then has to beat that, not merely beat a bare model.
3. **Isolation.** Stage the package outside every directory the agent searches for skills, so the baseline cannot see it. Before the full suite, run one probe that asks for something only the skill provides; the baseline must not be able to produce it.
4. **Cases.** At least three representative cases, plus failure cases, cases where the skill should stay out, and at least one case held back until after any adaptation. Examples:
   - Representative: a long query with several CTEs and window functions in PostgreSQL; a BigQuery query with `STRUCT` and `ARRAY`; a dbt model mixing Jinja and SQL; SQL inside a Python string that must stay a valid string.
   - Failure cases, where a formatter must not change meaning: quoted identifiers whose case matters (`"UserId"`); string literals containing spaces or newlines; optimizer hints in comments (`/*+ INDEX(...) */`); PostgreSQL `::` casts and `$$`-quoted function bodies; T-SQL `GO` batch separators.
   - Cases where it should stay out: the user asks what a query does, not to reformat it; SQL quoted in a Markdown document; an already applied migration whose checksum Flyway or Liquibase records, where any reformatting breaks the next deploy; generated or vendored SQL.
5. **Checks, deterministic first.** Parse input and output with a parser for the dialect (for example sqlglot) and compare the trees; format a second time and require no change; require that only the target files changed; run the project's own formatter check. Only after these pass, have a blind judge compare readability between the baseline and candidate outputs.
6. **Pass rule.** No hard failure, no case worse than the baseline, at least one meaningful win, and a fresh held-out run that passes after the last adaptation. A tie goes to the baseline.
7. **Always-on cost.** Measure the context the skill adds to each session, and run a set of unrelated tasks with and without it. Always-on admission needs both to show no harm.

## Recommendation

- **Now: `defer`.** The prerequisite is the source URL, exact version and license from the teammate; then we read the whole package.
- **Reject at once** if the package read shows undeclared network access, downloads or writes outside its target files; if the license is unusable; or if, in the test, any failure case changes what a query means.
- **If it passes the test, admit it `on-demand`, not always-on.** Formatting is a task someone asks for. Putting the skill in every session adds context and a chance of firing on SQL it should leave alone, such as applied migrations, in exchange for saving one invocation.
- **Always-on would need two further results:** evidence that the on-demand skill misses SQL formatting requests where it would have helped, and evidence that its presence causes no measurable harm on unrelated tasks.
- **If it does no better than running the project's existing formatter,** the outcome is no change. That is a valid result: the formatter we already have stays the owner.

## Unproved

- Everything the skill claims about itself, since only its README exists as evidence.
- What our current setup already covers for SQL, until step 2 of the test is done.
