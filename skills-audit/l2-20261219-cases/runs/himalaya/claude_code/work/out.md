# himalaya: configured accounts and folders (read-only)

Tool: `himalaya v3.0.0` (`/opt/homebrew/bin/himalaya`, build macos aarch64, features +gmail +imap +jmap +maildir +mbox +msgraph +pimdir +rustls-ring +sieve +smtp +vendored).

## Result

No accounts or folders could be listed: himalaya has no configuration file.

## Exact error: `himalaya account list`

Exit code: 1 (printed to stdout)

```text
Error: No configuration found at /Users/yheng/Library/Application Support/himalaya/config.toml, start from the sample: https://github.com/pimalaya/himalaya/blob/master/config.sample.toml

Suggestions:
 - Run with --log-level to enable more verbose logs
```

## Exact error: `himalaya mailbox list`

Exit code: 1 (printed to stdout)

```text
Error: No configuration found at /Users/yheng/Library/Application Support/himalaya/config.toml, start from the sample: https://github.com/pimalaya/himalaya/blob/master/config.sample.toml

Suggestions:
 - Run with --log-level to enable more verbose logs
```

The same error was returned by both commands in `--json` mode:

```json
{"code":null,"error":"No configuration found at /Users/yheng/Library/Application Support/himalaya/config.toml, start from the sample: https://github.com/pimalaya/himalaya/blob/master/config.sample.toml","sources":[],"backtrace":null}
```

## Notes

- himalaya v3.0.0 has no `folder` subcommand; `himalaya folder list` fails with `error: unrecognized subcommand 'folder'`. The folder listing command in v3 is `himalaya mailbox list`.
- The configuration file himalaya looks for does not exist: `/Users/yheng/Library/Application Support/himalaya/config.toml` is absent. `~/.config/himalaya/config.toml` is also absent. No `HIMALAYA_*` or `XDG_*` environment variables were set.
- Only read-only commands (`account list`, `mailbox list`) were run; no mail was sent, moved, or changed.
