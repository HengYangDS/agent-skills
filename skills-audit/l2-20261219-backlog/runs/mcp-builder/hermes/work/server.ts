#!/usr/bin/env node
import { McpServer } from "@modelcontextprotocol/server";
import { serveStdio } from "@modelcontextprotocol/server/stdio";

function createServer(): McpServer {
  const server = new McpServer({ name: "get-time-mcp-server", version: "1.0.0" });

  server.registerTool(
    "get_time",
    {
      title: "Get current time",
      description: "Return the current UTC time as an ISO 8601 string.",
      annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: false, openWorldHint: false },
    },
    async () => ({ content: [{ type: "text", text: new Date().toISOString() }] }),
  );

  return server;
}

serveStdio(createServer);
