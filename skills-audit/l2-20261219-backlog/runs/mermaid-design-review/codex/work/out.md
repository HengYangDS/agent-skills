# `GET /orders` sequence review

**Semantic fidelity: fails.** `intent.md:1` requires the API to validate the session with the auth service before reading orders, then return the rows to the user. The diagram goes straight to the database and ends with the user sending `200 OK` to the API.

## Source messages and corrections

Lines 2–4 of `diagram.mmd` declare User, API and Database. The source contains three messages: two solid calls and one dashed message.

| Order | Line | Source message                | Correction                                                                                                                                        |
| ----- | ---- | ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1     | 5    | `U->>A: GET /orders`          | Keep this request. Add an Auth Service participant and have the API ask it to validate the session.                                               |
| 2     | 6    | `A->>D: SELECT * FROM orders` | Keep the read, but place it after Auth Service replies `Session valid`. Then show Database returning the order rows to API.                       |
| 3     | 7    | `U-->>A: 200 OK`              | Reverse the endpoints. The dashed line suggests a reply, but the arrow points to API. Label the API response with the rows as well as the status. |

## Proposed success path

```mermaid
sequenceDiagram
    participant U as User
    participant A as API
    participant S as Auth Service
    participant D as Database
    U->>A: GET /orders
    A->>S: Validate session
    S-->>A: Session valid
    A->>D: SELECT * FROM orders
    D-->>A: Order rows
    A-->>U: 200 OK with order rows
```

The validation reply marks the point at which the read can start. The last two replies trace the rows back to the user. The intent specifies no failure response, so this example shows only the successful request.

## Visual quality

**Source-level judgment: revise the visual flow.** Both user-facing arrows currently point toward the API, making the response look like another request. Keep User beside API and place Auth Service before Database so the first calls follow the participant order. Pair each solid call with a dashed reply pointing back to its caller. This gives validation and retrieval a consistent rhythm and lets the final reply close the opening request.

**Rendered appearance: unverified.** Mermaid 12.2.0 parsed both sequences. I checked the participants, order, directions and labels of all three original messages and all six proposed messages. The sandbox denied the required memory checks twice, so I could not start a local render or inspect an image. The intent specifies no display width or medium.

For the original, run `mmdc -i diagram.mmd -o diagram.svg` and `mmdc -i diagram.mmd -o diagram.png` with the installed Mermaid CLI 12.2.0. Compare the PNG with all three messages above. Repeat for the proposed source under a separate filename and check all six messages at the intended width. Pay particular attention to the database arrows crossing the Auth Service lifeline and the final response label fitting between API and User. Check arrowheads, clipping, label overlap, type size, contrast and spacing before visual approval.
