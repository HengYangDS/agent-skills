## Why

The 2026-12-31 daily audit reported 71 `check_error` findings in one run. All 71 carried the same message, `failed to resolve address for github.com`, recorded in two bursts (15:58:01 and 16:01:13) by `skills-manager-cli skills check --all`. A transient DNS failure for one remote was reported as 71 separate new findings for 71 skills, hiding the one fact worth reporting: the upstream check could not reach GitHub.

## What Changes

- In `tools/skills-consistency.py`, after the upstream check, retry once with `--force` the skills whose check error is a network failure (DNS resolution or network class). A transient failure then clears instead of becoming a finding.
- When more than one network failure remains after the retry, report one `check_error` finding keyed `network`, with the count and the error text, instead of one finding per skill.
- Non-network check errors keep their current per-skill finding.

**BREAKING**: none.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None; `.openspec.yaml` sets `skip_specs: true`.

## Impact

`tools/skills-consistency.py`, `tools/test_skills_consistency.py`, and the docstring's `check_error` entry.
