# Remotion: 5-second title card

## Core concepts

- **`registerRoot()`** — entry point (`src/index.ts`). Tells Remotion which React component is the root; call it once.
- **`<Composition>`** — registers one renderable video in `src/Root.tsx`: `id`, `component`, `durationInFrames`, `fps`, `width`, `height`, and optional `defaultProps`. Give each composition its own JSX node with a literal `id` and an inline `defaultProps` object so it stays editable in Studio.
- **Duration is in frames, not seconds** — `durationInFrames = seconds × fps`. For 5 seconds at 30 fps that is `150` frames. Inside components, derive timing from `useVideoConfig().fps` (e.g. `2 * fps`) so a frame-rate change does not break the timing.
- **`useCurrentFrame()`** — the current frame number; drive all animation from it. Keep it in the smallest component that needs it, so unrelated subtrees do not re-render every frame.
- **`useVideoConfig()`** — `fps`, `width`, `height`, `durationInFrames` of the composition.
- **`<Still>`** — single-frame variant; no `fps` or `durationInFrames`.
- **`calculateMetadata`** — optional, for durations/dimensions/props computed from input props or fetched data.

## Commands

```bash
# Scaffold into an empty folder (skip --skills; installs deps)
npx create-video@latest --yes --blank --no-tailwind .

# Preview in Studio (use --no-open if you have an in-app browser)
npx remotion studio

# List composition IDs
npx remotion compositions

# Render (always pass the composition ID)
npx remotion render TitleCard out/title-card.mp4

# Render with input props (inline JSON or a file); shallow-merged over defaultProps
npx remotion render TitleCard out/title-card.mp4 --props='{"title":"Hello"}'

# Render specific frames as PNGs
npx remotion render TitleCard out/frames --frames=0,30,90 --image-format=png

# Render a still
npx remotion still TitleCard out/thumb.png
```

Add `@remotion/*` packages with `npx remotion add <package>` so versions match. Let Remotion use its own bundled browser; do not pass `--browser-executable`. Only pass `--license-key` if you have one (or `free-license` when eligible), and add `--is-production=false` for test renders.

## Minimal 5-second title card

`src/index.ts`

```tsx
import {registerRoot} from "remotion";
import {RemotionRoot} from "./Root";

registerRoot(RemotionRoot);
```

`src/Root.tsx`

```tsx
import {Composition} from "remotion";
import {TitleCard} from "./TitleCard";

export const RemotionRoot = () => (
  <Composition
    id="TitleCard"
    component={TitleCard}
    durationInFrames={150} // 5s × 30fps
    fps={30}
    width={1920}
    height={1080}
    defaultProps={{title: "Hello World"}}
  />
);
```

`src/TitleCard.tsx`

```tsx
import {
  AbsoluteFill,
  Easing,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

type Props = {readonly title: string};

export const TitleCard = ({title}: Props) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  const opacity = interpolate(frame, [0, 1 * fps], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.16, 1, 0.3, 1),
  });
  const scale = interpolate(frame, [0, 1 * fps], [0.9, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.16, 1, 0.3, 1),
    output: "perceptual-scale",
  });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#0f172a",
        justifyContent: "center",
        alignItems: "center",
      }}
    >
      <h1
        style={{
          color: "white",
          fontFamily: "system-ui, sans-serif",
          fontSize: 120,
          margin: 0,
          opacity,
          scale,
        }}
      >
        {title}
      </h1>
    </AbsoluteFill>
  );
};
```

## Best practices

### Markup and layout

- Design for video, not a webpage: one thing should draw the eye per scene, and build the frame around it. No redundant elements.
- Keep key content in a safe area: for 1080px-wide video, at least 80px from the sides and 100px from top and bottom.
- Minimum type sizes for 1080px-wide compositions: main headline 84px, supporting text 44px. Scale with composition width.
- Use `AbsoluteFill` for full-frame layers; use `type` (not `interface`) for props so `defaultProps` type-checks.
- Get `fps` from `useVideoConfig()` for every seconds-to-frames conversion, including timing props like `from`, `trimBefore`, `durationInFrames` — keep the expression on the JSX node (e.g. `trimBefore={4 * fps}`).
- Keep `defaultProps` inline on `<Composition>`, not in a variable or spread, so Studio can write edits back.

### Animations

- Drive every animation from `useCurrentFrame()` with `interpolate()` (or `spring()`). CSS `transition`/`animation` and Tailwind animation classes do not render correctly in Remotion — refactor them.
- Always clamp with `extrapolateLeft: "clamp"` / `extrapolateRight: "clamp"` so values stay put before and after the range.
- Use `Easing.bezier(...)` or `Easing.spring(...)` for timing; use `output: "perceptual-scale"` on `scale` animations.
- Prefer the individual CSS properties `scale`, `translate`, `rotate` over `transform` strings; keep `interpolate()` calls inline in `style` so keyframes stay editable in Studio.
- Keep `useCurrentFrame()` in the smallest component that needs it (split animated titles/overlays into their own components) to avoid re-rendering the whole scene each frame.
- Sequence and time-shift content with `<Sequence from={...} durationInFrames={...}>`; put the frame expression on the node.

### Assets

- Put files in the project's `public/` folder and reference them with `staticFile("name.png")`. Remote URLs can be passed directly.
- Use `<CanvasImage>` for images, `<AnimatedImage>` for GIF/APNG/WebP/AVIF (or `@remotion/gif` outside Chrome), and `<Video>` / `<Audio>` from `@remotion/media` for media. Use `staticFile()` for local files or a URL for remote ones.
- Load fonts with the Google Fonts helper or local-font loader rather than relying on system fonts.
