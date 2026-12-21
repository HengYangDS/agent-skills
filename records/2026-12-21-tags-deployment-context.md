# 2026-12-21: skill tags, deployment audit, and skill-listing context cost

## App update reruns (11:03)

The Skills Manager app updated `cua-driver` and `media-use` at 11:03 CST. Their
six L2 rows were rerun at the new content (`skills-audit/l2-20261221-appupdate3/`)
and passed. The `cua-driver` hermes first attempt did not load the skill
(`attempts/cua-driver_hermes_1/`); the rerun did and passed. The six rows in
`evals/evidence.json` now carry the new revisions and the new evidence paths.

## Tags

The library had 181 of 225 skills tagged, 18 distinct tags, and four tags used
once each (`nightly-runner`, `refactor-lens`, `quant-data-lineage`,
`weekly-local-ops-sweep`). They were deleted after a dry run (0 skills
affected). Every other skill was assigned through 63 `skills tag set` calls
from a controlled vocabulary of 14 tags: `agent-tooling` 33, `design` 24,
`operations` 24, `media` 19, `productivity` 19, `writing` 18, `data-quant` 16,
`testing-review` 16, `engineering` 15, `planning` 15, `security` 11,
`architecture` 9, `research` 9, `machine-learning` 2. Afterward: 225 skills,
0 untagged, 230 tag rows, 220 skills with one tag and 5 with two, 0 orphan
rows, database integrity ok.

## Deployment

Manager `agents list`: managed and enabled harnesses are `claude_code`,
`codex` and `hermes`; every other installed agent is disabled. `skill_targets`
has 569 rows, all `symlink` and `ok`: `claude_code` 186, `codex` 192, `hermes` 191. Every link resolves to its library package.

Intent evaluation (`tools/intent.py --evaluate --check`) after the change below:
207 packages evaluated, conform 207, missing 0, unexpected 0, unmanaged 0,
unused exceptions 0; excluded: candidate 17, no scope 1
(`baoyu-infographic`), outside library 175.

Twenty library skills have no target: 18 candidate skills that the owner has
not asked to deploy and the two `hindsight-coding-agent*` skills that live
outside the library root.

### hindsight-server-operations: description quote fix

Its frontmatter had an unquoted colon (`description: Self-hosted Hindsight
server: daemon, models, paused pages.`), so its YAML did not parse and the
Manager stored a null description. The line is now quoted in
`personal-agent-skills` commit `998f801b`; the lineage hash was updated in the
same commit; `deno task check` and `deno task test` pass. Manager
`skills update hindsight-server-operations` refreshed the library copy
(content_hash `4b0712b1265355575c6a96138359dc3bb0f208421926210f8f431b4cbf9fbb65`),
the description is now readable, and the library copy equals the source. Its
three L2 rows were rerun at the new content
(`skills-audit/l2-20261221-hindsight/`) and passed; the hermes first attempt
did not load the skill (`attempts/hindsight-server-operations_hermes_1/`), the
rerun did.

### rust-anything: lineage record

`rust-anything` had no lineage record, so intent evaluation excluded it as
`no scope`. `personal-agent-skills` commit `c2acd479` adds
`provenance/rust-anything/lineage.json`: state Upstream, scope portable,
license MIT (GitHub API), publisher `https://github.com/erkamyaman/rust-anything`,
subpath `skills/rust-anything`, pin `eb1940ff64a678511e25e2cc1d4f883b210fcd73`,
and a 14-file sha256 table from the library copy.

## Skill-listing context cost (measured 2026-12-21 11:59 CST)

The full `SKILL.md` body loads only when a skill is invoked; what sits in the
context on every turn is each harness's listing of skill names and
descriptions. Measured from the deployed `SKILL.md` frontmatter:

| Harness                                     | Skills | Listing chars | Est. tokens |
| ------------------------------------------- | ------ | ------------- | ----------- |
| claude_code managed                         | 186    | 59,720        | 15,300      |
| claude_code unmanaged (`~/.claude/skills`)  | 5      | 3,211         | 800         |
| claude_code enabled plugin skills           | 58     | 17,267        | 4,300       |
| codex managed (names and locations only)    | 192    | 13,266        | 3,300       |
| codex `.system`                             | 7      | 2,167         | 545         |
| hermes managed (descriptions clipped at 60) | 191    | ~15,100       | ~3,800      |

Managed description lengths: mean 304 chars, max 1,019 (`answer-me-with-html`),
23 over 500 chars, 84 over 300. Capping each managed description at 300 chars
would remove about 13,200 chars (~3,300 tokens); at 200 chars, about 23,900
chars (~6,000 tokens). The owner declined capping descriptions on
2026-12-21 (「这个不做，容易出错，且和官方不匹配」); descriptions stay as the
publishers wrote them.

Official behaviour, read 12-21:

- Claude Code 2.1.353: the listing holds every skill name, its description
  budget scales at 1% of the model's context window, and when it overflows
  Claude Code drops descriptions starting with the least-invoked skills. Each
  entry's `description` + `when_to_use` is capped at 1,536 chars. Settings:
  `skillListingBudgetFraction`, `skillListingMaxDescChars`, `skillOverrides`
  (`name-only`, `user-invocable-only`, `off`), `disable-model-invocation: true`
  (removes the description from context). `/skill-doctor` and `/doctor` report
  cost and unused skills. After compaction, invoked skills are re-attached for
  the first 5,000 tokens each, 25,000 tokens in total.
- Codex 0.179.0: since 0.176.0 the default list holds only names and locations;
  the budget is 2% of the context window (8,000 chars when unknown), raised
  here to `max_context_tokens = 10000` in `~/.codex/config.toml`.
- Hermes 1.0.6: the `<available_skills>` index sits in the system prompt; each
  row's description is clipped at `skills.index_desc_limit` (default 60,
  range 60–1,024), and categories can be demoted to names only.

No setting was changed for this measurement.
