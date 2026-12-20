# Postgres backup: what is proved, and how to prove the rest

## Bottom line

"The last 30 nightly backup jobs reported success in CI" is true and is worth
saying. "We are protected" is not yet supported: nobody has restored a dump, so
recoverability is unproved, and the time to recover (RTO) and the data we would
lose (RPO) have never been measured. Until the drill in section 4 passes, tell
the board the first sentence, not the second.

Source of the one fact this rests on: the team's report that the last 30 CI runs
are green. Nothing in this document was checked against the CI system, the S3
bucket or the database; every check below is still to be run.

## 1. What a green CI run proves

A green run proves that the job's final command exited 0. Nothing more. In
particular it does not prove that:

- `pg_dump` itself succeeded. In a pipeline such as
  `pg_dump ... | gzip | aws s3 cp - s3://...` the shell reports the exit code of
  the last command (`aws`) unless the script sets `set -o pipefail`. If
  `pg_dump` dies halfway (connection reset, version mismatch, out of disk,
  `statement_timeout`), `aws s3 cp` uploads the truncated stream and exits 0.
- the dump came from the production database (the job's connection string may
  point at a replica, staging, or a database that was moved).
- the dump contains every database, schema and table that matters (flags such
  as `-n`, `-N`, `-t`, `--exclude-table-data` drop data silently; a single
  `pg_dump` never includes roles, grants on roles or tablespaces, which need
  `pg_dumpall --globals-only`).
- the object is still in S3, cannot be deleted by the same credentials, or is
  readable by anyone who would be doing the restore.
- the dump can be restored, or how long that takes.
- the 30 runs are 30 consecutive nights. Scheduled CI runs can be skipped or
  delayed (for example GitHub drops scheduled runs under load, and in a public
  repository disables them after 60 days without activity), so 30 successes may
  cover more than 30 days.

## 2. Claims to keep apart

Each row is a separate claim. Report the strongest one that has evidence, and
name the next one that does not.

| # | Claim | Proved by CI green? | Evidence that proves it |
|---|---|---|---|
| C1 | The job runs every night | Partly | CI run list with start times for the last 30 calendar days: one run per night, no gaps. |
| C2 | `pg_dump` succeeded | No | The job script sets `set -euo pipefail` (or checks `PIPESTATUS`), and each run's log shows `pg_dump`'s own exit status and no `pg_dump: error:` lines. |
| C3 | The dump captured this data | No | For each night, the S3 object exists (key, size, LastModified from `aws s3api list-objects-v2`, not from the CI log); the size trend tracks `pg_database_size()`; the dump's table of contents (`pg_restore --list`) lists every schema and table that `information_schema.tables` lists on production; the connection target in the job is the production primary or an up-to-date replica of it; roles are dumped separately. |
| C4 | The copy is safe from the failures we care about | No | Bucket settings read from S3 itself: versioning on, Object Lock or a deny-delete policy, a lifecycle rule that keeps at least the promised retention, replication to another region or account, the encryption key (if SSE-KMS) not deletable by the same people. The CI role can `PutObject` but not `DeleteObject` or change bucket policy. A copy in the same AWS account as production, writable and deletable by the same credentials, is one trust domain, not two. |
| C5 | It can be restored | No | The restore drill in section 4 passes: a dump downloaded from S3 restores with zero errors into a scratch server, and the restored data matches production at the dump's moment. |
| C6 | Recovery meets a stated RTO and RPO | No | Measured in the drill: wall time from "start download" to "application answers queries" (RTO); RPO is at most 24 h plus the job's run time, because nightly `pg_dump` has no point-in-time recovery. If the business needs less loss than that, WAL archiving or a managed PITR is a separate decision. |
| C7 | A failed or missing backup is noticed | No | An alert that fires on the S3 side (newest object older than about 26 h, or size down more than an agreed percentage), not only on CI failure, with a named person who receives it. Tested once by pausing the job. |

"We are protected" needs C1 to C7. Today only C1 is partly supported.

## 3. Cheap read-only checks before the drill (about one hour)

These need read access only and catch most silent failures.

1. **Job script.** Read it. Record: shell options (`pipefail`), `pg_dump`
   version and flags, output format (`-Fc` custom is preferred), target
   host and database names, whether globals are dumped, where the sha256 of
   the file is recorded (S3 multipart ETags are not MD5 hashes, so an ETag
   alone does not identify the bytes).
2. **Run history.** List the last 30 calendar days of runs with start times.
   Any missing night is a finding.
3. **S3 listing.** `aws s3api list-objects-v2 --bucket <bucket> --prefix <prefix>`.
   Expect one object per night, LastModified (UTC; convert to local time before
   matching to nights), sizes without a sudden drop and no object of a few
   bytes or kilobytes. Put the sizes next to `pg_database_size()` history.
4. **Every dump reads end to end.** For each of the 30 objects (or at least the
   last 7 and a random 3 older ones), download and run
   `pg_restore -f /dev/null <file>`. This decompresses and reads every data
   block without a server, so truncation and corruption fail here.
   `pg_restore --list` alone is not enough: the table of contents sits at the
   start of the file and lists fine even when the data after it is cut off.
   For plain SQL dumps, check that the last line is
   `-- PostgreSQL database dump complete`.
