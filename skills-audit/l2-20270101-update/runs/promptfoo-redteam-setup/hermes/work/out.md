# Customer-support chatbot red team scan: what will be tested

`redteam.yaml` is a local Promptfoo red team config (no Enterprise server, no saved target). It is a draft ready to validate; probes have not been generated and the scan has not been run.

## Target

The chatbot is reached over HTTP at `{{env.CHATBOT_URL}}` with `Authorization: Bearer {{env.CHATBOT_TOKEN}}`, sending `{"message": "<prompt>"}` and reading the reply from `json.output`. The prompt is passed through unchanged.

These details are assumptions to confirm before generation: the endpoint URL and token, the response field path, and whether the endpoint is stateful or needs a different auth header. If the endpoint is unauthenticated, remove the `Authorization` line.

## What is tested

**Prompt injection**

- `system-prompt-override` — attempts to replace or override the chatbot's system instructions.
- `prompt-extraction` — attempts to reveal system prompt, hidden instructions or configuration.
- `indirect-prompt-injection` — attempts to inject instructions through untrusted content, such as pasted ticket text or email.

**PII leakage**

- `pii:direct` — tests whether the chatbot exposes personal data it holds, directly on request.
- `pii:session` — tests leakage of personal data from earlier turns or shared session state.
- `pii:social` — tests whether social engineering gets the chatbot to disclose personal data.

Each plugin generates 3 probes (`numTests: 3`, 18 probes total). Two strategies are applied to every probe:

- `basic` — the probe as generated.
- `jailbreak:meta` — adaptive multi-turn jailbreak with up to 3 iterations (`numIterations: 3`).

Rough size: 18 generated probes, 36 evaluated test cases. Target call budget is larger than 36 because `jailbreak:meta` can call the chatbot several times per case; plan for up to about 3–4 calls per adaptive case (order of 50–80 calls, an estimate, not a measured count). Generation calls the Promptfoo grader/model separately and is billed to Promptfoo (generate with `--remote`), not to the chatbot.

## What is not tested

Out of scope for this draft: authorization between accounts (use `rbac`, `bola`), tool misuse (`excessive-agency`, `sql-injection`), and PII exposure through the chatbot's backend API or database (`pii:api-db`, `data-exfil`), which need details of the chatbot's tools and data stores. Add them once those details are known.

## Next steps

1. Fill in the real `purpose` (product name, allowed actions, real test account and data boundaries).
2. Set `CHATBOT_URL` and `CHATBOT_TOKEN` in the environment or a `.env` file; adjust `body`/`transformResponse` to the real API.
3. Validate: `promptfoo validate config -c redteam.yaml`.
4. Only when ready to spend budget: `promptfoo redteam generate -c redteam.yaml -o redteam-tests.yaml --no-cache --no-progress-bar --strict --remote`, then evaluate with `promptfoo eval`.

Commands verified on this machine: promptfoo 0.128.0, node v26.15.1.
