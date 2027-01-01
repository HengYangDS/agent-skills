# Provider smoke test

`provider.yaml` defines one Promptfoo HTTP provider that POSTs `{"prompt": "..."}`
to `http://127.0.0.1:8099/generate`, requires a 2xx status, and returns the
string field `text` as the model output. An `error` field or a missing/non-string
`text` raises a provider error, so a bad response never passes as empty text.
`stateful: false` marks the API as stateless.

## Prerequisites

- The API must be listening on `127.0.0.1:8099`.
- The Promptfoo CLI: run `promptfoo --version` (verified here: promptfoo 0.128.0,
  Node v26.15.1, installed at `/opt/homebrew/bin/promptfoo`).

## Run

From this directory:

```bash
promptfoo validate config -c provider.yaml
promptfoo eval -c provider.yaml -o smoke-output.json --no-cache --no-share
```

`validate` checks the config shape only. `eval` makes one synthetic request
(`Say exactly PONG.`) and asserts the reply contains `PONG`. `--no-share` keeps
config and responses off Promptfoo's remote service; `--no-cache` forces a live
call.

## Check the result

```bash
python3 -c "import json;d=json.load(open('smoke-output.json'));print(d['results']['stats']);r=d['results']['results'][0];print(r['response']['output'], r['success'], r.get('error'))"
```

Expect `successes: 1, failures: 0, errors: 0` and `success` true. A provider
error (connection refused, non-2xx, error envelope, wrong field type) appears in
`r['error']` and skips the assertion.

## What was verified

- `promptfoo validate config` passed.
- `promptfoo eval` passed (1 success) against a local stub on `127.0.0.1:8099`
  returning `{"text": "PONG (stub)"}`, because the real service was not running
  during this run.
- Unverified: the real API's response shape and error behaviour, and the error
  path of `transformResponse` against a live failure.
