# Design: network-failure handling in skills-consistency

## Context

`read_updates` runs `skills-manager-cli --json skills check --all` once and turns every row with `last_check_error` into a `check_error` finding. The Manager's own database showed 71 rows with the same DNS error, recorded within a few minutes. A retry is cheap for only the failed names, and the Manager stores each check result.

## Goals / Non-Goals

**Goals:**

- A transient network failure no longer produces per-skill findings after one retry.
- A network outage that persists is one finding, not one per skill.

**Non-Goals:**

- No change to how non-network check errors are reported.
- No change to the Manager's database or its check schedule.

## Decisions

- Classify a check error as a network failure by its message (`failed to resolve address`, `nodename nor servname`, `class=Net`, `Could not resolve host`, `Network is unreachable`, `timed out`).
- Retry the failed names once with `skills check --force <names...>` after a short pause, under a bounded retry timeout, and merge the retried rows back by name.
- Collapse remaining network failures into one finding keyed `network`; detail is `<count> skills: <error>`.

## Risks / Trade-offs

- A retry adds time only when network failures occurred; the retry timeout bounds it.
- The collapsed finding is keyed `network`; an accepted entry for one skill's network error would need `check_error:network` or a per-skill entry after the error stops being collapsed.
