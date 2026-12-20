# Remotion: a 5-second title card — concepts, commands and practices

## 1. Core concepts

- **A video is a React component driven by a frame number.** `useCurrentFrame()` returns the current frame, starting at `0` and ending at `durationInFrames - 1`. `useVideoConfig()` returns `{fps, durationInFrames, width, height}`. A video has four properties: `width`, `height` (px), `durationInFrames`, and `fps`.
- **`registerRoot()`** registers the root component of the project. It lives in its own file (`src/index.ts`) separate from the compositions, because React Fast Refresh re-executes that file and `registerRoot()` must be called only once.
- **`<Composition>`** registers one renderable video: `id`, `component`, `width`, `height`, `fps`, `durationInFrames`, and optional `defaultProps`. Give each composition its own JSX node with a string-literal `id`; keep `width`, `height`, `fps`, `durationInFrames` and `defaultProps` inline on that node so Studio can write edits back. Use a `type` (not `interface`) for the props.
- **Duration is in frames.** For 5 seconds at 30 fps, `durationInFrames` is `5 * 30 = 150` (`durationInFrames={150}`). Inside a component, derive timing from `fps` obtained via `useVideoConfig()` (`0.6 * fps`, `trimBefore={4 * fps}`) instead of hard-coding frame numbers: Studio can edit the expression, and it stays correct if the frame rate changes.
- **`<Still>`** registers a single-frame image (no `durationInFrames` or `fps`). **`<Folder>`** groups compositions in the Studio sidebar (letters, numbers, hyphens only). **`calculateMetadata`** is for duration, dimensions or props that must be computed dynamically (from input props, fetched data or asset metadata).
- **Input props** passed at render time are shallow-merged over `defaultProps`.
- **Packages:** add Remotion packages with `npx remotion add <pkg>` (e.g. `npx remotion add @remotion/media`) so the version matches the rest of the project.

## 2. Minimal working snippet

Three files after scaffolding (`src/index.ts`, `src/Root.tsx`, `src/TitleCard.tsx`):

```tsx
// src/index.ts — entry point, separate from Root for Fast Refresh
import {registerRoot} from 'remotion';
import {RemotionRoot} from './Root';

registerRoot(RemotionRoot);
```

```tsx
// src/Root.tsx — one Composition per video
import {Composition} from 'remotion';
import {TitleCard} from './TitleCard';

export const RemotionRoot = () => (
  <Composition
    id="TitleCard"
    component={TitleCard}
    durationInFrames={150} // 5 seconds at 30 fps
    fps={30}
    width={1920}
    height={1080}
    defaultProps={{title: 'Hello, world', subtitle: 'A 5-second title card'}}
  />
);
```

```tsx
// src/TitleCard.tsx — the video itself
import {
  AbsoluteFill,
  Easing,
  Interactive,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';

type Props = {
  readonly title: string;
  readonly subtitle: string;
};

export const TitleCard = ({title, subtitle}: Props) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  return (
    <AbsoluteFill
      style={{backgroundColor: '#111111', justifyContent: 'center', alignItems: 'center'}}
    >
      <Interactive.Div
        name="Title"
        style={{
          color: 'white',
          fontSize: 96,
          fontWeight: 700,
          opacity: interpolate(frame, [0, 0.6 * fps], [0, 1], {
            extrapolateLeft: 'clamp',
            extrapolateRight: 'clamp',
            easing: Easing.bezier(0.16, 1, 0.3, 1),
          }),
          scale: interpolate(frame, [0, 0.8 * fps], [0.9, 1], {
            extrapolateLeft: 'clamp',
            extrapolateRight: 'clamp',
            easing: Easing.spring({damping: 200}),
            output: 'perceptual-scale',
          }),
        }}
      >
        {title}
      </Interactive.Div>
      <Interactive.Div
        name="Subtitle"
        style={{
          color: '#bbbbbb',
          fontSize: 44,
          marginTop: 24,
          opacity: interpolate(frame, [0.4 * fps, 1 * fps], [0, 1], {
            extrapolateLeft: 'clamp',
            extrapolateRight: 'clamp',
            easing: Easing.bezier(0.16, 1, 0.3, 1),
          }),
        }}
      >
        {subtitle}
      </Interactive.Div>
    </AbsoluteFill>
  );
};
```

## 3. Commands

