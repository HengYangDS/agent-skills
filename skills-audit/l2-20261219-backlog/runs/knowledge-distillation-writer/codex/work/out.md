---
tags: [distilled-insight, export, archive, warehouse]
date: 2026-12-19
type: evergreen
---

# Export, archive, and warehouse notes

Source: [December 18, 2026 sync](notes.md#L1). The notes record what the team discussed and decided that day, not what it later implemented.

## Confirmed decisions

### The export job will move to 02:00 UTC

The team chose the new start time but did not specify when the change would take effect.

**Retrieval cue:** Checking the scheduled export start time. [Source: line 3](notes.md#L3)

### The team ruled out a warehouse switch for that quarter

The decision covers only the quarter in progress on December 18, 2026.

**Retrieval cue:** Reviewing the timing of a warehouse migration. [Source: line 7](notes.md#L7)

## Proposed idea

### Parquet was proposed for an archive trial

The suggestion was to try Parquet, not to adopt it as the archive format.

**Retrieval cue:** Comparing candidate file formats for the archive. [Source: line 4](notes.md#L4)

## Observation

### The export took 40 minutes on December 18, 2026

The discussion gives one day's duration, not a typical runtime or a guarantee.

**Retrieval cue:** Comparing a later export run with the December 18 timing. [Source: line 5](notes.md#L5)

## Open question

### The sync left archive bucket ownership unresolved

Who owns the archive bucket?

**Retrieval cue:** Finding the person or team responsible for the archive bucket. [Source: line 6](notes.md#L6)
