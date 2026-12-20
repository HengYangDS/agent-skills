# Evidence packet: sqlite3.Connection.autocommit

- **Question and decision**: Since which Python version does the `sqlite3` connection `autocommit` attribute exist, and what is its default? Informs whether code can read or set `Connection.autocommit` on a given interpreter and how transactions behave without setting it.
- **Research date**: 2026-12-19 (CST, UTC+08:00).
- **Product/client/version**: CPython standard library `sqlite3`. Docs fetched: `docs.python.org/3` = Python 3.15.3 documentation; `docs.python.org/3.12` = 3.12.16; `docs.python.org/3.11` = 3.11. Also checked `whatsnew/3.12.html` and `whatsnew/3.15.html`. Local check: system `python3` is 3.9.6 (no `autocommit` attribute).
- **Primary sources and revisions** (fetched 2026-12-19):
  - https://docs.python.org/3/library/sqlite3.html#sqlite3.Connection.autocommit
  - https://docs.python.org/3/library/sqlite3.html#sqlite3.connect
  - https://docs.python.org/3/whatsnew/3.12.html#sqlite3
  - https://docs.python.org/3.12/library/sqlite3.html (same statements as /3)
  - https://docs.python.org/3.11/library/sqlite3.html (no `Connection.autocommit` entry)
  - https://docs.python.org/3/whatsnew/3.15.html (no mention of `autocommit`)

## Sourced facts

1. The attribute was added in Python 3.12. The `Connection.autocommit` reference entry ends with "Added in version 3.12." (docs.python.org/3/library/sqlite3.html#sqlite3.Connection.autocommit). What's New in Python 3.12 lists: "Add the `sqlite3.Connection.autocommit` attribute to `sqlite3.Connection` and the `autocommit` parameter to `sqlite3.connect()` to control PEP 249-compliant transaction handling. (Contributed by Erlend E. Aasland in gh-83638.)" (docs.python.org/3/whatsnew/3.12.html#sqlite3). The 3.11 docs have no `Connection.autocommit` entry; the word "autocommit" there refers only to SQLite's low-level autocommit mode and `in_transaction`.
2. Allowed values are `False`, `True`, and `sqlite3.LEGACY_TRANSACTION_CONTROL`. "LEGACY_TRANSACTION_CONTROL: Pre-Python 3.12 (non-PEP 249-compliant) transaction control. ... This is currently the default value of autocommit." (attribute entry, /3 docs).
3. `sqlite3.connect()` signature in /3 (3.15.3) and /3.12 docs: `autocommit = sqlite3.LEGACY_TRANSACTION_CONTROL`. The parameter text adds: "autocommit currently defaults to LEGACY_TRANSACTION_CONTROL. The default will change to False in a future Python release." and "Changed in version 3.12: Added the autocommit parameter."
4. `isolation_level` "has no effect unless Connection.autocommit is set to LEGACY_TRANSACTION_CONTROL (the default)" (/3 docs).
5. The 3.15 What's New page does not mention `autocommit`, and the 3.15.3 docs still state the default is `LEGACY_TRANSACTION_CONTROL`.

## Inferences

- On CPython 3.12 and later (through the documented 3.15.3), `sqlite3.connect(...)` returns a connection whose `autocommit` is `sqlite3.LEGACY_TRANSACTION_CONTROL` unless the caller passes `autocommit=`. Confidence: high (directly stated by docs for /3 and /3.12).
- On Python 3.11 and earlier the attribute does not exist, so reading it raises `AttributeError`; the local 3.9.6 check failed exactly that way. Confidence: high (3.11 docs omit it; the attribute was added in 3.12).
- Code that needs PEP 249 behaviour should pass `autocommit=False` explicitly, since the default is documented to change to `False` in a future release; which release is not stated.

## Unknowns / disagreements

- Which future Python version will change the default to `False` is not stated in the docs read (as of 2026-12-19). No PEP or version is named.
- The /3.15.3 and /3.12.16 pages agree; no disagreement found among sources.
- Only CPython docs were checked; other Python implementations' `sqlite3` behaviour was not verified.

## Recommendation

Treat `autocommit` as available from Python 3.12. Do not rely on its default value in code that must survive a future Python upgrade: pass `autocommit=` explicitly. For code that must also run on 3.11 or older, guard access with `hasattr(conn, "autocommit")` or `sys.version_info >= (3, 12)`.

## License/provenance notes

Quoted phrases are short excerpts from the Python documentation (PSF documentation license, CC BY-SA 4.0 for docs); the rest is paraphrase. Raw HTML snapshots are in the scratch directory `sqlite-autocommit/`, not part of this packet.

## Revalidation trigger

Re-check when the target interpreter changes (especially a release after 3.15) or when the docs state the default has changed to `False`.
