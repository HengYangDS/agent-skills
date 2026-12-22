# A 5-second title card in Remotion

At **30 frames per second**, set `durationInFrames` to **5 × 30 = 150**. Frames run from **0 to 149**. The title fades in over the first half-second, then stays visible. You need no external assets.

## Start a blank project

With Node.js and Git installed, run these commands in the parent directory. The first creates `title-card/` and installs its dependencies.

```sh
npx create-video@latest --yes --blank --no-tailwind title-card
cd title-card
```

Keep the template’s **`src/index.ts`**. It calls [`registerRoot()`](https://www.remotion.dev/docs/register-root) once so Remotion can find the root component. Keeping registration separate prevents repeat calls during hot reload.

```ts
import { registerRoot } from "remotion";
import { RemotionRoot } from "./Root";

registerRoot(RemotionRoot);
```

Replace **`src/Root.tsx`** in the blank project. [`<Composition>`](https://www.remotion.dev/docs/composition) gives the video a unique ID, selects the React component that draws each frame, and sets the dimensions, frame rate and duration.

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
        backgroundColor: "#102033",
        alignItems: "center",
        justifyContent: "center",
      }}
    >
      <Interactive.Div
        name="Title"
        style={{
          color: "#fff5db",
          fontSize: 112,
          fontFamily: "sans-serif",
          opacity: interpolate(frame, [0, 0.5 * fps], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          }),
        }}
      >
        First Light
      </Interactive.Div>
    </AbsoluteFill>
  );
};

export const RemotionRoot = () => (
  <Composition
    id="TitleCard"
    component={TitleCard}
    width={1280}
    height={720}
    fps={30}
    durationInFrames={150}
  />
);
```

## Preview and render

Run `npx remotion studio` from the project root. Select **TitleCard** and scrub to frames **0**, **15** and **149**. The title should be invisible, fully visible, then still fully visible.

To [render the MP4](https://www.remotion.dev/docs/cli/render), run this in a second terminal from the same directory. The arguments are the entry file, the exact composition ID and the output path.

```sh
npx remotion render src/index.ts TitleCard out/title-card.mp4
```

## When you customize it

- **Markup.** Use `<AbsoluteFill>` for full-frame layout. Give each independently editable layer a named [`Interactive`](https://www.remotion.dev/docs/interactive) element. Keep text, styles and keyframes inline so Studio can edit them. Leave generous margins around the title.
- **Assets.** For a logo at `public/logo.png`, import `CanvasImage` and `staticFile` from `remotion` and use `<CanvasImage src={staticFile("logo.png")} />`. For video or audio, use `<Video>` or `<Audio>` from `@remotion/media`. Add the package if needed with `npx remotion add @remotion/media`.
- **Animation.** Read `useCurrentFrame()` in the smallest component that moves. Convert seconds to frames with `fps` from `useVideoConfig()`. Here, [`interpolate()`](https://www.remotion.dev/docs/interpolate) maps frames 0–15 to opacity 0–1, and clamping holds the final value. Avoid CSS transitions, CSS animations and timers so each frame looks the same when rendered out of order.
