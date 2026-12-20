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
