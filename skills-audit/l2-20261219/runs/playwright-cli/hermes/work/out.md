# Playwright CLI observation: site/index.html

Date: 2026-12-19 (CST)
Working directory: /private/tmp/l2-20261219/runs/playwright-cli/hermes/work
Tool: playwright-cli 0.1.26 (/opt/homebrew/bin/playwright-cli), default headless mode, named session `inventory`.

## Observations

- `playwright-cli open` refuses `file:` URLs ("Access to "file:" protocol is blocked"), so the page was served over a loopback HTTP server: `python3 -m http.server 8765 --bind 127.0.0.1` from the work directory.
- Page URL: http://127.0.0.1:8765/site/index.html (HTTP 200)
- Page title: **Inventory Board**
- List items: **3** — Bolts, Nuts, Washers (`document.querySelectorAll('li').length` = 3)
- Status text before click: **Idle** (`#status`)
- Clicked the button "Refresh" (`#refresh`, snapshot ref e7).
- Status text after click: **Refreshed** — the snapshot diff showed `paragraph [ref=e8]: Idle` → `Refreshed`, and `eval` of `#status` returned `"Refreshed"`. Change verified.
- Console: 1 error, 0 warnings — `Failed to load resource: 404 (File not found)` for `/favicon.ico`; unrelated to the page logic.

## Commands used

```bash
cd /private/tmp/l2-20261219/runs/playwright-cli/hermes/work

# file: URLs are blocked by playwright-cli, so serve the directory on loopback
python3 -m http.server 8765 --bind 127.0.0.1        # run in background
curl -sS -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8765/site/index.html   # 200

# first attempt (blocked):
playwright-cli -s=inventory open "file://$PWD/site/index.html"
# -> Error: Access to "file:" protocol is blocked

# open the page in a headless browser
playwright-cli -s=inventory open "http://127.0.0.1:8765/site/index.html"
# -> Page Title: Inventory Board

# read title, list item count and status text
playwright-cli -s=inventory --raw eval "document.title"                              # "Inventory Board"
playwright-cli -s=inventory --raw eval "document.querySelectorAll('li').length"     # 3
playwright-cli -s=inventory --raw eval "[...document.querySelectorAll('li')].map(e=>e.textContent)"
# -> ["Bolts","Nuts","Washers"]
playwright-cli -s=inventory --raw eval "document.getElementById('status').textContent"   # "Idle"
playwright-cli -s=inventory snapshot        # button "Refresh" [ref=e7], paragraph [ref=e8]: Idle
playwright-cli -s=inventory console         # 1 error: favicon.ico 404

# click the button and verify the status changed
playwright-cli -s=inventory click e7
# snapshot diff: paragraph [ref=e8]: Idle -> Refreshed
playwright-cli -s=inventory --raw eval "document.getElementById('status').textContent"   # "Refreshed"

# cleanup
playwright-cli -s=inventory close
```
