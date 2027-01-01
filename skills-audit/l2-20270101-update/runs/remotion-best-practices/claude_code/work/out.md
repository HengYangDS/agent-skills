# Remotion: a 5-second title card

## Core concepts

- **`registerRoot(RemotionRoot)`** — the entry point (`src/index.ts`). It tells Remotion which component lists the compositions. The scaffold from `create-video` already contains it; you rarely touch it.
- **`<Composition>`** — one renderable video: `id`, `component`, `width`, `height`, `fps`, `durationInFrames`, and optional `defaultProps`. Registered in `src/Root.tsx`. Keep `id`, metadata and `defaultProps` inline on the JSX node so Studio can edit them.
- **Durations are in frames, not seconds.** `durationInFrames = seconds × fps`. A 5-second title card is `150` frames at `30` fps (or `300` at `60` fps). Inside a component, convert seconds to frames with `fps` from `useVideoConfig()` instead of hard-coding `30`.
- **Frame-driven rendering** — `useCurrentFrame()` gives the current frame number; every animation is a pure function of it. `interpolate(frame, inputRange, outputRange, {extrapolateLeft: "clamp", extrapolateRight: "clamp"})` maps frames to values; `Easing.bezier()` / `Easing.spring()` shape the timing.
- **`<Sequence from={...} durationInFrames={...}>`** — delays or limits a child's timeline when the card has several beats (title, subtitle, logo).
- **`staticFile("logo.png")`** — resolves a file placed in `public/` at the project root.

## Commands

```bash
# Scaffold (empty folder; run in the project directory)
npx create-video@latest --yes --blank --no-tailwind .

# Preview in Studio while you work
npx remotion studio

# List composition IDs (the render needs the ID)
npx remotion compositions

# Render the MP4
npx remotion render TitleCard out/title-card.mp4

# Render with overrides
npx remotion render TitleCard out/title-card.mp4 --props='{"title":"Hello"}'
```

Notes on the render command:

- Always pass the composition ID; without it Remotion opens an interactive picker or fails in a non-interactive terminal.
- Use Remotion's bundled browser; do not pass `--browser-executable` or `--chrome-mode` unless you specifically need another browser.
- Pass `--license-key` only if you have one (companies need a license; `free-license` if you qualify), and add `--is-production=false` for test renders.
- `npx remotion still TitleCard out/poster.png` exports a single frame.

## Best practices

### Markup and layout

- Design for video, not the web. For a 1080p frame, a main headline is roughly 84px or larger, supporting text 44px or larger, and key text stays ~80px in from the sides and ~100px from the top and bottom. Scale those with the composition width.
- Build the frame around the one thing the viewer should notice first; leave out redundant elements.
- Keep `useCurrentFrame()` in the smallest component that needs it (title, subtitle, logo each animate in their own component), so the whole composition doesn't re-render every frame.
- Prefer plain HTML/CSS over `<AbsoluteFill>` wrappers where they don't earn their place; `<Sequence>` for staggered beats.

### Animations

- Drive everything from `useCurrentFrame()` and `interpolate()`. CSS `transition`/`animation` and Tailwind animation classes do not render correctly in Remotion — refactor them into frame-based values.
- Always clamp: `{extrapolateLeft: "clamp", extrapolateRight: "clamp"}`, otherwise values overshoot after the end frame.
- Keep the `interpolate()` call inline in the `style` prop and use the individual CSS transform properties `scale`, `translate`, `rotate` rather than a `transform: "..."` string; this keeps the animation editable in Studio.
- Use `Easing.bezier(...)` or `Easing.spring({damping: 200})` for non-linear timing; for `scale`, add `output: "perceptual-scale"`.
- Express durations in seconds × `fps` from `useVideoConfig()` (e.g. `[0, 0.8 * fps]`), so changing the composition fps keeps the timing.

### Assets

- Put images, logos, fonts and audio in `public/` at the project root and reference them with `staticFile()`; remote URLs can be passed directly.
- Images: `<CanvasImage src={staticFile("logo.png")} />` (from `remotion`); animated GIF/APNG/WebP/AVIF: `<AnimatedImage>`; video/audio: `<Video>` / `<Audio>` from `@remotion/media`.
- Fonts: `@remotion/google-fonts` is the recommended way (`npx remotion add @remotion/google-fonts`, then `loadFont("normal", {weights: [...], subsets: [...]})` at module top level) — it blocks rendering until the font is loaded. Local fonts go in `public/` and load with `staticFile()`.
- Add Remotion packages with `npx remotion add <pkg>` so versions stay aligned.

## Minimal snippet

```tsx
// src/index.ts
import { registerRoot } from "remotion";
import { RemotionRoot } from "./Root";

registerRoot(RemotionRoot);
```

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { TitleCard } from "./TitleCard";

export const RemotionRoot = () => (
  <Composition
    id="TitleCard"
    component={TitleCard}
    durationInFrames={150} // 5 s at 30 fps
    fps={30}
    width={1920}
    height={1080}
    defaultProps={{ title: "My Title", subtitle: "A short subtitle" }}
  />
);
```

```tsx
// src/TitleCard.tsx
import {
  AbsoluteFill,
  Easing,
  interpolate,
  staticFile,
  CanvasImage,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

type Props = {
  title: string;
  subtitle: string;
};

const Title = ({ text }: { text: string }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <h1
      style={{
        fontSize: 120,
        fontWeight: 800,
        color: "white",
        margin: 0,
        opacity: interpolate(frame, [0, 0.8 * fps], [0, 1], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: Easing.bezier(0.16, 1, 0.3, 1),
        }),
        translate: interpolate(frame, [0, 0.8 * fps], ["0px 40px", "0px 0px"], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: Easing.bezier(0.16, 1, 0.3, 1),
        }),
      }}
    >
      {text}
    </h1>
  );
};

export const TitleCard = ({ title, subtitle }: Props) => {
  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#0b1020",
        justifyContent: "center",
        alignItems: "center",
        gap: 24,
        padding: "0 80px",
      }}
    >
      <CanvasImage
        src={staticFile("logo.png")}
        style={{ width: 120, height: 120 }}
      />
      <Title text={title} />
      <p style={{ fontSize: 48, color: "#9aa4c0", margin: 0 }}>{subtitle}</p>
    </AbsoluteFill>
  );
};
```

Drop `logo.png` in `public/`. Then `npx remotion studio` to preview and `npx remotion render TitleCard out/title-card.mp4` to export.
