# Tasks

## 1. Replace the line reader with tomllib

- [x] 1.1 `tools/skills-consistency.py` reads `managed.harnesses`, `[[pin]]` and `[[exception]]`
      with `tomllib`; the regex reader and `import re` are gone; done when the file has no
      line-reader code and imports `tomllib`. (2026-12-28: `managed_harnesses` and `read_blocks`
      call `tomllib.loads`; `import re` removed.)
- [x] 1.2 `tools/intent.py` imports `tomllib` without the `None` fallback; done when no
      `except ModuleNotFoundError` remains. (2026-12-28: plain `import tomllib`.)
- [x] 1.3 `AGENTS.md` names Python 3.14 for the daily audit and drops the line-reader passage;
      `CHANGELOG.md` has the `Unreleased` entry. (2026-12-28: both edited; the test for the old
      3.9 import path removed from `tools/test_skills_consistency_intent.py`.)

## 2. Verify

- [x] 2.1 `mise run test` passes on Python 3.14. (2026-12-28: the unit discover command under
      Python 3.14 ran 114 tests OK.)
- [x] 2.2 `python3.14 -I tools/skills-consistency.py --no-updates --json` prints `new: 0`,
      `accepted: 14`. (2026-12-28: new 0, accepted 14, unseen 0.)
- [x] 2.3 `ethos prove --readiness --execute` passes on this lane head. (2026-12-28 on commit
      `cc54cb2`: readiness passed, observed, 0 gaps.)

Workflow follow-up, not tasks: archive, one full proof of the archive head, landing on `dev`,
and the Lane's retirement.
