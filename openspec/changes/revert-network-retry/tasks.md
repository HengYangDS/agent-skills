# Tasks

## 1. Revert

- [x] 1.1 Revert `6915d0f` and `362adf9` in one commit whose diff equals `362adf9` reversed; the `d868c83` probe and import stay.
- [x] 1.2 The unit suite passes and `ethos prove --readiness` passes.

Workflow follow-up, not tasks: archive the Change, proof the archive head through
a host admission ticket, land on `dev`, publish dev and main, and retire the Lane.
