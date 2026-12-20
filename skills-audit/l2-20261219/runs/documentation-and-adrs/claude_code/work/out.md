# Detecting drift between ADR-001 and the code

ADR-001 is a historical record: once accepted, it is not edited to match the code. Drift means the code has stopped following the decision. The fix is either to bring the code back in line or to write a new ADR that supersedes ADR-001, never to rewrite ADR-001.

This directory is not a git repository and holds no billing service code yet, so neither check below can run here today. Until both exist, the honest answer is "can't tell".

## Commit order: has the code moved since the decision?

Compare the last commit that touched the ADR with the last commit that touched the code it governs. Set `CODE` to those paths (for example the dependency manifest, the migrations directory and the backup job configuration); the billing service does not have them yet.

```bash
adr=docs/adr/ADR-001-use-postgresql-for-billing-service.md
CODE="<dependency manifest> <migrations dir> <backup job config>"  # fill in real paths
code=$(git log -1 --format=%H -- $CODE)
doc=$(git log -1 --format=%H -- "$adr")
shallow=$(git rev-parse --git-path shallow)
if [ -z "$code" ] || [ -z "$doc" ]; then echo "can't tell: no commit touches one of the paths"
elif [ -f "$shallow" ] && grep -qx -e "$code" -e "$doc" "$shallow"; then
  echo "can't tell: shallow boundary commit, older history was not fetched"
elif [ "$code" = "$doc" ]; then echo "current: changed together"
elif git merge-base --is-ancestor "$doc" "$code"; then echo "review: code changed after the ADR"
elif git merge-base --is-ancestor "$code" "$doc"; then echo "current: ADR changed after the code"
else echo "can't tell"; fi
```

For an ADR, "code changed after the ADR" is the normal case and means "review", not "wrong". Divergent branches, a rebase or a shallow clone give "can't tell", which must never be reported as current. CI checkouts are shallow by default, so run `git fetch --unshallow` first when the answer matters.

## Contract checks: does the code still follow the decision?

Commit order only says that something moved. These checks fail the build when the code departs from ADR-001, run in CI against a freshly migrated PostgreSQL test database:

- The set of tables with row-level security enabled equals the declared list of tenant tables, compared by equality: `SELECT relname FROM pg_class WHERE relkind IN ('r', 'p') AND relrowsecurity ORDER BY relname;`
- The service's runtime role is neither a superuser nor `BYPASSRLS`: `SELECT rolsuper, rolbypassrls FROM pg_roles WHERE rolname = current_user;` returns `false, false`.
- The database drivers in the dependency manifest equal the one PostgreSQL driver the service declares.
- A scheduled job restores the latest backup into a scratch instance and checks it, because only a restore proves a backup works.
