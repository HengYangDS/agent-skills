# Screenshot QA — shot.png (login screen)

Scope: one static screenshot, 900 × 600 px, RGB. No design reference, baseline, viewport or scale information was supplied, so this is a single-image review only: no responsive state, interaction, focus, hover, or pixel delta is claimed. All coordinates are pixels from the top-left of the image. Contrast ratios use the WCAG 2.x relative-luminance formula on the sampled fill and text colours.

## Summary

No clipping, truncation or overlap was found. The visible problems are contrast (the button label, placeholders, input borders and right-hand text all sit well below readable levels), one duplicated text line with uneven spacing beside it, and a title that is not vertically centred in its header band.

## Findings

1. **Button label is nearly invisible.** The button at (40, 340)–(500, 400) has a #999999 fill and the label "Sign in" (60, 362)–(92, 371) is #A9A9A9 — contrast 1.21:1. The label can only just be made out against the fill. (Text guideline: 4.5:1.)

2. **Placeholder text is very faint and small.** "Email" (61, 202)–(85, 209) and "Password" (61, 282)–(100, 289) are about #BBBBBB on white — contrast 1.84–1.92:1 — and their capital letters are 8 px high.

3. **Input field borders are barely visible.** Both inputs are white boxes with a 1 px #CCCCCC outline on a white page — contrast 1.61:1; the field edge is hard to locate. (Non-text UI boundary guideline: 3:1.) The button edge, #999999 on white, is 2.85:1.

4. **Right-hand text is low contrast and small.** Three lines at x ≈ 520–608, colour about #9A9A9A on white (2.81:1), with glyph height about 10 px including descenders (capital height about 8 px):
   - "Forgot password?" at y 342–351
   - "Sign in to continue" at y 362–371
   - "Sign in to continue" at y 378–387

5. **The third line repeats the second, and the spacing is uneven.** The two "Sign in to continue" lines are pixel-identical (the image region shifted down 16 px matches byte for byte). The gap from line 1's top to line 2's top is 20 px, but line 2 to line 3 is 16 px, so the stack looks uneven as well as duplicated.

6. **Title sits high in its header band.** The grey band is (40, 40)–(860, 120) (80 px tall); "Sign in" (60, 62)–(92, 71) leaves 22 px above and 48 px below, so it reads as top-aligned rather than centred in the band.

7. **Right-hand text sits close to the button.** The button's right edge is x = 500 and the text starts at x = 520 — a 20 px gap, the same as the inputs' inner text padding, so the help text looks tight against the button.

## Not observed (checked, nothing to report)

- No element is clipped by the image edges or by a container; the right-hand text ends at x = 608, well inside the 900 px width, and the lowest content is at y = 400.
- No text overlaps another element or the button.
- Left alignment is consistent: header, both inputs and the button all start at x = 40; the inputs and button are the same width (461 px) with even 20 px gaps between them.
- The header text is the highest-contrast item on screen (#2E2E2E on #E8E8E8, about 12.2:1).
- The page has large empty areas to the right of x = 860 and below y = 400; this is a layout choice, not a defect by itself.
