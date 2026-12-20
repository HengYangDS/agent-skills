# Eval result: does a greeting contain 'Hello'?

- Question: does a greeting contain 'Hello'?
- Provider: `file://./provider.js` (label `hello-provider`), returns `Hello world`
- Prompt: `Greet the user.`
- Assertion: `contains` — `Hello`

## Result

| Field | Value |
| --- | --- |
| Output | Hello world |
| Pass | true |
| Score | 1 |
| Grading reason | All assertions passed |
| Assertion | contains "Hello" — pass, score 1 |

## Summary

1 passed, 0 failed, 0 errors. Overall score: 1 (100%).
