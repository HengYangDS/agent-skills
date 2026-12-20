# Does the greeting contain `Hello`?

Result: PASS. The local JavaScript provider `provider.js` returned `Hello world`, which contains `Hello` (case-sensitive).

Score: 1/1 (100%). 1 passed, 0 failed, 0 errors.

Promptfoo 0.128.0 · Node.js 26.15.1 · npm 11.21.3

```sh
promptfoo validate config -c eval.yaml
promptfoo eval -c eval.yaml --no-cache --no-share --no-write --no-progress-bar -j 1
```
