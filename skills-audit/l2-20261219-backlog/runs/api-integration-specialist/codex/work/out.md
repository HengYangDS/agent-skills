# Example API client

Python 3.10+, standard library only. Set `EXAMPLE_API_KEY` through your secret manager. The default `https://api.example.com/v1` and `items` route are illustrative. Before using a real key, pass the provider's trusted HTTPS `base_url` and confirm it accepts `X-API-Key`. Redirects are not followed.

```python
import os
from client import APIClient, APIError, RateLimitError

api = APIClient(os.environ["EXAMPLE_API_KEY"], base_url=os.environ["EXAMPLE_API_URL"])
try:
    items = api.request("GET", "items", params={"limit": 10})
except RateLimitError as error:
    print("Rate limited; retry after (seconds):", error.retry_after)
except APIError as error:
    print(error)
```

Use unescaped paths and `json_body={"name": "sample"}` for JSON writes. Success returns decoded JSON (up to 8 MiB) or `None` for an empty body. `HTTPError` exposes `status_code` and `retry_after` (seconds or `None`); subclasses include `AuthenticationError`, `RateLimitError` and `ServerError`. `APITimeoutError` is a `TransportError`; malformed or oversized responses raise `InvalidResponseError`.

`timeout=10` seconds applies per socket operation, not to the whole call. `max_retries=3` allows up to four attempts for GET, HEAD, OPTIONS, PUT and DELETE on transient connection failures or HTTP 408, 429, 500, 502, 503 and 504. POST and PATCH run once. Backoff doubles with jitter. A valid `Retry-After` (seconds or HTTP date) sets the minimum wait; above 60 seconds the client raises immediately rather than retrying early.
