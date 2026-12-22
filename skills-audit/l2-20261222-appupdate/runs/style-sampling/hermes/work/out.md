# Collage Explainer — "how tides work" — setup record

Status: blocked. The HyperFrames account signed in here is on the Free plan, and the
style template (`collage-explainer`) is a HyperFrames Pro item, so the template could
not be pulled and no project was set up.

## What was run

- `hyperframes auth status` — signed in as yheng.hep@gmail.com, plan: HyperFrames Free.
- `hyperframes templates list` — collage-explainer is listed (35.0 MB), all five templates
  marked "HyperFrames Pro, signed in".
- `hyperframes templates pull collage-explainer` — refused:
  "Creator templates are part of HyperFrames Pro; nothing was downloaded."
  Nothing was downloaded; the empty `.hyperframes/template-pulls/` folder it created was
  removed.

## Template structure

Not obtained. The template's files (`templates/collage-explainer/CHANNEL.md`,
`series/american-policy/TEMPLATE.md`, `REMIX.md`, `voice.md`, `frame.md`, `editing.md`,
`footage.md`, `sound.md`, `kit/`) only arrive with a successful pull. The style-sampling
skill forbids rebuilding a template from memory, the web or a copy found elsewhere, so no
structure is listed here beyond the file names the skill's remix notes mention.

## Scene plan

Not written. The scene plan depends on the template's series slots, components and kit,
which were not available. No script, storyboard, footage list or project files exist.

## Files created

- out.md (this file). No other files remain in the working directory.

## Next step (needs the owner)

Subscribe to HyperFrames Pro, then pull the template and continue:

    npx hyperframes billing subscribe --feature templates --skill style-sampling

Once the account is on Pro, the next run will pull `collage-explainer`, read the template,
and set up the project and scene plan for "how tides work". No video was rendered.
