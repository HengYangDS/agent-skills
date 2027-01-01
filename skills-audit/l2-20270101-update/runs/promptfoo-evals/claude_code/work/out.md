# Eval result: does a greeting contain 'Hello'?

- Config: `eval.yaml` (provider `file://provider.js`, prompt "Write a greeting.")
- Command: `promptfoo eval -c eval.yaml -o result.json --no-cache --no-share` (promptfoo 0.128.0)
- Config validation: passed (`promptfoo validate config -c eval.yaml`)
- Output: `Hello world`
- Assertion: `contains "Hello"` — passed
- Score: 1 (success)
- Stats: 1 passed, 0 failed, 0 errors (1 test case)
