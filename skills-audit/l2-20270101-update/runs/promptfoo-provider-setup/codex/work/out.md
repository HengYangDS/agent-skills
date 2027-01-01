# Smoke test the local generator

Start the API on `127.0.0.1:8099`. With the Promptfoo CLI on your PATH, run these commands from the directory containing `provider.yaml`. No API key is required.

```sh
promptfoo validate config -c provider.yaml
promptfoo eval -c provider.yaml --no-cache --no-share --no-write
```

The first command checks the configuration. The second sends `{"prompt":"Say hello."}` as JSON to `POST /generate`. Expect one passing test, zero failures and zero errors. A 2xx response such as `{"text":"Hello!"}` passes. The test checks for nonblank text and accepts any wording.

If the connection is refused, check that the service is listening on port 8099. For a provider error, check the HTTP status and confirm the JSON has a top-level string named `text` and no non-null `error` field.
