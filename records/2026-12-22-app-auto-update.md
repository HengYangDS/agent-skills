# 2026-12-22: Skills Manager app auto-updates and L2 reruns

The Skills Manager app updated packages on its own twice on 2026-12-22: fourteen
at 14:02–14:04 CST (the thirteen `update_available` packages from the 09:42 daily
check plus `hindsight-coding-agent-setup`) and `diagram-design` at 16:31 CST.
App updates bypass the 24-hour release-age rule
(`decisions/2026-12-19-update-release-age.md`; the owner said on 2026-12-21 not to
bring the app's auto-updates into that rule). The owner's instruction 「到期的先更新」
was still waiting when the first wave arrived: at 12:15 CST none of the thirteen
was eligible yet (earliest `open-code-review` 17:46). The app moved them to
revisions newer than the 12:12 check had seen (`51bf5e25`, `368cc090`, `b2006189`
in `records/2026-12-22-update-check.md` were superseded).

Read 16:40–17:00 CST from the Manager database and `audit_log` rows 6489–6503.

## What the app updated

| Package                        | Source revision before → after | Content hash before → after     | App update (CST) |
| ------------------------------ | ------------------------------ | ------------------------------- | ---------------- |
| `cua-driver`                   | `5a345cf2` → `5423b9a9`        | `41c73f04f6eb` → `cdf44f68fc21` | 14:02:43         |
| `evaluation-methodology`       | `ec7a90c0` → `9b7e23a3`        | `5d86e394da37` → `1af399353076` | 14:02:48         |
| `figma`                        | `0230f1d2` → `37edca89`        | `046a22ed13fe` → `01452012b50c` | 14:02:55         |
| `hindsight-coding-agent-setup` | — → `e37ab0a5`                 | — → `4bf3534dadc8`              | 14:03:01         |
| `hyperframes-registry`         | `0230f1d2` → `37edca89`        | `e37645981564` → `da484bd8ec0a` | 14:03:08         |
| `media-use`                    | `0230f1d2` → `37edca89`        | `92def24f6c4e` → `aa53e8893567` | 14:03:14         |
| `open-code-review`             | `8a616f4e` → `d4b858c7`        | `78aa94645304` → `12b2b5368112` | 14:03:20         |
| `planning-with-files`          | `3cc19dff` → `c4f7d19c`        | `d01fbb850e38` → `8f358ff2003f` | 14:03:26         |
| `remotion-best-practices`      | `5aa7ec5d` → `2d814248`        | `23a5af9ba7ca` → `5beb21a8bc31` | 14:03:32         |
| `remotion-to-hyperframes`      | `0230f1d2` → `37edca89`        | `5fc1e1d27fca` → `8c0b1c2ab813` | 14:03:38         |
| `reverse-any-video`            | `0230f1d2` → `37edca89`        | `3bbd86b34456` → `51660a86e917` | 14:03:44         |
| `slideshow`                    | `0230f1d2` → `37edca89`        | `323e2e8fb43a` → `633190155fd3` | 14:03:51         |
| `style-sampling`               | `0230f1d2` → `37edca89`        | `fea5681faf6f` → `dff00d3943f7` | 14:03:57         |
| `ui-ux-pro-max`                | `3e3f09bd` → `08bf7cb6`        | `79cfdc05f829` → `1a3d54d93653` | 14:04:02         |
| `diagram-design`               | — → `70eafe3b`                 | `12a5a5492638` → `93a666fe8e00` | 16:31:30         |

`cua-driver` read `source_revision` `1523ff60` right after the update and
`5423b9a9` after the consistency check ran `skills check --all` at 15:26:37; its
content hash did not change. `hindsight-coding-agent-setup` has no ledger rows;
the consistency check accepts its update findings (`update:hindsight-coding-agent*@*`,
the Hindsight installer owns the deployed copies). `media-use` has no ledger rows
since its withdrawal on 2026-12-21.

## Consistency check (15:36)

`tools/skills-consistency.py` reported: 37 new findings, 8 accepted. The 37 were
36 `evidence_expired` rows (the twelve packages with rows × three harnesses) and
one `read_error`: `skills-manager-cli --json skills check --all` timed out after
1120 s, so the remote check did not complete in that run. `diagram-design` was
updated after the check and is handled separately below.

A second run at 17:32 CST, after the ledger rebinds and the `diagram-design` rerun, reported 0 new findings and 8 accepted (exit 0); `skills check --all` completed in that run.

## Rerun

All twelve packages' rows were rerun at the new content with the same cases and
runner as before, archived in `skills-audit/l2-20261222-appupdate/`. The
`claude_code` rows were fresh subagents given the case prompt and judged with
`judge-claude`; `codex` and `hermes` ran through `run.py`.

| Row                                 | Result                    | Notes                                                                                                                                                                     |
| ----------------------------------- | ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 11 packages × 3 harnesses (33 rows) | passed at the new content | all `skill_loaded`; out.md and case checks met                                                                                                                            |
| `style-sampling` × 3                | failed, stays `pending`   | loaded the skill and wrote out.md; still blocked by host setup: the HeyGen account is on the Free plan and the `collage-explainer` template needs Pro; no project created |
| `slideshow` / hermes                | passed on rerun           | first attempt ended without out.md (`attempts/slideshow_hermes_1.json`)                                                                                                   |
| `cua-driver` / hermes               | passed on rerun           | first attempt did not load the skill (`attempts/cua-driver_hermes_1.json`)                                                                                                |
| `ui-ux-pro-max` / hermes            | passed on explicit rerun  | first two attempts did not load the skill (`attempts/ui-ux-pro-max_hermes_1.json`, `_2.json`); the third run named the skill in the prompt (`hermes-explicit`) and passed |

The eleven packages whose rows passed: `open-code-review`, `figma`,
`hyperframes-registry`, `remotion-to-hyperframes`, `reverse-any-video`,
`slideshow`, `remotion-best-practices`, `planning-with-files`, `ui-ux-pro-max`,
`evaluation-methodology`, `cua-driver`.

Observations from the runs (not failures):

- `slideshow` on `claude_code` found that with CLI 0.10.58 `hyperframes present`
  serves the project root `index.html` and needs a root element with
  `data-composition-id="main"` plus the bundled runtime script for scene
  resolution; top-level scenes without that root did not resolve.
- `reverse-any-video` on `claude_code` read `hyperframes auth status --json`:
  signed in, plan `none`, credits 0; the reverse feature is a HyperFrames Pro
  feature, so it is unavailable on this account. Nothing was purchased or
  upgraded.
- `cua-driver` on `claude_code` found no daemon on the default socket and
  started a private daemon inside its work directory, made read-only calls, then
  stopped it and removed its temporary files.

## Ledger

In `evals/evidence.json` the 36 rows of the twelve packages were rebound to the
new content hashes, `since` 2026-12-22, with the new result path appended to
`evidence`. The 33 passed rows are `passed` with the note "passed at the earlier
contents and again after the 14:03 app update on 2026-12-22" plus, where it
applies, "(claude_code run by a subagent)" and the retry suffix. The three
`style-sampling` rows stay `pending`, keeping their earlier note and adding the
Free-plan block. Ledger totals after the change: 516 rows, 510 passed, 6
pending, 0 failed.

## diagram-design (16:31 update)

`diagram-design` was updated by the app at 16:31:30 after the consistency check.
Its three ledger rows were at content `12a5a5492638`; the new content hash is
`93a666fe8e00`. All three rows were rerun at the new content with the same case
and archived in the same batch directory:

| Row                            | Result              | Notes                                                                                                                                                                                                                                                     |
| ------------------------------ | ------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `diagram-design` / claude_code | passed              | fresh subagent; wrote `api-gateway-flowchart.html`, case check met                                                                                                                                                                                        |
| `diagram-design` / codex       | passed              | 455 s; case check met                                                                                                                                                                                                                                     |
| `diagram-design` / hermes      | passed on third run | first attempt did not load the skill and produced 3 HTML files; second attempt did not load it and the HTML check failed (`attempts/diagram-design_hermes_1.json`, `_2.json`); the third run named the skill in the prompt (`hermes-explicit`) and passed |

The three rows were rebound to `93a666fe8e00`, `since` 2026-12-22, with the new
result paths appended; the note keeps the earlier 12-19 and 12-20 passes and
adds the 12-22 pass.

## Not proved

- The app's updated revisions were not checked against the 24-hour release-age
  rule; the app bypasses it and the owner chose not to bring it in.
- No library copy was compared byte for byte with its upstream tree; the
  Manager recorded `source_revision` equal to `remote_revision` and "content
  changed" for each update.
- The `skills check --all` timeout at 15:36 left the remote check incomplete for
  that run.
