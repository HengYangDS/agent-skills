# Remotion: 5-second title card — concepts, commands, best practices

## Core concepts

- **registerRoot** — the entry point (`src/index.ts`). Call it once with the root component so Studio, `compositions`, and `render` can find your compositions:
  `import {registerRoot} from "remotion"; registerRoot(RemotionRoot);`
- **Composition** — `src/Root.tsx` registers the renderable video with `id`, `component`, `width`, `height`, `fps`, `durationInFrames` (plus `defaultProps` for editable strings).
- **Duration** — measured in frames: `durationInFrames = seconds * fps`. At `fps={30}`, 5 seconds = `150`; at `fps={60}`, `300`. Inside a component, compute timing from `useVideoConfig().fps` (e.g. `2 * fps`) rather than hard-coding frames, so it survives an fps change.
- **useCurrentFrame()** — the animation clock. Animations are pure functions of the frame number; nothing relies on wall-clock time.
- **staticFile()** — resolves files placed in `public/`.

## Commands

```bash
npx create-video@latest --yes --blank --no-tailwind .   # scaffold in an empty folder
npx remotion studio                                      # preview (opens browser)
npx remotion compositions                                # list composition ids
npx remotion render TitleCard out/title-card.mp4         # always pass the composition id
```

`--props='{"title":"..."}'` (or `--props=./props.json`) overrides `defaultProps` at render time.

## Minimal snippet

```tsx
// src/index.ts
import {registerRoot} from "remotion";
import {RemotionRoot} from "./Root";

registerRoot(RemotionRoot);
```

```tsx
// src/Root.tsx
import {Composition} from "remotion";
import {TitleCard} from "./TitleCard";

export const RemotionRoot = () => (
  <Composition
    id="TitleCard"
    component={TitleCard}
    durationInFrames={150}
    fps={30}
    width={1920}
    height={1080}
    defaultProps={{title: "Your Title"}}
  />
);
```

```tsx
// src/TitleCard.tsx
import {AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig} from "remotion";

export const TitleCard = ({title}: {title: string}) => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();

  const inOpacity = interpolate(frame, [0, 0.6 * fps], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.16, 1, 0.3, 1),
  });
  const outOpacity = interpolate(frame, [durationInFrames - 0.6 * fps, durationInFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{backgroundColor: "#0b0d12", justifyContent: "center", alignItems: "center"}}>
      <h1
        style={{
          color: "#f5f1e8",
          fontFamily: "sans-serif",
          fontSize: 132,
          margin: 0,
          opacity: Math.min(inOpacity, outOpacity),
          translate: interpolate(frame, [0, 0.6 * fps], ["0px 40px", "0px 0px"], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
            easing: Easing.bezier(0.16, 1, 0.3, 1),
          }),
        }}
      >
        {title}
      </h1>
    </AbsoluteFill>
  );
};
```

## Best practices

**Markup**
- Keep `useCurrentFrame()` in the smallest component that needs it; a title that reads the frame should not force the whole scene to re-render every frame.
- Keep `interpolate()` calls inline in `style` props (and `defaultProps` inline on `<Composition>`) so Studio can edit them and save them back.
- Use `scale`, `translate`, `rotate` CSS properties instead of `transform: ...` strings — they stay editable.
- Drive everything from `useCurrentFrame()` + `interpolate()` with `extrapolateLeft/Right: "clamp"`. CSS `transition`/`animation` and Tailwind animation classes do not render frame-accurately in Remotion.
- Video-first layout: for 1080p, headline ≥ ~84px, supporting text ≥ ~44px, keep key content ≥ 80px from the sides and ≥ 100px from top/bottom.
- One focal element per scene; no redundant decoration.

**Assets**
- Put images, video, audio, fonts in `public/` at the project root; reference them with `staticFile("logo.png")`.
- Images: `<CanvasImage>`; video/audio: `<Video>`/`<Audio>` from `@remotion/media`; animated GIF/WebP/AVIF: `<AnimatedImage>`. Remote URLs can be passed directly.
- Load fonts with `@remotion/google-fonts` or `@remotion/fonts` (local) rather than system-font assumptions. Add `@remotion/*` packages with `npx remotion add <pkg>`.
- Don't tie markup to a transient `<audio>`/`<video>` DOM element state; keep media declarative.

**Animations**
- Easing: `Easing.bezier(...)` for entrance/exit curves; `Easing.spring({damping})` for springs. For `scale`, pass `output: "perceptual-scale"` to `interpolate` so the growth looks linear to the eye.
- Every animation should settle rather than run to the final frame; give a 5 s card roughly 0.5–1 s in, hold, 0.5 s out, with the duration taken from `durationInFrames`.
- Preview in Remotion Studio while editing, and render only when explicitly asked. On this host use the default `--chrome-mode=headless-shell` and don't override `--browser-executable`.
