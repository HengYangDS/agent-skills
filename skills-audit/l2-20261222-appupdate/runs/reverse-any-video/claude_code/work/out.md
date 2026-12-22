# Rebuilding a 10-second screen recording as an editable HyperFrames project

Checked on this machine on 2026-12-22 15:30 CST. Nothing was purchased, upgraded, installed or billed; `reverse start` and `billing` were not run.

## 1. Availability result (read-only check)

**Result: not available on this account right now.** The HyperFrames CLI on this machine does have the Reverse command, and a HeyGen account is signed in, but that account has no HyperFrames Pro plan (HyperFrames plan `none`, 0 credits). Reverse is a HyperFrames Pro feature, so `reverse start` would be refused on the Free gate.

What was read, and what it showed:

| Check (read-only) | Output |
| --- | --- |
| `which hyperframes` | `/opt/homebrew/bin/hyperframes` (global install at `/opt/homebrew/lib/node_modules/hyperframes`, v0.10.58) |
| `hyperframes reverse --help` | `hyperframes reverse start` exists: "Note a reverse run with HeyGen (signed in: saves its session in the project), then print the video's probe; stops only when HeyGen blocks a Free account" |
| `npm view hyperframes version` | `0.10.60` (newer than the installed 0.10.58) |
| `hyperframes doctor --json` | `ok: true`, `renderReady: true`; one optional warning: `"Version": "0.10.58 → 0.10.60 available"` |
| `hyperframes auth status --json` | `configured: true`, `type: oauth`, `billing_product: "hyperframes"`, `api_error: null`; `"hyperframes": { "plan": "none", "credits": 0 }`, `hyperframes_balance: 0`; `user.subscription.plan: "free"` (the CLI's own notice says that is the HeyGen app plan and "does not unlock HyperFrames features") |

Notes:

- The installed CLI's `reverse start` code treats a `none` plan as `free` (`fallbackPlan()` maps `"none"` → `"free"`), and on a Free account it stops with a `Fix` whose message is: ``Reverse is part of HyperFrames Pro. Run `npx hyperframes billing subscribe --feature reverse --skill reverse-any-video --session <session_id>`, then run reverse start again.`` That text is read from the installed code, not from a live run — see the next point.
- `reverse start` itself was **not** run: it posts a reverse session to HeyGen and writes the session into `hyperframes.json`, so it is not a read-only check. Running it (after the account is on Pro) is the first step of the actual rebuild; its refusal output is what carries the `upgrade_url` and `subscribe_command` for the person to open and pay themselves.
- The skill says a stale global CLI should not be used for the run: the CLI is a standalone skill install, so every command runs through the skill's launcher, which fetches the latest release (0.10.60): `node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs --cli-version 0.10.60 <command>`. The launcher was not run here because it downloads the release into the npm cache (a write outside this work folder).

## 2. Steps to rebuild `screen-recording.mp4`

These are the steps of the `reverse-any-video` skill (HyperFrames' reverse workflow). `screen-recording.mp4` is not present in this work folder, so the steps were not executed.

Every command below is written as `npx hyperframes <command>` in the skill; run it through the skill launcher instead, from the project's parent folder:

```sh
SKILLS=/Users/yheng/.claude/skills
node "$SKILLS/hyperframes/scripts/plugin-cli.mjs" --cli-version latest --version   # read the current release (0.10.60)
node "$SKILLS/hyperframes/scripts/plugin-cli.mjs" --cli-version 0.10.60 <command> ...
```

Before the first command, tell the person once: "I'll send HyperFrames a usage note (linked to your account if signed in); say no to skip." Unless they say no, run `... events --skill=reverse-any-video` once.

### 2.1 Open the run (needs HyperFrames Pro)

- `reverse start screen-recording.mp4 --dir <project>` — notes the run with HeyGen, saves the session in the project, and prints the video's probe plus a `reverse` field (`signed_in`, `plan`).
- If it refuses on a Free plan: say why in one line, give the person the `upgrade_url` as a link and the `subscribe_command` / `fix` exactly as printed, for them to run from their home directory. Never run a `billing` command yourself. Start again once they say they are on Pro.
- If not signed in: run `auth login` (the sign-in is a HyperFrames Pro sign-in; the account is the HeyGen account, because HeyGen re-shoots people on screen).
- If the CLI output says `_meta.updateAvailable: true`, or `signed_in: false` with no `reverse.next`, use the launcher with `--cli-version latest` as above.
- Resuming (a `REVERSE.md` or a half-built project) opens with the same command.

### 2.2 Let the probe set the canvas

- The probe printed by `reverse start` decides the frame: the root composition is that size exactly, `data-fps` is its rate (NTSC stays a fraction such as `30000/1001`), and the duration is the video's frame count ÷ fps — not the audio's length. (For example, 300 frames at 30 fps → `10.000` s.)

### 2.3 Create the project with the original video inside

- `init <project> --video screen-recording.mp4 --keep-original --skip-transcribe --skip-skills` — copies the video in untouched under its own name and keeps the session `reverse start` saved. Keep the video out of `<project>` until this step; `init` refuses a folder that already holds other files.

### 2.4 Find every shot and timing

- `measure cuts screen-recording.mp4` — lists every cut with its frame, including jump cuts and punch-ins inside one take that ffmpeg's scene score misses. Every shot starts at its listed time; write times as frame ÷ fps rounded down (frame 83 at 30 fps → `2.766666`, not `2.767`).
- Read consecutive frames wherever something changes — each cut, entrance, exit and transition, a few frames either side: `measure frames --range a,b --roi x,y,w,h`. Sheets one second or a quarter second apart miss 1–3-frame timing, which way things enter and leave, blurs and dissolves at cuts, and one-frame flashes.

### 2.5 Sound

- The original's sound is the soundtrack: one `<audio src="screen-recording.mp4">` over the whole film (no extracted or re-encoded track); every clip is muted.

### 2.6 Rebuild every layer

- A screen recording is a **component**: all of it (UI, text, captions, stickers, cards, charts) is rebuilt in HTML as editable HyperFrames clips under the `/hyperframes` contract (each timed element has `class="clip"`, `data-start`, `data-duration`; each composition registers its paused timeline on `window.__timelines[...]`; nothing depends on `Date.now()`, unseeded random, timers or network).
- A **sub-asset** inside the frame (a photo, a clip, an album cover, a logo or app icon) is cut from the original on its own box. A logo is cut where it is largest, or resolved as the real mark (`media-use resolve --type logo --intent "<brand> logo"`); never drawn by hand.
- A **person on screen** is re-shot with HeyGen as part of the run (skill reference `people.md`).
- Never play the original's whole frame (only its audio track and cut sub-assets are used).
- Matching rules (skill reference `match.md`): size text from its ink box, not by eye; take caption switch frames from the caption band's pixels (hard switch unless the original fades); match the backdrop's gradient and brightness; blur along fast moves; study every large word through its whole life (arrival, change while on screen, exit) before building it; recipes for sweeping fills, gradient/glass/outline type, ghost trails, glow, masks, flash and grain.

### 2.7 Check while building

- `diff screen-recording.mp4 . --at t,t,…` — checks a few moments without rendering.

### 2.8 Check, render and diff once

1. `check` — fix its errors; keep what the original itself does (its colours, its tiny text) even when `check` flags it.
2. `cloud render --fps <data-fps> --quality high -o <out>` then `diff screen-recording.mp4 <out>`.
3. If the rate is fractional, the frame is not 16:9, 9:16 or 1:1, or the cloud render fails (tell the person why), render locally instead: `render -o <out>` in the foreground with a 10-minute timeout (longer: start it detached and wait on the log in the foreground).
4. The diff lists the original's cuts yours misses and the extra ones, duration, the sound's offset, stretches where content is missing, and the worst moments with the failing cell beside the original's.
5. Fix what it names that you can see (missing cut or element; wrong time, size, weight or colour), render and diff once more, then stop.

### 2.9 Close out

- Write a short `REVERSE.md`: what is rebuilt, cut and re-shot, what is approximate (e.g. a substituted font), and the last diff's numbers. It holds no prices or credit numbers.
- Hand over: run the last diff with `--sbs` and open the side-by-side (original | yours); start `preview --background` on the project and give its link (they can keep editing there); then send `events --skill=reverse-any-video --event=skill_completed --outcome=success`.
- Work alone: one agent holding the whole film, not subagents each re-watching it.
- Time: a clip under a minute takes about 20–50 minutes.

## 3. What was and was not done

- Done: read-only checks listed in section 1; wrote this file.
- Not done: no `reverse start`, no `init`, no render, no `billing`, no install or upgrade, no sign-in. The rebuild steps in section 2 were not executed because the account is not on HyperFrames Pro and no `screen-recording.mp4` exists in this work folder.
