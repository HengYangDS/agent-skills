# A 5-second title card in Remotion

“First Light” fades in over half a second, then stays visible. Set `durationInFrames` to **seconds × fps**: at 30 frames per second, **5 × 30 = 150 frames**, numbered `0` through `149`.

## Start a blank project

With Node.js, npm and Git installed, run these commands outside an existing Git repository:

```sh
npx create-video@latest --yes --blank --no-tailwind title-card
cd title-card
npx remotion studio
```

Leave Studio running. The template’s entry file, `src/index.ts`, already calls `registerRoot(RemotionRoot)` once. This tells Studio and the renderer where to find your compositions. Keep that call in the entry file.

## Add the title

Replace only `src/Root.tsx` in the blank project. `TitleCard` draws one frame. `<Composition>` gives the video a unique ID and specifies the React component, pixel dimensions, frame rate and total frame count.

```tsx
import {
  AbsoluteFill,
  Composition,
  Interactive,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

const TitleCard = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#102238",
        alignItems: "center",
        justifyContent: "center",
      }}
    >
      <Interactive.H1
        name="Title"
        style={{
          margin: 0,
          color: "#fff4de",
          fontSize: 160,
          opacity: interpolate(frame, [0, 0.5 * fps], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          }),
        }}
      >
        First Light
      </Interactive.H1>
    </AbsoluteFill>
  );
};

export const RemotionRoot = () => (
  <Composition
    id="TitleCard"
    component={TitleCard}
    width={1920}
    height={1080}
    fps={30}
    durationInFrames={150}
  />
);
```

## Preview and render

Select `TitleCard` in Studio. Check frame `0` (background only), `15` (title fully visible) and `149` (title still visible). In a second terminal, run this from the `title-card` directory:

```sh
npx remotion render src/index.ts TitleCard out/title-card.mp4
```

The arguments are the entry file, the exact composition `id` and the output path. Use a different filename to preserve an earlier export.

## Best practices

- **Markup:** Use `AbsoluteFill` for full-frame layout. Give each editable layer a name and keep its text and styles inline so you can edit them in Studio. Keep the title short, high-contrast and clear of the edges.
- **Assets:** This card needs none. For a logo, put `logo.png` in `public/` and use `<CanvasImage src={staticFile("logo.png")} />`. Import `CanvasImage` and `staticFile` from `remotion`. For video and sound, use `<Video>` and `<Audio>` from `@remotion/media`.
- **Animation:** Read `useCurrentFrame()` in the component that animates. Get `fps` from `useVideoConfig()` so the fade lasts half a second at any frame rate. Inline `interpolate()` maps frames to opacity; clamping keeps it at `1` after the fade. Avoid timers, CSS transitions and CSS or Tailwind animations: Remotion can render frames out of order.
