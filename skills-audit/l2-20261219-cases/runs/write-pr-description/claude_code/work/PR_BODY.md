## Summary

`fetch` now retries `http_get` when it raises `TimeoutError`, up to `attempts` times (default 3), sleeping `2 ** i` seconds after each timeout. It also now takes the request URL and an optional attempt count: `fetch(url, attempts=3)`. Callers that call `fetch()` with no arguments will fail.

## Motivation

A single transient request timeout ended the request immediately. Retrying a few times with exponential backoff lets the request succeed once the timeout clears.

Only `TimeoutError` is retried. Any other exception propagates on the first attempt.

## Testing

No test run is recorded on the branch, and the added `tests/test_retry.py` does not exercise the change: it imports `fetch` and asserts `fetch is not None`, so it passes whether or not retry works. Retry, backoff, and the exhausted-attempts path are untested.

## Review notes

Recommended reading order:

1. `client.py` — the entire production change is these 11 lines.
2. `tests/test_retry.py` — decide whether the placeholder test should land as-is or be replaced before merge.

Points to look at in `client.py`:

- The bare `raise` at the end of `fetch` is outside the `except` block. When the last attempt times out, Python raises `RuntimeError: No active exception to reraise` instead of the `TimeoutError`. I confirmed this with a standalone Python 3 snippet. Raising inside the handler, or saving the exception and re-raising it, fixes it.
- `time.sleep(2 ** i)` runs after the final attempt too. With the default `attempts=3`, an exhausted call sleeps 1s, 2s, then 4s before failing.
- `http_get` is still not defined or imported in `client.py`; that is unchanged from `main`.
