# Knowledge notes: Sync 2026-12-18

Source: `notes.md` (`# Sync 2026-12-18`), 5 bullets. All notes below cite that file by line number. Nothing beyond it is added.

**Context / Problem:** Raw Sync notes of 2026-12-18 covering the export job schedule, an archive format idea, an export runtime measurement, archive bucket ownership, and a warehouse decision. The source records no owners, links, or dates beyond the sync date. Freshness: the runtime observation (note 4) and the "this quarter" scope (note 2) should be re-checked before use.

---

## 1. Export job moved to 02:00 UTC

- **Status:** Confirmed decision
- **Type:** evergreen
- **Date:** 2026-12-19 (revision; decided in source dated 2026-12-18)

**TL;DR:** On 2026-12-18 the team decided the export job moves to 02:00 UTC.

### Core Insight / Decision

The Sync of 2026-12-18 confirmed that the export job moves to 02:00 UTC (notes.md:3). The source does not record the previous time, the effective date, or who executed the change.

### Caveats / Unresolved

- Effective date and whether the change was applied are not stated.

**Retrieval cues:** "when does the export run", "export schedule change", "02:00 UTC export", "export cron time"

Source: notes.md:3, Sync 2026-12-18

---

## 2. Warehouse switch ruled out for this quarter

- **Status:** Confirmed decision
- **Type:** evergreen
- **Date:** 2026-12-19 (revision; decided in source dated 2026-12-18)

**TL;DR:** The team will not switch the warehouse this quarter.

### Core Insight / Decision

The Sync of 2026-12-18 decided not to switch the warehouse during the quarter (notes.md:7).

### Caveats / Unresolved

- Which quarter is not named in the source; the note carries the source date only.
- The reason for the decision and the date a switch could be reconsidered are not recorded.
- "This quarter" is drift-prone: recheck with the team once the quarter ends.

**Retrieval cues:** "warehouse migration", "switch warehouse", "warehouse decision this quarter", "data warehouse replatform"

Source: notes.md:7, Sync 2026-12-18

---

## 3. Proposal to try Parquet for the archive

- **Status:** Proposed idea (not a decision)
- **Type:** evergreen
- **Date:** 2026-12-19 (revision; proposed in source dated 2026-12-18)

**TL;DR:** Someone proposed trying Parquet for the archive; no decision was recorded.

### Core Insight / Decision

The Sync of 2026-12-18 listed "try Parquet for the archive" as an idea (notes.md:4). It was not decided.

### Caveats / Unresolved

- No owner, trial scope, success criterion, or decision date is stated.
- Treat as a probe to evaluate, not as the archive format.

**Retrieval cues:** "archive format", "Parquet archive", "archive storage proposal", "try Parquet"

Source: notes.md:4, Sync 2026-12-18

---

## 4. Export takes 40 minutes (observed 2026-12-18)

- **Status:** Observation (point-in-time measurement)
- **Type:** current fact, drift-prone
- **Date:** 2026-12-19 (revision; observed in source dated 2026-12-18)

**TL;DR:** On 2026-12-18 the export took 40 minutes.

### Core Insight / Decision

The Sync of 2026-12-18 recorded that the export takes 40 minutes "today" (notes.md:5).

### Caveats / Unresolved

- "Today" is the sync date, 2026-12-18. This is a snapshot, not a baseline guarantee; re-measure before relying on it.
- Whether it was measured before or after the move to 02:00 UTC (note 1) is not stated.
- No dataset size, environment, or variance is given.

**Retrieval cues:** "export duration", "how long does the export take", "40 minutes export", "export runtime baseline"

Source: notes.md:5, Sync 2026-12-18

---

## 5. Who owns the archive bucket?

- **Status:** Open question
- **Type:** evergreen (resolution tracking)

**TL;DR:** Ownership of the archive bucket was undecided at the 2026-12-18 sync.

### Core Insight / Decision

The Sync of 2026-12-18 left open the question "who owns the archive bucket?" (notes.md:6). No answer was recorded.

### Caveats / Unresolved

- Inference, not in the source: a Parquet trial for the archive (note 3) would likely need this owner; the source does not link the two.
- Owner, bucket name, and by-when are not stated in the source.

**Retrieval cues:** "archive bucket owner", "who owns the archive", "bucket ownership question", "archive storage accountability"

Source: notes.md:6, Sync 2026-12-18
