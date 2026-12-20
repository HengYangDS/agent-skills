`FIGMA_TOKEN` is missing from the shell and the project’s `.env` file. Setup stopped before import.

HyperFrames needs a Figma personal access token for an account that can view the source file. In Figma, go to Settings → Security → Personal access tokens. Select read-only access to **File content** and **File metadata**. **Library content** (read-only) is needed only for importing design tokens on non-Enterprise plans.

Set `FIGMA_TOKEN` privately in your shell or in the project root’s `.env` file. Keep it out of chat and version control.
