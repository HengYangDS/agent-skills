# Threat → mitigation mapping

Scope: T1 stolen session cookie, T2 SQL injection in search, T3 misconfigured S3 bucket, T4 admin brute force.

Assumption: no existing control inventory or architecture description was supplied with the request, so the status column says how completely the listed mitigations close the threat if adopted, not what is deployed today. If you have a control inventory, swap it in and re-grade the statuses.

## Mapping

| Threat | Recommended mitigations (type · layer) | Status | Why |
| --- | --- | --- | --- |
| T1 stolen session cookie | Cookies: `HttpOnly`, `Secure`, `SameSite=Lax/Strict`; session ID rotation on login and privilege change; short absolute timeout plus idle timeout; session revoked server-side on logout and on password change; bind session to a coarse client fingerprint; re-authenticate (step-up) for sensitive actions; detect reuse of a revoked or rotated ID (detective · application). Bind session token to a device-held key (demonstrably-bound cookies); alert on concurrent use from distant locations (detective · application) | Partial | Every preventive measure shrinks the window, but a cookie lifted from a victim's browser is still a valid credential until it expires or is revoked. Full coverage needs a binding factor (DPoP / bound cookie) or detection-and-revocation, neither of which stops the first abuse. |
| T2 SQL injection in search | Parameterised queries / prepared statements in the search query path (preventive · application); allowlist input validation on filters, sort keys, LIMIT/OFFSET (preventive · application); least-privilege database role for the app (preventive · data); WAF rule set as a second layer (preventive · network); log and alert on SQL error bursts from one client (detective · application) | Covered | Prepared statements alone close the injection class; the remaining items are defence in depth and detection. The only way it stays open is if any query path builds SQL by string concatenation — see gaps. |
| T3 misconfigured S3 bucket | Block Public Access at the account and bucket level; bucket owner enforced, ACLs disabled; bucket policy that denies non-TLS and unexpected principals; no wildcard `Principal: "*"` on `GetObject`/`ListBucket`; default encryption; `ListBucket` blocked so object enumeration is not possible (preventive · data/network); CloudTrail data events on `GetObject`/`PutObject`, GuardDuty S3 findings, config rule `s3-bucket-public-read-prohibited` (detective · data) | Covered | Block Public Access plus a deny-by-default bucket policy prevents the exposure. Residue: a bucket already public and indexed before the fix needs its cache cleaned — a corrective step, listed under gaps. |
| T4 admin brute force | MFA (phishing-resistant, WebAuthn/TOTP) on the admin login (preventive · application); rate limiting and progressive lockout per account and per IP (preventive · network/application); CAPTCHA or proof-of-work after N failures; ban credential-stuffing source lists; alert on failed-login spikes and on success after many failures (detective · application); credential breach monitoring for admin addresses (detective · process) | Partial | Rate limiting and lockout turn brute force into a slow, noisy attack; MFA makes a guessed password insufficient. But password-only admin endpoints with no lockout, or credential stuffing against reused passwords, still get through — full coverage depends on MFA actually being enforced on every admin path, including API tokens. |

Status summary: T2, T3 covered; T1, T4 partial; none entirely missing once the listed mitigations are adopted. "Missing" applies to the individual control gaps below, not to a threat with no recommended mitigation.

## Prioritised gaps

Ranked by expected loss first, effort second. Each gap says what to close and how to prove it closed.

1. **T2 — unparameterised query paths (missing).** Any search or filter endpoint that concatenates user input into SQL leaves the injection open regardless of the WAF. Close: grep every query builder in the search path and replace with prepared statements or an ORM; prove with a test that posts `' OR 1=1 --` to each search parameter and gets a 4xx or an empty result, not a 200 with rows.
2. **T1 — no server-side session revocation or binding (missing).** Cookie flags alone leave a stolen cookie valid until expiry. Close: server-side session store with revoke-on-logout and revoke-all on password change; idle and absolute timeouts; alert on the same session ID used from two networks at once. Prove by logging out on one browser and replaying the cookie, expecting 401.
3. **T4 — MFA not enforced on every admin path (missing / partial).** Confirm MFA is required on the admin UI, the admin API, and any break-glass account. Prove by attempting a password-only login to each and getting refused.
4. **T4 — lockout only by IP, or absent (partial).** Per-IP limits are bypassed by distributed credential stuffing. Close: per-account failure counter with exponential backoff plus a global anomaly alert. Prove with a scripted 20-attempt failure run from five IPs against one account and a check that the account is throttled.
5. **T3 — already-public buckets not cleaned (residue).** Turning on Block Public Access stops the leak but does not un-index cached copies. Close: for each bucket that was public, check search-engine and archive caches, rotate any secrets or tokens that lived in the exposed objects, and enable access logging going forward.
6. **T3 — no detective coverage on object access (partial).** Without data-event logging, a past exposure is invisible. Close: CloudTrail data events on the buckets, GuardDuty S3 findings routed to an alert recipient, and an AWS Config rule so a policy edit that re-opens public access is caught.
7. **T1 — sensitive actions not stepped up (partial).** Re-authentication before admin actions or credential changes limits the value of a stolen cookie. Low effort, apply after 1–3.
8. **Cross-cutting — no detection for any of the four (missing).** Logging and alerting for SQL errors, failed-login spikes, session reuse and S3 policy changes belong in one place. Cheapest to add once 1–3 are closed.

## What I assumed and did not check

- No code, infrastructure, or control inventory was in the working directory (`/private/tmp/l2-20261219/runs/threat-mitigation-mapping/hermes/work` is empty), so nothing here was verified against a real system. Statuses are a grading of the recommended mitigations, not an audit result.
- "Covered" means the threat is closed by the listed preventive control if it is in place; "partial" means the residual path needs a separate control or process to close.
