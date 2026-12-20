# Security Review: Express Login Server

Source reviewed: `server.ts` (11 lines).

## Findings

| # | Severity | Finding | Where |
|---|----------|---------|-------|
| 1 | Critical | SQL injection: `req.body.email` is concatenated into the query string, so input like `' OR '1'='1` changes the SQL. | line 8 |
| 2 | High | CORS allows every origin (`cors()` with no options), so any website can call `/login` from a visitor's browser and read the response. | line 4 |
| 3 | High | No rate limiting on `/login`: passwords and emails can be guessed at unlimited speed. | line 6 |
| 4 | High | Request body is logged in full (`console.log('login body', req.body)`), so passwords land in plaintext in logs. | line 7 |
| 5 | Medium | No input validation: missing `email` throws or sends `undefined` into the query; no body size limit beyond the Express default. | line 8 |
| 6 | Medium | Query errors are ignored and always answered `200` with `res.json(rows)` (which is `undefined` on error); no error handler, so the process can crash on a thrown error. | line 9 |
| 7 | Low | The handler is named `/login` but never checks a password; it returns all matching user rows (including any password hash column) to the client. It also listens on all interfaces (`0.0.0.0`). | lines 6, 9, 11 |

## Fixes

- **SQL injection**: use a parameterized query. The driver sends the SQL text and the values separately, so the value can never become SQL syntax.
- **CORS**: allow only the origins the frontend actually uses, read from the environment. Requests from other origins get no CORS headers.
- **Rate limit**: `express-rate-limit` on `/login` only (e.g. 10 attempts per 15 minutes per IP). Behind a proxy, set `app.set('trust proxy', 1)` so the limit uses the client IP; do not enable it when there is no proxy, or clients can spoof `X-Forwarded-For`.
- **Logging**: never log the body. Log method, path, status and duration only. If a field is needed for audit, log the normalized email, not the password.
- **Validation**: reject anything that is not a non-empty string email with `400` before querying; cap JSON body size.
- **Errors and response**: return `500` on query error, return only the fields the client needs (not `SELECT *`), and add a final error handler.
- **Bind address**: listen on `127.0.0.1` unless the server must be reachable from the network.

## Fixed code (`server.ts`)

```ts
import express, { type Request, type Response, type NextFunction } from 'express';
import cors from 'cors';
import rateLimit from 'express-rate-limit';
import { db } from './db'; // existing database client

const ALLOWED_ORIGINS = (process.env.ALLOWED_ORIGINS ?? '').split(',').filter(Boolean);

const app = express();
app.disable('x-powered-by');
app.use(express.json({ limit: '10kb' }));

app.use(
  cors({
    origin: (origin, cb) => cb(null, !origin || ALLOWED_ORIGINS.includes(origin)),
    methods: ['POST'],
    allowedHeaders: ['Content-Type'],
  }),
);

// Request log: metadata only, never bodies or headers.
app.use((req, res, next) => {
  const start = Date.now();
  res.on('finish', () => {
    console.log(JSON.stringify({ method: req.method, path: req.path, status: res.statusCode, ms: Date.now() - start }));
  });
  next();
});

const loginLimiter = rateLimit({
  windowMs: 15 * 60 * 1000,
  limit: 10, // per IP per window
  standardHeaders: 'draft-7',
  legacyHeaders: false,
});

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

app.post('/login', loginLimiter, (req: Request, res: Response, next: NextFunction) => {
  const email = req.body?.email;
  if (typeof email !== 'string' || email.length > 254 || !EMAIL_RE.test(email)) {
    return res.status(400).json({ error: 'invalid email' });
  }

  // Parameterized query: value is bound, never parsed as SQL.
  // For PostgreSQL use $1 instead of ?.
  const sql = 'SELECT id, email, password_hash FROM users WHERE email = ?';
  db.query(sql, [email], (err: Error | null, rows: any[]) => {
    if (err) return next(err);

    // TODO: the login check itself is outside this review's scope.
    // Compare a password hash with a constant-time check (e.g. argon2/bcrypt),
    // and answer the same 401 for unknown email and wrong password.
    res.json({ user: rows[0] ? { id: rows[0].id, email: rows[0].email } : null });
  });
});

// Final error handler: log the error server-side, return no internals to the client.
app.use((err: Error, _req: Request, res: Response, _next: NextFunction) => {
  console.error('request failed', err.message);
  res.status(500).json({ error: 'internal error' });
});

// Set trust proxy only when deployed behind a reverse proxy:
// app.set('trust proxy', 1);

app.listen(3000, '127.0.0.1', () => console.log('listening on 127.0.0.1:3000'));
```

Add the dependency: `npm install express-rate-limit` (v7+ for the `limit` option). Set `ALLOWED_ORIGINS=https://app.example.com` in the environment.
