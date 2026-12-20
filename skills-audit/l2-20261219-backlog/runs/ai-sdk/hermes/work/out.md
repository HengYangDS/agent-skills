# Streaming chat endpoint in TypeScript

**Library: the AI SDK (`ai`) by Vercel.** It is the default TypeScript layer over model providers: one `streamText` call works with any provider, and it ships the HTTP helpers that turn the token stream into a response. You do not need the OpenAI/Anthropic SDKs directly, and you do not need a provider package to start: a `provider/model` string routes through the Vercel AI Gateway (set `AI_GATEWAY_API_KEY`). Install a provider package instead (e.g. `@ai-sdk/openai`) only if you want to call a provider with your own key.

```bash
npm install ai
```

Checked against `ai` 7.1.x (7.1.14 installed and run; 7.1.15 is the latest on npm). Model IDs change often; pick one from `curl -s https://ai-gateway.vercel.sh/v1/models`.

## Minimal endpoint (Web `Request` → `Response`: Next.js App Router, Hono, Bun, Workers)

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

This is the endpoint shape that `useChat` (from `@ai-sdk/react`) expects: the request body is `{ messages: UIMessage[] }`, where each message carries `parts`, and the response is the UI message stream — Server-Sent Events (`text/event-stream`) with JSON events such as `text-delta`. A client without `useChat` can parse the same SSE stream with `readUIMessageStream` from `ai`, or you can send plain text instead (below).

## Why the helpers are written this way

In AI SDK 7 the response methods on the `streamText` result (`result.toTextStreamResponse()`, `result.toUIMessageStreamResponse()`, `result.pipeTextStreamToResponse()`, …) are **deprecated**. They still work in v7 with a warning and will be removed in the next major version. The current way is the stateless top-level helpers:

- `toTextStream({ stream })` — turns the model event stream into text deltas (`ReadableStream<string>`).
- `toUIMessageStream({ stream })` — turns it into the UI message event stream (text, tool calls, reasoning, metadata).
- `createTextStreamResponse({ stream })` / `createUIMessageStreamResponse({ stream })` — wrap a stream in an HTTP `Response` for the Web `Request`/`Response` runtimes.
- `pipeTextStreamToResponse({ response, stream })` / `pipeUIMessageStreamToResponse({ response, stream })` — write to a Node.js `res` (e.g. Express) instead.

`streamText` starts immediately but is lazy: tokens are only generated as the response body is consumed, so return the helper's `Response` and let the runtime read it.

## Plain text variant

For a simple non-UI client (`curl`, `fetch(...).text()`, a terminal), replace the response with:

```ts
import { createTextStreamResponse, streamText, toTextStream } from 'ai';

const result = streamText({
  model: 'anthropic/claude-sonnet-5.5',
  prompt: 'Invent a new holiday and describe its traditions.',
});

return createTextStreamResponse({
  stream: toTextStream({ stream: result.stream }),
});
```

That responds with `text/plain; charset=utf-8` and the raw deltas. Use the UI message variant whenever the client is (or will become) a chat UI built on `useChat`.

## Notes

- Any router that gives you standard `Request`/`Response` works; the handler is just a function. Pass extra context (system prompt, user id) by reading more fields from `req.json()` and adding them to `streamText` options (`instructions`, `messages`, `tools`, …).
- For a Node `http`/Express handler, use `pipeUIMessageStreamToResponse({ response: res, stream: toUIMessageStream({ stream: result.stream }) })` or `pipeTextStreamToResponse` instead of returning a `Response`.
- `convertToModelMessages` is async in v7; it converts `UIMessage[]` (with `parts`) to model messages. If your endpoint accepts plain `{ role, content }` objects instead, pass them as `messages` directly.
- Errors during generation are suppressed by default so the server does not crash; add an `onError` callback to `streamText` to log them.
