`FIGMA_TOKEN` is missing from the shell environment and the project `.env`. Setup stopped before importing any assets.

In figma.com → Settings → Security → Personal access tokens, create a personal access token for an account that can view the Figma file. Grant read-only **File content** and **File metadata**. Add read-only **Library content** only if importing brand colors and typography with `figma tokens` on a non-Enterprise plan.

Set `FIGMA_TOKEN` yourself in the shell environment or the project’s local `.env`. Keep it out of chat and version control.