| Purpose | Command |
| --- | --- |
| Scaffold in an empty folder | `npx create-video@latest --yes --blank --no-tailwind .` |
| Scaffold in a non-empty folder | `npx create-video@latest --yes --blank --no-tailwind my-video` |
| Preview in Studio | `npx remotion studio` |
| List composition IDs | `npx remotion compositions` |
| Render the video | `npx remotion render TitleCard out/title-card.mp4` |
| Render specific frames | `npx remotion render TitleCard out/frames --frames=0,30,90 --image-format=png` |
| Render a still | `npx remotion still` |
| Pass input props | `npx remotion render TitleCard out/video.mp4 --props='{"title":"Hi"}'` or `--props=./props.json` |

- `create-video` installs dependencies; if its install logs an error, run `npm i` in the project. Inspect the folder (including hidden files) first: only `.DS_Store`-style OS metadata is disposable; `.env` or `.git` means the folder is not empty.
- **Always pass the composition ID to `render`.** Without it Remotion shows an interactive picker and fails in a non-interactive terminal. If no output location is given, output goes to `out/`.
- Use Remotion's bundled browser for rendering; do not pass `--browser-executable`, `browserExecutable` or `chromeMode` unless a different browser is explicitly requested.
- If a license key is available, pass `--license-key=...` to every render (`free-license` if the project qualifies for the free license); omit the flag if no key is available (an empty value is invalid). Add `--is-production=false` for test renders.
- Preview the composition in Studio before building on it; render only when explicitly asked to export.

## 4. Best practices

### Markup

- **Design for video, not a webpage.** Decide the one thing the viewer should notice per scene and build the frame around it. Keep key content in a safe area: for a 1080px-wide video, at least 80px from the sides and 100px from the top and bottom. Minimum sizes for 1080px-wide compositions: main headline 84px, important supporting text 44px; scale with composition width.
- **Keep `useCurrentFrame()` in the smallest component that needs it.** Extract frame-dependent titles, overlays and volume into their own components; otherwise everything under a component that calls it re-renders every frame.
- **Make markup editable in Studio by default.** Use `Interactive.Div` (or `Interactive.create()` for custom components) with a literal, descriptive `name`; keep styles inline as plain object literals — no spread, constants, `useMemo`, or math; write fixed one-off text inline on the element; use `scale`, `translate`, `rotate` CSS properties instead of `transform` (only those are interactively editable); keep `defaultProps` and composition metadata inline. Programmatic markup is fine only for data-driven or per-frame computed content.
- **Read `fps` from `useVideoConfig()`** for every seconds-to-frames conversion, including timing props like `from`, `trimBefore`, `durationInFrames`.
- **Timeline structure:** `Track` for non-overlapping items with independent times; `TransitionSeries` for consecutive items that must stay adjacent when a duration changes; `Sequence` (or a timed component) for several layers sharing one trim/speed/start; follow the editable timeline structure guide for grouping. Use `Sequence` with `layout="none"` when it should not add a layout element.
- **Do not use CSS `transition`/`animation` or Tailwind animation classes.** They do not render correctly in Remotion; express the animation with `interpolate()` over frames.

### Assets

- Put assets in `public/` at the project root and reference them with `staticFile('name')`; remote URLs can be passed directly.
- Images: `<CanvasImage>` (or `<Img>`). Video and audio: `<Video>` and `<Audio>` from `@remotion/media`. Animated GIF/APNG/WebP/AVIF: `<AnimatedImage>` (`@remotion/gif` if not using Chrome).
- Effects: components such as `<CanvasImage>`, `<Video>`, `<Solid>`, shapes and `@remotion/gif` accept an `effects` prop (e.g. `vignette()`, `blur()`, `glow()`); plain HTML, `AbsoluteFill` and `Sequence` do not — wrap in `<HtmlInCanvas>` if the whole group needs an effect.
- Load fonts with `@remotion/google-fonts` (recommended) or local font loading.

### Animations

- Drive motion with `useCurrentFrame()` and `interpolate(frame, inputRange, outputRange, options)` over an explicit frame range; multiply seconds by `fps`.
- By default `interpolate()` does not clamp; pass `extrapolateLeft: 'clamp'` and `extrapolateRight: 'clamp'` so values do not run past the range.
- Shape timing with `Easing.bezier(...)` or `Easing.spring({damping: ...})`. For multiple keyframes pass an easing array of `n - 1` items.
- When animating `scale`, pass `output: 'perceptual-scale'` so the perceived scale stays linear as the scale grows.
- Keep the `interpolate()` call inline in the `style` prop with hardcoded output range, easing and extrapolation so Studio can keyframe it; the input range may use `fps`, `durationInFrames`, `width`, `height` from `useVideoConfig()` (e.g. `[0, 2 * fps]`, `[durationInFrames - 30, durationInFrames]`).
- `posterize` can intentionally reduce the frame rate; use only when it suits the effect.
