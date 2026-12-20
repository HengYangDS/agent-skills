# Decision: 30-day SPA session caching

**Reject the plan as written.** Do not put user session tokens in `localStorage`. A faster return visit has not been demonstrated, and even a measured speedup would not justify exposing a reusable credential to page scripts. First trace what delays the first usable signed-in screen.

## What breaks the argument?

**Who can read the token?** JavaScript running in the app’s origin can read and change the store. That includes an embedded third-party script or code introduced by cross-site scripting (XSS). If possession of the token grants access, a copy can be used outside the browser while the server accepts it. HTTPS protects transit, not this read. Encrypting the value with a key available to the same scripts does not establish isolation.

**What expires on day 30?** `localStorage` has no native expiration. It can survive browser restarts and is shared across same-origin tabs in the same browser profile. If the server expires the session sooner, the cached token is stale. If the server accepts it for 30 days, that is a decision about account access on shared or lost devices. Deleting one browser’s copy does not revoke other copies.

**Which wait disappears?** A local read is synchronous. It does not itself remove a network round trip, authorize a request, or fetch private data. If the first protected request already carries a session cookie, saving another credential may remove no work at all. Fewer login prompts and faster page loads are different goals.

## What would have to be true?

**The cached value would have to be safe to disclose and replace.** That rules out a usable session or refresh token. The following are acceptance conditions for a different design, not mitigations that make the original plan safe.

1. **Keep authority out of the cache.** Allow only optional, non-sensitive display preferences. With storage blocked, full, cleared, corrupt, or replaced by a valid-looking value, demonstrate the same identity, permissions, private data visibility and business effects as on a cache miss, without login loops.
2. **Protect the session independently.** Document the current credential flow and who can read each value. If a same-origin backend is available, keep API tokens there and use an opaque, host-only `Secure; HttpOnly; SameSite=Strict` session cookie over HTTPS where compatible. Check authorization on every protected request and defend state changes against cross-site request forgery. `HttpOnly` prevents direct cookie reads; injected scripts can still act in the open session. Retain XSS defenses.
3. **Prove server-enforced limits.** Test idle and absolute expiry, rotation at sign-in and privilege changes, and revocation of session and renewal rights on logout or security events. Background refresh must not count as user activity, reset the absolute deadline or revive a revoked session. Require fresh authentication for sensitive actions. Justify any 30-day “remember me” option separately, with explicit opt-in and device revocation.
4. **Prove account isolation.** Switch from A to B in another tab. An old A form must not commit a change as B. After logout, timeout or a role downgrade, late responses and restored pages must not redisplay private data under the old authority. Test Back, restart and offline recovery. Lock locally on offline logout; report revocation as pending until the server confirms it. Verify reconnection cannot silently restore the old session.
5. **Prove a net speedup.** Trace the critical path. If it shows a redundant session check, test combining it with the first authorized data request. Compare against the unchanged flow with matched login states and session policy. Measure median and p95 time to usable signed-in content on cold and repeat visits across representative devices and networks. Set a minimum improvement over baseline and success and timeout thresholds in advance. Count all starts, including failures. Any security regression blocks release.

## Review boundary

Three independent, fresh-context reviews challenged the proposal, then two revisions of the acceptance criteria. The last round exposed gaps in offline logout, permission changes and performance comparisons. Those checks are included above and remain unverified. No app code, session policy or timing data was supplied. This is a design decision, not a finding of compromise or a benchmark. Cross-model skipped: non-interactive context.

**References:** OWASP, _Session Management Cheat Sheet_ (Web Storage, cookie attributes, session expiration) and _Cross-Site Request Forgery Prevention Cheat Sheet_; WHATWG, _HTML_ §12, Web storage; MDN, _Window: localStorage_ and _Web Storage API_; web.dev, _Back/forward cache_ (sensitive data after restore).
