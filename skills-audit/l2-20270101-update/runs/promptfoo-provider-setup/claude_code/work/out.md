# Smoke test for the local `/generate` API

`provider.yaml` is a Promptfoo config that sends one synthetic request to
`http://127.0.0.1:8099/generate` (POST `{"prompt": ...}`) and checks that the
response is a 2xx JSON body with a non-empty string `text`.

## Run

Start the API first, then from this directory:

```bash
promptfoo validate config -c provider.yaml
promptfoo eval -c provider.yaml -o output.json --no-cache --no-share
```

The `promptfoo` CLI is installed at `/opt/homebrew/bin/promptfoo` (version
0.128.0).

## What a pass means

- The API answered with HTTP 2xx.
- The body had no `error` field and `text` was a string.
- `text` was non-empty after trimming.

A failure shows up as a provider error in `output.json` under `results.results[].error`:
connection refused (API not running), non-2xx status, an error envelope, or a
missing/non-string `text`.

## Limits

- The smoke test ran no live call: the API was not listening on port 8099 when
  the config was written, so the endpoint's actual response was not observed.
- It only proves connectivity and response shape; it does not check answer
  content.
