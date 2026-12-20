# blogwatcher status (read-only)

No blogs are being tracked and no articles are stored.

## Evidence

- `blogwatcher blogs` → `No blogs tracked yet. Use 'blogwatcher add' to add one.` (exit 0)
- `blogwatcher articles --all` → `No articles found.` (exit 0)
- State DB `~/.blogwatcher/blogwatcher.db` (last modified 2026-12-15 23:45:37 CST), opened read-only: tables `blogs` and `articles`, both 0 rows.

No error occurred.
