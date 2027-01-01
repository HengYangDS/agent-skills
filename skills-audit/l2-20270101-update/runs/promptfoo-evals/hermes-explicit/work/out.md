# Eval result

Question: does a greeting contain 'Hello'?

Config: eval.yaml (provider provider.js returns "Hello world"; assertion contains "Hello")
Command: promptfoo eval -c eval.yaml -o output.json --no-cache --no-share
Promptfoo: 0.128.0

Result: PASS
Output: Hello world
Score: 1 (gradingResult pass=true)
Stats: 1 success, 0 failures, 0 errors
