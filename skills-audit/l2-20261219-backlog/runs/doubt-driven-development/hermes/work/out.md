# Verdict: caching session tokens in localStorage for 30 days

**Verdict: do not ship as proposed.** The plan fails its own contract. It trades a
page-bound credential for a durable, portable bearer token that any script on
the origin can read, while leaving XSS, third-party tags and CSP untouched, and
it does not define server-side expiry or revocation. The stated speed gain is
unmeasured and can be had without giving the SPA the credential.

This verdict comes from one fresh-context adversarial review of the proposal
and its contract, reconciled against the artifact text. A cross-model second
opinion was not run (not authorized in this turn); ask for it if wanted.

## What fails

1. **The baseline contradicts the plan (blocker).** The contract baseline is an
   HttpOnly cookie the SPA cannot read. The plan stores "the session token the
   auth server issues at login" in localStorage. Page script cannot read an
   HttpOnly cookie, so either the login response already hands a token to JS
   (the baseline is weaker than the contract says), or issuance must change
   (which the plan denies). Resolve this from the login handler first; it sets
   the severity of everything below.
2. **A copied token is replayable for 30 days from anywhere (blocker).** Any
   XSS payload, injected tag or script reads `localStorage.getItem(key)` and
   ships the value off-origin. With the HttpOnly baseline the attacker acts
   only while the page is open; with localStorage the attacker holds a
   machine-independent credential for 30 days. Nothing sender-binds it.
3. **Third-party scripts run with the same storage access (blocker).** Analytics
   and marketing tags on the same pages can read the key; some session-replay
   and autocapture SDKs record storage or request headers. The plan changes no
   CSP and no hosting, so the token is exposed to every vendor and every
   tag-manager change.
4. **Revocation, logout and expiry are not defined (major).** "Until the user
   logs out" does not say that logout revokes on the server. With a self-contained
   token validated by signature only, logout on another device and account
   disable take effect only at 30-day expiry. A client-side 30-day check depends
   on the device clock and is not tied to the server's idle or absolute session
   timeout; a sliding server session can keep the token alive indefinitely with
   no rotation.
5. **Logout across tabs and the 401 path are missing (major).** Other tabs keep
   the token in memory after one tab logs out unless they listen for the
   `storage` event; a tab that then saves state can re-persist it. The boot path
   says "treat as authenticated until the server rejects it" without defining
   the 401 handler, clearing the key, or forbidding cached protected data from
   rendering before validation.
6. **Restart persistence widens shared-device exposure (major).** The plan
   reuses the token across browser restarts for 30 days; the baseline cookie's
   lifetime is never stated. On a shared profile or stolen device the next person
   stays signed in. Chromium encrypts cookie values at rest with the OS key;
   it does not do the same for localStorage values in the profile's LevelDB.
7. **The benefit is not measured (major).** The plan removes one auth round trip
   but not the first protected data call, which still needs the server. If the
   auth check already runs in parallel with that fetch, the gain is near zero,
   and the rejected-token path is slower than today.

Minor: `localStorage` throws in some sandboxed or cookie-blocked contexts and
needs try/catch fallbacks; the "owned" key can be overwritten by any script on
the origin; tokens must never move into URLs for WebSocket or analytics.

## What would have to be true for it to be safe

The cheapest safe version: **do not give the SPA the credential.** Keep the
session in the HttpOnly, Secure, SameSite cookie. Store only a non-secret shell
(display name, role, feature flags) in localStorage to paint the UI instantly,
validate with the server in parallel, and clear it on 401 and logout. Measure
time-to-authenticated against today; if the round trip was on the critical
path, this recovers it with none of the exposure above.

If the credential itself must live in the browser, all of these must hold:

1. **Not replayable.** The stored secret alone is useless to an attacker:
   either it is never readable by JS (cookie only), or it is sender-bound — a
   non-extractable WebCrypto key in IndexedDB signing each request (DPoP-style),
   or a WebAuthn-bound credential. Short-lived access token (minutes) plus a
   rotating refresh token with reuse detection and a server-side binding to the
   device; 30 days is the refresh-chain maximum, not a readable token lifetime.
2. **No script can read it.** No third-party scripts, tag managers or ads on
   any page that can read the key, or those pages served from a separate origin
   without the token. Verified CSP: no inline script, no eval, explicit
   `script-src` host allowlist, SRI on first-party vendor files, Trusted Types
   where supported. Token never in a URL, log or error report.
3. **Server is the authority.** Every request validates the token or its
   signature plus revocation on the server; absolute and idle timeouts stated
   and enforced server-side; logout calls the revocation endpoint before the
   key is cleared; account disable checked per request, not only at login;
   expiry returned by the login response and enforced client-side only as a
   hint.
4. **Lifecycle is complete.** One 401 handler clears the key and routes to
   sign-in; every tab listens for `storage` and drops its in-memory token on
   removal; only login writes the key; no protected data from local state
   renders before a server-validated response.
5. **Exposure no worse than baseline.** Persistence across restarts is no
   longer than the baseline cookie's lifetime, or the store is session-scoped
   (`sessionStorage`) when restart persistence is not actually required.
6. **The gain is proven.** Time-to-interactive for returning users measured
   before and after on the same network, with the auth check on the critical
   path, and the rejected-token path measured too.
7. **Threat model matches deployment.** The plan states, from the actual
   deployment, that malicious extensions with host access and shared or stolen
   devices are accepted risk, or the sender-bound design in (1) is in place.

## Assumptions this verdict rests on (not verified here)

The verdict reviews the plan text only. It did not read the SPA code, the login
handler, the token format, the current CSP, the baseline cookie's lifetime, or
any timing; those unverified facts are why item 1 is a blocker to resolve first.
