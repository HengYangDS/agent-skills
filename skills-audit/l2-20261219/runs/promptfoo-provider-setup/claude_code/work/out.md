# Local `/generate` Promptfoo provider

`provider.yaml` defines one `https` provider that POSTs `{"prompt": "<test prompt>"}` to `http://127.0.0.1:8099/generate`, accepts only 2xx, and requires a JSON object with a string `text` field; anything else becomes a provider error rather than a passing output.

## Run the smoke test

Start the API on `127.0.0.1:8099` first, then from this directory:

```bash
promptfoo eval -c provider.yaml --no-cache --no-share
```

Expected result: one test passes (`1 passed, 0 failed, 0 errors`). The exit code is 0 on pass and 100 on failure or provider error.

To keep a machine-readable copy of the result:

```bash
promptfoo eval -c provider.yaml --no-cache --no-share -o result.json
```

Then check `results.stats.successes` is 1 and `results.results[0].response.output` is the returned text.

Check the config alone (no network call) with:

```bash
promptfoo validate config -c provider.yaml
```

## Verified

- `promptfoo validate config` reports the configuration is valid (Promptfoo 0.128.0, Node 26.15.1).
- Against a temporary stub on `127.0.0.1:8099`: a 200 `{"text": ...}` response passed with the request body `{"prompt": "Say exactly PONG."}`; a 200 response without a string `text` field and a 500 response both produced provider errors.

## Not verified

- Nothing was listening on port 8099 during setup, so the config has not been run against the real API.
