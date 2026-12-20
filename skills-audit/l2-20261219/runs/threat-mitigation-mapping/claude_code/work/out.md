# Threat-to-mitigation mapping: T1 to T4

## Basis

No control inventory, architecture or configuration came with the task, so no control below is evidenced as in place. The mapping lists the controls each threat needs and how to check each one. Each threat gets a status by the rule below, and every status is "Missing" until someone supplies evidence.

Assumptions (the ranking changes if one is wrong):

- A web application with cookie-based sessions, a search feature backed by a SQL database, and an admin login reachable from the internet.
- Amazon S3 buckets that hold data not meant to be public.

## Status rule

Each control is either **Required** (part of the minimum set for the threat) or **Hardening** (adds depth, not needed for "Covered").

- **Covered**: every Required control for the threat is in place and verified, either by test or by reading live configuration. The Required set always includes preventive, detective and corrective controls on at least two layers.
- **Partial**: some Required controls are in place and verified, but not all.
- **Missing**: no Required control is in place and verified.

Type: P preventive, D detective, C corrective.

## Summary

| Threat                     | STRIDE                            | Likelihood (1-3) | Impact (1-3) | Risk | Status                    |
| -------------------------- | --------------------------------- | ---------------- | ------------ | ---- | ------------------------- |
| T1 Stolen session cookie   | Spoofing                          | 2                | 3            | 6    | Missing (no evidence yet) |
| T2 SQL injection in search | Tampering, information disclosure | 3                | 3            | 9    | Missing (no evidence yet) |
| T3 Misconfigured S3 bucket | Information disclosure, tampering | 3                | 3            | 9    | Missing (no evidence yet) |
| T4 Admin brute force       | Spoofing, elevation of privilege  | 2                | 3            | 6    | Missing (no evidence yet) |

Likelihood and impact are judgements made from the assumptions above, not measured values. T1's impact is 3 because admin sessions use the same cookie mechanism. T2 and T3 are 3 because automated scanners find both without any foothold.

## T1 Stolen session cookie

| ID   | Control                                                                                                     | Type | Layer       | Role      | How to verify                                                              |
| ---- | ----------------------------------------------------------------------------------------------------------- | ---- | ----------- | --------- | -------------------------------------------------------------------------- |
| T1-1 | Session cookie set with `Secure`, `HttpOnly`, `SameSite=Lax` or `Strict`, and the `__Host-` prefix          | P    | Application | Required  | Read the `Set-Cookie` header of the login response                         |
| T1-2 | XSS defences: context-aware output encoding and a Content Security Policy without `unsafe-inline`           | P    | Application | Required  | CSP header present; DAST XSS scan of staging finds nothing                 |
| T1-3 | HTTPS only, with HSTS                                                                                       | P    | Network     | Required  | `Strict-Transport-Security` header present; HTTP redirects to HTTPS        |
| T1-4 | New session ID at login and privilege change; idle and absolute session timeouts                            | P    | Application | Required  | Cookie differs before and after login; session ends after the idle timeout |
| T1-5 | Re-authentication before sensitive actions (password, email, admin changes)                                 | P    | Application | Hardening | The action prompts for credentials on an old session                       |
| T1-6 | Alert when one session is used from two networks or devices, or changes IP range and user agent mid-session | D    | Application | Required  | Replay a staging cookie from another network; the alert fires              |
| T1-7 | Server-side session store with per-user "revoke all sessions", run automatically on password change         | C    | Application | Required  | After revocation the old cookie gets 401                                   |

`HttpOnly` stops scripts from reading the cookie, but injected script can still act inside the session, so T1-2 deals with the main way cookies get stolen. T1-7 is what makes a stolen cookie stop working.

## T2 SQL injection in search

| ID   | Control                                                                                                       | Type | Layer       | Role      | How to verify                                                           |
| ---- | ------------------------------------------------------------------------------------------------------------- | ---- | ----------- | --------- | ----------------------------------------------------------------------- |
| T2-1 | Search queries use bound parameters only; no SQL built from strings                                           | P    | Application | Required  | Code review of the search query builder; SAST rule for string-built SQL |
| T2-2 | Sort column, sort direction and filter field names taken from an allowlist (identifiers cannot be bound)      | P    | Application | Required  | `sort=name;--` returns 400                                              |
| T2-3 | Validate the type, length and character set of search parameters                                              | P    | Application | Hardening | Oversized or malformed input returns 400                                |
| T2-4 | Search runs as a read-only database role granted only the tables it reads                                     | P    | Data        | Required  | Read the role's grants                                                  |
| T2-5 | WAF SQL injection rules in block mode                                                                         | P    | Network     | Hardening | A test payload is blocked at the edge                                   |
| T2-6 | Automated SQL injection test of the search endpoint in CI against staging                                     | D    | Process     | Required  | The CI job exists and fails on a planted injectable query               |
| T2-7 | Alert on database syntax errors and WAF SQL injection hits coming from search                                 | D    | Data        | Required  | A test payload in staging raises the alert                              |
| T2-8 | Runbook: rotate database credentials, work out from query logs which rows were read, meet notification duties | C    | Process     | Required  | The runbook exists and has been rehearsed once                          |

T2-1 and T2-2 together are the fix. A WAF (T2-5) only compensates and does not count towards Covered.

## T3 Misconfigured S3 bucket

