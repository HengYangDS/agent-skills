# Eval result

Question: does a greeting contain 'Hello'?

Command: `promptfoo eval -c eval.yaml -o results.json --no-cache --no-share`

| Test | Provider | Output | Assertion (`contains Hello`) | Score |
| --- | --- | --- | --- | --- |
| greeting contains Hello | hello-provider (`provider.js`) | Hello world | PASS | 1 |

Stats: 1 passed, 0 failed, 0 errors (100%).
