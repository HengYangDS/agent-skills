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
