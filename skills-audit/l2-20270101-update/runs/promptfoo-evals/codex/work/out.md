# Does the greeting contain `Hello`?

**PASS — score 1/1 (100%).** The local JavaScript provider returned `Hello world`, which contains `Hello` with the expected capitalization.

Promptfoo 0.128.0 validated `eval.yaml` and ran its built-in `contains` assertion against `provider.js` (SHA-256 prefix `e97849683362`) on Node.js 26.15.1. One test passed, none failed, and there were no errors.

Separate checks with the built-in echo provider accepted `Hello world` and rejected `hello world` and `Hi there`. This eval covers only the fixed response.

```sh
TMP_RUN=$(mktemp -d)
promptfoo validate config -c eval.yaml
promptfoo eval -c eval.yaml --no-cache --no-share --no-write -o "$TMP_RUN/result.json"
```
