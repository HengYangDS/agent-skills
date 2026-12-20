# Implementation plan: Export feature

Source: `spec.md` (account data export as CSV; includes tasks, notes, tags; exports over 100 MB delivered by email link; PDF export must not be implemented; acceptance: a user can request an export and download the CSV within 5 minutes).

## Scope

In scope: CSV export containing tasks, notes and tags; size-based delivery (direct download up to 100 MB, email link above 100 MB); the request-to-download flow meeting the 5-minute acceptance criterion.

Out of scope: PDF export. The export format contract is a closed set of one format: CSV.

## Tasks

### T1 — Define the export format contract

**Depends on:** none

**Deliverable:** A written CSV format contract: one section per included entity, with column names, types and the keys that link tasks, notes and tags (for example task–tag and note–tag associations).

**Acceptance criteria:**
- The contract names every exported column for tasks, notes and tags.
- Every column has a type and every relation between the three entities is defined once.
- The format list is closed to CSV.

### T2 — Implement CSV export generation

**Depends on:** T1

**Deliverable:** Code that reads a user's tasks, notes and tags and produces a CSV archive matching the T1 contract.

**Acceptance criteria:**
- A user with tasks, notes and both tagged and untagged items gets all three entity types in the output, with tags linked to their owning items.
- A user with no tasks, no notes or no tags gets a valid CSV (header present, empty body) rather than an error.
- Values containing commas, quotes and newlines round-trip through a standard CSV parser unchanged.
- Output matches the T1 contract column for column.

### T3 — Implement size-based delivery

**Depends on:** T2

**Deliverable:** Delivery branch on the generated archive size: at or below 100 MB, a direct download; above 100 MB, an email containing a link to the archive.

**Acceptance criteria:**
- An archive of exactly 100 MB is delivered by direct download.
- An archive above 100 MB sends an email to the user's verified address with a working download link and does not expose a direct download.
- The linked archive is retrievable after the email is sent (link expiry, if any, is stated in the email).

### T4 — Implement the export request and download flow

**Depends on:** T2, T3

**Deliverable:** The user-facing entry point to request an export, the job that produces it, and both delivery paths from T3 wired end to end.

**Acceptance criteria:**
- A user can request an export and, for a small account, download the CSV within 5 minutes of the request (measured from request timestamp to completed download).
- A user with data over 100 MB receives the email link within 5 minutes of the request, and the link downloads a complete archive.
- A second request while one is in progress does not produce duplicate or interleaved files.
- A failed generation reports failure to the user and leaves no partial archive downloadable.

### T5 — Acceptance verification

**Depends on:** T4

**Deliverable:** An end-to-end verification run against a seeded account covering both delivery paths, with timing recorded.

**Acceptance criteria:**
- The full acceptance criterion (request → CSV download within 5 minutes) is demonstrated for a normal-size account and for an over-100 MB account (email link path).
- Output contains tasks, notes and tags as specified.
- The only export format exposed is CSV.

## Dependency order

T1 → T2 → T3 → T4 → T5 (T3 may start once T2's output shape is stable; T4 needs both T2 and T3).

## Requirements coverage

| Spec requirement | Tasks |
| --- | --- |
| Export includes tasks, notes and tags | T1, T2, T5 |
| Exports over 100 MB delivered by email link | T3, T5 |
| PDF export must not be implemented | Scope (closed CSV-only format contract, T1, T5) |
| Request and download CSV within 5 minutes | T4, T5 |
