import { strict as assert } from "node:assert";
import { Client } from "@modelcontextprotocol/client";
import { StdioClientTransport } from "@modelcontextprotocol/client/stdio";

const client = new Client({ name: "smoke", version: "1.0.0" });
await client.connect(new StdioClientTransport({ command: process.execPath, args: ["server.ts"] }));

const { tools } = await client.listTools();
assert.deepEqual(tools.map((t) => t.name), ["get_time"]);

const before = Date.now();
const res = await client.callTool({ name: "get_time" });
const after = Date.now();
assert.ok(!res.isError, JSON.stringify(res.content));
const text = res.content[0].text;
assert.match(text, /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$/);
const t = Date.parse(text);
assert.ok(t >= before - 1000 && t <= after + 1000, `time out of range: ${text}`);

await client.close();
console.log("smoke passed:", tools[0].name, text);
