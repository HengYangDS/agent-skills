# example.com API client - usage

`client.py` is a synchronous, dependency-free (stdlib only) client for `https://api.example.com/v1`.

## Quick start

```python
from client import Client, APIError, RateLimitError

cli = Client("YOUR_API_KEY")          # X-API-Key: YOUR_API_KEY
item = cli.get("items/1", {"expand": "owner"})
created = cli.post("items", {"name": "widget"})
```

- `base_url` defaults to `https://api.example.com/v1`; override it for staging.
- `api_key_header` defaults to `X-API-Key`. For `Authorization: Bearer <key>`, pass
  `api_key_header="Authorization"` and `api_key="Bearer <key>"`.
- `get(path, params)`, `post(path, json_body)` and `request(method, path, params=, json_body=, headers=)`.
  Path segments are URL-quoted; `None` params are dropped.
- Returns the decoded JSON body, the raw text for non-JSON replies, or `None` for an empty body (e.g. 204).

## Retries, timeouts, rate limits

- `timeout=10.0` seconds per attempt; `max_retries=3`.
- Retried: 429 on any method (waits for `Retry-After`, seconds or HTTP-date; if it exceeds
  `max_retry_after=60` the `RateLimitError` is raised at once), and 5xx or connection/timeout
  failures on idempotent methods only (GET, HEAD, PUT, DELETE). POST is retried on 429 only.
- Backoff between attempts: `min(max_backoff, backoff_factor * 2**attempt)` plus up to
  `backoff_factor` of jitter (defaults 0.5 s, cap 30 s).

## Errors

All errors subclass `APIError` and carry `.status` and `.body`:

| Exception | When |
| --- | --- |
| `ValidationError` | 400, 422 |
| `AuthenticationError` | 401 |
| `PermissionDeniedError` | 403 |
| `NotFoundError` | 404 |
| `RateLimitError` | 429 (`.retry_after` in seconds, or `None`) |
| `ServerError` | 5xx |
| `APIConnectionError` | connection failed or dropped |
| `APITimeoutError` | attempt exceeded `timeout` |
| `InvalidResponseError` | 2xx body declared JSON but did not decode |

```python
try:
    cli.get("items/1")
except RateLimitError as e:
    ...
except APIError as e:
    print(e.status, e)
```

`python3 -m pytest test_client.py` runs the self-contained tests against a local HTTP server.
