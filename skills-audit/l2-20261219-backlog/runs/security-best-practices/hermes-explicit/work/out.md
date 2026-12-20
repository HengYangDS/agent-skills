# Security Best-Practices Review — server.ts (Express / TypeScript)

Source reviewed: `server.ts` (11 lines). Guidance: `security-best-practices`
references `javascript-express-web-server-security.md`.

## Executive summary

The server has four high-impact flaws, all on the single `/login` route:
SQL injection reachable from an unauthenticated request body (line 8), the
full login body — password included — written to stdout (line 7), CORS open to
every origin (line 4), and no rate limiting on authentication (line 6).
Two lesser gaps (no body size limit, no security headers) are noted below.
The fixes are shown in full at the end.

## Findings (by severity)

### SBP-01 — SQL injection via string-concatenated query
- Severity: Critical
- Rule: EXPRESS-INJECT-001
- Location: `server.ts` lines 8–9, `POST /login`
- Evidence:
  ```ts
  const q = "SELECT * FROM users WHERE email = '" + req.body.email + "'";
  db.query(q, (err, rows) => res.json(rows));
  ```
- Impact: Any caller can send `{"email":"' OR '1'='1"}` (or `'; DROP TABLE …`)
  to read or alter arbitrary rows; this is direct data theft from the users table.
- Fix: Use a parameterized query; pass `email` as a bound value, never
  concatenated. Validate that `email` is a string first.

### SBP-02 — Request body logged, including passwords
- Severity: High
- Rule: §0 "MUST NOT log … secrets"; EXPRESS-ERROR-001 (log with redaction)
- Location: `server.ts` line 7
- Evidence:
  ```ts
  console.log('login body', req.body);
  ```
- Impact: Every password sent to `/login` is written in plaintext to logs,
  where it is retained, copied into log shipping, and readable by anyone with
  log access. This is a credential leak independent of any other flaw.
- Fix: Never log the body of an auth request. Log only non-secret metadata
  (e.g. the outcome and a request id), and redact any field named `password`.

### SBP-03 — No rate limiting on the login endpoint
- Severity: High
- Rule: EXPRESS-AUTH-001
- Location: `server.ts` line 6, `POST /login` (no limiter middleware)
- Evidence: route is registered with no throttling; `app.listen(3000)` only.
- Impact: Unlimited password guessing per IP/account; brute-force is
  unthrottled.
- Fix: Apply `express-rate-limit` to `/login` (per-IP window), and in a real
  auth flow also limit consecutive failures per email+IP.

### SBP-04 — CORS allows every origin
- Severity: Medium
- Rule: EXPRESS-CORS-001
- Location: `server.ts` line 4
- Evidence:
  ```ts
  app.use(cors());
  ```
- Impact: Any website can call this API from a browser. If an auth cookie is
  ever added and `credentials: true` is set, this becomes cross-site account
  abuse; even without credentials it exposes the endpoint to untrusted origins.
- Fix: Use an explicit origin allowlist (from an env var), and never combine
  a wildcard with `credentials: true`.

### SBP-05 — No body size limit (defense in depth)
- Severity: Low
- Rule: EXPRESS-BODY-001
- Location: `server.ts` line 5 (`express.json()` with no `limit`)
- Fix: `express.json({ limit: '10kb' })`.

### SBP-06 — Missing security headers and error handling (defense in depth)
- Severity: Low
- Rules: EXPRESS-HEADERS-001, EXPRESS-ERROR-001, EXPRESS-FINGERPRINT-001
- Location: `server.ts` (no `helmet()`, no error handler, default
  `X-Powered-By`)
- Fix: `helmet()`, `app.disable('x-powered-by')`, a final error handler that
  logs server-side and returns a generic message, and handle the `db.query`
  error instead of always `res.json(rows)`.

## Fixed code (`server.ts`)

```ts
import express from 'express';
import cors from 'cors';
import helmet from 'helmet';
import rateLimit from 'express-rate-limit';

const app = express();
app.disable('x-powered-by');

// SBP-06: security headers.
app.use(helmet());

// SBP-04: explicit origin allowlist; never a wildcard with credentials.
const allowedOrigins = (process.env.ALLOWED_ORIGINS ?? '').split(',').filter(Boolean);
app.use(cors({
  origin: (origin, cb) =>
    !origin || allowedOrigins.includes(origin) ? cb(null, true) : cb(new Error('Not allowed by CORS')),
  credentials: true,
}));

// SBP-05: bounded body size.
app.use(express.json({ limit: '10kb' }));

// SBP-03: throttle the login endpoint per IP.
const loginLimiter = rateLimit({
  windowMs: 15 * 60 * 1000,
  limit: 10,               // express-rate-limit v7+
  standardHeaders: 'draft-7',
  legacyHeaders: false,
});

app.post('/login', loginLimiter, (req, res, next) => {
  // SBP-02: never log the request body or credentials.
  const email = req.body?.email;
  if (typeof email !== 'string' || email.length > 254) {
    return res.status(400).json({ error: 'Invalid email' });
  }

  // SBP-01: parameterized query — email is a bound value, not concatenated SQL.
  const q = 'SELECT id, password_hash FROM users WHERE email = $1';
  db.query(q, [email], (err, rows) => {
    if (err) {
      console.error('login query failed', err.code);
      return next(err);
    }
    // Authentication (hash comparison) is out of scope of this review;
    // never return password_hash to the client.
    res.json({ ok: rows.rows.length > 0 });
  });
});

// SBP-06: generic error handler; details stay in server logs.
app.use((err: unknown, _req: express.Request, res: express.Response, _next: express.NextFunction) => {
  console.error('unhandled error', err instanceof Error ? err.message : err);
  res.status(500).json({ error: 'Internal server error' });
});

app.listen(3000);
```

Notes on the fix:
- `$1` is the PostgreSQL placeholder; use `?` for MySQL, `@p1`/named params for
  SQL Server. The parameterization is the fix; only the placeholder syntax is
  driver-specific.
- The original route returned the full `rows` array (including any password
  column). The fixed version returns only whether the user exists; the actual
  password-hash comparison from the original `db.query(q, (err, rows))` flow is
  unchanged in responsibility but its placeholder/callback handling should be
  wired alongside this query.
- `express-rate-limit` v7 uses `limit`; on v6 it is `max`.
- New dependencies required: `helmet`, `express-rate-limit` (both standard,
  maintained Express middleware).
