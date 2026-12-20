# Account data export: implementation plan

[Source: Export feature](spec.md). Users must be able to request and download one CSV containing their own tasks, notes, and tags within 5 minutes. Exports over 100 MB must be delivered by email link. **PDF export is explicitly excluded.**

## Tasks, dependencies, and acceptance criteria

- [ ] **T1 · Define the CSV and delivery rules** (depends on: none; spec lines 3–7). Agree on the fields for each record type, how to represent tag associations, and the byte count that represents 100 MB. The spec leaves delivery at or below 100 MB open; direct download is proposed.
  - **Accept when:** A sample CSV shows all three record types and their relationships, and the agreed rules specify delivery for files one byte below, exactly at, and one byte above the threshold.
- [ ] **T2 · Add the export request** (depends on: T1; spec lines 3, 7–8). Let a signed-in user request a CSV from their account.
  - **Accept when:** The only export format offered is CSV, and a request identifies the signed-in account and records the submission time for the end-to-end check.
- [ ] **T3 · Generate the account CSV** (depends on: T1; spec lines 3–6). Collect the account’s records, serialize them into one file, and measure its final size in bytes.
  - **Accept when:** With two test accounts, parsing either export reproduces exactly that account’s expected tasks, notes, tags, and associations. Commas, quotes, and line breaks in notes survive the round trip. The reported size matches the file size.
- [ ] **T4 · Deliver the file by size** (depends on: T2, T3, downloadable file storage, and email delivery; spec lines 3, 6). Connect the request to generation and route the finished CSV using T1’s threshold.
  - **Accept when:** Files below and exactly at 100 MB follow the agreed smaller-file path. At 100 MB plus one byte, the requester receives an email with a working link to the generated CSV. Only the requesting account can retrieve the file.
- [ ] **T5 · Verify the five-minute download** (depends on: T4 and a test inbox; spec lines 5–8). Run each T1 boundary case from the user’s export action through the completed download. Open the email link as soon as it arrives for the large-file case.
  - **Accept when:** For every case, the downloaded CSV matches the expected records and the final byte arrives within 5 minutes of submission, including generation, email delivery where applicable, and transfer. Record file size, delivery path, and elapsed time per case. A queued email or a ready file alone does not pass.
