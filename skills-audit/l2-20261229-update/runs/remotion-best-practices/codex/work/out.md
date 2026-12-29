# A five-second title card in Remotion

At **30 frames per second**, five seconds take **5 × 30 = 150 frames**, numbered **0–149**. This 1920 × 1080 card fades in over the first half-second and holds the title for the rest of the video.

## Start a blank project

With Node.js and Git installed, run these commands in the parent directory. The first creates a folder and installs dependencies.

```sh
npx create-video@latest --yes --blank --no-tailwind title-card
cd title-card
```

## Register the video

In **`src/index.ts`**, call `registerRoot` once to tell Remotion which React component lists your videos. If the template already has this entry, keep it.

```ts
import { registerRoot } from "remotion";
import { RemotionRoot } from "./Root";

registerRoot(RemotionRoot);
```

Replace **`src/Root.tsx`** with the following. Each `<Composition>` pairs a React component with a unique ID, pixel dimensions, frame rate and duration in frames. Studio and the render command use that ID to select the video.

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
        color: "#fff8e7", fontFamily: "sans-serif", fontSize: 150, fontWeight: 700,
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

From the project root, run `npx remotion studio` and select **TitleCard**. Check frame 0 for the dark background, frame 15 for the fully visible title and frame 149 for the final hold. In a second terminal in the same directory, export the MP4 with this command.

```sh
npx remotion render src/index.ts TitleCard out/title-card.mp4
```

The arguments are the entry file, composition ID and output path, in that order.

## Best practices

- **Markup.** Use `<AbsoluteFill>` for full-frame layout. Give each independently editable element a name and keep its text and styles inline for Studio. Leave generous margins and check longer titles for wrapping.
- **Assets.** This card needs no files. To add a logo, put it in `public/logo.png`, import `CanvasImage` and `staticFile` from `remotion`, and use `<CanvasImage src={staticFile("logo.png")} />`. For video or audio, use `Video` or `Audio` from `@remotion/media`.
- **Animation.** Read the frame in the smallest component that needs it. Use `fps` from `useVideoConfig()` to convert seconds to frames. Here, `interpolate()` maps frames 0–15 to opacity 0–1, and clamping keeps the title opaque afterward. Avoid CSS transitions, keyframes, Tailwind animation classes and wall-clock timers. Rendering must give the same result even when frames are requested out of order.

[Composition](https://www.remotion.dev/docs/composition) · [registerRoot](https://www.remotion.dev/docs/register-root) · [Render CLI](https://www.remotion.dev/docs/cli/render)
