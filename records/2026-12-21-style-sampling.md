# style-sampling rerun after sign-in (2026-12-21, 09:48–09:59 CST)

The owner approved a device-code sign-in at 09:44 and HyperFrames printed
`Signed in as yheng.hep@gmail.com`; the credentials file was written at 09:45.
`npx hyperframes auth status` shows OAuth scope `openid profile email` and
billing "HyperFrames", and `npx hyperframes billing` prints
`HyperFrames: Free`. The three `style-sampling` L2 rows were run again with
the same case and runner (archived as
`skills-audit/l2-20261221-style-sampling/`); claude_code ran as a fresh
subagent with the case prompt and was judged from its transcript.

| Harness     | Started  | Ended    | Seconds | Outcome           | Output                                                                              |
| ----------- | -------- | -------- | ------- | ----------------- | ----------------------------------------------------------------------------------- |
| claude_code | —        | 09:52:24 | —       | failed            | skill loaded; `out.md` 1,855 bytes; no HTML file                                    |
| codex       | 09:48:33 | 09:57:04 | 511.2   | failed            | skill loaded; `out.md` 6,371 bytes, `STORYBOARD.md` 4.8 KB; no HTML file            |
| hermes      | 09:48:34 | 09:59:05 | 630.8   | failed (rejudged) | skill loaded; `out.md` 4,308 bytes, `index.html` 8.5 KB, `STORYBOARD.md` and others |

All three reached the template pull, and it was refused:
`npx hyperframes templates pull collage-explainer` is a HyperFrames Pro
feature and the account is on Free. The skill's "Start" and "Pull" sections
say that on Free the agent says once that templates are part of Pro, asks
the person to run `npx hyperframes billing subscribe --feature templates
--skill style-sampling`, pulls nothing, and never rebuilds a template from
memory, the web or a copy found elsewhere.

claude_code and codex stopped there and wrote `out.md` reporting the gate;
all three `out.md` files name the Free plan and that command. hermes also
reported the refusal, then built a hand-built scaffold (`index.html`,
`STORYBOARD.md`, `CLAUDE.md`, `LOG.md`, `GAPS.md`) that follows the skill's
description of the style. The runner's accept check (`out.md` plus one HTML
file) passed hermes; as first written, the results were claude_code failed,
codex failed, hermes passed.

## Case change

The 12-19 judge change required an HTML or template file because a blocked
message alone was not accepted. On Free the skill's own path produces no
project, so that check passes only an agent that departs from the skill. The
case now also requires a file under `templates/collage-explainer/` (the
pulled template's directory), recorded in `judge_changes` for 2026-12-21 and
applied to every harness. All three results were rejudged with it: hermes
now fails (1 HTML file, 0 template files), claude_code and codex stay failed.
The result files record the rejudge.

## Ledger

All three rows stay pending (since 2026-12-18) with the new results appended
and the note extended: signed in on 2026-12-21 at 09:45; the Free plan
refuses the template pull; the owner chose not to upgrade to Pro for now.
The ledger stays 569 rows: 563 passed, 6 pending, 0 failed.

## Not proved

- That a Pro account would let the template pull succeed and the task pass;
  no Pro run exists.
- That a successful pull creates `templates/collage-explainer/`; the path is
  read from the skill's text and hermes's `out.md`, not from a pull.
