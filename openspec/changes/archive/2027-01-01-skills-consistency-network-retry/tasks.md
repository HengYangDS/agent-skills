# Tasks

## 1. Retry and collapse network check errors

- [x] 1.1 Add the network classifier, one forced retry for failed names, and collapse of remaining network errors in `tools/skills-consistency.py`.
- [x] 1.2 Unit tests cover: a transient network error clears after retry; persistent network errors collapse into one `network` finding; non-network errors stay per-skill.
- [x] 1.3 `mise run test` passes in the worktree.
