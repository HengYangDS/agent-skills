# STRIDE Threat Model: PDF Upload and Text Extraction

## System overview

- **Components**: client, upload API, S3 bucket, extraction worker, extracted-text store, admin review UI.
- **Flow**: user -> API (PDF + auth token) -> S3 (object) -> worker (reads PDF, extracts text) -> text store -> admin (reads extracted text).
- **Trust boundaries**: internet -> API; API/worker -> S3 and text store; user zone -> admin zone.
- **Assets**: uploaded PDFs (may hold PII or confidential data), extracted text, object keys and URLs, credentials and signing keys, admin session.

## Spoofing

| ID | Threat | Mitigation |
|----|--------|------------|
| S1 | Attacker uploads without valid credentials or forges another user's token | Strong auth on the API (short-lived signed tokens, server-side identity from the token); reject unsigned/expired tokens; no client-supplied user ID trusted as identity |
| S2 | Attacker forges presigned S3 URLs or the worker->S3 role | Presigned URLs short-lived, scoped to one object and one method; no static keys; IAM role per service (API write-only prefix, worker read-only prefix) |
| S3 | Someone impersonates the admin on the review UI | Admin login with MFA; separate admin auth boundary; session tokens via HttpOnly/Secure/SameSite cookies; CSRF protection |
| S4 | Recipient of extracted text is spoofed (worker sends text to a fake downstream) | Authenticated, mutually verified internal channels (mTLS or signed messages); fixed allowlisted destination |

## Tampering

| ID | Threat | Mitigation |
|----|--------|------------|
| T1 | PDF modified in transit between client and API | TLS only (HSTS); integrity check (hash of upload computed by client/token, verified after receipt) |
| T2 | Malicious PDF content exploits the parser (RCE, crafted objects) | Run the extractor in a sandboxed container with no network and no write access outside the result; parse only with a maintained library; size and page limits; strict type check (magic bytes, not extension) |
| T3 | Attacker overwrites or deletes another user's S3 object or drafted text | Object keys generated server-side (UUID), never from user input; bucket versioning + Object Lock; deny `s3:PutObject`/`DeleteObject` on existing keys; per-tenant prefixes with IAM conditions |
| T4 | Uploaded PDF contains a misleading filename or embedded scripts that are re-served | Sanitize filename for display; serve objects with `Content-Disposition: attachment` and a fixed content type; no HTML rendering of uploaded content |
| T5 | Extracted text altered after worker saves it, or before admin reads it | Integrity hash per text on write, stored beside it; atomic write-once objects / immutable store; DB permissions split by role; audit triggers on update |

## Repudiation

| ID | Threat | Mitigation |
|----|--------|------------|
| R1 | User denies uploading a given PDF or a harmful file | Log upload with authenticated user ID, timestamp, source IP, object key and PDF hash; append-only log |
| R2 | Admin denies reading or changing extracted text | Log every admin view/approve/reject action against the admin identity; separate admin audit log, write-only to admins |
| R3 | Logs themselves altered or removed | Centralized append-only / WORM logging (CloudTrail data events, S3 Access Logs with Object Lock); clock sync; retention policy |
| R4 | Worker denies processing a file or its output | Signed worker run records (file ID, version, timestamp, text hash) emitted on success and failure; queue message IDs retained |

## Information disclosure

| ID | Threat | Mitigation |
|----|--------|------------|
| I1 | S3 bucket public or misconfigured ACL exposes PDFs | Block Public Access at account and bucket level; default-private; bucket policy denies non-TLS and non-role access; review with AWS Access Analyzer / S3 policy checks |
| I2 | Extracted text leaks via guessable URLs or object keys | Random UUID keys; no public listing; API access via short-lived signed URLs bound to the caller, or proxied through the API with authz check |
| I3 | PII/confidential data in text read by unauthorized staff or other users | Role-based access: users see own documents only, admins see review queue; encrypt at rest (SSE-KMS, per-tenant key); field-level redaction if the extracted text is shown outside admin |
| I4 | Extraction logs, error messages or worker temp files leak document contents | Exclude text from logs; redact errors; worker uses ephemeral storage cleared after each job; minimal logging of filenames only |
| I5 | Cross-tenant access through IDOR (guessing document IDs) | Every read authorized server-side against the authenticated principal; opaque IDs; deny-by-default checks in one place |
| I6 | Admin views on a shared or compromised session | Per-admin sessions, idle timeout, MFA, optional IP allowlist; audit and alert on bulk reads |

## Denial of Service

| ID | Threat | Mitigation |
|----|--------|------------|
| D1 | Upload flood fills the bucket or the worker queue | Per-user rate limits and quotas; max file size and page count; API gateway throttling; queue backpressure with bounded retries and dead-letter queue |
| D2 | A single crafted PDF (zip bomb, deeply nested objects, huge page count) stalls or crashes the worker | Extraction time limits and memory caps per job; run worker with resource limits; timeout and quarantine; reject documents over declared limits before queueing |
| D3 | Worker retries a failing job forever, starving others | Bounded retries with exponential backoff, dead-letter queue, poison-message quarantine |
| D4 | Admin review UI overwhelmed by spam uploads or a compromised user | Review queue rate limits and triage/filtering; per-sender throttles; separate quota for anonymous vs verified accounts |

## Elevation of privilege

| ID | Threat | Mitigation |
|----|--------|------------|
| E1 | Regular user reaches admin review functions or another user's document | Role checks on every endpoint (RBAC, server-side), deny-by-default; separate admin service/route; never trust role claims from the client |
| E2 | Crafted PDF or filename causes path traversal or command injection in the worker | Never build shell commands or filesystem paths from user input; generated filenames; sandbox with read-only rootfs |
| E3 | Over-broad service credentials (API, worker, admin) allow lateral movement | Least privilege per service; separate IAM roles and permission scopes; no wildcards on S3/KMS; short-lived credentials |
| E4 | Extracted text rendered in the admin UI carries stored XSS that escalates to admin actions | Render text as plain text, never HTML; output encoding; strict CSP; admin session cookie HttpOnly + re-auth for sensitive actions |
| E5 | Worker compromise leads to host or cloud account access | Container sandbox with no ambient credentials beyond its own role; hardening (non-root, seccomp, read-only FS); isolate network egress |

## Highest-priority items

1. T2/I3: sandboxed extraction and per-role access to extracted text (PII is the main exposure).
2. I1/I5: private bucket and server-side authorization on every document read.
3. E4: stored XSS from extracted text into the admin UI.
4. E3: least-privilege service roles.
