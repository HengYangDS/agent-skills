# 5-second title card with Remotion

## Core concepts

- **`registerRoot(RemotionRoot)`** — entry point (`src/index.ts`). Registers the root component. Keep it in its own file, separate from the composition list, because React Fast Refresh re-runs the file it touches and `registerRoot()` must run once.
- **`<Composition>`** — defines one renderable video: `id`, `component`, `width`, `height`, `fps`, `durationInFrames`, `defaultProps`. Put each composition on its own authored JSX node in `src/Root.tsx` with inline metadata and default props (so Studio can edit them). `<Folder name="...">` groups them; `<Still>` is for single frames.
- **Durations are frames, not seconds.** For 5 s at 30 fps: `durationInFrames={5 * 30}` (150). Inside a component get `fps` from `useVideoConfig()` and write expressions like `2 * fps` rather than hard-coded frame numbers, so timings stay right if fps changes.
- **Rendering:** `npx remotion render <composition-id> out/video.mp4`. Always pass the composition ID; without it Remotion opens an interactive picker or fails in a terminal. List IDs with `npx remotion compositions`. Props: `--props='{"title":"Hello"}'`. Use Remotion's bundled browser; do not pass `--browser-executable` / `chromeMode` unless a different browser is explicitly wanted. Only render when the user asks for an export — Studio (`npx remotion studio`) is for previewing.

## Scaffold (empty folder)

```bash
npx create-video@latest --yes --blank --no-tailwind .
npx remotion studio          # preview while you work
```

## Minimal snippet

`src/index.ts`

```ts
import {registerRoot} from 'remotion';
import {RemotionRoot} from './Root';

registerRoot(RemotionRoot);
```

`src/Root.tsx`

```tsx
import {Composition} from 'remotion';
import {TitleCard} from './TitleCard';

export const RemotionRoot = () => (
  <Composition
    id="TitleCard"
    component={TitleCard}
    durationInFrames={5 * 30}
    fps={30}
    width={1920}
    height={1080}
    defaultProps={{title: 'Hello'}}
  />
);
```

`src/TitleCard.tsx`

```tsx
import {useCurrentFrame, useVideoConfig, interpolate, Easing} from 'remotion';

type Props = {readonly title: string};

export const TitleCard = ({title}: Props) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  return (
    <div style={{width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#111', color: '#fff'}}>
      <h1
        style={{
          fontSize: 120,
          opacity: interpolate(frame, [0, 0.6 * fps], [0, 1], {
            extrapolateLeft: 'clamp',
            extrapolateRight: 'clamp',
            easing: Easing.bezier(0.16, 1, 0.3, 1),
          }),
          scale: interpolate(frame, [0, 0.6 * fps], [0.9, 1], {
            extrapolateLeft: 'clamp',
            extrapolateRight: 'clamp',
            output: 'perceptual-scale',
            easing: Easing.spring({damping: 200}),
          }),
        }}
      >
        {title}
      </h1>
    </div>
  );
};
```

Render:

```bash
npx remotion render TitleCard out/video.mp4
```

## Best practices

### Markup
- Keep `useCurrentFrame()` in the smallest component that needs it; extract animated titles/overlays instead of subscribing a whole scene (unrelated siblings would re-render every frame).
- Animation must come from `useCurrentFrame()` + `interpolate()`. CSS `transition`/`animation` and Tailwind animation classes do not render in Remotion — refactor them.
- Keep `interpolate()` inline in the `style` prop and prefer the `scale`, `translate`, `rotate` CSS properties over `transform` strings so values stay editable in Studio. Use `output: 'perceptual-scale'` for `scale`.
- `<Interactive.Div name="...">` (from `remotion`) makes a node editable in Studio; markup is editable by default.
- Register `<Composition>`/`<Still>` as individual JSX nodes with string-literal `id` and inline `defaultProps`; use `type` (not `interface`) for props.

### Assets
- Put files in `public/` and reference them with `staticFile('logo.png')`; remote URLs can be passed directly to `src`.
- Media components: `<CanvasImage>` for images, `<Video>`/`<Audio>` from `@remotion/media`, `<AnimatedImage>` for GIF/APNG/WebP/AVIF.
- Load fonts with Google Fonts (recommended) or local fonts via the skill's font guides.
- Add packages with `npx remotion add @remotion/media` so versions match.

### Animations & layout
- Frame-driven interpolation with `extrapolateLeft/Right: 'clamp'` and `Easing.bezier()` or `Easing.spring()` for timing.
- Design as a video, not a webpage: one focal point per scene, generous safe area (for 1080px wide, keep text ≥80px from sides, ≥100px from top/bottom), minimum sizes for 1080px wide — headline 84px, supporting text 44px; scale with width.

### Render
- Use the bundled headless browser; `npx remotion compositions` lists IDs; `npx remotion render <id> out/video.mp4`.
- A license key (`--license-key`) is only for companies that need a Remotion license; add `--is-production=false` to test renders.
