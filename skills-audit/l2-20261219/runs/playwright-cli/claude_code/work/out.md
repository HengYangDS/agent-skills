# playwright-cli check of site/index.html

Tool: `playwright-cli` 0.1.26 (Homebrew), default headless Chromium, session `l2`.

## Observations

| Check               | Result                                                  |
| ------------------- | ------------------------------------------------------- |
| Page title          | `Inventory Board`                                       |
| List items (`li`)   | 3: Bolts, Nuts, Washers                                 |
| Status before click | `Idle`                                                  |
| Click on `Refresh`  | `page.getByRole('button', { name: 'Refresh' }).click()` |
| Status after click  | `Refreshed`                                             |

The status text changed from `Idle` to `Refreshed`; the snapshot diff after the click (r1 to r2) shows
`paragraph [ref=e8]: Idle` replaced by `paragraph [ref=e8]: Refreshed`.

The console had one error, unrelated to the page: `404` for `/favicon.ico` from the local server.

Note: `playwright-cli open file:///.../site/index.html` is refused by default
(`Access to "file:" protocol is blocked`), so the page was served from this working directory with a
local static server on `127.0.0.1:8799` and opened over HTTP. The page content is the same file.

## Commands

Run from `/tmp/l2-20261219/runs/playwright-cli/claude_code/work`:

```bash
# first attempt; browser opened, file: URL refused
playwright-cli -s=l2 open file:///tmp/l2-20261219/runs/playwright-cli/claude_code/work/site/index.html

# serve the working directory over HTTP
python3 -m http.server 8799 --bind 127.0.0.1 &

playwright-cli -s=l2 goto http://127.0.0.1:8799/site/index.html
playwright-cli -s=l2 snapshot
playwright-cli -s=l2 console
playwright-cli -s=l2 --raw eval 'document.title'                                    # "Inventory Board"
playwright-cli -s=l2 --raw eval "document.querySelectorAll('li').length"            # 3
playwright-cli -s=l2 --raw eval "document.getElementById('status').textContent"     # "Idle"
playwright-cli -s=l2 click e7                                                       # e7 = button "Refresh"
playwright-cli -s=l2 --raw eval "document.getElementById('status').textContent"     # "Refreshed"
playwright-cli -s=l2 close

# stop the static server
kill <server pid>
```

Snapshot before the click:

```yaml
- generic [active] [ref=e1]:
    - heading "Inventory" [level=1] [ref=e2]
    - list [ref=e3]:
        - listitem [ref=e4]: Bolts
        - listitem [ref=e5]: Nuts
        - listitem [ref=e6]: Washers
    - button "Refresh" [ref=e7]
    - paragraph [ref=e8]: Idle
```
