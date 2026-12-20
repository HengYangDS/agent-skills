# Changelog

## [1.4.0] - 2026-12-20

**Breaking change: This release drops support for Python 3.9.** Upgrade to Python 3.10 or newer before installing 1.4.0.

### Added

- **You can export reports as CSV.**

### Fixed

- **Reports with no rows no longer cause a crash.** `safe()` returns `None` instead of trying to read a missing first row.

## [1.3.0] - 2026-11-20

### Added
- CSV preview in the report viewer.
