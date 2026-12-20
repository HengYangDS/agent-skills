# Python `sqlite3.Connection.autocommit`

Research date: 2026-12-19 (Asia/Shanghai)

## Sourced facts

- **Introduced in Python 3.12.** The [Python 3.12 release notes](https://docs.python.org/3.12/whatsnew/3.12.html#sqlite3) list both the `sqlite3.Connection.autocommit` attribute and the `autocommit` keyword argument to `sqlite3.connect()`.
- **Default: `sqlite3.LEGACY_TRANSACTION_CONTROL`.** The [Python 3.12](https://docs.python.org/3.12/library/sqlite3.html#sqlite3.Connection.autocommit) and [Python 3.15](https://docs.python.org/3.15/library/sqlite3.html#sqlite3.Connection.autocommit) references agree: omitting `autocommit` preserves pre-3.12 transaction handling. They recommend `False`, but it is not the default.

## Inference

Code that relies on this standard-library attribute without a fallback requires Python 3.12 or later.

## Unknown

The [Python 3.15 `sqlite3.connect()` documentation](https://docs.python.org/3.15/library/sqlite3.html#sqlite3.connect) says the default will change to `False` but does not specify which release will make that change.
