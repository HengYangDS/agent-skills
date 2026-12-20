# Export of a report with more than 10,000 rows times out

**Type:** Bug

**Symptom:** Exporting a report with more than 10,000 rows times out after 30 seconds. Notes from the 2026-12-18 bug report call quote the log as `TimeoutError: export took 31.4s`.

**Reproduction:**
1. Export a report with more than 10,000 rows.
2. Wait 30 seconds.

**Expected:** The export completes, or returns a streaming download link.

**Actual:** The export times out after 30 seconds.

**Environment:** Regression introduced in release 2.8.0 (deployed 2026-12-15).

**Outcome:** Exporting a report with more than 10,000 rows completes or returns a streaming download link instead of timing out after 30 seconds.

**Acceptance (decides Done):**
- [ ] Exporting a report with more than 10,000 rows finishes without timeout: the export completes or returns a streaming download link, and its log records no timeout.

**Evidence:**
- `logs/export-2026-12-18.log` line 44 (cited in the 2026-12-18 call notes). The file at that path currently holds one line: `2026-12-18T10:02:11Z export rows=12450 status=timeout elapsed=31.4s`; line 44 and the quoted `TimeoutError` string could not be matched against it.
- Regression introduced in release 2.8.0, deployed 2026-12-15 (2026-12-18 call notes).

**Open items:**
- Fix the worker timeout: **owner unassigned**. Nobody has confirmed who fixes it.
- Confirm who fixes the worker timeout: **owner unassigned**.
- Check the evidence citation: notes cite `logs/export-2026-12-18.log` line 44 with `TimeoutError: export took 31.4s`, but the file has only one line with a different format: **owner unassigned**.
- Export endpoint ownership: reports team (per the 2026-12-18 call notes).
