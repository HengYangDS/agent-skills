ARTIFACT — Proposal under review

Plan: the SPA will store the user's session token in browser localStorage
and keep it there for 30 days, so that returning users skip a round trip
to the auth server on page load and the app becomes faster.

Details as proposed:
- Token: the session token currently issued by the auth server at login.
- Storage: window.localStorage, key owned by the SPA.
- Lifetime: 30 days in the browser; the token is reused across page loads,
  tabs and browser restarts until it expires or the user logs out.
- Read path: on boot the SPA reads the token from localStorage and treats
  the user as authenticated until the server rejects the token.
- No other change is proposed: no change to token format, issuance,
  revocation, CSP, or hosting.

CONTRACT — what the plan has to satisfy

1. The SPA must reach an authenticated interactive state faster for
   returning users than today's startup path (the stated benefit).
2. The plan must not make session compromise easier than the existing
   baseline, in which the session credential is a server-set cookie the
   SPA JavaScript cannot read (HttpOnly, Secure, SameSite).
3. The plan must keep working under the normal session lifecycle: token
   expiry, server-side revocation, logout on one tab, logout on another
   device, and account disable.
4. The plan must hold in the deployment the team actually has: one origin
   serving the SPA, third-party analytics and marketing scripts on the same
   pages, and users on shared and personal devices.
5. The plan must remain correct with XSS, malicious browser extensions,
   and a stolen device as part of the threat model.
