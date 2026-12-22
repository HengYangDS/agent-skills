# Rebuilding a 10-second screen-recording.mp4 as an editable HyperFrames project

## Availability on this machine (read-only check)

Not available. I ran `hyperframes auth status --json` (read-only; the HyperFrames CLI is v0.10.58 and knows the `reverse` command). It reports a signed-in OAuth account, but the HyperFrames plan is `"none"` and the balance is 0:

```
"type": "oauth",
"billing_product": "hyperframes",
"hyperframes": { "plan": "none", "credits": 0 },
"hyperframes_balance": 0
```

Reverse is a HyperFrames Pro feature, so on this account it refuses to start. The result also notes that `user.subscription` (`"plan": "free"`) is the HeyGen app plan and does not unlock HyperFrames features. No billing or upgrade command was run.

To unlock it, you would sign in on a HyperFrames Pro plan (the CLI's refusal prints the exact upgrade link / subscribe command for you to run yourself), then rerun `hyperframes reverse start`.

## Steps to rebuild it (once Reverse is available)

1. Open the run: `hyperframes reverse start screen-recording.mp4 --dir <project>`. It notes the run with HeyGen, saves the session in the project, and prints a probe of the video: exact width/height, fps (`data-fps`, kept as a fraction such as `30000/1001` if that is what it is), and duration = frames ÷ fps.
2. Set up the project: `hyperframes init <project> --video screen-recording.mp4 --keep-original --skip-transcribe --skip-skills`. It copies the video in untouched and keeps the saved session. Keep the video out of the project folder until this step, because `init` refuses a non-empty folder.
3. Read the original properly:
   - `hyperframes measure cuts screen-recording.mp4` to get every cut with its frame; start each shot at frame ÷ fps rounded down (frame 83 at 30 fps is `2.766666`, not `2.767`).
   - Keep the original sound as a single `<audio src="screen-recording.mp4">` across the whole film; mute every clip.
   - `hyperframes measure frames --range a,b --roi x,y,w,h` around each cut, entrance, exit or transition, a few frames either side, to catch 1–3-frame timing, moves and dissolves. Look at every large word through its whole life.
4. Rebuild each layer by hand:
   - Every screen-recorded UI element, text, caption, sticker, card and chart is rebuilt as HTML (a component), sized from its measured ink, with colours, motion blur, gradients, fills and outlines matched per `references/match.md`.
   - Real sub-assets (logo, icon, photo) are cut from the original on their own box, or fetched via `hyperframes media-use resolve`; never hand-drawn, and never play the whole original frame.
   - People on screen are re-shot with HeyGen as part of the run (`references/people.md`).
5. Check while building without rendering: `hyperframes diff screen-recording.mp4 . --at t,t,...`.
6. Final gate: `hyperframes check`, fix its errors (keeping what the original itself does), then render — `hyperframes cloud render --fps <data-fps> --quality high -o out.mp4` (or local `hyperframes render -o out.mp4` for a fractional rate, non-16:9/9:16/1:1 frame, or a failed cloud render) — and run `hyperframes diff screen-recording.mp4 out.mp4`. Fix missed/extra cuts, wrong timing, size, weight or colour, then render and diff once more.
7. Close out: write a short `REVERSE.md` (what was rebuilt, cut and re-shot; what is approximate, e.g. a substituted font; the last diff's numbers, no prices), run the final diff with `--sbs`, start `hyperframes preview --background` and hand over the link.

For a 10-second clip this typically takes about 20–50 minutes.