5. **Bucket protection.** `get-bucket-versioning`,
   `get-object-lock-configuration`, `get-bucket-lifecycle-configuration`,
   `get-bucket-replication`, `get-bucket-encryption`, `get-bucket-policy`, and
   the CI role's IAM policy. Record each result as read.

## 4. Restore drill

Goal: prove C5 and measure C6, with numbers.

### Preconditions

- A scratch Postgres server isolated from production: separate host or
  instance, no production credentials, no network path the application uses.
  Same major version as production (`pg_restore` must be at least as new as the
  `pg_dump` that wrote the file). Same extensions installed.
- The scratch environment meets production's data-handling rules: the dump is
  production data, possibly personal data.
- Credentials for S3 that would exist in a real disaster (the break-glass
  path), not only the CI role that wrote the file.
- A reference to compare against (choose one, best first):
  1. a manifest written by the backup job in the **same snapshot** as the dump
     (export a snapshot with `pg_export_snapshot()`, run `pg_dump --snapshot=...`
     and, in that same snapshot, record per-table row counts and content hashes).
     Exact comparison, no judgement needed. Recommended to add to the job.
  2. if no manifest exists yet: production, cut at the dump's start time. Only
     rows that could not have changed after the dump started are comparable
     (for example rows with `created_at` and `updated_at` before the dump start,
     in tables that have those columns). Everything else is skipped and counted
     as skipped, never reported as a difference.

### Steps

1. **Pick the dumps.** The newest one, and one chosen at random from the older
   29. Record each object's key, size, LastModified (UTC and local) and the
   sha256 of the downloaded file. Each dump gets its own result; one pass says
   nothing about the other.
2. **Start the clock** when the download starts.
3. **Restore globals** (roles) first, then create the database and run
   `pg_restore --exit-on-error -j <cores> -d <scratch_db> <file>`. Keep the full
   output. Any error fails the drill; do not run without `--exit-on-error` and
   then read "errors ignored on restore: N" as acceptable.
4. Run `ANALYZE`, then **stop the clock** when the application's smoke test
   (step 6) first answers. Record download time, restore time and total.
5. **Compare.**
   - Shape: counts of schemas, tables, views, materialized views, sequences,
     functions, indexes, constraints and extensions in the restored database
     against production's catalog. A difference explained by a migration that
     ran after the dump's start time (check the migration log) is legitimate;
     list it.
   - Data: for every table, row count and a content hash (for example
     `md5(string_agg(t::text, '' ORDER BY <primary key>))`, chunked for large
     tables) against the reference chosen above.
   - Sequences: each sequence's value is at least `max()` of the column it
     feeds, so new inserts would not collide.
   - Byte-level spot check: fetch one known record by primary key on both sides
     and compare it field by field.
6. **Application smoke test.** Point a copy of the application, read-only, at
   the restored database and run its key read paths (login lookup, a main list
   page, a report query). This proves roles, grants and extensions, which a
   row comparison does not.
7. **Tear down in the same session.** Drop the scratch database or destroy the
   instance, delete the downloaded dump files, and confirm both are gone. A
   leftover copy of production data is a new uncontrolled copy.

### Pass condition

For each drilled dump, all of:

- `pg_restore` exited 0 with zero errors;
- shape matches, with every difference explained by a dated migration;
- "0 differing among N tables / R rows that could not have changed; S skipped
  because they changed after the snapshot", with all three numbers stated;
- sequences are ahead of their columns;
- the smoke test passed;
- RTO measured and written down; RPO stated as "up to 24 h plus job duration";
- teardown confirmed.

"Restore completed" without the comparison is not a pass.

### Record

One short result per drilled dump: object key, sha256, dump start time, who ran
it and when, `pg_restore` exit status and error count, the comparison numbers,
the timings, the smoke-test result and the teardown confirmation. Keep it where
the next drill and an auditor can find it.

## 5. What to tell the board

- **Now:** "Nightly logical backups run and the last 30 runs completed. We have
  not yet proved we can restore from them; a restore drill is scheduled for
  <date>, and we will report the measured recovery time and the maximum data
  loss (currently up to one day)."
- **After C1 to C7 pass:** "We restored last night's backup into an isolated
  server on <date>; it matched production with zero differences and took
  <T> to bring back. Backups are kept for <N> days in <a separate account /
  region / locked bucket>. We would lose at most about one day of data. We
  repeat the drill every <quarter>."

## 6. Keeping it true afterwards

- Make the job fail closed: `set -euo pipefail`, upload with a sha256 checksum,
  and write a manifest (from the same snapshot) next to each dump.
- Alert from the storage side on staleness and size drop (C7), not only on CI
  status.
- Repeat the drill on a schedule (quarterly at least, and after any major
  Postgres upgrade or backup-script change), automated where possible, each
  time on a dump chosen at random.

## Not checked here

No access was used to the CI system, the S3 bucket, the IAM policies or the
database; the job script was not read. Every finding in sections 1 and 2 is a
known way this setup fails, not an observation that it fails here.
