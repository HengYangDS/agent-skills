# Design: declare the GitHub publication peer

## Context

`ethos publish` reads the repository's publication topology from
`.ethos/release.toml`. The file is absent in agent-skills, so the probe reports
`publication_peers_missing` and nothing reaches `origin/dev`.

## Goals / Non-Goals

**Goals:**

- Declare one publication peer so `ethos publish` can push `origin/dev`.

**Non-Goals:**

- Declaring a `ci_cd` capability or protected refs; `ethos publish` for a plain
  branch does not read them.

## Decisions

One peer, mirroring the shape ETHOS uses for its own GitHub peer:

- `id = "github"`, `provider = "github"`, `role = "public_distribution"`;
- `git_remote = "origin"`, the repository's only remote;
- `capabilities = ["repository", "publication"]`.

`ci_cd` is left out because the repository has no CI workflow file to name as
`ci_surface`. `protected_refs` and `[release]` are omitted: they are not read by
`ethos publish` for a branch and the defaults apply.

## Risks / Trade-offs

- If the peer declaration were invalid, `ethos status` would report
  `publication_topology_*` gaps before any proof.

## Verification

- `ethos prove --readiness --execute` passes the same nine gates.
- `ethos prove --full --execute` on this lane head proves the change.
- After land, `ethos publish --ref refs/heads/dev --probe-remote` no longer
  reports `publication_peers_missing`.
