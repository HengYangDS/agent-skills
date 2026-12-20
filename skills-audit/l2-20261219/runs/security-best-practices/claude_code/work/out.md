# Security review: `server.ts` (Express, TypeScript)

## Executive summary

`server.ts` is an 11-line Express server with one route, `POST /login`. It has two critical-impact flaws and four
weaker ones:

- the login query is built by string concatenation, so anyone can run their own SQL (F1);
- the route never checks a password and returns every column of the matched user rows (F2);
- it logs the whole request body, passwords included (F3);
- CORS allows every origin (F4);
- the login route has no rate limit (F5);
- database errors are ignored and there is no error handler or security-header middleware (F6).

All six are fixed in the one corrected file at the end; each change carries a comment with its finding ID.

Scope and assumptions:

- `db` is never declared or imported in `server.ts`, so the file as given does not compile. Its callback
  `(err, rows)` matches the `mysql`/`mysql2` client, so the review and the fix assume MySQL through `mysql2`.
- No `package.json` or lockfile was provided, so the Express and middleware versions were not checked.
- TLS and HSTS are left out on purpose; they belong to the deployment. CSRF does not apply: no cookie-based
  authentication is visible.

## Critical

### F1. SQL injection in the login query

- Rule: EXPRESS-INJECT-001 (with EXPRESS-INPUT-001)
- Location: `server.ts:8-9`, `POST /login`
- Evidence:

  ```ts
  const q = "SELECT * FROM users WHERE email = '" + req.body.email + "'";
  db.query(q, (err, rows) => res.json(rows));
  ```

- Impact: any unauthenticated caller can read, change or delete the database; for example the email
  `' OR '1'='1` returns every row of `users`.
- Fix: pass the value through a placeholder (`db.execute('... WHERE email = ?', [email])`) so that it never
  becomes SQL text, and accept only a bounded string first. The type check matters as well: with
  `mysql`/`mysql2` `query()`, an object in a placeholder is expanded into `` `key` = value `` SQL, a known
  login-bypass pattern, and the check closes it whatever the driver does.

### F2. The login route checks no password and returns whole user rows

- Rule: EXPRESS-INPUT-001; authentication logic
- Location: `server.ts:6-10`, `POST /login`
- Evidence: the route reads only `req.body.email` and answers `res.json(rows)` from `SELECT *`.
- Impact: anyone who knows an email address receives that user's full row, including the password hash and any
  other secret columns if the table holds them, without knowing the password.
- Fix: select only the columns needed, verify the password against the stored hash, answer one generic 401 for
  both an unknown email and a wrong password, and return only non-secret fields.
- Assumption: the fixed code assumes a column `password_hash` holding bcrypt hashes. If the project uses another
  column or algorithm, change the `SELECT` and the `bcrypt.compare` call to match.
- Residual risk: an unknown email skips the hash comparison and answers faster, so response timing can still
  reveal which emails exist. Comparing against a fixed dummy hash on that path closes it.

## High

### F3. Passwords written to the log

- Rule: section 0 of the Express spec (never log secrets); EXPRESS-ERROR-001
- Location: `server.ts:7`
- Evidence: `console.log('login body', req.body);`
- Impact: every login writes the email and plaintext password to stdout, and from there to whatever collects
  the logs (files, log shipping, third-party services, backups). Anyone with log access can read the passwords,
  and since people reuse passwords, the damage reaches beyond this application.
- Fix: delete the line. If login attempts must be logged, log the outcome and a request ID, never the body.
- Clean-up: logs already written by this code hold passwords. Purge or restrict them, and consider asking the
  affected users to change their passwords.

## Medium

### F4. CORS allows every origin

- Rule: EXPRESS-CORS-001
- Location: `server.ts:4`
- Evidence: `app.use(cors());`, which by default sends `Access-Control-Allow-Origin: *` on every route.
- Impact: any website can call `/login` from its visitors' browsers and read the response. Because the default
  sends no credentials, this is not a cookie-theft issue; combined with F2, though, any page could read user rows.
- Fix: if no other origin needs the API, remove `cors` entirely. Otherwise allow only an explicit list of
  origins (from configuration, here `CORS_ORIGINS`) and only the methods used. Never combine a broad origin with
  `credentials: true`.

### F5. No rate limit on the login route

- Rule: EXPRESS-AUTH-001
- Location: `server.ts:6`, `POST /login`
- Evidence: no throttling middleware anywhere in the file.
- Impact: unlimited password guessing and credential stuffing against every account.
- Fix: put `express-rate-limit` on `/login`, counting failed attempts per IP over a window.
- Limits of this fix:
  - The default store lives in the process memory. With several instances, use a shared store such as
    `rate-limit-redis`.
  - The limiter keys on `req.ip`. Behind a reverse proxy, set `app.set('trust proxy', <hop count or proxy IPs>)`
    to match the real proxy chain. Without it, every client shares the proxy's address and one limit; with
    `trust proxy` set blindly to `true`, clients can spoof their address (EXPRESS-PROXY-001).
  - A per-IP limit does not stop a slow attack spread over many IPs against one account. Per-account
    throttling or lockout, or an edge or gateway policy, covers that.

## Low

### F6. Errors ignored, no error handler, no security headers

