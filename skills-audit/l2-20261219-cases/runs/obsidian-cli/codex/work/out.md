# Obsidian note listing

Both `obsidian help` and `obsidian files ext=md` returned this error:

```text
The CLI is unable to find Obsidian. Please make sure Obsidian is running and try again.
```

Open the Obsidian desktop app and select your vault. In **Settings → General**, make sure **Command line interface** is enabled. Keep the app open and run `obsidian help` in Terminal. Once it works, run `obsidian files ext=md | head -n 5` to list the first five Markdown notes.
