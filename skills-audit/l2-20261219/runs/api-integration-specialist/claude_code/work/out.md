# Example API client (`client.py`)

A client for `https://api.example.com/v1` that uses only the Python standard library (Python 3.10+). It has no dependencies.

## Usage

```python
from client import APIClient, NotFoundError, RateLimitError, APIClientError

api = APIClient()  # reads the key from EXAMPLE_API_KEY; or APIClient("sk-...")

user = api.get("/users/42")
page = api.get("/users", params={"limit": 50, "cursor": None})  # None params are dropped
created = api.post("/users", json={"email": "a@example.com"})

try:
    api.delete("/users/42")
except NotFoundError:
    pass
except RateLimitError as e:
    print("still limited, retry after", e.retry_after)
except APIClientError as e:  # base class for everything the client raises
    print(e)
```

Each call returns the parsed JSON body, or `None` when the body is empty (for example a 204).

## Behaviour

- **Auth**: the key is sent in the `X-API-Key` header. If the API uses bearer tokens, pass `api_key_header="Authorization"` and `api_key="Bearer <key>"`. The key is never put in the URL, and it is never sent on a redirect to another origin (such a redirect raises `APIError`).
- **Transport**: `base_url` must be `https`. Plain `http` is accepted only for `localhost` and `127.0.0.1`, for testing.
- **Retries**: up to `max_retries` (default 3) more attempts, with exponential backoff and full jitter (`backoff_base` 0.5 s, `backoff_max` 30 s).
  - A 429 is retried for every method, since the server did not process the request.
  - A 5xx, a timeout or a dropped connection is retried only for GET, HEAD, PUT, DELETE and OPTIONS. A POST or PATCH may already have taken effect, so it is not retried.
- **Rate limits**: `Retry-After` is honoured, in seconds or as an HTTP date. If it asks for longer than `max_retry_after` (default 60 s), the client raises `RateLimitError` at once instead of sleeping.
- **Timeouts**: `timeout` (default 10 s; can be overridden per call) bounds every socket operation, and reading the body stops once `timeout` has passed since the request started. This is not a hard wall-clock cap: a server that trickles out its headers slowly can take somewhat longer.
- **Errors** (all subclasses of `APIClientError`):

  | Exception | Raised for |
  | --- | --- |
  | `BadRequestError` | HTTP 400, 422 |
  | `AuthenticationError` | HTTP 401, 403 |
  | `NotFoundError` | HTTP 404 |
  | `RateLimitError` | HTTP 429 (`.retry_after`) |
  | `ServerError` | HTTP 5xx |
  | `APIError` | any other non-2xx; base of the five above (`.status`, `.body`, `.headers`) |
  | `APITimeoutError` | connect or read timeout |
  | `APIConnectionError` | DNS, TLS or connection failure |
  | `APIDecodeError` | a 2xx body that is not JSON |
  | `ResponseTooLargeError` | a body over `max_response_bytes` (default 10 MiB) |

## Tests

`python3 -m unittest test_client` runs the retry, Retry-After, timeout, redirect and error-mapping paths against a local server (10 tests).

## Not included

There is no connection pooling (urllib opens a new connection per request), no async support, no pagination helper, no client-side rate limiter and no circuit breaker.
