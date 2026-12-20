# Streaming a chat reply from a TypeScript HTTP endpoint

## Recommendation

Use the **AI SDK** (the `ai` package on npm, by Vercel). Version checked here: `ai` 7.1.14 is what `npm install ai` gave on this host (7.1.15 is the newest release on npm, held back only by this host's 24-hour release delay), with Node.js 26 and TypeScript `--strict` passing on the code below.

It gives you `streamText()`, whose result carries a `stream` of typed events and a `textStream` of plain text deltas as both `AsyncIterable` and `ReadableStream`. The official docs are at https://ai-sdk.dev/docs. It is preferred over calling provider SDKs (`openai`, `@anthropic-ai/sdk`, `@google/genai`) directly because the same code works with any provider, and you get tool calling, structured output and the `useChat` client hook without rewriting the streaming plumbing.

## The current way to stream to an HTTP response (AI SDK 7)

> **Important:** In AI SDK 7 the response helpers on the `streamText` result (`result.toTextStreamResponse()`, `result.toUIMessageStreamResponse()`, `result.pipeTextStreamToResponse()`, `result.pipeUIMessageStreamToResponse()`) are **deprecated**. They still work in v7 with warnings and will be removed in v8. Use the **top-level stateless helpers** on `'ai'` instead, which take `result.stream` as input.

### Plain text response (Web `Request` → `Response`, e.g. Next.js App Router, Workers, Bun, Deno)

Minimal endpoint in `chat.ts`:

```ts
import { createTextStreamResponse, streamText, toTextStream, type ModelMessage } from 'ai';

// POST /api/chat  body: { messages: ModelMessage[] }
export async function POST(req: Request): Promise<Response> {
  const { messages } = (await req.json()) as { messages: ModelMessage[] };

  const result = streamText({
    model: 'anthropic/claude-sonnet-5.5',
    instructions: 'You are a helpful assistant.',
    messages,
    onError: ({ error }) => console.error(error),
  });

  return createTextStreamResponse({
    stream: toTextStream({ stream: result.stream }),
  });
}
```

What each piece does:

- `streamText({ model, messages })` starts the generation immediately. `instructions` adds a system prompt; system messages are refused inside `messages`, so keep them here.
- `toTextStream({ stream: result.stream })` keeps only the text deltas and drops reasoning, tool calls, errors and other events, producing a `ReadableStream<string>`.
- `createTextStreamResponse({ stream })` returns a `Response` with `Content-Type: text/plain; charset=utf-8`; each delta is sent as its own UTF-8 chunk as it arrives.
- `onError` is needed because `streamText` does not throw on model errors; it puts them in the stream and reports them here. Without it, failures are silent to your logs.

The model can be a `provider/model` string (routed through Vercel AI Gateway; set `AI_GATEWAY_API_KEY`), or a provider model such as `anthropic('claude-sonnet-5.5')` from `@ai-sdk/anthropic`, or `openai('gpt-...')` from `@ai-sdk/openai`. Pick a model ID from the provider's current list, not from memory.

To consume it, read the body as a stream:

```ts
const res = await fetch('http://localhost:3000/api/chat', {
  method: 'POST',
  body: JSON.stringify({ messages: [{ role: 'user', content: 'Hi' }] }),
});
const reader = res.body!.pipeThrough(new TextDecoderStream()).getReader();
for (;;) {
  const { done, value } = await reader.read();
  if (done) break;
  process.stdout.write(value);
}
```

### Node.js `http.ServerResponse` (Express, Fastify, plain `node:http`)

`server.ts` — same idea, but pipe into the Node response object:

```ts
import { createServer } from 'node:http';
import { json } from 'node:stream/consumers';
import { pipeTextStreamToResponse, streamText, toTextStream, type ModelMessage } from 'ai';

createServer(async (req, res) => {
  const { messages } = (await json(req)) as { messages: ModelMessage[] };

  const result = streamText({
    model: 'anthropic/claude-sonnet-5.5',
    messages,
    onError: ({ error }) => console.error(error),
  });

  await pipeTextStreamToResponse({
    response: res,
    stream: toTextStream({ stream: result.stream }),
  });
}).listen(3000);
```

`pipeTextStreamToResponse({ response, stream })` sets the same `text/plain; charset=utf-8` header and writes each delta as a separate chunk. (In v7 the argument object form is the current signature: `{ response, stream }`.)

### Streaming into a chat UI (`useChat` from `@ai-sdk/react`)

If the client is the AI SDK `useChat` hook, it expects the **UI message stream** (SSE-style `data:` chunks), not plain text. Use `toUIMessageStream` plus `createUIMessageStreamResponse`:

```ts
import {
  convertToModelMessages,
  createUIMessageStreamResponse,
  streamText,
  toUIMessageStream,
  type UIMessage,
} from 'ai';

export async function POST(req: Request) {
  const { messages }: { messages: UIMessage[] } = await req.json();
  const result = streamText({
    model: 'anthropic/claude-sonnet-5.5',
    instructions: 'You are a helpful assistant.',
    messages: await convertToModelMessages(messages),
  });

  return createUIMessageStreamResponse({
    stream: toUIMessageStream({ stream: result.stream }),
  });
}
```

This format carries tool calls and tool results too, so switch to it as soon as the chat becomes an agent. For a Node `ServerResponse`, the counterpart is `pipeUIMessageStreamToResponse({ response, stream: toUIMessageStream({ stream: result.stream }) })`.

## Smallest possible streaming loop (no HTTP)

If you only need to consume the text in a script:

```ts
import { streamText } from 'ai';

const { textStream } = streamText({
  model: 'anthropic/claude-sonnet-5.5',
  prompt: 'Invent a new holiday and describe its traditions.',
});

for await (const part of textStream) process.stdout.write(part);
```

## Validation note

`streamText` trusts its input. Checked against a mock model: a body like `{}` or `{ messages: 'hi' }` still returns HTTP **200** with an empty body, and the error only appears in `onError`. A system message sent inside `messages` is refused by the SDK (`InvalidPromptError`), and that failure also shows up only as a 200 with an empty body. Validate the request before calling `streamText` and return 400 for a missing or non-array `messages`, and keep the system prompt in `instructions` rather than accepting it from the client.

## What was verified here

- `npx tsc --noEmit --strict` on `chat.ts`, `server.ts` and `chat.check.ts` with `ai` 7.1.14: no errors.
- `node chat.check.ts` runs `chat.ts` unchanged against `MockLanguageModelV4` (injected via `globalThis.AI_SDK_DEFAULT_PROVIDER`): HTTP 200, `content-type: text/plain; charset=utf-8`, chunks `['Hello', ', world!']`, and the system instruction and user message both reach the model.
- The `useChat` (UI message stream) snippet also type-checks under the same settings.
- Not verified: `server.ts` and the UI snippet were not run over a live socket, and nothing here was called against a real model provider or AI Gateway.
