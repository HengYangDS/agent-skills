# openhue light listing — 2026-12-19

Result: could not list lights. The openhue CLI is installed (`/opt/homebrew/bin/openhue`) but has no bridge configured, and no `~/.openhue/config.yaml` exists.

Exact output of `openhue get lights --json`:

    openhue-cli not configured yet, please run the 'setup' command

(`openhue list lights` printed the same line.)

Note: the command still exits with code 0 despite the error.

No lights were changed; nothing was written to the bridge.
