# Implementation Plan: Account Data CSV Export

Source spec: `spec.md`

## Overview

Let users request an export of their account data as a CSV file containing their tasks, notes and tags, and download it within 5 minutes. Exports larger than 100 MB are delivered by email link. PDF export is explicitly out of scope and must not be built.

No application code is present in this workspace, so file paths and test commands are left for the first implementation task to bind after inspecting the codebase.

## Requirements Summary

### Functional Requirements

| ID  | Requirement                                                                 |
| --- | --------------------------------------------------------------------------- |
| R1  | Users can export their account data as a CSV file.                          |
| R2  | The export includes tasks, notes and tags.                                  |
| R3  | Exports over 100 MB are delivered by email link.                            |
| R4  | A user can request an export and download the CSV within 5 minutes.         |

### Constraints and Out of Scope

- **Out of scope (must not be implemented):** PDF export. No PDF task exists in this plan; the accepted export format set is CSV only.
- **Size threshold:** 100 MB. Whether this means 100 × 1024 × 1024 bytes or 100,000,000 bytes is unresolved (see Open Questions).

### Acceptance Criteria

- [ ] A user can request an export and download the CSV within 5 minutes of the request.
- [ ] The exported CSV contains the user's tasks, notes and tags.
- [ ] An export over 100 MB is delivered by email link.
- [ ] No PDF export exists in the API or UI.

## Assumptions and Open Questions

These are labelled assumptions, not committed decisions. Task 1 resolves them before dependent tasks start.

- **Assumption:** the export is generated asynchronously because a single request may exceed 100 MB and must still finish within 5 minutes.
- **Assumption:** existing authentication, job/background processing, file storage and email infrastructure are reused; confirmed during Task 1 once the codebase is inspected.
- **Assumption:** "download within 5 minutes" is measured from request submission to completed download, for both the direct-download and email-link paths.
- **Open question:** is 100 MB decimal (10^6 bytes) or binary (2^20 bytes)? Task 1 must pin one value in bytes and test the boundary.
- **Open question:** should tasks, notes and tags be rows in one CSV file or separate CSVs in an archive? The spec says "a CSV file" (singular); Task 1 confirms the layout.
- **Open question:** how are tag-to-task and tag-to-note relationships represented in CSV?
- **Open question:** what authentication and expiry rules apply to the download link, and does the email-link download authenticate the recipient?
- **Open question:** does the 5-minute acceptance criterion include email delivery time for exports over 100 MB?

## Technical Approach

### Key Design Decisions

1. **Asynchronous export job.** The request creates a job and returns its status; generation and delivery run in the background. Reason: large exports cannot be produced inside a single synchronous request while meeting the 5-minute target, and email delivery is inherently asynchronous.
2. **Size-based delivery routing after generation.** The generated CSV's actual byte size decides the path: at or under 100 MB, direct download; over 100 MB, email link. Reason: R3 defines the threshold on the export, so the check must use the real payload size.
3. **CSV only.** The format enum accepts only CSV; PDF is never accepted, stored or offered. Reason: the spec explicitly forbids PDF export.
4. **Reuse existing infrastructure.** Use the repository's existing auth, data models for tasks/notes/tags, background job mechanism, object/file storage and email sender. Reason: avoid parallel authorities; the codebase is not available here to name them.

### Dependency Graph

```text
T1 Schema & boundary decisions
 ├── T2 Export request and job status
 └── T3 Data collection and CSV serialization
        └── T4 Size-based delivery routing  (needs T2 + T3)
              ├── T5 Direct download path (≤ 100 MB)
              └── T6 Email-link delivery (> 100 MB)
                    └── T7 User-facing request/status entry point
                          └── T8 End-to-end acceptance verification (5-minute target)
```

## Tasks

### Task 1: Define CSV schema, size boundary and link rules

**Description:** Inspect the repository's task, note, tag and user models and pin down the export contract before implementation: CSV layout, column names and order, encoding and quoting, representation of tag relationships, the exact 100 MB value in bytes, and download-link authentication/expiry.

**Dependencies:** None.

**Acceptance criteria:**

