# Evidence packet: `sqlite3.Connection.autocommit`

- **Research date:** 2026-12-19
- **Bounded question:** Since which Python version does the `sqlite3.Connection.autocommit` attribute exist, and what is its default?
- **Decision informed:** Whether code may rely on `Connection.autocommit` (and the `connect(..., autocommit=...)` keyword) on a given Python version, and which transaction-control model a new connection starts in.

## Answer

`sqlite3.Connection.autocommit` was added in **Python 3.12** (along with the `autocommit` keyword parameter to `sqlite3.connect()`). Its default is **`sqlite3.LEGACY_TRANSACTION_CONTROL`** (numeric value `-1`), which keeps the pre-3.12, non-PEP-249 transaction behaviour controlled by `isolation_level`. The official documentation states that the default will change to `False` in a future Python release; as of the Python 3.15.3 docs fetched for this research, it has not yet changed.

## Primary sources (all official Python documentation)

1. **Stable/current docs ("Python 3.15.3 documentation")**
   - Attribute: https://docs.python.org/3/library/sqlite3.html#sqlite3.Connection.autocommit
   - Constant: https://docs.python.org/3/library/sqlite3.html#sqlite3.LEGACY_TRANSACTION_CONTROL
   - `connect()`: https://docs.python.org/3/library/sqlite3.html#sqlite3.connect
   - Snapshot: `sources/sqlite3-current.html`
2. **Python 3.12 docs ("Python 3.12.16 documentation")**
   - https://docs.python.org/3.12/library/sqlite3.html#sqlite3.Connection.autocommit
   - Snapshot: `sources/sqlite3-3.12.html`
3. **Python 3.11 docs ("Python 3.11.18 documentation")** — used to confirm the attribute is absent before 3.12
   - https://docs.python.org/3.11/library/sqlite3.html
   - Snapshot: `sources/sqlite3-3.11.html`
4. **Python 3.14 docs ("Python 3.14.11 documentation")**
   - https://docs.python.org/3.14/library/sqlite3.html
   - Snapshot: `sources/sqlite3-3.14.html`
5. **Python 3.12 What's New**
   - https://docs.python.org/3/whatsnew/3.12.html (sqlite3 section)
   - Snapshot: `sources/whatsnew-3.12.html`

## Sourced facts (quoted from the official docs)

- **Added in 3.12 — attribute.** The `sqlite3.Connection.autocommit` attribute section ends with "Added in version 3.12." (present in the 3.12, 3.13, 3.14 and current 3.15.3 docs; the anchor `sqlite3.Connection.autocommit` does not exist in the 3.11 docs).
- **Added in 3.12 — `connect()` parameter.** The `sqlite3.connect()` reference lists `autocommit=sqlite3.LEGACY_TRANSACTION_CONTROL` as a keyword-only parameter and states "Changed in version 3.12: Added the autocommit parameter."
- **What's New 3.12.** "Add the `sqlite3.Connection.autocommit` attribute to `sqlite3.Connection` and the `autocommit` parameter to `sqlite3.connect()` to control PEP 249-compliant transaction handling. (Contributed by Erlend E. Aasland in gh-83638.)"
- **Allowed values and default.** The attribute section says `autocommit` has three allowed values: `False` (PEP 249-compliant; recommended), `True` (SQLite autocommit mode), and `LEGACY_TRANSACTION_CONTROL` ("Pre-Python 3.12 (non-PEP 249-compliant) transaction control… This is currently the default value of autocommit.").
- **`connect()` default note.** The `autocommit` parameter description says: "autocommit currently defaults to LEGACY_TRANSACTION_CONTROL. The default will change to False in a future Python release." (This sentence appears in the 3.12, 3.13, 3.14 and current 3.15.3 docs.)
- **Constant meaning.** `sqlite3.LEGACY_TRANSACTION_CONTROL` — "Set autocommit to this constant to select old style (pre-Python 3.12) transaction control behaviour."
- **Interaction with `isolation_level`.** "The `isolation_level` attribute has no effect unless `autocommit` is `LEGACY_TRANSACTION_CONTROL`."

## Supporting observation (local runtime, not official documentation)

On the host, Python 3.14.11 reports:

- `hasattr(sqlite3.Connection, 'autocommit')` → `True`
- `sqlite3.LEGACY_TRANSACTION_CONTROL` → `-1`
- `sqlite3.connect(':memory:').autocommit` → `-1` (`== sqlite3.LEGACY_TRANSACTION_CONTROL`)
- `sqlite3.connect(':memory:').isolation_level` → `''`
- `sqlite3.connect(':memory:', autocommit=True).autocommit` → `True`; `autocommit=False` → `False`
- `sqlite3.connect.__text_signature__` includes `*, autocommit=sqlite3.LEGACY_TRANSACTION_CONTROL`

## Inference

- The numeric value `-1` for `LEGACY_TRANSACTION_CONTROL` is **not stated in the fetched documentation prose**; it was observed from the local Python 3.14.11 runtime. It is consistent with the documented default being that constant. (Confidence: high for 3.14; not checked against the 3.12 runtime directly.)
- The statement "the default will change to `False` in a future Python release" was still present in the current docs (3.15.3) at fetch time, so as of 2026-12-19 the documented default remains `LEGACY_TRANSACTION_CONTROL`. Whether the change lands in a later pre-release or future version is not inferable from these stable-docs snapshots alone.

## Unknown / not verified

- The exact numeric value of `LEGACY_TRANSACTION_CONTROL` in the documentation text (docs name the constant only); observed as `-1` locally in 3.14.11.
- Whether any alpha/beta/RC documentation or development branch has already changed the default to `False`; only the stable docs (3.11–3.15.3) were checked.
- Behaviour on Python 3.12.x specifically was verified from the 3.12 documentation, not by executing a 3.12 interpreter.

## Recommendation

For code that must run on Python 3.12+, `Connection.autocommit` and the `connect(autocommit=...)` keyword are available. Do not assume the default is `False`: pass `autocommit=False` explicitly if PEP 249-compliant behaviour is wanted, or do not read/write `connection.autocommit` on versions before 3.12 (feature-detect with `hasattr` or guard on `sys.version_info >= (3, 12)`).
