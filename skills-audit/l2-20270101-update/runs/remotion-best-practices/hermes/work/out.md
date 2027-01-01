# Remotion: 5-second title card

## Core concepts

- **Composition** — a `<Composition>` registers one renderable video: `id`,
  `component`, `width`, `height`, `fps`, `durationInFrames`, `defaultProps`.
  Register one `<Composition>` JSX node per independently editable video, with
  the `id` as a string literal and `defaultProps` as an inline object literal
  (Studio writes edits back to that node).
- **registerRoot** — `src/index.ts` calls `registerRoot(RemotionRoot)` from
  `remotion`; `RemotionRoot` is the component that returns the `<Composition>`
  elements. It is the entry point Remotion's CLI bundles.
- **Durations are in frames, not seconds** — `durationInFrames = fps * seconds`.
  For 5 s: 150 frames at 30 fps, 120 at 24 fps, 300 at 60 fps. Inside a
  composition get `fps` from `useVideoConfig()` for any seconds-to-frames math
  (e.g. `2 * fps`), so the timing survives an fps change.
- **Runtime hooks** — `useCurrentFrame()` returns the current frame number;
  `interpolate()` maps frame ranges to values; `useVideoConfig()` gives
  `fps`, `width`, `height`, `durationInFrames`.

## Commands

```bash
# Scaffold (only in an empty folder; use a subfolder if it is not empty)
npx create-video@latest --yes --blank --no-tailwind .

# List composition IDs
npx remotion compositions

# Preview in Studio (long-running; reopen while editing)
npx remotion studio

# Render — always pass the composition ID
npx remotion render TitleCard out/title-card.mp4

# Add a Remotion package at the matching version
npx remotion add @remotion/media
```

Use Remotion's bundled browser for rendering; do not set `--browser-executable`
or `chromeMode` unless a different browser is explicitly required. Pass input
props with `--props='{"title":"..."}'` or `--props=./props.json`. Render only
when a render is explicitly asked for.

## Best practices

### Markup / layout

- Design the frame around the one thing the viewer should notice first; drop
  redundant elements.
- Keep important content inside a safe area: for 1080 px-wide video, at least
  80 px from the sides and 100 px from the top and bottom.
- Minimum type sizes for 1080 px-wide compositions: headline ~84 px, important
  supporting text ~44 px. Scale with composition width.
- Keep `useCurrentFrame()` in the smallest component that needs it (title,
  overlay, volume) so the whole composition does not re-render every frame.
- Use `scale`, `translate`, `rotate` CSS properties instead of `transform`
  strings, with the `interpolate()` call inline on the `style` prop.
- Use `defaultProps` for composition-wide values; use `type` (not `interface`)
  for props. Use `<Sequence>` for timing boundaries and `<Interactive.*>`
  wrappers if the markup should be editable in Studio.

### Assets

- Put files in `public/` at the project root and reference them with
  `staticFile("logo.png")`; remote URLs can be passed directly.
- Images: `<CanvasImage>` (or `<Img>`); animated GIF/APNG/WebP/AVIF:
  `<AnimatedImage>`; video and audio: `<Video>` / `<Audio>` from
  `@remotion/media`.
- Load fonts with Google Fonts (recommended) or local fonts; install
  `@remotion/*` packages via `npx remotion add`.

### Animations

- Drive everything from `useCurrentFrame()` + `interpolate()`. CSS `transition`
  and `animation` (and Tailwind animation classes) do not render correctly and
  must be converted.
- Clamp interpolation with `extrapolateLeft: "clamp"` and
  `extrapolateRight: "clamp"` so values do not overshoot.
- Customize timing with `Easing.bezier(...)` or `Easing.spring(...)`; for
  `scale`, pass `output: "perceptual-scale"`.
- A 5 s card needs only an intro (e.g. 0–1 s) and a hold; keep keyframe arrays
  short and readable.

## Minimal 5-second title card

`src/TitleCard.tsx`

```tsx
import {Easing, interpolate, useCurrentFrame, useVideoConfig} from "remotion";

type Props = {
  readonly title: string;
};

export const TitleCard = ({title}: Props) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        backgroundColor: "#111111",
        color: "#ffffff",
        fontSize: 96,
        fontWeight: 700,
        padding: "100px 80px",
      }}
    >
      <div
        style={{
          opacity: interpolate(frame, [0, 1 * fps], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          }),
          translate: interpolate(frame, [0, 1 * fps], ["0px 40px", "0px 0px"], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
            easing: Easing.bezier(0.16, 1, 0.3, 1),
          }),
        }}
      >
        {title}
      </div>
    </div>
  );
};
```

`src/Root.tsx`

```tsx
import {Composition} from "remotion";
import {TitleCard} from "./TitleCard";

export const RemotionRoot = () => {
  return (
    <Composition
      id="TitleCard"
      component={TitleCard}
      durationInFrames={150}
      fps={30}
      width={1920}
      height={1080}
      defaultProps={{title: "Hello World"}}
    />
  );
};
```

`src/index.ts`

```ts
import {registerRoot} from "remotion";
import {RemotionRoot} from "./Root";

registerRoot(RemotionRoot);
```

150 frames / 30 fps = 5 seconds. Render with
`npx remotion render TitleCard out/title-card.mp4`; preview with
`npx remotion studio`.
