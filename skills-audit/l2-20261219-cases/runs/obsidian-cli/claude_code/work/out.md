# Obsidian CLI: could not list notes

## Exact error

```
$ obsidian help
The CLI is unable to find Obsidian. Please make sure Obsidian is running and try again.
```

The same message was returned by `obsidian --version` and `obsidian` with no arguments. The command exits with status 0 even though it failed.

## What was checked

- The `obsidian` CLI is installed at `/opt/homebrew/bin/obsidian`.
- The desktop app is installed at `/Applications/Obsidian.app`.
- No Obsidian process is running (`pgrep -fl Obsidian` returned nothing), so the CLI cannot reach its local socket.
- The Obsidian config at `~/Library/Application Support/obsidian/obsidian.json` has `"cli": true` and lists one vault: `/Users/yheng/Documents/Obsidian Vault` (marked `open`). The CLI setting is already enabled; the missing piece is the running app.

## How to fix

1. Open the Obsidian desktop app (`open -a Obsidian`) and let the vault finish loading.
2. Retry, for example:
   - `obsidian vaults`
   - `obsidian vault="<vault name>" files` (or `obsidian files` to use the open vault)
3. If the message still appears while Obsidian is open, confirm Settings → General → Command line interface is turned on (see https://help.obsidian.md/cli) and that the shell is not sandboxed away from the app's local socket.
