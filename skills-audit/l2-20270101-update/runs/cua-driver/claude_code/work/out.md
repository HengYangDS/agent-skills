# cua-driver read-only window query: no result, daemon not running

Date: 2027-01-01 (local). Directory: /Users/yheng/projects/agent-skills/skills-audit/l2-20270101-update/runs/cua-driver/claude_code/work

No list of open applications, window IDs, or frontmost window title could be obtained with cua-driver. The command failed because the cua-driver daemon is not running. Nothing was clicked or changed; the daemon was not started because that would change host state outside the work directory.

## Commands run and exact output

`cua-driver --version` (exit 0):

    cua-driver 0.89.0

`cua-driver list_apps` (exit non-zero):

    Cua Driver daemon is not running on /Users/yheng/Library/Caches/cua-driver/cua-driver.sock. `call` does not start it automatically.
    Start it with: cua-driver permissions grant

`cua-driver list_windows` (exit non-zero):

    Cua Driver daemon is not running on /Users/yheng/Library/Caches/cua-driver/cua-driver.sock. `call` does not start it automatically.
    Start it with: cua-driver permissions grant

`cua-driver status` (exit 0):

    Cua Driver daemon is not running

## Diagnostic context (`cua-driver doctor`, read-only, exit 0)

    [ok  ] binary: cua-driver 0.89.0 (aarch64-macos)
    [ok  ] daemon: not running on /Users/yheng/Library/Caches/cua-driver/cua-driver.sock
    [ok  ] accessibility: granted
    [ok  ] screen recording: granted
    [ok  ] input monitoring: granted

## Permission status (`cua-driver permissions status`, read-only, exit 0)

    Accessibility (use your mouse and keyboard): ✅ on
    Screen Recording (see your screen):          ✅ on
    Test screenshot:                             ✅ worked on 2026-11-17 (checked by `cua-driver permissions grant`)

## Unproved

Which applications currently have windows open and the frontmost window's title remain unknown; they would require a running daemon (for example `cua-driver serve`) before `list_apps` / `list_windows` can answer.
