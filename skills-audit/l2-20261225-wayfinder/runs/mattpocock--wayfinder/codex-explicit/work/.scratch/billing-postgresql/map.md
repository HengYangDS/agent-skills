# Move billing from SQLite to PostgreSQL without downtime

Label: wayfinder:map
Status: open

## Destination

Reach an implementation-ready migration plan that keeps the billing API available, preserves invoices and payments, and accounts for nightly reconciliation. The plan must explain how to prove correctness, switch stores and recover safely.

## Notes

Draft scope pending owner confirmation. Consult Wayfinder, grilling and domain-modeling. Chart decisions only. Keep proposed availability limits and recovery guarantees open until agreed.

The [billing architecture notes](../../docs/billing.md) describe direct API access to `var/billing.db` and a nightly full invoice scan that updates payment status. Its file lock can block writes. The [service overview](../../README.md) names source paths absent from this checkout. Treat documented behavior as a starting point, not runtime evidence.

Scan `issues/` in numerical order. Take the first open ticket whose blockers are all resolved. Set its status to claimed before work. Record the answer in the ticket, mark it resolved and link its title below with a one-line summary.

## Decisions so far

## Not yet specified

- Operational hazards specific to the chosen transfer mechanism, especially interrupted progress during a long copy.
- Exceptions in historical billing data that may need business review once the actual schema and data profile are known.
- Deployment-specific coordination and monitoring gaps that emerge once the writer topology and recovery path are known.

## Out of scope

- Implementing or running the migration, provisioning infrastructure and deleting the SQLite file.
- Adding a reporting replica or redesigning billing rules. The reporting limitation is documented separately from the availability goal.
