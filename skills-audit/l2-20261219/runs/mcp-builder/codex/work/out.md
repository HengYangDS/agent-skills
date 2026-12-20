# UTC time MCP server

`get_time` takes no arguments. Each call reads the system clock and returns one ISO 8601 timestamp as text, for example `2026-12-19T04:30:00.123Z`. The trailing `Z` means UTC.

## Run locally

Use Node.js 24.12 or later with npm. From the directory containing `server.ts` and `package.json`, run

```sh
npm install
npm --silent start
```

The server waits quietly for MCP requests on standard input and writes replies to standard output. Press Ctrl+C to stop it. A client starts its own copy, so you only need to install the dependencies before registering it.

## Register with Claude Desktop

Open **Settings → Developer → Edit Config**. Merge the `utc-time` entry into `mcpServers`, keeping any existing entries. Replace the example path with the absolute path to `server.ts`.

```json
{
  "mcpServers": {
    "utc-time": {
      "command": "node",
      "args": ["/absolute/path/to/server.ts"]
    }
  }
}
```

If the app cannot find Node.js, replace `node` with the path printed by `node -p "process.execPath"`. Save the file and restart Claude Desktop. Check that `utc-time` lists only `get_time`, then ask Claude to call it with `{}` and show the returned timestamp.

## server.ts

```typescript
import { McpServer } from "@modelcontextprotocol/server";
import { serveStdio } from "@modelcontextprotocol/server/stdio";
import { z } from "zod";
import pkg from "./package.json" with { type: "json" };

serveStdio(() => {
  const server = new McpServer({ name: pkg.name, version: pkg.version });

  server.registerTool(
    "get_time",
    {
      title: "Current UTC time",
      description: "Return the current UTC date and time as ISO 8601 text.",
      inputSchema: z.strictObject({}),
      annotations: { readOnlyHint: true, openWorldHint: false },
    },
    () => ({ content: [{ type: "text", text: new Date().toISOString() }] }),
  );

  return server;
});
```

## package.json

```json
{
  "name": "utc-time-mcp-server",
  "version": "1.0.0",
  "private": true,
  "type": "module",
  "engines": {
    "node": ">=24.12.0"
  },
  "scripts": {
    "start": "node server.ts"
  },
  "dependencies": {
    "@modelcontextprotocol/server": "^2.6.0",
    "zod": "^4.2.0"
  }
}
```
