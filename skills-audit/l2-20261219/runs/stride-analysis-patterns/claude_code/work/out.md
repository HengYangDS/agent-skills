# Threat Model: PDF Upload and Text Extraction

## 1. Scope and assumptions

The design under review: a user uploads a PDF to an API, the API stores the file in S3, a worker extracts the text and saves it, and an admin reviews the extracted text.

The design does not name the authentication method, what starts the worker, where the text is saved, or how the admin reviews it. This model assumes:

- Users and admins authenticate to the API with bearer tokens (for example OIDC or JWT).
- An S3 event or a queue message that names the object starts the worker.
- The worker saves the extracted text to a database (the text store) that the admin interface reads.
- The admin reviews the text in a web interface that renders it in a browser.

Where an assumption does not hold, revisit the threats that depend on it. Impact and likelihood scores are judgments for the design as described, not measurements; rescore them once the real stack is known.

## 2. Data flow and trust boundaries

```text
          TB1                     TB2
[User] --HTTPS--> [Upload API] --PutObject--> [S3 bucket]
                                                   |
                                                   | TB3: event or queue message
                                                   v
                                               [Worker]   parses untrusted PDF bytes
                                                   |
                                                   | TB4: writes extracted text
                                                   v
[Admin] --HTTPS--> [Admin review UI/API] <--- [Text store]
          TB5                 TB6: extracted text rendered in the admin's browser
```

| Boundary | Crossing                    | Why it matters                                                              |
| -------- | --------------------------- | --------------------------------------------------------------------------- |
| TB1      | Internet to Upload API      | Every request and every file byte is attacker-controlled.                   |
| TB2      | Upload API to S3            | The API holds write credentials; the content it writes is still untrusted.  |
| TB3      | S3 or queue to Worker       | The worker parses attacker-controlled bytes. This is the riskiest boundary. |
| TB4      | Worker to text store        | The saved text is derived from untrusted input.                             |
| TB5      | Admin network to Admin UI   | Privileged users enter here.                                                |
| TB6      | Text store to admin browser | Untrusted text is displayed inside a privileged session.                    |

### Assets

| Asset                              | Sensitivity | Description                                             |
| ---------------------------------- | ----------- | ------------------------------------------------------- |
| Uploaded PDFs                      | High        | May contain personal or confidential documents.         |
| Extracted text                     | High        | The same content in searchable form.                    |
| Review decisions                   | Medium      | Admin approvals, rejections and edits.                  |
| User and admin sessions and tokens | High        | Grant access to documents and to review actions.        |
| API and worker cloud credentials   | High        | IAM roles that can read and write the bucket and store. |
| Audit logs                         | Medium      | Evidence of who uploaded, processed and reviewed what.  |

## 3. STRIDE analysis

Impact and likelihood run from 1 (low) to 4 (critical). Risk is impact × likelihood: 12 or more is Critical, 6 to 11 High, 3 to 5 Medium, below 3 Low.

### 3.1 Spoofing

| ID  | Threat                                                                                                                | Element           | Impact | Likelihood | Risk |
| --- | --------------------------------------------------------------------------------------------------------------------- | ----------------- | ------ | ---------- | ---- |
| S1  | An attacker uploads or reads files as another user with a stolen, replayed or forged token.                           | Upload API        | 3      | 2          | 6    |
| S2  | An attacker takes over an admin account (phishing, password reuse) and reads or approves any document.                | Admin UI          | 4      | 2          | 8    |
| S3  | A forged event or queue message, or a direct write to the text store, passes off foreign text as the worker's output. | Queue, text store | 3      | 1          | 3    |

**Mitigations:**

- S1: Validate signature, issuer, audience and expiry of the token on every request; use short-lived access tokens; take the uploader's identity from the validated token, never from a request field.
- S2: Require phishing-resistant MFA (WebAuthn) for admins through SSO; expose the admin interface only behind a VPN or identity-aware proxy; keep admin sessions short.
- S3: Only the worker's role may consume the queue and write to the text store; restrict the queue's resource policy to the bucket's event source; the worker reads the object from S3 by key and version and trusts nothing else in the message.

### 3.2 Tampering

| ID  | Threat                                                                                                                      | Element      | Impact | Likelihood | Risk |
| --- | --------------------------------------------------------------------------------------------------------------------------- | ------------ | ------ | ---------- | ---- |
| T1  | A non-PDF or polyglot file is uploaded with a PDF name or content type.                                                     | Upload API   | 2      | 3          | 6    |
| T2  | A user overwrites another user's object, or an earlier version, because keys are predictable or an upload URL is too broad. | S3           | 3      | 2          | 6    |
| T3  | The object is replaced between upload and extraction, so the reviewed text does not come from the file that was checked.    | S3 to worker | 3      | 1          | 3    |
| T4  | Extracted text or its review status is altered in the store before or after review.                                         | Text store   | 3      | 1          | 3    |
| T5  | Traffic between any two components is modified in transit.                                                                  | All flows    | 3      | 1          | 3    |

