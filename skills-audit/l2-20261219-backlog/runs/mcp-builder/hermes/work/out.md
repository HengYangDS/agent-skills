# get-time MCP server

A single-tool stdio MCP server built with the TypeScript SDK v2 (`@modelcontextprotocol/server` 2.6). The `get_time` tool takes no arguments and returns the current UTC time as an ISO 8601 text string, for example `2026-12-19T11:54:23.470Z`.

## Files

- `server.ts` — the whole server: one `McpServer`, one `registerTool` call, served over stdio.
- `package.json` — one runtime dependency (`@modelcontextprotocol/server`), `npm start` runs `node server.ts`.
- `smoke.mjs` — client-side check: starts the server, asserts the tool list is exactly `get_time`, and checks the returned text is a valid ISO 8601 UTC time close to now.

## Run

Needs Node 22.18 or later (tested on 26.15); Node strips the TypeScript types itself, so there is no build step.

```bash
npm install
npm start          # speaks MCP on stdin/stdout; nothing is printed to the terminal
```

To run it by hand in MCP Inspector:

```bash
npx @modelcontextprotocol/inspector node server.ts
```

To re-run the included check (the client package is installed without being saved to `package.json`):

```bash
npm install --no-save @modelcontextprotocol/client
node smoke.mjs
```

## Register with a client

Most clients that launch stdio servers take the same JSON block; put the absolute path of `server.ts` in `args`:

```json
{
  "mcpServers": {
    "get-time": {
      "command": "node",
      "args": ["/absolute/path/to/server.ts"]
    }
  }
}
```

That block goes in Claude Desktop's `claude_desktop_config.json`, Cursor's `.cursor/mcp.json`, or VS Code's `.vscode/mcp.json` (VS Code uses the same server shape under the key `servers`).

Command-line registration:

```bash
# Claude Code
claude mcp add get-time -- node /absolute/path/to/server.ts

# Codex CLI
codex mcp add get-time -- node /absolute/path/to/server.ts
```

Only `smoke.mjs` was run against this server; the Inspector and the per-client registration commands above were not executed.
