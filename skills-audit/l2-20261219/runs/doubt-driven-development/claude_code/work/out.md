# Adversarial verdict: caching session tokens in localStorage for 30 days

**Verdict: do not commit to this plan as written.** A session token in `localStorage` for 30 days fails the
security constraint, and it is the storage choice OWASP's HTML5 Security Cheat Sheet advises against (session
identifiers in local storage are always readable by JavaScript; an `HttpOnly` cookie is not). The speed goal is
separable from that storage choice and can be met without any JS-readable token. Ship only the alternative
below, and only after measuring that it actually makes the SPA faster.

## Why the proposal fails

| #   | Issue                                      | Failure path                                                                                                                                                                                                       | Severity |
| --- | ------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------- |
| 1   | Any same-origin script can read the token  | One XSS, a compromised dependency or a third-party tag calls `localStorage.getItem`, sends the token out, and the attacker uses it from another machine for up to 30 days. An `HttpOnly` cookie cannot be copied out this way. | Critical |
| 2   | 30-day persistence on shared devices       | On a library, hotel or shared workstation the next person opens the app already logged in, or copies the token from DevTools. Closing the tab, a crash or a failed logout does not end the session.               | Critical |
| 3   | "Cache" is not "valid"                     | Caching a token the server expires in minutes gains nothing once it expires. Making it work for 30 days silently requires a server-issued long-lived token or refresh token, which the proposal does not mention. | High     |
| 4   | Logout and revocation conflict             | If the token is a stateless 30-day JWT, a password change or reported compromise cannot revoke it. If logout only clears `localStorage`, a copied token stays valid.                                                | High     |
| 5   | Speedup is unmeasured and may be zero      | Caching the token removes neither the page-load session check nor the data requests. If the current session is already a cookie, there are no logins left to remove.                                              | High     |
| 6   | No comparison with the reasonable baseline | An `HttpOnly` session cookie, a BFF, or an in-memory access token with an `HttpOnly` refresh cookie were not considered.                                                                                            | High     |
| 7   | Uncontrolled XSS and leak surface          | Third-party scripts unknown, no CSP stated, and a token sent by code as a header can leak through logs or error monitoring.                                                                                        | Medium   |
| 8   | 30 days is not reliably durable            | Safari's tracking prevention deletes script-writable storage, `localStorage` included, after 7 days of browser use without interaction with the site; private mode and quotas can also drop it.                   | Medium   |
| 9   | No idle timeout, re-auth or multi-tab plan | Two tabs fight over one key; logout in one tab leaves others using the token; a user away for hours is still signed in.                                                                                            | Medium   |
| 10  | Compliance unknown                         | The applicable regulation is not stated, so a fixed 30-day lifetime cannot be called compliant. Some regimes set short idle timeouts (PCI DSS v4 requirement 8.2.8: 15 minutes, for access to cardholder-data systems). | Medium   |

## What would have to be true

**For the literal plan** (token in `localStorage`, 30 days) to be safe, all of these would have to hold:

1. No attacker-controlled script ever runs on the origin during the token's 30-day life: no XSS, no compromised
   dependency or third-party script, no malicious extension with site access.
2. The device is never shared, lost or used by anyone else.
3. The server can revoke the token at any time, and logout revokes it server-side, not only in the browser.
4. The token is useless if copied, for example sender-constrained with DPoP (RFC 9449). Even that does not stop
   a script running on the page from using the key in place.
5. The applicable regulation allows a 30-day session.
6. Measurement shows the cache actually saves logins or round trips.

Conditions 1 and 2 cannot be guaranteed; CSP and script review only shrink the window. **So the literal plan
cannot be made safe.** The storage location has to change.

**For the goal (a faster SPA) to be met safely,** all of these must hold:

1. **No JS-readable long-lived credential.** The session lives in a cookie flagged `HttpOnly`, `Secure`,
   `SameSite=Lax` (or Strict), with the `__Host-` prefix, holding an opaque random ID. Nothing secret goes into
   `localStorage`, `sessionStorage` or IndexedDB.
2. **Server-side revocation works.** A session store exists; the API checks it on each request. Logout deletes
   the server session and only then reports success. Password change, role change, account suspension or
   reported compromise invalidates all of that user's sessions. What happens when the store is unavailable
   (refuse or accept) is decided and written down.
3. **Rotation with safe reuse detection** (only if refresh tokens are used). Reuse of a rotated token revokes the
   family. Any grace window for lost responses runs from the moment of rotation, not from issuance, and returns
   the successor already issued rather than minting a new one. Refreshes are single-flight within a tab and
   across tabs, with a timeout if the leading tab dies.
4. **Persistence is opt-in.** 30 days only after an explicit "keep me signed in". Otherwise a session cookie,
   backed by a server-side idle and absolute timeout, because browsers that restore sessions keep session
   cookies across restarts. Rotation never upgrades a session cookie to a persistent one. Sensitive operations
   (password, email, payment) require re-authentication.
