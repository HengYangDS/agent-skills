# Threat coverage and prioritised gaps

**Coverage evidence: 0 covered, 0 partial, 4 missing.** The input lists threats only. No control inventory, deployed configuration, code or test results were available. **Missing** means no evidence of protection, not proof that a control is absent. **Partial** requires evidence of some protection but leaves a relevant path or test unresolved. **Covered** requires verified controls across the affected paths, including detection and response.

## Threat-to-control mapping

All controls below are recommendations, not deployment findings.

| Threat | Coverage | Prevent or limit harm | Detect | Respond |
| --- | --- | --- | --- | --- |
| T1 — Stolen session cookie | Missing | Use HTTPS and `Secure`, `HttpOnly` and appropriate `SameSite` settings. Enforce idle and absolute expiry on the server. Require fresh authentication for sensitive actions. | Flag unexpected changes in session use without logging cookie values. | Revoke the session server-side and issue a new ID after reauthentication. Cookie flags alone cannot stop replay of a stolen value. |
| T2 — SQL injection in search | Missing | Bind search terms and filters as query parameters. Map sort fields and directions to fixed choices. Grant the search role read access only to required data. | Alert on unusual query errors or unexpected database access by the search role. | Disable the affected query path, correct the query and review database audit records for impact. |
| T3 — Misconfigured S3 bucket | Missing | For private data, enforce all four S3 Block Public Access settings. Restrict bucket and access point policies to approved principals, actions and objects. | Review IAM Access Analyzer findings for public and cross-account access. Alert on policy changes. | Remove unintended grants, restore approved policies and review available object access logs for exposure or changes. |
| T4 — Admin brute force | Missing | Require phishing-resistant multi-factor authentication (MFA) on every admin sign-in path. Apply progressive delays per account and rate limits per source. | Alert on repeated failures, especially a subsequent success. | Temporarily restrict the affected account, revoke suspect sessions and verify the administrator's identity before recovery. |

## Prioritised gaps

This is a verification order, not a finding of exploitation. It assumes private bucket data, public search and admin sign-in, and an ordinary user session for T1. Confirmed exposure or suspected compromise takes precedence, especially a stolen admin session. Verify first and fix any failed checks. For each row, retain the effective configuration or code, a passing test, a sample alert and evidence that the response worked in a controlled exercise.

| Rank | Gap and proposed owner | Why this order | Evidence needed to close the gap |
| --- | --- | --- | --- |
| 1 | T3 — Effective bucket permissions · Cloud security | Unintended public access could expose the entire bucket without a login. | Compare effective grants with the approved access list. Verify anonymous and unapproved cross-account reads and writes are denied while approved workloads still work. |
| 2 | T2 — Search query construction · Search team | One exposed query could disclose many records without a compromised account. | Review every query variant and database grant. Regression tests show punctuation stays literal, invalid sort choices are rejected and results stay within the caller's permissions. |
| 3 | T4 — Admin sign-in enforcement · Identity team | A successful guess could confer broad privileges, but requires a valid credential. | Verify every admin entry point requires MFA. In a test account, confirm repeated failures trigger throttling and an alert, then confirm legitimate recovery works. |
| 4 | T1 — Session replay window · Application team | A stolen cookie can act as its owner until invalidated; the assumed scope is one user. | Check redacted cookie headers and server expiry policy. Verify logout, revocation and expiry each invalidate the old ID, and a cookie alone cannot authorise a sensitive change. |

**Control references:** OWASP Cheat Sheet Series: *Session Management* (T1), *SQL Injection Prevention* (T2), *Authentication* (T4). Amazon S3 User Guide: *Blocking public access to your Amazon S3 storage* and *Reviewing bucket access using IAM Access Analyzer for S3* (T3).
