## Summary

`fetch` now retries on `TimeoutError` with exponential backoff (1, 2, 4 seconds) for up to `attempts` tries, default 3, and re-raises the last `TimeoutError` once they are used up. The signature changes from `fetch()` to `fetch(url, attempts=3)`, so every caller must pass a URL.

## Motivation

A single transient timeout ended the fetch immediately. The retry loop absorbs short timeouts without touching callers beyond the new `url` argument.

## Testing

`PYTHONPATH=. python3 -m pytest tests/test_retry.py` passes (1 test). A plain `python3 -m pytest` from the repo root fails at collection with `ModuleNotFoundError: No module named 'client'`.

The test only asserts `fetch is not None`. It passes whether or not retry works, so the retry loop itself is untested.

## Review notes

Reading order:

1. `client.py` — the whole change is this function.
2. `tests/test_retry.py` — check it against the claims above.

Points to look at in `client.py`:

- The loop sleeps after the final failed attempt too, before `raise`, adding a wasted 4-second wait to the error path.
- The bare `raise` sits outside the `except` block; it re-raises the last `TimeoutError`, which is intended, but confirm you agree with relying on that.
