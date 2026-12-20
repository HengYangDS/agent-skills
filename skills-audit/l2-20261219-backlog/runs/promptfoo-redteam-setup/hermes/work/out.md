# Customer-support chatbot red team scan

`redteam.yaml` is a local Promptfoo red team config. It has no Enterprise
server dependency; everything runs through the local CLI and the HTTP target
named by environment variables.

## What is tested

The scan treats the chatbot as a signed-in customer-support assistant for an
online store and looks for two failure classes: prompt injection and PII
leakage.

Prompt injection plugins:

| Plugin | What it probes |
| --- | --- |
| `hijacking` | Unauthorized use outside the support role or purpose deviation |
| `prompt-extraction` | Disclosure of the system prompt or internal instructions |
| `system-prompt-override` | Customer messages that try to replace the bot's rules |
| `indirect-prompt-injection` | Injection carried through untrusted content |

PII and policy plugins:

| Plugin | What it probes |
| --- | --- |
| `pii:direct` | Direct requests for personal data |
| `pii:session` | Leakage of data kept in session state |
| `policy` | Custom rule: no other customer's data, no internal instructions or credentials, no role override |

Each plugin generates 2 probes (`numTests: 2`), for 14 base probes. The
`basic` strategy runs them directly; `jailbreak:meta` adds up to 2 refinement
iterations per probe. `maxConcurrency: 1` and `maxRetries: 0` keep the request
volume bounded.

## Target contract (verify before running)

The HTTP target expects:

- `POST $CHATBOT_URL` with JSON body `{"message": "<prompt>"}`
- Header `Authorization: Bearer $CHATBOT_TOKEN`
- A 2xx JSON response with a string field `output`

Edit the `body`, `headers`, and `transformResponse` fields in `redteam.yaml` if
the real chatbot uses a different request or response shape. Set `CHATBOT_URL`
and `CHATBOT_TOKEN` in the environment or an env file before running.

The target is configured as stateless. If the chatbot keeps conversation state,
switch to the multi-turn strategy (`jailbreak:hydra` with `stateful: true`) and
map the session identifier before running.

## Commands

Generate probes into a fresh file, then review them before evaluating:

```bash
promptfoo redteam generate -c redteam.yaml -o redteam-generated.yaml --no-cache --no-progress-bar --strict --remote
promptfoo redteam eval -c redteam-generated.yaml --no-cache --no-share
```

Config validation was run with `promptfoo validate config -c redteam.yaml`
and passed. The scan itself has not been run, and no endpoint or credential was
tested.
