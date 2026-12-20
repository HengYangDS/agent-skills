# Local HTTP provider smoke test

`provider.yaml` is a Promptfoo config that calls the local JSON API:

- request: `POST http://127.0.0.1:8099/generate` with body `{"prompt": "<rendered prompt>"}`
- response: `{"text": "<string>"}`; the provider returns `text` as the output
- only 2xx responses are accepted; a non-string or missing `text` makes the request an error
- `maxRetries: 0` so a stopped server fails in a couple of seconds instead of waiting through retries

## Prerequisites

- Promptfoo on `PATH` (tested with 0.128.0)
- The API listening on `127.0.0.1:8099`

A quick check that the API is up:

```bash
curl -sS -X POST http://127.0.0.1:8099/generate \
  -H 'Content-Type: application/json' \
  -d '{"prompt":"ping"}'
```

## Smoke test

```bash
promptfoo eval -c provider.yaml --no-cache --no-share -o out.json
```

Optional config check without calling the API:

```bash
promptfoo validate config -c provider.yaml
```

## Reading the result

A healthy run exits 0 and reports `1 passed (100%)` with `0 errors`. The saved
`out.json` contains one result whose `response.output` is the API's `text`
value and whose `success` is `true`.

A stopped server or a malformed reply exits 100 with `1 error (100%)`; the
error text is in the eval table and in `out.json` under `results[].error`.
