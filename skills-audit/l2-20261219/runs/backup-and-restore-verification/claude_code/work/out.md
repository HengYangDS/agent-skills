# Postgres backup verification plan

## Verdict

The 30 green CI runs do not show that the data is protected. They show at most that the nightly job process ended with a success status 30 times. No evidence is recorded here for the rest: that a dump object exists in S3, that it is recent, that it contains every database, role and schema we need, or that it can be loaded back. Do not tell the board we are protected. The strongest claim available today is "the backup job reports success"; say that, and say the restore is unproved until the drill in section 4 passes.

## 1. Four claims to keep apart

Report each claim with its own evidence; never let one stand in for the next.

| Claim | What proves it | What we have today |
|---|---|---|
| 1. The job runs | A scheduler record and a run log with a timestamp | 30 CI runs with a timestamp (CI history) |
| 2. The job succeeded | The backup tool's own status for the last run: `pg_dump` exit code, bytes written, upload result, read now — not a CI green dot or a wrapper exit code | CI says the pipeline passed; what it actually checks is unverified |
| 3. It captured this data | S3's own listing of the bucket: object key, size, last-modified, checksum; compared against the declared list of databases, schemas, roles/globals and any non-database assets | None recorded |
| 4. It can be restored | A restore into a scratch Postgres from the off-site object, compared with the source as of the snapshot, with a stated result | None |

Claim 2 itself splits in two. A CI job that runs `pg_dump | gzip | aws s3 cp -` without `pipefail` reports success when `pg_dump` fails and the upload stores a truncated or empty stream. And a successful upload says the bytes arrived, not that they contain the data (claim 3). A green pipeline also proves nothing if the step is skipped, cached, or pointed at a stale database or replica.

## 2. Evidence each claim needs, and what to check now

For claim 2 (job succeeded), read the job's own record, not the scheduler's opinion:
- `pg_dump` exit code from the tool, not the shell pipeline's; confirm `set -o pipefail` or equivalent, or that the exit code is captured and written to a status file.
- Dump format and size, and the upload tool's own confirmation (S3 PUT response ETag, or object checksum).
- Timestamp of the last successful run, and that it is within the agreed RPO (nightly means up to 24 h of data can be lost; the board should hear that number).
- Confirm the dump ran against the intended server (primary or a replica that is not lagging, the intended Postgres major version), and that `pg_dump` version is compatible with the server.

For claim 3 (captured this data), derive coverage independently of the job:
- Write down the declared source list: every database, `pg_dumpall --globals-only` for roles/tablespaces, any non-table assets (large objects, extensions installed, external config). Note that `pg_dump` covers one database only; a single-database job silently misses the others.
- From S3's listing (`aws s3api list-objects-v2` or equivalent), list the objects for the latest run: key, size, last-modified, storage class, checksum. Compare count and names against the declared list; zero missing is the invariant.
- Compare the dump size against the database size (`pg_database_size` sum, or a known baseline). A sudden drop with all runs green is the cheap detector for a silent shrink (empty database, wrong host, truncated upload).
- Check exclusions by policy: `pg_dump` flags (`--exclude-table`, `--schema`), lifecycle rules on the bucket (expiry before the retention window), encryption key availability, versioning/object lock.
- Confirm the object is in a different trust domain from the primary (different account/bucket/region as declared); an object on the same disk or account is one copy.
- Confirm a manifest is produced with each dump: server version, database list, table list with row counts and per-table checksum, `pg_dump` version, start/end timestamps. If it is not produced today, the drill can only compare structure and smoke queries until it is added.

For claim 4 (can be restored): the drill in section 4.

## 3. What is unproved right now

- Whether any object for the last 30 runs is in S3 at all, and its size/checksum.
- Whether the dumps are complete (all databases, roles, sequences, extensions, large objects).
- Whether the dump is loadable by the matching `pg_restore`/`psql` into the current Postgres major version.
- Whether the retention window covers the agreed restore point (lifecycle rules unread).
- Whether the encryption key (SSE-KMS or client-side) is available to a restorer.
- Whether anyone has timed a restore, so RTO is unknown.
- Whether the CI "success" reflects `pg_dump`'s own exit code.

## 4. Restore drill to run

Run this now on the latest dump, then monthly (or after any change to the backup job, Postgres version or bucket policy). Do it on a host or container separate from production; never restore over the live database.

1. **Fetch from the off-site object.** Download the latest dump object from S3 into a fresh empty scratch directory, not from any local cache. Record its size and SHA256 and compare with the object's checksum from the S3 listing.
2. **Record the snapshot moment.** Use the dump's own start time (or the manifest's) as `T_snapshot`. Also record the dump duration and size.
3. **Start a scratch Postgres** of the same major version as production, with a fresh empty data directory. Do not reuse an existing cluster that holds other data.
4. **Restore globals first, then the dump.** `psql -v ON_ERROR_STOP=1` the globals dump (roles, tablespaces) if one exists, then `pg_restore --exit-on-error --single-transaction` (or `psql -v ON_ERROR_STOP=1` for plain SQL) into a new database. Record every warning and error; any non-zero exit fails the drill.
5. **Verify shape.** Compare object counts against the manifest or the source's `pg_catalog`: tables, indexes, sequences, views, functions, extensions, large objects, owners/grants. Zero missing objects is the pass condition.
6. **Verify content at the snapshot's moment.** For each table compare row count and a content checksum against the manifest written at dump time (for example `SELECT count(*), md5(string_agg(t::text, '' ORDER BY <primary key>)) FROM <table> t`, run identically on both sides). If no manifest exists yet, compare against the live database only for tables that provably did not change after `T_snapshot` (e.g., append-only or audit tables where max(created_at) <= `T_snapshot`), and mark the rest unverified. Do not compare mutable tables with live data and call differences damage.
7. **Verify sequences and permissions.** `last_value` of each sequence at least the restored max(id); connect as an application role and run read/write smoke queries; confirm `search_path` and extensions resolve.
8. **Byte-level spot check.** Pick one small table or `pg_dump -s` output and compare schema text between source (as of snapshot) and restore; confirm at least one known record exists.
9. **Record results:** pass/fail with numbers (e.g., "0 errors; 142/142 tables; row counts and checksums matched for N/N tables; restore took X min; data age at snapshot Y h"). State both counts in the pass line.
10. **Clean up in the same batch.** Drop the scratch database, stop and delete the scratch cluster/container, delete the downloaded dump, and confirm the scratch directory and host are back to their prior state. Leftover restores are a second uncontrolled copy.
11. **Report.** Send the result to the ops lead with the four claims from section 1 answered separately. If the drill fails, the board message stays "restore unproved"; record the failing object and step.

## 5. Gaps to close in the job (after the first drill)

- Capture `pg_dump`'s own exit code (`pipefail` or direct check) and write a status file with timestamp, object key, bytes and checksum.
- Emit a manifest per dump (databases, tables, row counts, checksums, versions) into the same S3 prefix.
- Alert on missing/stale status file or size drop, not only on CI failure.
- Confirm bucket lifecycle keeps dumps for the agreed retention, and that the restore key is accessible to the restore owner.
- Re-run the drill on a schedule and keep its result with the backup status.