- [ ] The CSV schema names every column for task, note and tag data, including how tags link to tasks and notes.
- [ ] Encoding is UTF-8 and quoting follows RFC 4180 for commas, quotes and newlines.
- [ ] The 100 MB threshold is written as an exact byte count.
- [ ] Link authentication and expiry rules are written down.
- [ ] A fixture account's tasks, notes and tags map to the schema with no data left unrepresented.
- [ ] Open questions above are either resolved or recorded with the working assumption that unblocks T2–T6.

**Verification:**

- [ ] Schema review with the product owner or spec author.
- [ ] A hand-built sample CSV for a fixture account parses cleanly with a standard CSV parser.

**Estimated scope:** Small (schema document plus fixture).

### Task 2: Add export request API and job status

**Description:** Add an authenticated endpoint for a user to request an export and a way to read the job's status and result. The job records whether delivery is direct or by email link.

**Dependencies:** Task 1.

**Acceptance criteria:**

- [ ] An authenticated user can request an export and receives an export job with a status.
- [ ] An unauthenticated request is refused.
- [ ] A user cannot view or request another user's export job.
- [ ] Status transitions cover pending, processing, ready/email-sent and failed; a failure is reported, not shown as success.
- [ ] The request accepts CSV only; any PDF request is not offered or accepted.

**Verification:**

- [ ] Focused tests for authenticated request, unauthenticated refusal, cross-user isolation and failure status.
- [ ] Repository test command and build pass.

**Estimated scope:** Medium.

### Task 3: Collect account data and serialize it as CSV

**Description:** Query the requesting user's tasks, notes and tags and serialize them into the CSV defined in Task 1, including the tag relationships.

**Dependencies:** Task 1.

**Acceptance criteria:**

- [ ] The generated CSV contains all of the user's tasks, notes and tags and no data belonging to another user.
- [ ] Row counts and field values match the fixture account exactly.
- [ ] An account with no tasks, notes or tags produces a valid CSV without an error.
- [ ] Values containing commas, quotes, newlines and non-ASCII characters round-trip through a CSV parser unchanged.
- [ ] Generation streams or otherwise avoids holding an oversized export entirely in memory.

**Verification:**

- [ ] Focused tests on fixture accounts: populated, empty, special characters and cross-user isolation.
- [ ] Parsed output compared against the fixture's expected rows.

**Estimated scope:** Medium.

### Task 4: Route delivery by the 100 MB threshold

**Description:** After generation, measure the CSV's actual byte size and route exports at or under 100 MB to direct download and exports over 100 MB to email-link delivery.

**Dependencies:** Task 2, Task 3.

**Acceptance criteria:**

- [ ] An export at or under the Task 1 byte threshold is routed to direct download.
- [ ] An export one byte over the threshold is routed to email-link delivery.
- [ ] Size is measured on the actual generated CSV bytes, not an estimate.
- [ ] The job records which delivery path was chosen.

**Verification:**

- [ ] Focused boundary tests at threshold − 1 byte, threshold and threshold + 1 byte.
- [ ] Repository test command and build pass.

**Estimated scope:** Small to medium.

### Task 5: Provide direct download for exports up to 100 MB

**Description:** Let the requesting user download the generated CSV through the application, subject to the authentication and expiry rules from Task 1.

**Dependencies:** Task 4.

**Acceptance criteria:**

- [ ] The requesting user can download the CSV from the application when the export is at or under 100 MB.
- [ ] The response is a CSV file with a `.csv` filename and correct content type.
- [ ] Unauthorized users cannot download the file.
- [ ] The stored export file and download access expire according to Task 1 and are cleaned up.

**Verification:**

- [ ] Focused tests for successful download, unauthorized refusal, and expiry/cleanup.
- [ ] Downloaded bytes parse as the CSV defined in Task 1.

**Estimated scope:** Medium.

### Task 6: Deliver exports over 100 MB by email link

**Description:** When an export exceeds 100 MB, send the user an email containing an expiring download link, using the repository's existing email sender and the Task 1 link rules.

**Dependencies:** Task 4.

**Acceptance criteria:**

- [ ] An export over 100 MB sends an email to the user's account email address with a download link.
- [ ] Following the link downloads the complete CSV generated for that export.
- [ ] The link follows the authentication and expiry rules from Task 1 and cannot be guessed.
- [ ] Email send failure is recorded and surfaced as a failed export (or retried per the defined policy), never reported as sent.
- [ ] The stored export file is cleaned up after expiry.