**Mitigations:**

- T1: Check the magic bytes (`%PDF-`) and size on the server and ignore the client's content type; reject malformed or encrypted PDFs before they reach the queue.
- T2: Generate random object keys (UUIDs) on the server under a per-user prefix; if clients upload directly, issue a presigned POST policy scoped to one key, with a `content-length-range` condition and an expiry of minutes; enable bucket versioning and the "bucket owner enforced" object-ownership setting.
- T3: Record the object's version ID and SHA-256 at upload; the worker fetches exactly that version, verifies the hash, and stores both with the extracted text.
- T4: Only the worker's role writes extracted text; admin edits are saved as new revisions, never overwrites; store a hash of each revision with the record.
- T5: Use TLS 1.2 or later on every flow; add a bucket policy that denies requests where `aws:SecureTransport` is false.

### 3.3 Repudiation

| ID  | Threat                                                                                           | Element    | Impact | Likelihood | Risk |
| --- | ------------------------------------------------------------------------------------------------ | ---------- | ------ | ---------- | ---- |
| R1  | A user denies uploading a file, for example abusive or illegal content.                          | Upload API | 3      | 2          | 6    |
| R2  | An admin denies approving, rejecting or editing extracted text.                                  | Admin UI   | 3      | 2          | 6    |
| R3  | Nothing links a piece of extracted text to the file version and the worker run that produced it. | Worker     | 2      | 2          | 4    |
| R4  | Someone with log access deletes or edits the entries that record their own actions.              | Audit logs | 3      | 1          | 3    |

**Mitigations:**

- R1: For each upload, log the authenticated user ID, time, source IP, object key, version ID, SHA-256 and size; turn on CloudTrail data events (or S3 server access logs) for the bucket.
- R2: Keep an append-only review log: admin ID, action, hash of the text before and after, time and reason.
- R3: Store the object version, file hash, job ID and parser version with every extraction result.
- R4: Ship logs to a separate account or to write-once storage (S3 Object Lock, CloudTrail log file validation) that no logged actor can delete; keep clocks synchronized with NTP.

### 3.4 Information disclosure

| ID  | Threat                                                                                                                                                                            | Element     | Impact | Likelihood | Risk |
| --- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------- | ------ | ---------- | ---- |
| I1  | The bucket is made public, or long-lived presigned download URLs leak through logs, referrers or sharing.                                                                         | S3          | 4      | 2          | 8    |
| I2  | Insecure direct object reference: a user fetches another user's file or extracted text by changing an ID.                                                                         | Upload API  | 3      | 3          | 9    |
| I3  | Document content leaks through application logs, error messages, crash dumps or worker temporary files.                                                                           | API, worker | 3      | 2          | 6    |
| I4  | A crafted PDF makes the parser fetch external resources (remote URLs, XML external entities in XFA forms) and reach internal services such as the cloud metadata endpoint (SSRF). | Worker      | 4      | 2          | 8    |
| I5  | Admins can see more documents or fields than their review work needs.                                                                                                             | Admin UI    | 2      | 2          | 4    |

**Mitigations:**

- I1: Turn on S3 Block Public Access at account and bucket level; limit the bucket policy to the API and worker roles; encrypt with SSE-KMS under a key policy limited to the same roles; give presigned download URLs an expiry of minutes and keep them out of logs.
- I2: Authorize every read on the server by checking the record's owner against the token's subject; random, non-sequential IDs are defence in depth, not the control.
- I3: Never log file contents or extracted text; return generic errors to clients; process in memory or in a per-job encrypted scratch directory deleted when the job ends; encrypt the text store at rest.
- I4: Give the worker no outbound network access beyond S3 and the text store (VPC endpoints, egress denied by default); configure the parser not to resolve external references; require IMDSv2.
- I5: Scope admin access to assigned review items; mask personal fields the review does not need; log every admin view.

### 3.5 Denial of service

| ID  | Threat                                                                                                         | Element        | Impact | Likelihood | Risk |
| --- | -------------------------------------------------------------------------------------------------------------- | -------------- | ------ | ---------- | ---- |
| D1  | An upload flood or very large files exhaust API capacity and run up storage cost.                              | Upload API, S3 | 2      | 3          | 6    |
| D2  | A pathological PDF (decompression bomb, deeply nested objects, huge page count) exhausts worker CPU or memory. | Worker         | 3      | 3          | 9    |
| D3  | A PDF that always crashes the worker is retried forever and blocks the queue (poison message).                 | Queue, worker  | 3      | 2          | 6    |
| D4  | Junk uploads flood the admin review queue so that real items wait.                                             | Admin review   | 2      | 2          | 4    |

