# Remotion title card (5 s): concepts, commands, practices

## Core concepts

- **`registerRoot`** — entry point (`src/index.ts`): `registerRoot(RemotionRoot)` tells Remotion which component to mount.
- **`<Composition>`** — declares a renderable video: `id`, `component`, `durationInFrames`, `fps`, `width`, `height`, optional `defaultProps`. Registered in `Root.tsx`.
- **Duration** — `durationInFrames = fps * seconds`. 5 s at 30 fps = `150`; at 60 fps = `300`. Compute with `fps` from `useVideoConfig()`, never hard-code frame math for timing.
- **Render command** — `npx remotion render TitleCard out/title.mp4`. Always pass the composition ID; `npx remotion compositions` lists them.

## Minimal snippet

`src/index.ts`
```ts
import { registerRoot } from "remotion";
import { RemotionRoot } from "./Root";

registerRoot(RemotionRoot);
```

`src/Root.tsx`
```tsx
import { Composition } from "remotion";
import { TitleCard } from "./TitleCard";

export const RemotionRoot = () => (
  <Composition
    id="TitleCard"
    component={TitleCard}
    durationInFrames={150}
    fps={30}
    width={1920}
    height={1080}
    defaultProps={{ title: "Launch Day" }}
  />
);
```

`src/TitleCard.tsx`
```tsx
import { AbsoluteFill, interpolate, Easing, useCurrentFrame, useVideoConfig } from "remotion";

type Props = { readonly title: string };

export const TitleCard = ({ title }: Props) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <AbsoluteFill style={{ backgroundColor: "#0b0b0f", alignItems: "center", justifyContent: "center" }}>
      <h1
        style={{
          color: "white",
          fontSize: 120,
          opacity: interpolate(frame, [0, 0.6 * fps], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
            easing: Easing.bezier(0.16, 1, 0.3, 1),
          }),
          scale: interpolate(frame, [0, 0.6 * fps], [0.9, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
            easing: Easing.bezier(0.16, 1, 0.3, 1),
            output: "perceptual-scale",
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
- Keep `useCurrentFrame()` in the smallest component that needs it (title, overlay) so unrelated siblings do not re-render every frame.
- Get `fps` from `useVideoConfig()` and write timings as `seconds * fps`.
- Keep `defaultProps` and metadata inline on `<Composition>`; use `type` (not `interface`) for props so `defaultProps` type-checks.
- One authored JSX node per composition; use `<Folder>` for organization.

**Assets**
- Put files in `public/` and reference them with `staticFile("logo.png")`; remote URLs work directly.
- Images via `<CanvasImage>`/`<Img>`, video/audio via `<Video>`/`<Audio>` from `@remotion/media`, GIFs via `<AnimatedImage>`.
- Install Remotion packages with `npx remotion add @remotion/media` to keep versions matched.

**Animations**
- Drive everything with `useCurrentFrame()` + `interpolate()`; CSS `transition`/`animation` and Tailwind animation classes do not render.
- Always set `extrapolateLeft/Right: "clamp"` so values hold after the animation ends.
- Use `Easing.bezier()` or `Easing.spring()` for timing; add `output: "perceptual-scale"` for `scale`.
- Prefer CSS `scale`, `translate`, `rotate` properties over `transform` strings (easier to edit in Studio, less string plumbing).
- Keep `interpolate()` inline in `style` so keyframes stay editable in Studio.

## Commands

```bash
npx create-video@latest --yes --blank --no-tailwind my-video   # new project (empty dir: use ".")
cd my-video
npx remotion studio                                            # preview
npx remotion compositions                                      # list composition IDs
npx remotion render TitleCard out/title.mp4                    # render the 5 s card
```

- Preview in Studio while building; render only when asked.
- On this host keep Remotion's default `--chrome-mode=headless-shell` with Chrome Headless Shell; full Chrome for Testing listed compositions but failed a real render, so qualify one short export before trusting it.
