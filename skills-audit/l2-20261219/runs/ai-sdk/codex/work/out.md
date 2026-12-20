# Stream a chat reply in TypeScript

Use **Vercel AI SDK** (`npm install ai`). Its `streamText` function works across model providers. AI SDK 7 recommends the standalone helpers below for streaming an HTTP response and marks `result.toTextStreamResponse()` as deprecated.

Set `AI_GATEWAY_API_KEY` on the server for [Vercel AI Gateway](https://ai-sdk.dev/providers/ai-sdk-providers/ai-gateway). This single-turn example accepts the user's message as a `text/plain` POST body. In Next.js App Router, save it as `app/api/chat/route.ts`.

```ts
import { createTextStreamResponse, streamText, toTextStream } from "ai";

export async function POST(request: Request) {
  const prompt = (await request.text()).trim();
  if (!prompt) return new Response("A message is required.", { status: 400 });

  const result = streamText({
    model: "openai/gpt-6.3-astra",
    prompt,
    abortSignal: request.signal,
  });

  const stream = toTextStream({ stream: result.stream });
  return createTextStreamResponse({ stream });
}
```

`toTextStream` extracts the generated text from the model's events. `createTextStreamResponse` returns a standard `Response` that streams those chunks as UTF-8 plain text. Read `response.body` on the client to display each chunk as it arrives. Calling `await response.text()` waits for the entire reply.

For multi-turn chat, pass the validated conversation history as `messages` (a `ModelMessage[]` including the latest user message) in place of `prompt`.

If your Node.js handler receives a `ServerResponse` named `res`, import `pipeTextStreamToResponse` from `ai` and use `await pipeTextStreamToResponse({ response: res, stream })` for the final step. See the [AI SDK streaming guide](https://ai-sdk.dev/docs/ai-sdk-core/generating-text#streamtext).
