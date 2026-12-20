# Calm product launch — background music

The HyperFrames launcher exited with code 1 before the resolver could list candidates. Whether a reusable track exists is unknown. No media was generated, downloaded, or purchased.

```sh
HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 HYPERFRAMES_NO_UPDATE_CHECK=1 HYPERFRAMES_SKIP_SKILLS=1 timeout -k 3s 45s node "$HOME/.codex/skills/hyperframes/scripts/plugin-cli.mjs" media-use resolve --type bgm --intent 'calm product launch' --project . --candidates --local-only --json </dev/null
```

## Exact error

The permission change suggested by npm was not run.

```text
npm error code EPERM
npm error syscall open
npm error path /Users/yheng/.npm/_cacache/tmp/***
npm error errno EPERM
npm error
npm error Your cache folder contains root-owned files, due to a bug in previous versions of npm which has since been addressed.
npm error
npm error To permanently fix this problem, please run:
npm error   sudo chown -R 501:20 "/Users/yheng/.npm"
npm error Log files were not written due to an error writing to the directory: /Users/yheng/.npm/_logs
npm error You can rerun the command with `--loglevel=verbose` to see the logs in your terminal
```
