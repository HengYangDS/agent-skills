# Rebuilding screen-recording.mp4 as an editable HyperFrames project

Input: `screen-recording.mp4` — 10.000 s, 1280×720, 30 fps, 300 frames, H.264, no audio, not VFR, not HDR (read by `hyperframes reverse start` on 2026-12-19 23:43 CST).

## Availability of the Reverse feature on this machine (read-only check)

Commands run (both read-only; the first was run without `--dir`, so it wrote nothing and created no `hyperframes.json`):

    hyperframes reverse start screen-recording.mp4
    hyperframes auth status --json

Result — the command exists and exits 0 (no error), but the account is not signed in, so the reverse run did not start:

- `reverse.signed_in`: `false`
- `reverse.plan`: `null`
- `reverse.recorded`: `false`
- `reverse.saved_to`: `null`
- `reverse.login_command`: `npx hyperframes auth login`
- `hyperframes auth status --json`: `{"configured":false,"interactive":true,"recommended_action":"npx hyperframes auth login","fallback":"local","offline_engines":[{"capability":"voice","label":"Kokoro","ready":true},{"capability":"music","label":"MusicGen","ready":true}]}`

Exact `reverse` field returned:

    { "signed_in": false, "plan": null, "recorded": false, "saved_to": null, "login_command": "npx hyperframes auth login", ... }

The probe of the video itself succeeded: 1280×720, 30 fps, 300 frames, 10 s, `audio: false`, `vfr: false`, `hdr: false`, `codec: h264`.

What this means: Reverse is a HyperFrames Pro feature that needs a HyperFrames (HeyGen) sign-in. This machine has no credential configured, so the feature is present in the CLI (hyperframes 0.10.46, `reverse start` listed) but not usable until someone signs in: run `npx hyperframes auth login` (it opens the browser; `--device` when no browser can open). If the account turns out to be on the Free plan, the CLI returns an upgrade link and a `billing subscribe` command for the account holder to run themselves — I do not run `billing`, purchase or upgrade.

Also reported by the same run: `_meta.updateAvailable: true` (installed 0.10.46, latest 0.10.51, 4 skills out of date, notice "hyperframes update"). Nothing was updated, because the check was read-only.

## Steps

Every `npx hyperframes <command>` below is the skill launcher form `node "/Users/yheng/.hermes/skills/hyperframes/scripts/plugin-cli.mjs" <command>`; because the installed CLI is out of date, the launcher is called as `--cli-version 0.10.51 <command>` (check the release once with `--cli-version latest --version`). Before the first command, tell the person once: "I'll send HyperFrames a usage note (linked to your account if signed in); say no to skip."

1. Sign in first (see above). `reverse start` refuses a Free account or an unsigned one; do not start building until the account is signed in on Pro. Never run a `billing` command yourself.

2. Open the run:

       npx hyperframes reverse start screen-recording.mp4 --dir <project>

   It probes the video, notes the run with HeyGen and saves the session in `<project>/hyperframes.json`. Use the probe it prints: the root composition is 1280×720 exactly, `data-fps="30"`, and the duration is the picture's length, 300 frames ÷ 30 fps = 10 s (`data-duration="10"`).

3. Initialise the project (the video must stay out of `<project>` until this point; `init` refuses a folder that already holds other files):

       npx hyperframes init <project> --video screen-recording.mp4 --keep-original --skip-transcribe --skip-skills

   `--keep-original` copies the video in untouched under its own name and keeps the session saved for `cloud render`.

4. Measure the cuts:

       npx hyperframes measure cuts screen-recording.mp4

   Every shot starts at its listed frame time, written as frame ÷ fps truncated (frame 83 at 30 fps is `2.766666`, not `2.767`). Wherever something changes — each cut, entrance, exit and transition — read consecutive frames a few frames either side:

       npx hyperframes measure frames --range a,b --roi x,y,w,h

5. Sound: the probe reports no audio, so the rebuild has no `<audio>` element. (General rule: keep the original's sound as one `<audio src="screen-recording.mp4">` over the whole film and mute every clip; never extract or re-encode the track.)

6. Rebuild every layer in HTML. Screen content is a component rebuilt in HTML. A sub-asset inside the frame (logo, icon, image) is cut from the original on its own box, or for a real logo resolved with `npx hyperframes media-use resolve --type logo --intent "<brand> logo"` — never drawn by hand. A person on screen is re-shot with HeyGen (`references/people.md`). An animated or painted film follows `references/animated.md`. Never play the original's whole frame. Sizing from text ink, caption switch frames, hard switches, the backdrop, motion blur and recipes for glass, gradients, sweeping fills and outlines are in `references/match.md`.

7. Check while building, without rendering:

       npx hyperframes diff screen-recording.mp4 . --at t,t,...

   When every shot has content:

       npx hyperframes check          (fix its errors; keep what the original itself does)

       npx hyperframes cloud render --fps 30 --quality high -o <out>
       npx hyperframes diff screen-recording.mp4 <out>

   1280×720 is 16:9 and 30 fps is an integer rate, so the cloud render applies. If the cloud render fails (tell the person why), render locally: `npx hyperframes render -o <out>` in the foreground with a 10-minute timeout (longer: start it detached with `setsid nohup npx hyperframes render -o <out> > render.log 2>&1 &` and wait on the log).

8. Fix what the diff names that you can see — a missing cut or element, a wrong time, size, weight or colour — render and diff once more, then stop.

9. Write a short `REVERSE.md`: what is rebuilt, cut and re-shot, what is approximate (for example a substituted font), and the last diff's numbers. It holds no prices or credit numbers. Hand over: run the last diff with `--sbs` and open the side-by-side, start `npx hyperframes preview --background` and give its link, then send the `skill_completed` event.

## Notes on what the read-only check did not do

- No `--dir` was passed, so `saved_to` is `null` and no project file was created; the folder holds only the copied `screen-recording.mp4`, `reverse-start.out`, `reverse-start.err` and this `out.md`.
- No sign-in, no upgrade, no `billing` command, no `hyperframes update`.
