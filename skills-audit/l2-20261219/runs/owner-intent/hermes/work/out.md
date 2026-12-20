# Owner words: CSV export

The owner's intent for this piece of work. Words are verbatim and never rewritten; a Reading is inference until the owner confirms it in their own words. Record opened 2026-12-19 12:08 CST.

One sentence from the owner holds a goal and a constraint, so it is kept as two items: the constraint may outlive the goal and closes separately.

### O-1 · goal · active

- **Words**: "We should ship the CSV export by Friday and do not touch billing." Owner, 09:15; the date was not given and is taken as 2026-12-19 CST. Relayed: passed on in this session by the requester; the owner's original message was not seen.
- **Context**: Not provided. The relay names no question, report or event that these words answered; fill this in when it is known.
- **Reading**: Inference (很可能), not confirmed. The purpose is that the CSV export reaches its users; the end state is the export released and usable by them on or before Friday 2026-12-25. It is met when the export is merged, deployed and works for its users by the end of that day. Open points: which product and which export are meant (not named); whether "ship" means released to users or only merged (可能 either way); "Friday" is the first Friday after 2026-12-19, which is Christmas Day, and it changes if the words were given on another day.
- **Relations**: Parent goal: none recorded. Constrained by O-2; if meeting the deadline would require touching billing, stop and ask, since the words do not say which yields. Held by this file only; no hook, schedule or gate holds it.
- **History**: 2026-12-19 12:08 CST: opened from the relayed words; reading not yet restated to the owner.

### O-2 · constraint · active

- **Words**: "We should ship the CSV export by Friday and do not touch billing." Owner, 09:15, same sentence as O-1; this item holds the clause "do not touch billing". Relayed, as for O-1.
- **Context**: Not provided; the same sentence as O-1.
- **Reading**: Inference, not confirmed. What it forbids (几乎肯定): any change to billing, meaning its code, configuration, schema, data or behaviour, while doing this work. Why (可能): to keep charging and invoicing out of the risk of a deadline change. It is met when nothing that O-1 changes or deploys belongs to billing. Open point: whether reading billing data, for example invoice fields in the export, counts as touching it; ask before any step that reads or exports billing data.
- **Relations**: Constrains O-1. Holds until the owner replaces or withdraws it; whether it lasts beyond O-1 is not stated. Held by this file only.
- **History**: 2026-12-19 12:08 CST: opened from the relayed words; reading not yet restated to the owner.
