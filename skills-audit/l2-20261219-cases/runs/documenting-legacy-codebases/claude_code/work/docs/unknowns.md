# Unknowns

What was not determined about the legacy reporting tool, with what was checked before stopping. Required even when the list is short.

Status: drafted. Claims are Measured against the code in this working tree on 2026-12-19; second-reader review is pending.

## Unresolved

- **Production use and schedule.** No deployment file, service definition, scheduler entry, or cron record exists in the tree. Checked: full file listing of the task working tree (`find . -type f` -> README.md, legacy/report.py, legacy/run.sh). Who runs the tool and how often is unknown.
- **Where `orders.csv` comes from.** The file is not in the tree. Checked: `find . -name 'orders.csv'` -> 0 results. The wrapper fails without it until a file is placed beside the script.
- **Owner and author.** The root README says "Ask Dana before changing." No full name, role, or contact is recorded. Checked: entire tree contents. Whether Dana is still the owner is unknown.
- **Intent behind error swallowing and truncation.** No tests, comments, or history exist to show whether skipping malformed rows and truncating cents are deliberate. Checked: full source of both files (19 lines total) and absence of version-control history. Left for the owner to classify in [findings.md](findings.md).
- **Input encoding in practice.** The script uses the platform default encoding. Checked: on this host it is UTF-8. The encoding of real production CSV files is unknown.
- **Behavior under concurrent runs.** The output write is not atomic. Checked: source inspection only; no concurrent run was executed. The exact interleaving outcome is unmeasured.
- **Behavior on non-Unix platforms.** The wrapper is POSIX shell and the CSV file is opened without a newline argument. Checked: source inspection only; only macOS was run.
- **Previous documentation or reports.** No old docs exist beyond the 66-byte root README. Checked: full file listing. Whether docs exist elsewhere is unknown.
