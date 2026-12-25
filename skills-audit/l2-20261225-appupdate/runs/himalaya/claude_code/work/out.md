# himalaya: configured accounts and folders (read-only)

- Run at: 2026-12-25 16:48:50 CST
- Binary: himalaya v3.0.0 +gmail +imap +jmap +maildir +mbox +msgraph +pimdir +rustls-ring +sieve +smtp +vendored
- Outcome: no accounts and no folders could be listed, because himalaya finds no configuration on this host.

## Exact error

`himalaya account list` (exit code 1) and `himalaya mailbox list` (exit code 1) printed the same text on stdout; stderr was empty.

```
Error: No configuration found at /Users/yheng/Library/Application Support/himalaya/config.toml, start from the sample: https://github.com/pimalaya/himalaya/blob/master/config.sample.toml

Suggestions:
 - Run with --log-level to enable more verbose logs
```

## Checks (read-only)

- `HIMALAYA_CONFIG` and `XDG_CONFIG_HOME` are unset.
- `/Users/yheng/Library/Application Support/himalaya/config.toml` does not exist, and neither does its directory.
- `/Users/yheng/.config/himalaya/config.toml` does not exist, and neither does its directory.
- `/Users/yheng/.himalaya/config.toml` and `/Users/yheng/.himalayarc` do not exist.

The himalaya skill reference names `~/.config/himalaya/config.toml` as the config path; this build reported only the Application Support path. Whether it would also read `~/.config/himalaya/config.toml` if that file existed is not verified, because there is no such file to test.

No mail was sent, moved or changed.
