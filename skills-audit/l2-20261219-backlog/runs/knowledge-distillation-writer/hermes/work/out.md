# Distilled notes — Sync 2026-12-18

Source: `notes.md` ("Sync 2026-12-18"). Every item below traces to one line of that note; the line number is given so each claim can be checked against the original. Types are kept apart: a confirmed decision is not a proposal, an observation is not a decision, and an open question is not settled by any of them.

## Confirmed decisions

### D1 — The export job moves to 02:00 UTC

**What was decided:** The export job's schedule changes to 02:00 UTC.
**Status:** Decided at the 2026-12-18 sync.
**Basis:** `notes.md` line 3 ("Decided: the export job moves to 02:00 UTC.").
**Limits / what this does not say:** The note names no effective date, no reason for the move, no owner, and no rollback. Those are unknown, not implied.
**Retrieval cues:** export job schedule, 02:00 UTC, export timing change.

### D2 — The warehouse will not be switched this quarter

**What was decided:** No warehouse switch in the current quarter.
**Status:** Decided at the 2026-12-18 sync; scoped to "this quarter" only.
**Basis:** `notes.md` line 7 ("Decided: we will not switch the warehouse this quarter.").
**Limits / what this does not say:** It is a deferral, not a rejection of a switch in general; the next quarter is unaddressed. No candidate warehouse, reason, or re-evaluation date is recorded.
**Retrieval cues:** warehouse switch deferred, warehouse migration, this-quarter scope.

## Proposed ideas (not decided)

### I1 — Try Parquet for the archive

**The idea:** Use Parquet as the archive format.
**Status:** Idea only; the note records no decision, owner, trial, or acceptance criterion.
**Basis:** `notes.md` line 4 ("Idea: try Parquet for the archive.").
**Retrieval cues:** Parquet archive, archive file format, Parquet trial.

## Observations (point-in-time, drift-prone)

### O1 — The export took 40 minutes on 2026-12-18

**What was observed:** One run of the export took 40 minutes, measured on the sync day.
**Status:** A single-day observation, not a baseline or a trend. It may change after D1 takes effect.
**Basis:** `notes.md` line 5 ("Observed: the export takes 40 minutes today.").
**Retrieval cues:** export duration, 40 minutes, export performance measurement.
**Freshness trigger:** re-measure after the 02:00 UTC schedule (D1) is live; the note gives no target or threshold.

## Open questions

### Q1 — Who owns the archive bucket?

**The question:** Ownership of the archive bucket is unassigned.
**Status:** Open; the note names no owner and no date for an answer.
**Basis:** `notes.md` line 6 ("Open: who owns the archive bucket?").
**Retrieval cues:** archive bucket owner, bucket ownership, archive responsibility.

## Gaps in the source

- No reasons, owners, dates, or acceptance criteria accompany any item except where quoted above.
- The relation between the archive idea (I1) and the archive bucket question (Q1) is not stated in the source.
- No disagreement or counterargument is recorded in the source.
