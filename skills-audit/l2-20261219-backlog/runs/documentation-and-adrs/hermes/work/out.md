# Notes

## Detecting docs drifting from code (e.g. ADR-001)

Compare the newest commit touching the doc with the newest commit touching the
code it describes:

    code=$(git log -1 --format=%H -- src/billing/db.py)
    doc=$(git log -1 --format=%H -- docs/adr/ADR-001-postgresql-over-sqlite.md)
    if [ -z "$code" ] || [ -z "$doc" ]; then echo "can't tell"
    elif [ "$code" = "$doc" ]; then echo "current: changed together"
    elif git merge-base --is-ancestor "$doc" "$code"; then echo "stale: code changed after the doc"
    elif git merge-base --is-ancestor "$code" "$doc"; then echo "current: doc changed after the code"
    else echo "can't tell: history diverged"; fi

- "stale" means the code moved on after the doc was last edited: re-read the
  doc against the code before trusting it.
- A shallow clone makes git treat the cut-off commit as a root, so both paths
  resolve to it and the check wrongly says "current". Unshallow first
  (`git fetch --unshallow`) or report "can't tell".
- Commit order only flags candidates. The real drifts are content: a table
  without RLS, a second writer to SQLite, backups without PITR — any of these
  contradicts ADR-001 even if the doc was edited last.
