# Obsidian CLI: could not list vault notes

Obsidian is not running, so the CLI could not reach it. Nothing in the vault was read or changed.

## Exact error

Command: `obsidian files` (also `obsidian vaults` and `obsidian help`)

    The CLI is unable to find Obsidian. Please make sure Obsidian is running and try again.

Exit code: 1

## How to fix

1. Open the Obsidian desktop app (for example: `open -a Obsidian`), and wait until the vault window is showing.
2. Make sure the command line interface is turned on in Obsidian: Settings -> General -> Command line interface (see https://help.obsidian.md/cli). The `obsidian` binary is already installed at /usr/local/bin/obsidian.
3. Run `obsidian files` again; the first few names can then be written to out.md.
4. If the same message appears while Obsidian is visibly open, the shell may be sandboxed and blocking the CLI's local socket; run the command from a normal Terminal window instead.
