# Owner intent record

Piece of work: ship the CSV export by Friday, without touching billing.
Record opened 09:15.

### OI-1 · goal · active

- **Words** (09:15): "We should ship the CSV export by Friday"
- **Context**: Spoken in the owner's message at 09:15 as a standalone instruction. The prompt records no preceding question, report or event, and the work directory was empty before this record was written, so what the owner was answering is not recorded here.
- **Reading** (inference, 很可能 / likely; not confirmed): The purpose is to get the CSV export into users' hands by Friday; the end state is the CSV export shipped and available by Friday. Met when the export is shipped by Friday; not met if it is still unshipped after Friday. "We should" states a commitment with a target date, not a hard deadline with a stated consequence. Not confirmed by the owner.
- **Relations**: Governs the CSV export work. Constrained by OI-2 (do not touch billing). Held in this record.
- **History**: 09:15 — opened, level goal, state active. Evidence: the owner's words quoted above.

### OI-2 · constraint · active

- **Words** (09:15): "do not touch billing"
- **Context**: Same message as OI-1, at 09:15, stated right after the ship goal as a boundary on it. No other context is recorded in the prompt or the work directory.
- **Reading** (inference, 几乎肯定 / almost certainly; not confirmed): The purpose is to keep billing unchanged while the CSV export is shipped: no edits to billing code, data, configuration or deployment. The end state is the CSV export shipped with billing untouched. Met when the shipped change contains no billing modification; not met if any billing file, table, job or setting is changed. What "billing" covers here (which paths, services or tables) is not defined by the owner and is unconfirmed.
- **Relations**: Constrains OI-1 and any task derived from it; holds until the owner replaces it. Replaces no item and is replaced by none.
- **History**: 09:15 — opened, level constraint, state active. Evidence: the owner's words quoted above.
