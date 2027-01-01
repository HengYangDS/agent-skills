## Context

The accepted head `94a2f04` sits on `d868c83`, `6915d0f` and `362adf9`. The
last two carry no proof taken through the host admission queue. ETHOS refuses
`lane restore-accepted` on this head (`accepted_head_already_attested`), so the
accepted history is wound back by a forward revert commit.

## Goals / Non-Goals

**Goals:**

- Undo `362adf9` and `6915d0f` in one commit on `94a2f04`.
- Keep the `d868c83` probe and import unchanged.

**Non-Goals:**

- Restoring the reverted content: a following change does that.
- Touching the pin, the ledger or the L2 batch of `d868c83`.

## Decisions

- Reverting `6915d0f` first restores the active change folder, then reverting
  `362adf9` removes it; the pair yields one commit whose tree is `94a2f04`
  without `362adf9`.
- The revert is proved through a host admission ticket.

## Risks / Trade-offs

- Between this landing and the following restore, `tools/skills-consistency.py`
  has neither the retry nor the `network` finding; the probe still stops the
  upstream check when `github.com` is unreachable.
