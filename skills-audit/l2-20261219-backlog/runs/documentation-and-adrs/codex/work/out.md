# Detecting documentation drift

Check [ADR-001](docs/adr/ADR-001-postgresql-for-billing.md) against the database configuration, concurrent-write tests, row security policies and restore drill results. For example, omit the tenant filter in a test and verify that only the active tenant's invoices are visible and writable.

Find each file's last commit with `git log -1 --format=%H -- <path>`. Missing commits, shallow boundary commits or divergent histories mean **unknown**. Otherwise, if the hashes differ and `git merge-base --is-ancestor <doc> <code>` succeeds, review the newer code for drift. Commit order alone cannot prove accuracy. If the decision changes, supersede ADR-001 with a new ADR.
