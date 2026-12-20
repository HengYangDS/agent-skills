# Changelog

## [1.4.0] - 2026-12-19

### Breaking changes
- **Python 3.9 is no longer supported.** The minimum supported version is now Python 3.10 (`compat.MIN_PYTHON = (3, 10)`). To migrate, run 1.4.0 on Python 3.10 or newer.

### Added
- CSV export for reports.

### Fixed
- **No crash when a report has no rows.** `safe()` now returns `None` for an empty list instead of indexing it and raising `IndexError`.

## [1.3.0] - 2026-11-20

### Added
- CSV preview in the report viewer.