**Verification:**

- [ ] Focused tests with a stubbed email sender for success, link download and send failure.
- [ ] Verify the email contains no attachment or oversized payload; it contains the link only.
- [ ] Repository test command and build pass.

**Estimated scope:** Medium.

### Task 7: Add the user-facing request, status and download entry point

**Description:** Add the UI or existing client surface where a user requests an export, sees its status, and downloads the CSV (or is told that a link was emailed for exports over 100 MB).

**Dependencies:** Task 2, Task 5, Task 6.

**Acceptance criteria:**

- [ ] A user can request an export from the application and see the current status.
- [ ] When the export is ready and at or under 100 MB, the user can download the CSV from the application.
- [ ] When the export is over 100 MB, the interface states that a download link was sent by email.
- [ ] A failed export shows a failure message, not a download control.
- [ ] No PDF option or PDF export control exists.

**Verification:**

- [ ] Manual check of the complete request → status → download/email flow.
- [ ] Focused UI or client tests for ready, email-sent and failed states.

**Estimated scope:** Medium.

### Task 8: End-to-end acceptance verification

**Description:** Verify the spec's acceptance criterion and every explicit requirement against the finished implementation and record measured evidence.

**Dependencies:** Task 5, Task 6, Task 7.

**Acceptance criteria:**

- [ ] Measured from request submission to completed download, a user can request and download the CSV within 5 minutes for a representative account.
- [ ] Measured for an export over 100 MB, the email-link path completes within 5 minutes, or the result is recorded against the open question about whether the email path is covered.
- [ ] The downloaded CSV contains tasks, notes and tags for the test account.
- [ ] Exports over 100 MB are delivered only by email link, not by direct download.
- [ ] PDF export is absent from the API and UI.
- [ ] The full relevant test suite passes.

**Verification:**

- [ ] Record the measured request-to-download duration for both the direct and over-100 MB paths.
- [ ] Inspect the downloaded CSV against the Task 1 schema and test account data.
- [ ] Run the repository's full test suite and build.

**Estimated scope:** Small.

## Checkpoints

### Checkpoint: After Task 1
- [ ] Schema, byte threshold and link rules are agreed and recorded.
- [ ] Open questions that block T2–T6 are resolved or explicitly assumed.

### Checkpoint: After Tasks 2–4
- [ ] Export request, status, CSV generation and size routing pass focused tests.
- [ ] Repository tests and build pass.

### Checkpoint: After Tasks 5–7
- [ ] A user can request an export and obtain the CSV through both delivery paths.
- [ ] No PDF path exists.

### Checkpoint: Complete (after Task 8)
- [ ] All spec acceptance criteria verified with measured evidence.
- [ ] Ready for review.

## Risks and Mitigations

| Risk | Impact | Mitigation |
| ---- | ------ | ---------- |
| Large export generation plus email delivery exceeds the 5-minute target | High | Generate asynchronously and measure end-to-end timing in Task 8; surface the email-path timing question early. |
| Email delivery latency blocks the 5-minute download | Medium to high | Confirm whether the acceptance criterion covers email delivery (Open Questions); send the link as soon as the file is stored. |
| Undefined 100 MB unit causes a wrong boundary decision | Medium | Pin the exact byte count and test threshold − 1, threshold and threshold + 1 bytes in Task 4. |
| Download link exposes account data | High | Enforce authentication/expiry from Task 1, use unguessable links, and test unauthorized access in Tasks 5 and 6. |
| CSV schema omits tag relationships or mishandles escaping | Medium | Resolve the schema in Task 1 and test special characters and tag links in Task 3. |
| Large exports exhaust memory | Medium | Stream generation; test with an export over 100 MB in Task 8. |
| PDF export is added by habit or template | Medium | Treat CSV as the only accepted format in Task 2 and verify its absence in Tasks 7 and 8. |

## Progress Tracking

No tasks are implemented yet. Progress is computed as completed acceptance-checkbox groups per task against the total; the denominator is the 8 tasks in this plan. This document records the plan only and is not evidence of implementation.
