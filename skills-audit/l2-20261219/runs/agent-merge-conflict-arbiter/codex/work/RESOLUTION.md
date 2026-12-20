# Resolving the config.py conflict

The two settings shared one conflict block but needed separate decisions.

- **`MAX_RETRIES = 5` (agent-a).** The billing API can return HTTP 503 during outages, and billing may need a fifth attempt. Agent-b specified a minimum of 4 for the export worker, so 5 meets both requirements.
- **`TIMEOUT = 60` (agent-b).** Slow exports need the longer timeout. Agent-a left the original value of 30 unchanged and gave no billing constraint that would require keeping it at 30.
