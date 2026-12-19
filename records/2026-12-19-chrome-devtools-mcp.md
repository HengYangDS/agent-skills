# chrome-devtools MCP server for browser-testing-with-devtools (2026-12-19 05:30–06:05 CST)

`browser-testing-with-devtools` (addyosmani) is deployed on claude_code,
codex and hermes, and its description says it needs the chrome-devtools MCP
server. No harness had one, so the skill could send an agent to a missing tool
or to `npx -y chrome-devtools-mcp@latest`, an unpinned install outside
Homebrew. Playwright MCP 0.0.87 (measured 2026-12-18) has no performance
insights, Lighthouse audit, CSS-style reads or heap snapshots, which this
server has.

## Decision

The owner, asked to install it or withdraw the skill, said 「装 1.16.0」
(05:30:55). Homebrew core had moved the formula to 1.17.0 at
2026-12-18T19:17Z (bottle 19:48Z) and keeps one version per formula, so
1.16.0 could not be installed; my 1.16.0 had come from an unrefreshed local
API cache. Put the choice again, with the 24-hour wait on Homebrew's side
ending about 2026-12-20 03:48 CST, the owner said 「现在就装 1.17.0」
(about 05:46). npm had published 1.17.0 at 2026-12-17T15:58Z, more than 24
hours earlier; OSV had no record for 1.16.0 or 1.17.0, and the npm package
has no dependencies or install scripts (read by the supply-chain session).

## Install

The owner's answer was relayed to the supply-chain session, which owns
Homebrew on this host and had said it would check the words against this
session's transcript before installing. `chrome-devtools-mcp` 1.17.0 was
installed from homebrew/core at 05:57:07 (install receipt: on request,
poured from bottle); `/opt/homebrew/bin/chrome-devtools-mcp --version` prints
1.17.0. That session reported afterwards that it had found the owner's
words at 05:46:02 in this session's transcript (origin human) before
installing; it ran with HOMEBREW_NO_AUTO_UPDATE, NO_INSTALL_UPGRADE and
NO_INSTALL_CLEANUP, `brew list --versions` differed by that one line only,
node stayed 26.15.1, and it adds the formula to the toolchain repository's
`tools.toml`.

## Registration

One server named `chrome-devtools`, as the skill names it, with the same
command on each harness:

```text
/opt/homebrew/bin/chrome-devtools-mcp --isolated --headless --no-usage-statistics --no-performance-crux
env CHROME_DEVTOOLS_MCP_NO_USAGE_STATISTICS=1 CHROME_DEVTOOLS_MCP_NO_UPDATE_CHECKS=1
```

- `--isolated`: a temporary browser profile, removed when the browser closes;
  the owner's Chrome profile is never attached (`--autoConnect` is not used).
- `--headless`: no window.
- The server sends usage statistics to Google, page URLs to the CrUX API from
  performance traces, and checks npm for updates by default (1.16.0 and
  1.17.0 README and configuration reference); all three are turned off.

Each harness's native command wrote the entry: `claude mcp add -s user`,
`codex mcp add`, `hermes mcp add` (which probes the server and enables all 38
tools). Each was first run against a throwaway config home and the real files
were hashed before and after. After the real run:

- Claude Code: `~/.claude.json` gained only `mcpServers.chrome-devtools`; the
  six other servers are unchanged.
- Codex: `~/.codex/config.toml` gained only the `[mcp_servers.chrome-devtools]`
  table and its env table.
- Hermes: parsed as YAML, `~/.hermes/config.yaml` differs only by
  `mcp_servers.chrome-devtools`. Hermes's saver also re-encoded two
  personality strings from escaped emoji to literal emoji, with the same
  value.

Undo: `claude mcp remove chrome-devtools -s user`, `codex mcp remove
chrome-devtools`, `hermes mcp remove chrome-devtools`; then the supply-chain
session uninstalls the formula.

## Verification

- Direct stdio probe: server `chrome_devtools` 1.17.0, 38 tools, including
  `performance_start_trace`, `performance_analyze_insight`,
  `lighthouse_audit`, `get_css_styles` and `take_heapsnapshot`. Its stderr
  confirms usage statistics are off.
- Hermes: `hermes mcp test chrome-devtools` connected in 704 ms and found 38
  tools.
- Codex: `codex mcp get` shows the entry enabled; `codex debug prompt-input`
  lists `mcp__chrome_devtools` among its deferred tool namespaces.
- Claude Code: `claude mcp get` shows the user-scope entry; its health check
  reports "Not checked (folder not trusted)" from a non-interactive shell, as
  it does for the existing `hindsight` server. A new Claude Code session will
  connect it.

## Not done or unproved

- No browser was launched: no tool call ran on any harness, so a real page
  load, a trace or a Lighthouse audit is unproved.
- Running sessions pick the server up only when they reconnect: Hermes says
  open sessions reconcile automatically; Claude Code and Codex need a new
  session.
- The skill's own setup text still recommends
  `npx -y chrome-devtools-mcp@latest`; it is a publisher package and is not
  edited here. With the server registered, its "if the tools are available"
  path applies.
