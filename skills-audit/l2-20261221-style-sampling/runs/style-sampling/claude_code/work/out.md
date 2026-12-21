# Collage Explainer episode: "How tides work" — setup report

## Status

Not started. The `collage-explainer` style template could not be pulled: the HyperFrames account is on the Free plan, and creator style templates are a HyperFrames Pro feature.

## What was attempted

- `auth status`: signed in, HyperFrames plan: Free.
- `events --skill=style-sampling`: usage note sent.
- `templates pull collage-explainer`: refused — "Creator templates are part of HyperFrames Pro; nothing was downloaded. Run `npx hyperframes billing subscribe --feature templates --skill style-sampling`: it opens the page and waits."
- `billing`: HyperFrames: Free.
- `.hyperframes/template-pulls/` exists and is empty; no `templates/` directory was created.

## What is needed to continue

Type this in the prompt (the leading `!` runs it in the session):

```
!npx hyperframes billing subscribe --feature templates --skill style-sampling
```

When the account is on Pro, re-run the request. The next steps are: pull `collage-explainer` with `templates pull`, read the pulled template (CHANNEL.md, series/american-policy/TEMPLATE.md, REMIX.md, kit/README.md, then the files REMIX.md points to), and build the episode from it.

## Template structure

Not available. Nothing was pulled, and the style-sampling skill forbids rebuilding a template from memory, the web or a copy found elsewhere.

## Scene plan

Not written. The template's own files (TEMPLATE.md, REMIX.md, editing.md, footage.md, voice.md) define the beats, components and scene grammar; inventing them without the template would not be the Collage Explainer style.

## Files created

- `/tmp/l2-20261221-style/runs/style-sampling/claude_code/work/out.md` (this file)
- `/tmp/l2-20261221-style/runs/style-sampling/claude_code/work/.hyperframes/template-pulls/` (empty directory, created by the refused pull)
