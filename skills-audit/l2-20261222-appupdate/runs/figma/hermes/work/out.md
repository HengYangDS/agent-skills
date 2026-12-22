# Figma brand-asset import: blocked on missing token

Nothing was set up or imported. The project has only `package.json`, and no Figma token is configured: `FIGMA_TOKEN` is not in the shell environment, and there is no `.env` file in this project.

To unblock, create a Figma personal access token yourself and put it in the shell or the project `.env`:

1. Go to figma.com → Settings → Security → Personal access tokens → generate a new token.
2. Give it read-only scopes: **File content** and **File metadata**. Add **Library content** if you will import brand tokens on a non-Enterprise plan.
3. Set it as `FIGMA_TOKEN` in the shell or in a `.env` file in this project. Do not paste the token into chat.

Once the token is set, the import commands are:

- `npx hyperframes figma tokens <fileKey>` for brand colours and type
- `npx hyperframes figma asset '<url or fileKey:nodeId>' --format svg|png` for logos and layers
- `npx hyperframes figma component '<url or fileKey:nodeId>'` for frames as editable HTML

The Figma file URL or file key for your brand assets is also needed to run these.