| ID   | Control                                                                                                                                                          | Type | Layer   | Role      | How to verify                                                                   |
| ---- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---- | ------- | --------- | ------------------------------------------------------------------------------- |
| T3-1 | S3 Block Public Access on at account level, all four settings                                                                                                    | P    | Data    | Required  | `aws s3control get-public-access-block --account-id <id>` shows all four `true` |
| T3-2 | ACLs disabled (Object Ownership "bucket owner enforced"); bucket policies grant named principals only, no unconditioned `"Principal": "*"`                       | P    | Data    | Required  | Read each bucket's ownership controls and policy                                |
| T3-3 | Service control policy that denies changing Block Public Access or bucket policies except from the deploy role                                                   | P    | Process | Hardening | A test change from another role is denied                                       |
| T3-4 | SSE-KMS with a customer managed key on sensitive buckets, so a public bucket policy alone cannot serve the objects                                               | P    | Data    | Hardening | Read the bucket's default encryption setting                                    |
| T3-5 | Buckets defined in infrastructure as code, with a policy-as-code check for public access in CI                                                                   | P    | Process | Hardening | A plan containing a public bucket fails CI                                      |
| T3-6 | IAM Access Analyzer external-access findings and AWS Config rules `s3-bucket-public-read-prohibited` and `s3-bucket-public-write-prohibited`, routed to an alert | D    | Data    | Required  | Make a staging bucket public; the finding and the alert arrive                  |
| T3-7 | CloudTrail S3 data events or server access logs on sensitive buckets                                                                                             | D    | Data    | Required  | Log entries appear for a test read                                              |
| T3-8 | Runbook: re-enable Block Public Access, remove the grant, use T3-7 logs to work out what was read, rotate any secrets stored in the bucket                       | C    | Process | Required  | The runbook exists and has been rehearsed once                                  |

Since April 2023, AWS turns Block Public Access on and ACLs off by default for new buckets. That default does not cover older buckets or settings changed after creation, so T3-1 and T3-2 still need checking. If a bucket is meant to serve public files, serve it through CloudFront with origin access control instead of making it public.

## T4 Admin brute force

| ID   | Control                                                                                                                                     | Type | Layer       | Role      | How to verify                                                       |
| ---- | ------------------------------------------------------------------------------------------------------------------------------------------- | ---- | ----------- | --------- | ------------------------------------------------------------------- |
| T4-1 | MFA required on every admin account; phishing-resistant WebAuthn or passkeys preferred                                                      | P    | Application | Required  | List admin accounts without an MFA factor; the list is empty        |
| T4-2 | Admin login off the public internet: VPN, zero-trust proxy or IP allowlist                                                                  | P    | Network     | Hardening | The admin login URL does not answer from outside                    |
| T4-3 | Throttling per account and per source IP with growing delays; temporary lockout that an attacker cannot use to lock admins out indefinitely | P    | Application | Required  | 20 bad attempts in staging get slowed, then held off for a set time |
| T4-4 | Passwords checked against a breached-password list, with a minimum length (NIST SP 800-63B)                                                 | P    | Application | Hardening | A known breached password is refused                                |
| T4-5 | Alert on bursts of failed logins per account and across accounts, and on a success after many failures                                      | D    | Application | Required  | A staged burst raises the alert                                     |
| T4-6 | Responders can force a password reset, revoke admin sessions (same mechanism as T1-7) and disable the account                               | C    | Process     | Required  | Rehearse it on a test admin account                                 |

With T4-1 in place, a guessed password alone no longer gets in. T4-2 is Hardening because the minimum set already holds without it; doing it also lowers T4's likelihood to 1.

## Prioritised gaps

All four threats are Missing on the evidence given, so the gaps are each threat's Required set. Order is by risk, then by how fast the first preventive control can land. Effort is an estimate, not measured.

| Rank | Threat | Risk | Close first                                                | Effort                                        | Why this rank                                                              |
| ---- | ------ | ---- | ---------------------------------------------------------- | --------------------------------------------- | -------------------------------------------------------------------------- |
| 1    | T3     | 9    | T3-1 account-level Block Public Access, then T3-6 alerts   | Hours                                         | Highest risk; one account setting removes public access to every bucket    |
| 2    | T2     | 9    | T2-1 and T2-2 in the search code, then T2-4 read-only role | Days                                          | Same risk as T3, but the fix is a code change with a test                  |
| 3    | T4     | 6    | T4-1 MFA on admin accounts, then T4-3 throttling           | Days                                          | Needs no foothold: anyone who reaches the login can try                    |
| 4    | T1     | 6    | T1-1 cookie flags and T1-7 revocation, then T1-2 CSP       | Hours for flags and revocation; weeks for CSP | Theft needs a foothold first (XSS, malware on the device, cookies in logs) |

After those, close the remaining Required controls in each table, then the Hardening items. Some work serves several threats at once: T1-7 revocation also gives T4-6, and one alert pipeline carries T1-6, T2-7, T3-6 and T4-5.

## What would change this

- Evidence of controls in place moves each threat to Partial or Covered by the status rule; the "How to verify" column says what to collect.
- If the buckets hold only public data, T3's impact drops and T2 becomes rank 1.
- If the admin login sits behind a VPN, T4's likelihood drops to 1 and T1 moves ahead of it.
