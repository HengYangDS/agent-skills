## Summary

`fetch(url, attempts=3)` adds exponential backoff for transient timeouts. Only `TimeoutError` triggers a retry, with three attempts total by default. Callers that used `fetch()` must now pass a URL.

## Motivation

The previous client made one attempt and left recovery to callers. Backoff gives the service time to recover, at the cost of making the caller wait between attempts.

## Testing

`PYTHONPATH=. pytest -q -p no:cacheprovider tests/test_retry.py` passed (1 test). It only checks that `fetch` is not `None`. It never calls the function.

I also checked the default retry loop with a stubbed `http_get` and recorded sleep calls instead of waiting:

- Two timeouts followed by success: `fetch` requested delays of 1 and 2 seconds, then returned the third result.
- Three timeouts: `fetch` requested another 4 seconds of sleep after the last attempt. The bare `raise` outside the handler then produced `RuntimeError` instead of `TimeoutError`.

## Review notes

Recommended reading order:

1. `client.py` — Start with `fetch` and its call to `http_get(url)`. As on `main`, the module neither defines nor imports `http_get`. Without a stub, `fetch(url)` raised `NameError` before any retry. Should the final timeout propagate immediately without another sleep?
2. `tests/test_retry.py` — Compare the assertion with the two cases above. Both need regression coverage for the call count, delays, and final result or exception.
