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
