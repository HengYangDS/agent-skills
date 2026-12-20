# Review: diagram.mmd against intent.md

## Verdict

- Semantic fidelity: **fail**. The diagram drops the auth step entirely, invents a response from the wrong party, and never shows the rows coming back.
- Visual quality: **acceptable for its size, with one semantic defect visible in the render** — the dashed `200 OK` arrowhead points at the API, so it reads as "User replies 200 OK to API".

Rendered with mermaid-cli 12.2.0 to PNG and inspected (Chrome executable via a temporary `-p` config). Source has 7 lines, 3 messages.

## Message ledger (source, in order)

| # | Line | Message | Verdict |
|---|------|---------|---------|
| 1 | 5 | `U->>A: GET /orders` | OK — request enters the API |
| 2 | 6 | `A->>D: SELECT * FROM orders` | Premature — runs before any session check |
| 3 | 7 | `U-->>A: 200 OK` | Wrong sender and wrong direction |

## Semantic defects (against intent.md)

1. **Auth service is missing.** intent.md requires the API to validate the session with the auth service before reading orders. There is no `Auth` participant and no validation message, so the diagram shows an unauthenticated read.
2. **Order of operations is wrong.** The database query (line 6) happens first; validation must precede it.
3. **Response direction is inverted.** `U-->>A: 200 OK` (line 7) sends the response from the User to the API. It should be `A-->>U`. In the render the arrowhead sits on the API lifeline, so the picture confirms the error.
4. **Database return is missing.** The rows read from the database never travel back to the API; the flow jumps from `SELECT` to `200 OK`.
5. **Response label hides the payload.** intent.md says the API returns the rows; `200 OK` alone omits that. Use `200 OK with rows` (or similar).
6. **Unspecified auth outcome.** intent.md does not say what happens when validation fails. The corrected diagram below states the happy path only; if a failure branch is wanted, add an `alt` block — do not invent it silently.

## Visual observations (from the inspected render)

- No clipping or overlap; labels are legible and fit between lifelines.
- The `200 OK` return arrow sits close to the bottom participant boxes and the vertical spacing is compressed; adding the Auth participant and two more messages will fix this naturally.
- Participant order matters: place `Auth` between `API` and `Database`, or before `API`, so the auth arrows do not cross the database arrows. Putting `Auth` to the right of `API` and `Database` further right avoids crossings in the corrected flow.

## Corrected diagram (proposed diagram.mmd)

```mermaid
sequenceDiagram
    participant U as User
    participant A as API
    participant Auth as Auth Service
    participant D as Database
    U->>A: GET /orders
    A->>Auth: Validate session
    Auth-->>A: Session valid
    A->>D: SELECT * FROM orders
    D-->>A: Order rows
    A-->>U: 200 OK with rows
```

Checks for the corrected source: 4 participants; 6 messages in the order request → validate → valid → query → rows → response; every return is dashed and points back to its caller; `Auth` and `Database` never appear as senders of a response to the User.

## Unresolved limits

- Whether a failed-validation branch should be shown is not stated in intent.md; the corrected diagram shows the happy path only.
- No display-size target was given, so legibility was judged at native render size only.
