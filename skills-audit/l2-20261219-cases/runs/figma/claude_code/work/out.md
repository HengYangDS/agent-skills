# Missing Figma token

No Figma token is configured, so the Figma brand-asset import was not set up and no HyperFrames command was run.

## What I checked

- `FIGMA_TOKEN` in the shell environment: not set.
- A project `.env` file in `/tmp/l2-20261219/runs/figma/claude_code/work`: none exists (the project currently has only `package.json`).
- `FIGMA_ACCESS_TOKEN` in the shell environment: not set.

## What is needed

Set `FIGMA_TOKEN` in the shell or in the project `.env` file at `/tmp/l2-20261219/runs/figma/claude_code/work/.env`. Create the token yourself at figma.com → Settings → Security → Personal access tokens, with the read-only scopes **File content** and **File metadata** (plus **Library content** if you will import `tokens` on a non-Enterprise plan). Do not paste the token into the chat.

## Next step

Once `FIGMA_TOKEN` is available in the environment or the project `.env`, re-run the setup to import the brand assets from the Figma file.
