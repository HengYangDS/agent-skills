# Headless browser check for `site/index.html`

**Passed.** Clicking **Refresh** once changed the visible text in `#status` from `Idle` to `Refreshed`. Both the text readings and the Playwright snapshot diff confirmed the change.

- The page title (`document.title`) was **Inventory Board**.
- The page contained **3** list items (`li`) in order — Bolts, Nuts, Washers.

## Commands used

From the workspace root, I served `site/` on the loopback interface.

```sh
python3 -m http.server 0 --bind 127.0.0.1 --directory site
```

The server assigned port `49559`. For a repeat run, use the port the server prints. In a separate shell at the workspace root, I used `playwright-cli` 0.1.26 with the installed Chrome Headless Shell and a workspace-local session directory.

```sh
export PWTEST_DAEMON_SESSION_DIR="$PWD/.pw-daemon"
export PLAYWRIGHT_MCP_EXECUTABLE_PATH="$HOME/Library/Caches/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-mac-arm64/chrome-headless-shell"
export PLAYWRIGHT_MCP_HEADLESS=true
set -e
playwright-cli -s=inventory-check open http://127.0.0.1:49559/index.html
playwright-cli -s=inventory-check eval 'document.title'
playwright-cli -s=inventory-check eval 'document.querySelectorAll("li").length'
playwright-cli -s=inventory-check eval 'document.querySelector("#status").innerText'
playwright-cli -s=inventory-check click '#refresh'
playwright-cli -s=inventory-check eval 'document.querySelector("#status").innerText'
playwright-cli -s=inventory-check close
```

I stopped the server with Ctrl+C after the browser closed.
