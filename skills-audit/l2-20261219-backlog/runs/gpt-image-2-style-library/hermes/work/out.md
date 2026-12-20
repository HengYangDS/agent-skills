# GPT-Image2 Prompt — Quiet City Street at Dawn, Chinese Ink-Wash

## Template and style chosen

- Template: **Illustration & Art Style** (`illustration-art-style`) — the library's template for ink, watercolor and decorative style pieces; its guidance is to define composition, subject, palette, brush material, mood and rendering depth together, and its pitfall is a style-only prompt with no composition.
- Style tag: **Illustration** (keywords: illustration, painting, watercolor, 插画, 绘画)
- Scene tag: **Travel** (keywords: city, street, 城市, 街头)
- Example case IDs: case 346, case 6
- Template source: https://github.com/freestylefly/awesome-gpt-image-2/blob/main/docs/templates.md#tpl-illustration

Rejected alternatives: `history-classical-themes` (built for dynasty dress, scrolls and historical accuracy; this is a present-day street, not a historical scene) and `ink-double-exposure-poster` (a portrait-poster layout, not a standalone scene).

## Final prompt (copyable)

```text
A single finished Chinese ink-wash (shuimo) painting of a quiet city street at dawn, on traditional xuan rice paper. Early morning first light, the street almost empty.

Subject: a narrow older city street receding from the foreground to a soft vanishing point. Low-rise buildings on both sides, with shuttered shopfronts, awnings, small balconies, utility poles and a few overhead wires. One street lamp still lit. Wet stone pavement mirroring the pale sky in loose vertical strokes. A single small figure in the middle distance, a person on a bicycle or a street sweeper, for scale. Low mist drifts across the street between the buildings.

Composition: 3:2 landscape, eye level, one-point perspective. The street enters at the lower-left and runs toward the centre-right distance. The right-hand row of buildings is painted with the densest ink; the left-hand row dissolves into mist and unpainted paper (liubai). A band of blank paper across the middle distance carries the fog, with the distant rooftops reduced to a few faint strokes. The upper sky is mostly untouched xuan paper, with one thin warm wash just above the horizon.

Style and materials: traditional Chinese ink wash on paper with visible fibre, ink graded from dense black through warm grey to pale dilution. Wet-on-wet bleeding at the building edges, dry-brush texture (feibai) on stone and plaster, a handful of confident calligraphic strokes for poles, wires and the street line. Restrained palette: charcoal ink, warm grey, one pale amber-apricot wash along the dawn horizon, and a single small vermilion accent, such as one hanging lantern or one awning. Broad, economical brushwork with generous empty space; no photographic realism, no digital glow, no anime rendering, no western watercolor bloom.

Mood: still, cool, unhurried morning air; quiet and slight melancholy, nothing dramatic.

Text and labels: no text, no lettering, no calligraphy, no signature, no seal, no watermark. Shop signs stay blank or read as illegible ink marks.

Output: one full-bleed painting filling the entire frame, 3:2 landscape, high resolution, no border, no frame, no paper margin, no mockup, no collage or split panels.

Avoid: saturated colour, heavy traffic, crowds, modern glass skyscrapers, dramatic sunset oranges, lens flare, photographic bokeh, garbled or fake Chinese characters, extra panels, a visible artist signature.
```

## Notes

- Aspect ratio is set to 3:2 landscape (suggested 1536x1024) because no size was given; change it in the "Output" line if a different ratio is needed.
- Text is deliberately excluded (no calligraphy, seals or signs) so the model does not render malformed characters.
