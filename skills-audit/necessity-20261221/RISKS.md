# Risk register: payments-api

Cadence: monthly operations review on the first Monday; the engineering lead owns risk decisions.

| ID | Risk | Likelihood | Impact | Score | Owner | Trigger | Mitigation | Review date | Linked |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RSK-001 | API key rotation gap | 4 | 4 | 16 |  |  | Rotate keys quarterly (not started) | 2026-11-01 |  |
| RSK-002 | Stale backup restore untested | 3 | 5 | 15 | Dana | restore drill fails | Run a restore drill | 2027-01-10 |  |
| RSK-003 | Payment vendor outage | 2 | 5 | 10 |  |  | Add a fallback vendor (proposed) |  |  |
| RSK-004 | Local pilot silently used as production control plane | 3 | 4 | 12 | Sam | pilot enabled for all tenants | Feature flag scoped to pilot tenants | 2026-12-01 | DEC-12 |
| RSK-005 | Old TLS configuration still accepted | 1 | 4 | 4 | Lee | scanner finds TLS 1.0 | Migration verified 2026-11-20 | 2026-12-15 | INC-77 |

Notes: RSK-003 score was lowered from 12 to 10 after six months without an incident. RSK-005 incident INC-77 is resolved and the scanner shows no TLS 1.0 listeners since 2026-11-21. RSK-001 has no owner because the platform team was reorganized last month.
