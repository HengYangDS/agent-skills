## Context

The library holds newer contents for nine deployed packages than their L2
evidence rows record: `trycua--cua-driver`, `cathrynlavery--diagram-design`,
`nousresearch--hermes-agent`, `huggingface--hf-cli`, `promptfoo-evals`,
`promptfoo-provider-setup`, `promptfoo-redteam-run`,
`promptfoo-redteam-setup` and `remotion-dev--remotion-best-practices`. The
library moved to these contents after the 2026-12-30 batch.

`hengyangds--data-department-work` published v11.5.0 (commit
`bd2b9588c3667c83b0e38975032c26a3bbe1730d`, annotated tag `59b11353`); the
library already holds v11.5.0 with the same content hash `849402cf0eb0` as
v11.4.0, since the changes between the tags are docs and OpenSpec records only.

The daily check's upstream step runs `skills-manager-cli skills check --all`.
All 214 git packages live on `github.com`. On 2027-01-01 `github.com` timed out
(answer: curl timed out; `api.github.com` answered), so each per-skill git
call stalled and the whole command hit its 2320 s bound.

## Goals / Non-Goals

**Goals:**

- Move the ddwg pin to v11.5.0 and keep its three L2 rows as they are.
- Rerun the 25 expired L2 rows at the current library contents and rebind them.
- Make the upstream check fail fast as one `read_error` when `github.com` is
  unreachable.

**Non-Goals:**

- Updating any library package: `github.com` was unreachable during the run,
  and `cathrynlavery--diagram-design` reports `update_available`.
- Changing any acceptance rule or case.

## Decisions

- The reachability probe is an HTTPS read of `https://github.com/robots.txt`
  with a 5 s timeout at the start of `read_updates`. A failed read raises
  before the Manager command runs, so `read_state` records one `read_error`.
  A TCP connect alone succeeded while TLS stalled, so the probe uses HTTPS.
- Cases are copied unchanged from the newest batch holding each package
  (`l2-20261230-update` for cua-driver, diagram-design, hermes-agent;
  `l2-20261219-cases` for the four promptfoo packages and hf-cli;
  `l2-20261229-update` for remotion-best-practices).
- claude_code rows are run by general-purpose subagents and judged with
  `judge-claude`; codex and hermes rows through `l2_runner.py`.

## Risks / Trade-offs

- The probe only checks `github.com`; other network failures still surface
  through the Manager's own error rows.
- Rebinding to the current content is superseded as soon as the Manager applies
  the pending diagram-design update.
