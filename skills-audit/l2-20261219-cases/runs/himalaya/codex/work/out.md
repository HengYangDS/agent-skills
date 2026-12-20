# Himalaya accounts and folders

Both read-only queries returned exit code 1 with the same error (Himalaya v3.0.0):

- Accounts: `himalaya account list`
- Folders: `himalaya mailbox list`

```text
Error: No configuration found at /Users/yheng/Library/Application Support/himalaya/config.toml, start from the sample: https://github.com/pimalaya/himalaya/blob/master/config.sample.toml

Suggestions:
 - Run with --log-level to enable more verbose logs
```
