# Notes from the bug report call (2026-12-18)
- User reports that exporting a report with more than 10,000 rows times out after 30 seconds.
- Expected: the export completes or streams a download link.
- Log shows: "TimeoutError: export took 31.4s" (see logs/export-2026-12-18.log line 44).
- The export endpoint is owned by the reports team; nobody has confirmed who fixes the worker timeout.
- Regression introduced in release 2.8.0 (deployed 2026-12-15).
