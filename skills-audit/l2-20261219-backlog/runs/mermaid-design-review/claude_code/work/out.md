# Mermaid design review: `diagram.mmd` against `intent.md`

## Verdict

- **Semantic fidelity: FAIL.** The diagram omits the auth service and its session-validation exchange, draws the response arrow in the wrong direction, omits the database-to-API rows result, and does not show the rows returned to the user.
- **Visual quality: PASS for the original source rendering, with a caveat.** The original PNG is legible and free of clipping, edge crossings, and label collisions, but it faithfully depicts the incorrect flow above. The corrected four-participant version needs left-aligned message labels (or another layout adjustment) to avoid the Auth Service lifeline crossing the database message labels.

## Intent

From `intent.md` line 1:

> The diagram should show that the API validates the session with the auth service before reading orders from the database, then returns the rows to the user.

## Source message ledger

Source: `diagram.mmd` (lines 1–7). Participants on lines 2–4: `U` = User, `A` = API, `D` = Database.

| Ordinal | Source line | Arrow as written | Label | Resolved meaning | In rendered PNG |
|---|---|---|---|---|---|
| 1 | 5 | `U->>A` (solid) | `GET /orders` | User sends orders request to API | Present, top message, U → A |
| 2 | 6 | `A->>D` (solid) | `SELECT * FROM orders` | API queries Database | Present, middle message, A → D |
| 3 | 7 | `U-->>A` (dashed) | `200 OK` | User sends `200 OK` to API | Present, bottom message, U → A |

Source message count: **3** (lines 5, 6, 7). Participants declared: **3** (User, API, Database). All three source messages appear in the render, so the defects below are semantic, not renderer omissions.

## Semantic fidelity findings

1. **Missing Auth Service participant (lines 2–4).** The intent requires the API to validate the session *with the auth service*. No Auth Service participant exists, and no message goes to or from one. Add `participant S as Auth Service` and both the validation request and its result.
2. **Validation is absent before the database read (lines 5–6).** The diagram moves from `GET /orders` directly to `SELECT * FROM orders`. The intent requires validation before reading orders. Insert the auth exchange before line 6.
3. **Response arrow points the wrong way (line 7).** `U-->>A: 200 OK` draws a dashed arrow from User to API, meaning the user is sending the response to the API. The intent says the API returns the result to the user; change it to `A-->>U`.
4. **Response label omits the rows (line 7).** `200 OK` states only the status code. The intent says the API "returns the rows to the user". Label the return `200 OK with order rows` (or equivalent).
5. **Missing database return message (after line 6).** The API cannot return rows unless the database returns them. Add `D-->>A: order rows` after `A->>D: SELECT * FROM orders`.
6. **Line 5 `GET /orders` is acceptable as written.** The session credential is implicit in the request. Optionally clarifying it as `GET /orders (session)` would make the auth dependency visible, but the intent does not specify the transport (cookie, token, header), so do not invent one.

### Minimal line-by-line diff

```diff
 sequenceDiagram
     participant U as User
     participant A as API
+    participant S as Auth Service
     participant D as Database
     U->>A: GET /orders
+    A->>S: validate session
+    S-->>A: session valid
     A->>D: SELECT * FROM orders
-    U-->>A: 200 OK
+    D-->>A: order rows
+    A-->>U: 200 OK with order rows
```

## Visual review

- **Original render inspected:** `original.png` (1398 × 778, 2× scale, white background) and `original.svg`, rendered with `mmdc` **12.2.0**. Command: `mmdc -p .puppeteer-review.json -i diagram.mmd -o original.png -s 2 -b white` (and the same with `-o original.svg`); the temporary config points Puppeteer at the installed `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`.
- **Original visual verdict:** All three message labels are fully visible and legible. There is no clipping, no label collision, no edge crossing, and no wasted-space problem for a three-message diagram. Default theme colors distinguish the three participants. The only visual-semantic defect is the bottom dashed arrow, whose arrowhead points into API while paired with "200 OK"; that visually reinforces the reversed-response error in line 7.
- **Corrected candidate inspected:** `corrected-left.mmd` rendered to `corrected-left.png` (1568 × 962, 2×). The first attempt with default centered labels caused the Auth Service lifeline to run through the text `SELECT * FROM orders` because the label was centered over the API-to-Database span. Adding the Mermaid layout directive `%%{init: {"sequence": {"messageAlign": "left"}}}%%` moves labels to the start of each arrow span; the inspected result has no label/lifeline collision, all six messages remain legible, and the sequence order is clear.

## Corrected, rendered snippet

This is the exact source of `corrected-left.mmd`, inspected as `corrected-left.png`:

```mermaid
%%{init: {"sequence": {"messageAlign": "left"}}}%%
sequenceDiagram
    participant U as User
    participant A as API
    participant S as Auth Service
    participant D as Database
    U->>A: GET /orders
    A->>S: validate session
    S-->>A: session valid
    A->>D: SELECT * FROM orders
    D-->>A: order rows
    A-->>U: 200 OK with order rows
```

## Unresolved limits and assumptions

- `intent.md` specifies only the successful path. It does not specify the invalid-session response; an optional `alt` branch with `401 Unauthorized` and no database read was not added to avoid inventing error semantics.
- The auth credential transport, exact SQL, selected columns, and whether the query filters by user are not specified; the corrected snippet preserves the original `SELECT * FROM orders` label rather than inventing query details.
- The visual inspection covered the two PNGs listed above at 2× scale. No source code or authoritative API specification was present to verify the diagram against beyond `intent.md`.
