# Remotion: 5-second title card

## 1. Scaffold a new project

From an empty folder:

```bash
npx create-video@latest --yes --blank --no-tailwind .
```

If the folder already has files, scaffold into a new subfolder (`... my-video`) and leave the existing files in place. `create-video` installs dependencies; if that step logs an error, run `npm i`.

## 2. Core concepts

- **`registerRoot(RemotionRoot)`** — the entry point (usually `src/index.ts`). It tells Remotion which component holds the composition list. You write it once; `create-video` already generates it.
- **`<Composition>`** — registers one renderable video: `id`, `component`, `width`, `height`, `fps`, `durationInFrames`. Each independently editable video gets its own JSX node with a string-literal `id` and inline metadata and `defaultProps` (do not pull `defaultProps` from a variable or helper; Studio cannot save hidden defaults back).
- **Durations are in frames, not seconds.** A 5-second video is `durationInFrames = fps × 5`. At 30 fps that is `150`; at 60 fps, `300`. Inside a component, get `fps` from `useVideoConfig()` and write seconds as `fps` multiples (for example `2 * fps`) so timing stays correct if the frame rate changes.
- **`<Still>`** is for single-frame images (no `durationInFrames` or `fps`).
- **`<Sequence>`, `from`, `durationInFrames`, `trimBefore`, `playbackRate`, `loop`** — the timing props. Order of operations: `from` → `trimBefore` → `durationInFrames` → `playbackRate` → `loop`. Built-in components accept them directly; wrap anything else in `<Sequence>`.
- **`calculateMetadata`** — only if duration or dimensions must be computed from props or data; a fixed 5-second card does not need it.

## 3. Commands

```bash
npx remotion studio                     # live preview in the browser; keep it open while editing
npx remotion compositions               # list composition IDs
npx remotion render TitleCard out/title-card.mp4   # always pass the composition ID
npx remotion still TitleCard out/frame.png         # single frame
npx remotion add @remotion/media        # add a Remotion package at the matching version
```

- Always pass the composition ID to `render`. Without it Remotion opens an interactive picker or fails in a non-interactive terminal.
- Use Remotion's bundled browser; do not pass `--browser-executable` or `chromeMode` unless the user explicitly asks for a different browser.
- Pass props with `--props='{"title":"Hello"}'` or `--props=./props.json`; they are shallow-merged over `defaultProps`.
- License: pass `--license-key=...` (or `free-license` when the user qualifies) only when a key is available; add `--is-production=false` for test renders.

## 4. Markup best practices

- Design for video, not a webpage: one focal element per frame; keep key text at least 80 px from the sides and 100 px from top and bottom on a 1080 px-wide frame; headline about 84 px or larger and supporting text 44 px or larger, scaled with the composition width.
- Keep `useCurrentFrame()` in the smallest component that needs it (extract animated titles and overlays into their own components) so unrelated descendants do not re-render every frame.
- Keep each independently editable item as its own JSX node with a literal name and inline timing and style props. Use `Interactive.Div` / `Interactive.create()` when Studio editing matters.
- Use plain HTML for layout and decoration inside an editable unit.

## 5. Assets

- Put files in `public/` at the project root and reference them with `staticFile('logo.png')`.
- Images: `<Img>` or `<CanvasImage>` from `remotion`. Video and audio: `<Video>` and `<Audio>` from `@remotion/media` (install with `npx remotion add @remotion/media`). Animated GIF/APNG/WebP/AVIF: `<AnimatedImage>` (`@remotion/gif` outside Chrome).
- Remote URLs can be passed directly as `src`.
- Fonts: Google Fonts (recommended) or local fonts through the dedicated loaders; do not rely on system fonts being identical on the render machine.

## 6. Animation best practices

- Drive every animation from `useCurrentFrame()` and `interpolate()`. CSS `transition`/`animation` and Tailwind animation classes do not render correctly and must be rewritten as frame-driven values.
- Clamp both ends with `extrapolateLeft: 'clamp'` and `extrapolateRight: 'clamp'`.
- Customize timing with `Easing.bezier(...)` or `Easing.spring(...)`. For `scale` animations, pass `output: 'perceptual-scale'`.
- Keep the `interpolate()` call inline in the `style` prop, and animate `scale`, `translate`, `rotate` CSS properties instead of a `transform` string, so Studio can edit the keyframes.
- Use `Easing.spring()` for a snappy title entrance; a 5-second card usually needs an in-animation of 0.5–1 s, a hold, and a short out-animation.

## 7. Minimal working snippet

`src/index.ts`

```tsx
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
    durationInFrames={5 * 30} // 5 seconds at 30 fps = 150 frames
    fps={30}
    width={1920}
    height={1080}
    defaultProps={{title: 'Hello, World'}}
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
} from 'remotion';

type Props = {
  readonly title: string;
};

export const TitleCard = ({title}: Props) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  const opacity = interpolate(frame, [0, 0.6 * fps], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.bezier(0.16, 1, 0.3, 1),
  });

  const scale = interpolate(frame, [0, 0.8 * fps], [0.9, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.spring({damping: 200}),
    output: 'perceptual-scale',
  });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#111111',
        justifyContent: 'center',
        alignItems: 'center',
      }}
    >
      <h1
        style={{
          margin: 0,
          fontFamily: 'Arial, sans-serif',
          fontSize: 96,
          color: 'white',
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

Render it with:

```bash
npx remotion render TitleCard out/title-card.mp4
```
