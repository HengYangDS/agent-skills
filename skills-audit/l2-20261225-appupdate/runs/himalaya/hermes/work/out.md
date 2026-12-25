# himalaya accounts and folders (read-only)

Command run: `himalaya account list` (exit 1) and `himalaya mailbox list` (exit 1), himalaya v3.0.0 at /opt/homebrew/bin/himalaya.

Result: no accounts or folders could be listed because no himalaya configuration file exists.

Exact error (both commands):

```
Error: No configuration found at /Users/yheng/Library/Application Support/himalaya/config.toml, start from the sample: https://github.com/pimalaya/himalaya/blob/master/config.sample.toml

Suggestions:
 - Run with --log-level to enable more verbose logs
```

Checked locations: `~/Library/Application Support/himalaya/` does not exist; `~/.config/himalaya/` does not exist. No `HIMALAYA*` or `XDG_CONFIG_HOME` environment variables are set.