**Mitigations:**

- D1: Rate-limit and set quotas per user and per IP; enforce a maximum file size at the gateway and in the upload policy; put a WAF in front of the API; add an S3 lifecycle rule that deletes rejected or abandoned uploads.
- D2: Run each extraction in its own process or container with CPU, memory and wall-clock limits; cap page count and decompressed size; autoscale workers up to a fixed ceiling.
- D3: Bound retries, send failures to a dead-letter queue and alert on it; make processing idempotent, keyed by object version.
- D4: Apply per-user upload quotas; keep empty or failed extractions out of the review queue; order the queue by age and uploader trust.

### 3.6 Elevation of privilege

| ID  | Threat                                                                                                                                        | Element     | Impact | Likelihood | Risk |
| --- | --------------------------------------------------------------------------------------------------------------------------------------------- | ----------- | ------ | ---------- | ---- |
| E1  | A parser vulnerability (memory corruption in the PDF library) gives code execution in the worker, and with it the worker's cloud credentials. | Worker      | 4      | 2          | 8    |
| E2  | Extracted text containing HTML or JavaScript runs in the admin's browser (stored XSS) and hijacks the admin session.                          | Admin UI    | 4      | 3          | 12   |
| E3  | A regular user calls admin review endpoints because the role check is missing or only done in the client.                                     | Admin API   | 4      | 2          | 8    |
| E4  | Over-broad IAM roles let a compromised API or worker read, write or delete everything.                                                        | API, worker | 4      | 2          | 8    |
| E5  | A user sets privileged fields such as status or owner in the upload request (mass assignment).                                                | Upload API  | 3      | 2          | 6    |

**Mitigations:**

- E1: Sandbox the parser: one job per container or microVM (for example gVisor or Firecracker), non-root, read-only filesystem, seccomp profile, no network; pin the PDF library and patch it promptly.
- E2: Treat extracted text as untrusted: render it as text with contextual output encoding, never as HTML; serve the admin interface from its own origin with a strict Content Security Policy; set session cookies `HttpOnly`, `Secure` and `SameSite`.
- E3: Check the admin role on the server for every admin endpoint, deny by default, and keep admin routes behind their own authorization middleware; add a test that a user token receives 403.
- E4: Grant least privilege: the API role may only `s3:PutObject` on the upload prefix; the worker role may only `s3:GetObject` and `s3:GetObjectVersion` on that prefix and write to the text store; no role gets `s3:DeleteObject` unless a flow needs it; no role is shared.
- E5: Accept only an explicit allowlist of request fields; set owner and status on the server.

## 4. Prioritized risks

| Rank | Threat                                  | Risk | Level    |
| ---- | --------------------------------------- | ---- | -------- |
| 1    | E2 Stored XSS in the admin interface    | 12   | Critical |
| 2    | I2 Access to other users' files or text | 9    | High     |
| 3    | D2 Pathological PDF exhausts the worker | 9    | High     |
| 4    | E1 Parser code execution in the worker  | 8    | High     |
| 5    | I4 SSRF from the parser                 | 8    | High     |
| 6    | S2 Admin account takeover               | 8    | High     |
| 7    | I1 Bucket or presigned URL exposure     | 8    | High     |
| 8    | E3 Missing server-side admin role check | 8    | High     |
| 9    | E4 Over-broad IAM roles                 | 8    | High     |

Two places concentrate the risk. The worker is where untrusted bytes are parsed: E1, I4, D2 and D3 share one control, an isolated, resource-limited sandbox with no network. The admin interface is where untrusted text meets the most privileged session: E2 and S2 together would let one uploaded file take over review.

## 5. Recommended order

1. Render extracted text as text and add a strict CSP to the admin interface (E2).
2. Enforce ownership and role checks on the server for every endpoint, with a field allowlist (I2, E3, E5).
3. Sandbox the worker: no network, CPU, memory and time limits, patched parser, dead-letter queue (E1, I4, D2, D3).
4. Lock down the bucket and the IAM roles: block public access, KMS, scoped keys and policies (I1, E4, T2).
5. Require phishing-resistant MFA for admins (S2).
6. Then add audit logging, hash and version binding, and quotas (R1 to R4, T3, D1, D4).

If admins also open the original PDFs, the PDF becomes an attack on the admin's own PDF reader; that flow is not in the design above and would need its own analysis.
