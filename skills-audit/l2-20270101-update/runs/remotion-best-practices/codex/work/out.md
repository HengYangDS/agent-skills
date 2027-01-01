# A five-second Remotion title card

At **30 fps**, five seconds takes **5 × 30 = 150 frames**, numbered **0–149**. This 1920 × 1080 card fades the title in over half a second and holds it for the remaining 4.5 seconds.

## Start a blank project

With Node.js and Git installed, run these commands from the parent directory. The first creates `title-card/`, installs dependencies and may initialize Git.

```sh
npx create-video@latest --yes --blank --no-tailwind title-card
cd title-card
```

Keep the template’s `src/index.ts`. It imports `RemotionRoot` from `./Root` and calls `registerRoot(RemotionRoot)` once so Studio and the CLI can discover your compositions.

Replace the blank template’s `src/Root.tsx` with this example. Each `<Composition>` pairs a unique render ID with a React component, dimensions, frame rate and duration in frames.

```tsx
import {
  AbsoluteFill, Composition, Interactive, interpolate,
  useCurrentFrame, useVideoConfig,
} from "remotion";

const TitleCard = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{
      backgroundColor: "#101828", alignItems: "center", justifyContent: "center",
    }}>
      <Interactive.Div name="Title" style={{
        color: "white", fontFamily: "sans-serif", fontSize: 152, fontWeight: 700,
        opacity: interpolate(frame, [0, 0.5 * fps], [0, 1], {
          extrapolateLeft: "clamp", extrapolateRight: "clamp",
        }),
      }}>
        First Light
      </Interactive.Div>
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

Run `npx remotion studio` from the project root. Select **TitleCard** and scrub to frames 0, 15 and 149. The title should be invisible, fully visible, then still fully visible.

To export, run this in a second terminal from the same directory. `TitleCard` must match the composition ID. The last argument names the output file.

```sh
npx remotion render TitleCard out/title-card.mp4
```

## Best practices

- **Markup.** Use `AbsoluteFill` for full-frame layout. Give each independently editable element a named JSX node. Keep text, styles and keyframes inline so Studio can edit them. Leave generous margins around the title.
- **Assets.** This card needs none. For a logo, put the file at `public/logo.png` and use `<CanvasImage src={staticFile("logo.png")} />`. Import both helpers from `remotion`. Use `Video` and `Audio` from `@remotion/media` for clips.
- **Animation.** Read the frame in the smallest component that needs it. Use `fps` from `useVideoConfig()` to convert seconds to frames. Clamping keeps opacity at 1 after frame 15. Avoid CSS transitions, keyframes and Tailwind animation classes because the renderer can request frames out of order.

[Root registration](https://www.remotion.dev/docs/register-root) · [Composition](https://www.remotion.dev/docs/composition) · [Render CLI](https://www.remotion.dev/docs/cli/render)
