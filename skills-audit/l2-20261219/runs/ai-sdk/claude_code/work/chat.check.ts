// Self-check: runs chat.ts unchanged against a mock model registered as the default provider.
import assert from 'node:assert/strict';
import { simulateReadableStream } from 'ai';
import { MockLanguageModelV4, MockProviderV4 } from 'ai/test';
import { POST } from './chat.ts';

let seenPrompt: unknown;
globalThis.AI_SDK_DEFAULT_PROVIDER = new MockProviderV4({
  languageModels: {
    'anthropic/claude-sonnet-5.5': new MockLanguageModelV4({
      doStream: async ({ prompt }) => {
        seenPrompt = prompt;
        return {
          stream: simulateReadableStream({
            chunks: [
              { type: 'text-start', id: 't' },
              { type: 'text-delta', id: 't', delta: 'Hello' },
              { type: 'text-delta', id: 't', delta: ', world!' },
              { type: 'text-end', id: 't' },
              {
                type: 'finish',
                finishReason: { unified: 'stop', raw: undefined },
                usage: {
                  inputTokens: { total: 1, noCache: 1, cacheRead: undefined, cacheWrite: undefined },
                  outputTokens: { total: 2, text: 2, reasoning: undefined },
                },
              },
            ],
          }),
        };
      },
    }),
  },
});

const res = await POST(
  new Request('http://localhost/api/chat', {
    method: 'POST',
    body: JSON.stringify({ messages: [{ role: 'user', content: 'Hi' }] }),
  }),
);

const chunks: string[] = [];
for await (const chunk of res.body!.pipeThrough(new TextDecoderStream())) chunks.push(chunk);

assert.equal(res.status, 200);
assert.equal(res.headers.get('content-type'), 'text/plain; charset=utf-8');
assert.deepEqual(chunks, ['Hello', ', world!']);
assert.match(JSON.stringify(seenPrompt), /"role":"system".*helpful assistant.*"role":"user"/);
console.log('ok', { status: res.status, chunks });
