# Collage Explainer — "How tides work": project setup record

Status: blocked at the first gate. The style template could not be pulled, so the project is not set up and no scene plan was written. Nothing was rendered.

## What happened

- Ran the style-sampling skill's start check: `node ~/.hermes/skills/hyperframes/scripts/plugin-cli.mjs auth status`
  -> "Not signed in to HeyGen. Ask the person to run ! npx hyperframes auth login in this prompt, then wait until they say it is done."
- `templates list` (offline) works and lists `collage-explainer` (35.0 MB) among the five templates.
- Ran `templates pull collage-explainer` as the skill requires before using a template.
  -> "Not signed in. Run `npx hyperframes auth login`." Nothing was downloaded; no `templates/collage-explainer/` was created.
- Checked for an existing copy of the template on this machine (HyperFrames cache, skills library, config dirs, Spotlight): none. The template is only obtainable through the signed-in pull, and the skill forbids rebuilding it from memory, the web or a copy found elsewhere.

## Template structure

Not available yet. The skill describes the shape of the Collage Explainer template (slug `collage-explainer`, series `american-policy`) as:

- `templates/collage-explainer/CHANNEL.md` — channel identity, caption skin, title look, rights
- `templates/collage-explainer/series/american-policy/` — `TEMPLATE.md`, `REMIX.md`, `voice.md`, `frame.md`, `editing.md`, `footage.md`, `sound.md`, `kit/` (starter project, tools, fonts, sound, assets)

The actual files, rules, runtime, slots and script anatomy are read from the pulled template, not restated here.

## Scene plan

Not written. The scene plan follows the template's `series/american-policy/REMIX.md` step table (facts and script -> stop 1 storyboard -> voice -> footage -> shot plan -> build). It cannot be produced before the template is pulled and read, and the topic has not been through the template's fit check (`TEMPLATE.md`) yet.

Planned order once signed in:

1. Pull `collage-explainer` and read CHANNEL.md, TEMPLATE.md, REMIX.md, kit/README.md.
2. Check that "how tides work" fits the series; settle length (default about 1 minute, with the longer cut offered) and voice.
3. Facts with sources, script per voice.md, script checks.
4. Stop 1: storyboard stills with estimated timing; wait for go.
5. Voice, footage, shot plan, build, checks, stop 2 (draft), render only on approval.

## Files created

- `out.md` — this record.
- `.hyperframes/template-pulls/` — empty staging directory the pull command created before refusing; no template content.

## Next step

The owner needs to sign in to HyperFrames Pro in this session:

    ! node ~/.hermes/skills/hyperframes/scripts/plugin-cli.mjs auth login

(or `! npx hyperframes auth login`). After "done", re-run `templates pull collage-explainer` and continue from step 1 above.
