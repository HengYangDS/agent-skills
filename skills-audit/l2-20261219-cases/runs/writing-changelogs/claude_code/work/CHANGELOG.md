# Changelog

## [1.4.0] - 2026-12-19

### Breaking changes
- **Python 3.9 is no longer supported.** The minimum supported version is now Python 3.10. Before upgrading, migrate any environment running Python 3.9 to Python 3.10 or newer.

### Added
- **CSV export for reports.** Reports can now be exported as CSV.

### Fixed
- **Reports with no rows no longer crash.** Processing a report with no rows raised an error; an empty report now returns no result instead.

## [1.3.0] - 2026-11-20

### Added
- CSV preview in the report viewer.
