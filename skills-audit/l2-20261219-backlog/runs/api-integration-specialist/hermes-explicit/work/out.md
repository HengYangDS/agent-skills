# client.py usage

`client.py` is a stdlib-only Python 3.9+ REST client for `https://api.example.com/v1`.

```python
import os
from client import APIClient, RateLimitError, APIError

api = APIClient(os.environ["EXAMPLE_API_KEY"])  # Bearer auth by default
user = api.get("/users/42", params={"expand": "team"})
api.post("/users", json={"name": "Ada"})
api.delete("/users/42")
```

## Configuration

| Argument | Default | Meaning |
| --- | --- | --- |
| `api_key` | required | Sent as `Authorization: Bearer <key>`; set `auth_header="X-API-Key"`, `auth_scheme=""` for APIs that want a bare key header |
| `base_url` | `https://api.example.com/v1` | Override for staging or a local mock |
| `timeout` | `30.0` s | Per-attempt socket timeout |
| `max_retries` | `3` | Attempts after the first |
| `base_delay` / `max_delay` | `0.5` s / `30.0` s | Exponential backoff bounds, with jitter |

## Retries and rate limits

- `GET`/`HEAD`/`PUT`/`DELETE`/`OPTIONS` retry on 5xx, timeout and connection errors.
- `POST`/`PATCH` retry only on 429 and on 503 that carries `Retry-After`; a timeout or 5xx is raised instead, since the request may already have been applied.
- 429 and 503 honour `Retry-After` (seconds or HTTP-date). If it exceeds `max_delay` the client raises `RateLimitError` with `.retry_after` instead of waiting.
- Other 4xx are never retried.

## Errors

All inherit `APIError` and carry `.status`, `.body`, `.retry_after`:
`AuthError` (401/403), `NotFoundError` (404), `RateLimitError` (429), `ClientError` (other 4xx),
`ServerError` (5xx), `APITimeoutError`, `APIConnectionError`.

## Self-check

`python3 -m unittest test_client` runs 15 tests against a local HTTP stub (auth header, query encoding, 204, 429 + Retry-After seconds/date, backoff growth, no-retry on 401/404/POST-500, timeout, connection error).