5. **CSRF and Origin protection on every state-changing endpoint**, not only refresh and logout. Cookies are
   sent automatically, and `SameSite=Lax` does not block same-site sibling subdomains. Use a custom header or
   CSRF token, an Origin check, and a credentialed CORS allowlist of exactly the app's origins. The session ID
   is regenerated at login, and OAuth flows use `state` and PKCE.
6. **XSS and supply chain under control.** A CSP `script-src` allowlist; third-party scripts inventoried and
   reviewed; `Authorization` and `Cookie` headers scrubbed from logs and error reports.
7. **Measured first.** A baseline of login frequency and auth round trips at page load, compared against direct
   `HttpOnly`-cookie auth (no extra auth round trip at page load), with any BFF hop and per-request session
   lookup included. No measured gain means no ship.
8. **Compliance reviewed.** Identify the applicable regulation and its timeout, retention and consent rules
   before fixing any lifetime.

## Recommended shape

1. Measure. If auth is not what slows the SPA, stop here.
2. **API on the same site:** authenticate the API directly with the `__Host-` `HttpOnly` session cookie, plus
   conditions 2, 4, 5 and 6. No JS-readable token exists and page load needs no extra auth round trip.
3. **API cross-site or bearer-only:** a BFF on the SPA origin holds the token server-side and sets the `__Host-`
   cookie. The SPA talks only to the BFF, and logout also revokes the upstream token.
4. **Last resort, only if a JS-readable token cannot be avoided:** an access token of at most 5 minutes, kept in
   memory only and fetched by POST to a same-origin refresh path that uses an `HttpOnly` refresh cookie. This
   path is still exposed to page scripts while they run, costs one auth round trip per page load, and allows a
   revocation delay of up to the token's lifetime. It needs a written reason why options 2 and 3 do not work.

Unknowns to resolve before any implementation: whether the API is same-site with the SPA, whether a session
store exists today, which third-party scripts run on the origin, how much latency would actually be saved, and
which regulation applies.

## Review record

- **Claim under review:** "Caching user session tokens in localStorage for 30 days makes the SPA faster and is
  acceptable to adopt." It was kept from all three reviewers; each got only the artifact and the contract.
- **Contract given to the reviewers:** a measurable speedup; no material rise in token-theft or takeover risk
  against a reasonable alternative; logout and server-side revocation work; shared or public devices possible;
  consistent with OWASP and applicable regulation; the unknowns listed above.
- **Cycle 1** (fresh reviewer, artifact = the one-sentence plan): 17 findings, 3 critical. Valid and actionable:
  XSS exfiltration, shared devices, revocation, cache vs. validity, unmeasured gain, no baseline comparison,
  third-party scripts, log leakage, Safari storage cap, multi-tab. Overstated, then corrected: "30-day sessions
  cannot satisfy PCI DSS" (8.2.8 covers access to cardholder-data systems, not necessarily customer sessions).
  Noise: "a JWT enlarges the request body" (it goes in a header, and a cookie would carry it too).
- **Cycle 2** (new fresh reviewer, artifact = revised cookie, refresh and DPoP design): 10 findings, all valid
  and actionable. A refresh at every page load cancels the speedup; a `__Host-` cookie reaches only its own
  host; page scripts can call the refresh endpoint and walk off with a bearer token; rotation logs users out on
  lost responses; deleting a session does not kill an already-issued access token; DPoP does not stop scripts
  on the page; CSRF and Origin checks were incomplete; rotation can turn a session cookie into a persistent
  one; timeouts were placeholders; the session store was assumed. The design was changed to direct-cookie or
  BFF first, with the JS token as a last resort.
- **Cycle 3** (new fresh reviewer, artifact = the design above, before the final edits): 17 findings, still
  substantive but all about implementing the safe alternative, not about rescuing the original plan. Folded in:
  the grace window counted from rotation and returning the same successor; CSRF on every endpoint; login CSRF,
  session fixation, OAuth `state` and PKCE; logout success only after server-side deletion; browser session
  restore; store outage policy; the single-flight timeout; the BFF upstream token; BFF hop in the measurement.
  Accepted as trade-offs: the last-resort path's revocation delay and exposure (stated in option 4); refusing
  a missing or `null` Origin can break sandboxed or embedded flows, so list every legitimate origin.
- **Stop:** the 3-cycle limit was reached while cycle 3 was still finding substantive issues. Per the skill this
  goes back to the decision owner and was not looped further: the verdict on the original plan is stable across
  all three cycles, but the alternative needs its own design review once the unknowns are answered.
- **Cross-model skipped: non-interactive context.** No external CLI was invoked.
- **Not re-read this session:** the OWASP cheat sheet, WebKit's storage-cap announcement and PCI DSS 8.2.8 are
  cited from prior knowledge; a fetch of the first two failed (the Firecrawl account had no credits).
