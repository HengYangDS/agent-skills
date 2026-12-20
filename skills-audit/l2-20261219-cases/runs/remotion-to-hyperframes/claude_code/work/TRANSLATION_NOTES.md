# Translation notes: Remotion `Title.tsx` → HyperFrames

Import level: **Native** (HTML + GSAP). Source: `src/Title.tsx` and `src/Root.tsx`.

## What mapped directly

| Remotion | HyperFrames |
| --- | --- |
| `<Composition id="Title" durationInFrames={150} fps={30} width={1920} height={1080}>` | root `#stage` with `data-composition-id="Title" data-start="0" data-duration="5" data-fps="30" data-width="1920" data-height="1080"` |
| `<AbsoluteFill style={{ opacity, background: '#111', color: '#fff', justifyContent: 'center', alignItems: 'center', fontSize: 80 }}>` | `#title-fill` child of the scene root: `position:absolute; inset:0; display:flex; flex-direction:column; justify-content:center; align-items:center`, background `var(--background, #111111)`, color `var(--text-color, #ffffff)`, font-size `calc(var(--font-size, 80) * 1px)` |
| `interpolate(frame, [0, 30], [0, 1])` | `tl.fromTo("#title-fill", { opacity: 0 }, { opacity: 1, duration: 1, ease: "none" }, 0)` (30 frames / 30 fps = 1 s, linear) |
| Remotion render page `* { box-sizing: border-box }` | the same rule once in `index.html` `<style>` |

`lint_source.py src` reported 0 blockers, 0 warnings, 0 infos.

## Differences and assumptions

- **Extrapolation past frame 30.** Remotion's `interpolate` defaults to `extrapolateRight: "extend"`, so after frame 30 the computed opacity keeps growing above 1 and CSS clamps it to 1. The GSAP tween ends at 1 and holds; visible frames are identical.
- **Background behind the fade.** The source's `AbsoluteFill` is the only painted element and is fully transparent at frame 0, so the page behind it shows through during the first 30 frames. `index.html` sets `html, body { background: #000 }` on the assumption that Remotion's rendered video encodes that unfilled frame as black (transparent PNG frames into H.264). This is an assumption: no Remotion baseline render was supplied, and the skill's eval flow says not to run `npm install` in someone else's Remotion project, so no frame-by-frame `hyperframes diff` was run. If the baseline shows white at frame 0, change that one rule to `#fff`; no other file changes.
- **No `font-family` in the source.** The text renders in the browser's default serif in both engines, so no font was substituted or declared.
- **`npx hyperframes check` craft warning `first_frame_empty`** is expected: frame 0 is at opacity 0 in the source too. It was left unchanged to keep fidelity.
- **Variables added for Studio editability.** The source took no props; the visible values are exposed as root variables: `title` (text, default `Q4 Review`), `background` (`#111111`), `text-color` (`#ffffff`), `font-size` (80 px). A render with all four overridden confirmed they apply.
- **Project shape.** One scene, mounted from `index.html` as sub-composition `compositions/title.html` (the skill's one-sub-composition-per-scene layout), not inlined in the root.
