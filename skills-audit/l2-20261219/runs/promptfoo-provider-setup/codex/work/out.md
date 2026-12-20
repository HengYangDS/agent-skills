# Smoke-test the local generate API

Start the API on `127.0.0.1:8099`. With the Promptfoo CLI on your PATH, run these commands from the directory containing `provider.yaml`. The provider assumes a stateless endpoint with no authentication and needs no environment variables.

```sh
promptfoo validate config -c provider.yaml
promptfoo eval -c provider.yaml --no-cache --no-share --no-write
```

The first command checks the YAML configuration. The second sends `POST /generate` with the JSON body `{"prompt":"Say hello."}`. It skips the cache and prints the result without saving or sharing the evaluation.

Expect one pass and no failures or errors. A 2xx response such as `{"text":"Hello!"}` passes if `text` is a string containing at least one non-whitespace character and the response has no error. The wording can vary.

If you see `ECONNREFUSED`, check that the API is listening on port 8099 in the same environment where you run Promptfoo.
