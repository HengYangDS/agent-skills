# Background music (bgm) resolve: calm product-launch video

Nothing resolved. The project and the global media cache hold no reusable `bgm` asset, and a fresh resolve cannot fetch one here: HyperFrames is not signed in to HeyGen and the `heygen` CLI is not installed. No media was generated, downloaded or paid for.

- Project: `/tmp/l2-20261219/runs/media-use/claude_code/work`
- Resolver: HyperFrames 0.10.46, through the media-use skill launcher (`node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs media-use resolve ...`)

## Commands and exact output

1. Sign-in check (`auth status`):

   ```
   Not signed in to HeyGen.
   Ask the person to run ! npx hyperframes auth login in this prompt, then wait until they say it is done.
   ```

2. Reusable candidates (`--type bgm --intent "calm product launch" --candidates`):

   ```
   no reuse candidates found (project or global cache)
   ```

   With `--json`: `{"ok":true,"candidates":[],"truncated":false,"total":{"project":0,"global":0},"similar":0}`

3. Fresh resolve (`--type bgm --intent "calm product launch"`), exit code 1:

   ```
   media-use: heygen CLI not found — it runs the free HeyGen catalog search for images and icons, and for music and sound effects without a HyperFrames sign-in. Install the CLI from https://developers.heygen.com/cli, then run: hyperframes auth login
   error: bgm needs the heygen CLI, which is not installed: use your host app's own music tool if it has one, or install the CLI.
   ```

4. Offline resolve (`--type bgm --intent "calm product launch" --local-only`), exit code 1:

   ```
   error: no provider could resolve bgm: "calm product launch"
   ```

## State left behind

- The project directory was empty before this file and no media or manifest file was created.
- The resolver appended its own miss records to `~/.media/misses.jsonl` (the two `bgm` entries above with `local_only` `false` and `true`); nothing else was written.
