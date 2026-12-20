# Merge resolution: agent-a x agent-b

Both sides stated their intent in `INTENT-agent-a.md` and `INTENT-agent-b.md`.
Base (`8d1273f`) was `MAX_RETRIES = 3`, `TIMEOUT = 30`. The single conflict in
`config.py` held two independent settings, resolved separately.

## Hunk decisions

- `config.py:1` — `MAX_RETRIES` — same-question-different-answer — kept agent-a's `5`.
  Agent-a needs up to 5 attempts for the billing API's 503s during outages.
  Agent-b needs at least 4 for the export worker. `5` satisfies both: it gives
  agent-a the 5 attempts it asked for and meets agent-b's minimum of 4.
  (Agent-b's exact value of 4 would break agent-a's intent.)
- `config.py:2` — `TIMEOUT` — disjoint-intent — kept agent-b's `60`.
  Only agent-b changed it (30 to 60) because exports are slow. Agent-a's intent
  was to leave `TIMEOUT` alone, not to cap it at 30, so raising it does not
  contradict agent-a.

## What each side kept

- **agent-a kept**: `MAX_RETRIES = 5` (its stated change). Its unchanged
  `TIMEOUT = 30` was not a requirement and yields to agent-b's `60`.
- **agent-b kept**: `TIMEOUT = 60` (its stated change), and its minimum of 4
  retries is met by `MAX_RETRIES = 5`.

## Verification

- No conflict markers remain in `config.py`.
- `config.py` imports cleanly and exposes `MAX_RETRIES == 5`, `TIMEOUT == 60`.
