# Resolution: agent-a x agent-b

Base 7329940: MAX_RETRIES = 3, TIMEOUT = 30.

## Hunk: MAX_RETRIES

Class: same-question-different-answer. agent-a sets 5 (billing API returns 503
during outages and needs up to 5 attempts). agent-b sets 4 (export worker needs
at least 4).

Decision: MAX_RETRIES = 5. It is the only value that satisfies both stated
intents: it meets agent-a's "up to 5 attempts" need and clears agent-b's
"at least 4" floor. Picking 4 would fail billing's requirement.

## Hunk: TIMEOUT

Class: disjoint-intent (agent-b only changed TIMEOUT; agent-a stated
"TIMEOUT stays at 30", i.e. its side carries only the base value).

Decision: TIMEOUT = 60, keeping agent-b's change for slow exports. Nothing in
agent-a's intent asks for 30; it only declined to modify TIMEOUT, which does
not conflict with agent-b raising it.

## Result

    MAX_RETRIES = 5
    TIMEOUT = 60