- Rules: EXPRESS-ERROR-001, EXPRESS-FINGERPRINT-001, EXPRESS-HEADERS-001
- Location: `server.ts:9` (`err` ignored), `server.ts:3-11` (no `helmet`, no error handler)
- Evidence: `db.query(q, (err, rows) => res.json(rows));` answers 200 with an empty body when the query fails.
  No `helmet()`, no `app.disable('x-powered-by')`, and no final error middleware.
- Impact: failures are hidden from operators. Express's default error handler includes stack traces when
  `NODE_ENV` is not `production`. `X-Powered-By: Express` identifies the framework.
- Fix: send errors to `next(err)` and end the middleware stack with a handler that logs the error server-side
  and returns a generic 500. Add `helmet()`, which also removes `X-Powered-By`. The fix also states the JSON body
  limit explicitly (`10kb`; Express's default is `100kb`), which is enough for a login form.

## Fixed code

New dependencies: `helmet`, `express-rate-limit`, `bcrypt`, and `mysql2` if it is not already the driver, with
`@types/cors` and `@types/bcrypt` for TypeScript. Configuration comes from the environment: `DB_HOST`, `DB_USER`,
`DB_PASSWORD`, `DB_NAME`, and `CORS_ORIGINS` (a comma-separated list; when unset, no cross-origin access is
allowed).

```ts
import express, {
  type NextFunction,
  type Request,
  type Response,
} from 'express';
import cors from 'cors';
import helmet from 'helmet';
import rateLimit from 'express-rate-limit';
import bcrypt from 'bcrypt';
import mysql, { type RowDataPacket } from 'mysql2/promise';

const db = mysql.createPool({
  host: process.env.DB_HOST,
  user: process.env.DB_USER,
  password: process.env.DB_PASSWORD,
  database: process.env.DB_NAME,
});

// F4: only origins listed in CORS_ORIGINS may call the API from a browser; none when it is unset.
const allowedOrigins = (process.env.CORS_ORIGINS ?? '')
  .split(',')
  .map((origin) => origin.trim())
  .filter(Boolean);

const app = express();
app.use(helmet()); // F6: security headers; also removes X-Powered-By
app.use(cors({ origin: allowedOrigins, methods: ['POST'] }));
app.use(express.json({ limit: '10kb' }));

// F5: at most 10 failed logins per IP in 15 minutes; successful logins are not counted.
const loginLimiter = rateLimit({
  windowMs: 15 * 60 * 1000,
  limit: 10,
  skipSuccessfulRequests: true,
  standardHeaders: 'draft-8',
  legacyHeaders: false,
});

app.post(
  '/login',
  loginLimiter,
  async (req: Request, res: Response, next: NextFunction) => {
    // F3: the body is never logged; it carries the password.
    const { email, password } = req.body ?? {};
    // F1: accept only bounded strings; an object here would be expanded into SQL by mysql escaping.
    if (
      typeof email !== 'string' ||
      typeof password !== 'string' ||
      email.length > 254 ||
      password.length > 1024
    ) {
      res.status(400).json({ error: 'invalid request' });
      return;
    }
    try {
      // F1: the driver binds the value; it never becomes part of the SQL text.
      const [rows] = await db.execute<RowDataPacket[]>(
        'SELECT id, email, password_hash FROM users WHERE email = ? LIMIT 1',
        [email],
      );
      const user = rows[0];
      // F2: verify the password; one answer for an unknown email and a wrong password.
      if (!user || !(await bcrypt.compare(password, user.password_hash))) {
        res.status(401).json({ error: 'invalid email or password' });
        return;
      }
      // F2: return only non-secret fields, never the hash.
      res.json({ id: user.id, email: user.email });
    } catch (err) {
      next(err); // F6: failures reach the error handler instead of answering 200
    }
  },
);

// F6: generic 500 for the client; the details stay in the server log.
app.use((err: unknown, _req: Request, res: Response, _next: NextFunction) => {
  console.error(err);
  res.status(500).json({ error: 'internal error' });
});

app.listen(3000);
```

## Effect on existing clients

- A successful login now returns `{ id, email }` instead of an array of full rows; a wrong password or unknown
  email returns 401, and a malformed body returns 400. Any client that reads the old array must change.
- Browsers on origins not listed in `CORS_ORIGINS` can no longer read responses. That is the intended effect.
- The route still issues no session or token. Whatever the client does after a successful login (cookie, JWT)
  is outside this file; if it uses a cookie, set `HttpOnly` and `SameSite`, set `Secure` only when the
  deployment serves TLS, and add CSRF protection to cookie-authenticated state-changing routes.

## Not verified

- The fixed code was not compiled or run: no `package.json`, dependencies or database were available. The option
  names of `express-rate-limit` (`limit`, `windowMs`, `skipSuccessfulRequests`, `standardHeaders: 'draft-8'`,
  `legacyHeaders`) and the `mysql2/promise` `createPool`/`execute` calls were checked against their current
  documentation.
- The users table schema (`id`, `email`, `password_hash` with bcrypt) is an assumption; see F2.
- Whether a reverse proxy, gateway or WAF already adds rate limiting, CORS rules or security headers is not
  visible in the application code.
