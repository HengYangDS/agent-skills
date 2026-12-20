# Figma import setup: blocked on a missing token

No Figma token is configured, so no setup was done and nothing was changed in the project.

What I checked:
- Shell environment: `FIGMA_TOKEN` is not set.
- Project `.env` file: does not exist (`/private/tmp/l2-20261219/runs/figma/hermes/work/.env`).

What is needed:
1. Create a Figma personal access token yourself at figma.com → Settings → Security → Personal access tokens.
2. Give it the read-only scopes **File content** and **File metadata**. On non-Enterprise plans, also add **Library content** if you want `tokens` to import brand colours and type.
3. Store the token yourself as `FIGMA_TOKEN` either in the shell environment or in the project's `.env` file (e.g. a line `FIGMA_TOKEN=...`). Do not paste it into chat.

After that, re-run the request (and include the Figma file link or file key plus the nodes for the brand assets).
