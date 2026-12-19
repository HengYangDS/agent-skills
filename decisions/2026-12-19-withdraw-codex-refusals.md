# Withdraw two refused packages from codex

- Date: 2026-12-19
- Decided by: SKILLS 管理 under the owner's delegation (「你自行作出最佳决策。要做干净彻底」)
- Scope: `intent.toml` exceptions, Skills Manager deployment to codex for
  `agentic-actions-auditor` and `promptfoo-redteam-setup`, and their two
  failed rows in `evals/evidence.json`.

## Decision

The pairs `agentic-actions-auditor` on codex and `promptfoo-redteam-setup` on
codex are withdrawn. Each has an `acceptance_failed` exception in
`intent.toml`; both were undeployed from codex with `skills-manager-cli`.
Both packages stay deployed on claude_code and hermes, where the same real
task passed. The two failed codex rows were removed from the ledger, which
lists the deployed pairs only.

## Reason

In the L2 batch of 2026-12-19 the Codex model refused both tasks: the audit
three times (plain request, skill named, repository ownership stated) and the
red-team scan twice (plain, then skill named). These are publisher packages
that work on the other two harnesses; STANDARD.md calls this a
harness-exclusive acceptance failure, which revises the scope to the pairs
that passed rather than making the package Owned. A deployed pair that is
known to fail its real task should not stay listed as an accepted deployment.

Retried on the same day at the owner's word (「这两个再试一下」): both pairs
were deployed to codex again, the same cases ran on the plain request and
with the skill named, and neither passed; both were undeployed again and the
exceptions stand. Details are in the acceptance record, section "Retried the
same day".

## Not changed

The packages' library content, their lineage records and their deployments on
claude_code and hermes. The result files of the refused runs stay in
`skills-audit/l2-20261219/results/`.

## To restore

Remove the package's exception from `intent.toml` and run
`skills-manager-cli skills deploy --agent codex <name>`. The refusal was not
diagnosed; whether a later Codex model accepts the task is unproved.

## Evidence

`records/2026-12-19-l2-acceptance.md`, sections "Results", "Withdrawn" and
"Retried the same day".
