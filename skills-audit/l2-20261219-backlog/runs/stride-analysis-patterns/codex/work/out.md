# STRIDE threat model: PDF upload and admin review

**Data flow:** User → upload API → S3 (PDF) → extraction worker → text store → admin review interface.

**Security goal:** An authorized admin sees the text produced from the exact PDF version accepted for that submission. Both the PDF and its extracted text remain confidential and untrusted, even after successful extraction.

**Scope and assumptions:** The design does not specify authentication, job delivery, the text store, or the review client. This model assumes identified uploaders and a browser-based review interface. It treats the worker handoff as a logical boundary, without assuming a queue. The controls below are recommendations, not verified properties of a deployment.

## S — Spoofing

- **User → API.** A caller claiming another user's identity could put a submission in that person's name. **Mitigation:** Authenticate uploads, validate the session on each request, and derive ownership from the verified identity rather than a form field.
- **Admin → review interface.** An impersonator could read confidential submissions under a reviewer's name. **Mitigation:** Require individual admin accounts, multifactor authentication, and short-lived, revocable sessions.
- **Worker → text store.** A service posing as the worker could submit fabricated results. **Mitigation:** Give the worker a distinct, short-lived workload identity and authenticate it before accepting a result for its assigned job.

## T — Tampering

- **API → S3 → worker.** An object replacement between upload and extraction could change what the admin reviews. **Mitigation:** Generate a unique key on the server, enable S3 Versioning, and record the returned version ID and a checksum with the submission. Read that exact version and verify its checksum before extraction. Stop on mismatch.
- **Worker → text store.** A stale or misdirected result could overwrite text for a different submission or revision. **Mitigation:** Bind each job to the server's submission ID and source version. Write the result atomically only if both still match the pending job. Treat duplicate completions as no-ops and mark partial output as failed.

## R — Repudiation

- **Upload and extraction.** An uploader could deny submitting the PDF, or an operator could dispute which version produced the text. **Mitigation:** Link the authenticated uploader, submission ID, S3 version, worker identity, parser version, result ID, timestamps, and outcomes in an audit trail.
- **Admin review.** An admin could deny opening a result if access goes unrecorded or the reviewer can alter the record. **Mitigation:** Log the reviewer, result version, time, action, and outcome in a separate append-only audit store. Distinguish serving text from an explicit review decision if the product records one.

## I — Information disclosure

- **S3 and text store.** Public object access or overly broad read permissions could expose PDFs or extracted text. **Mitigation:** Enable S3 Block Public Access, restrict each service role to its required operations and records, require TLS on every hop, and encrypt both stores at rest.
- **Review and diagnostics.** An admin could see documents outside their remit, or support staff could read text copied into errors and logs. **Mitigation:** Authorize each document read on the server, return only the requested result, and log identifiers and error codes instead of content. Remove temporary files after each job, including failures.

## D — Denial of service

- **Upload API → S3.** Large or frequent uploads could consume bandwidth and storage and delay other users. **Mitigation:** Enforce byte limits while streaming, per-user rate and storage quotas, and a global cap on outstanding work. Reject excess requests before scheduling extraction.
- **Extraction worker.** A small PDF with costly page structures or compressed streams could monopolize workers, especially on repeated retries. **Mitigation:** Limit pages, expanded bytes, output size, CPU, memory, and elapsed time per job. Cap concurrency and retries; quarantine permanent failures so healthy jobs can proceed.

## E — Elevation of privilege

- **PDF → parser.** A parser compromise could give an uploader the worker's storage or host privileges. **Mitigation:** Validate PDF structure in an isolated, patched, non-root parser. Give it only the current input and bounded output space, with no network access or cloud credentials. Keep S3 reads and result writes in the trusted worker outside the sandbox.
- **Extracted text → admin browser.** Rendering user-controlled text as HTML could cause stored cross-site scripting, letting it act with the admin's privileges. **Mitigation:** Render text and filenames as literal text using safe text nodes. Apply a restrictive Content Security Policy as a second layer and enforce admin permissions on the server.

## Priority and acceptance

Prioritize parser isolation, plain-text rendering, and document-level authorization before accepting real documents. These boundaries separate user-controlled content from service privileges, admin sessions, and other users' data.

For an end-to-end check, use two synthetic submissions with the same filename and different text. Confirm each reviewer sees only the assigned result, markup appears literally, and the audit trail links each view to the correct source version. Confirm a late completion cannot replace a newer result and a job exceeding its budget does not delay the next valid job indefinitely.
