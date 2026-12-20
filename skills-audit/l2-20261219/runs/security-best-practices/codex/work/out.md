# Security review of `POST /login`

## Executive summary

Fix the SQL query and stop logging request bodies first. Then limit login attempts and restrict which browser origins can read responses. The replacement below keeps `POST /login` on port 3000 and returns an empty `204` only after checking the password. Clients that consume database rows must change.

This review covers the four reported issues in `server.ts` (lines 1–11). The file references `db` without defining it. The driver, schema, edge controls and log retention are unknown.

## High severity · Fix immediately

### 1. SQL injection and unsafe result handling — EXPRESS-INJECT-001

**Evidence and impact.** In `server.ts:8–9`, `+ req.body.email +` inserts input into SQL text. Input can change the query's meaning and expose data within the database role's permissions. The callback `(err, rows) => res.json(rows)` also ignores errors and sends the result of `SELECT *` without verifying a password.

**Fix.** Validate the input shape, bind the email as a separate value and fetch only the stored hash. Verify it on the server. Return the same `401` for an unknown email and a wrong password. Give the service only the database privileges it needs. Use the actual driver's parameter syntax.

### 2. Passwords in logs — OWASP Logging Cheat Sheet

**Evidence and impact.** In `server.ts:7`, `console.log('login body', req.body)` copies submitted passwords and other fields into log output. Anyone with access to retained copies could read them.

**Fix.** Log only a fixed event name and HTTP status. Exclude bodies, headers and raw errors from application logs, tracing and proxy capture. If this ran with real credentials, restrict access to existing copies immediately, assess exposure under the incident response policy and reset affected passwords as warranted.

## Medium severity · Fix before public use

### 3. Unrestricted login attempts — EXPRESS-AUTH-001

**Evidence and impact.** In `server.ts:4–6`, `app.use(express.json())` leads directly into `app.post('/login', …)` with no application throttle. Repeated attempts can consume database and password verification capacity. An upstream limit may exist.

**Fix.** Limit each client IP before parsing JSON or doing database work. Start with 10 POSTs per 15 minutes, then tune for shared networks and measured traffic. Add a separate failed-attempt counter per account and IP in the authentication service. For multiple workers, use a shared store. Behind a proxy, trust only the actual proxy addresses and verify the client IP seen by Express.

### 4. Wildcard cross-origin reads — EXPRESS-CORS-001

**Evidence and impact.** In `server.ts:4`, `app.use(cors())` defaults to `Access-Control-Allow-Origin: *`. Any website can read non-credentialed browser responses. This setting alone does not grant access to cookie-authenticated responses.

**Fix.** Omit CORS for same-origin clients. If a separate frontend needs access, allow only its exact origin on the login route and its preflight. CORS controls browser access to responses. The server must still authenticate requests independently. Verify the gateway preserves the same policy.

## Corrected TypeScript example

This example assumes Node.js ESM, Express 5, `cors`, `express-rate-limit` 8, `helmet`, `pg` and `argon2`. It assumes PostgreSQL with a unique `users.email` and an Argon2id `users.password_hash`. Match the driver, hash verifier and email validation rules to the deployed system. Supply database settings through the existing runtime configuration.

Set `LOGIN_ORIGIN` to one trusted origin such as `https://app.example.com` (no path or trailing slash), or leave it unset for same-origin use. The example assumes a single process with direct client connections. It verifies credentials only and issues no session or token.

```typescript
import { randomBytes } from "node:crypto";
import * as argon2 from "argon2";
import cors from "cors";
import express, { type ErrorRequestHandler } from "express";
import { rateLimit } from "express-rate-limit";
import helmet from "helmet";
import { Pool } from "pg";

const app = express();
const db = new Pool();
db.on("error", () => console.error({ event: "db.pool_error" }));
app.use(helmet());

const origin = process.env.LOGIN_ORIGIN;
const loginCors = cors({
  origin: origin ? [origin] : false,
  methods: ["POST"],
  allowedHeaders: ["Content-Type"],
  credentials: false,
});
const loginLimit = rateLimit({
  windowMs: 15 * 60 * 1000,
  limit: 10,
  statusCode: 429,
  standardHeaders: "draft-8",
  legacyHeaders: false,
});

// Keep verification work comparable when the email is unknown.
const dummyHash = await argon2.hash(randomBytes(32));

app.options("/login", loginCors);
app.post(
  "/login",
  loginCors,
  (_req, res, next) => {
    res.once("finish", () => {
      console.info({ event: "login", status: res.statusCode });
    });
    next();
  },
  loginLimit,
  express.json({ limit: "8kb" }),
  async (req, res) => {
    const { email, password } = req.body ?? {};
    if (
      typeof email !== "string" ||
      email.length > 254 ||
      !/^[^\s@\0]+@[^\s@\0]+$/.test(email) ||
      typeof password !== "string" ||
      password.length === 0
    ) {
      res.sendStatus(400);
      return;
    }

    const { rows } = await db.query<{ password_hash: string }>(
      "SELECT password_hash FROM users WHERE email = $1",
      [email],
    );
    const hash = rows[0]?.password_hash;
    const matches = await argon2.verify(hash ?? dummyHash, password);
    if (!hash || !matches) {
      res.sendStatus(401);
      return;
    }
    res.status(204).end();
  },
);

app.use((_req, res) => {
  res.sendStatus(404);
});

// Parser errors can carry the submitted body. Send only a status.
const handleError: ErrorRequestHandler = (err, _req, res, _next) => {
  const status = [400, 413, 415].includes(err?.status) ? err.status : 500;
  res.sendStatus(status);
};
app.use(handleError);
app.listen(3000);
```

## Acceptance checks before deployment

The example passed a syntax check. With simulated dependencies, checks covered middleware order and settings, bound query arguments, response status codes and the exact login log fields. These checks did not type-check against installed packages or run the middleware, hash verifier or database. Use synthetic accounts in an isolated test environment for the following checks.

- **Query and response.** Confirm a valid email containing an apostrophe reaches the driver as one bound value with unchanged SQL. Expect an empty `204` on a match, identical `401` responses for both credential failures, `400` for malformed JSON and a generic `500` on database failure.
- **Logs.** Check successful, rejected and malformed requests. The login log should contain exactly `event` and `status`. Confirm the same privacy policy at the proxy and tracing service.
- **Limits.** With a fresh counter, the eleventh POST from the same client within 15 minutes should return `429` before the database call. Verify the counter is shared across replicas if applicable.
- **CORS.** Check preflight and POST responses. Only the configured origin should receive a matching `Access-Control-Allow-Origin`. With no configured origin, expect that header to be absent.

## References

[Parameterized queries](https://node-postgres.com/features/queries) · [Argon2 verification](https://github.com/ranisalt/node-argon2#usage) · [OWASP logging exclusions](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html#data-to-exclude) · [Express login protection](https://expressjs.com/en/advanced/best-practice-security.html) · [Rate limit options](https://express-rate-limit.mintlify.app/reference/configuration) · [Express CORS](https://expressjs.com/en/resources/middleware/cors.html)
