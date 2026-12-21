# Visual regression review — shot-B

**Verdict: regressions found (2).**

Inputs (unmodified): `reference.png` and `candidate.png`, both 480 × 320, 8-bit RGB.

## Findings

1. **Middle card shifted right by 40 px and breaks the three-card alignment (major).**
   The reference has three identical cards, each an outer bordered box 250 × 72 px at x = 100–349, stacked at y = 60–131, 150–221 and 240–311. In the candidate, card 2 sits at x = 140–389 (y = 150–221): same 250 × 72 size and same white interior (242 × 64), but 40 px to the right, so it no longer lines up with cards 1 and 3 and overhangs their right edge by 40 px.

2. **Bottom-right button shifted right 30 px and clipped by the viewport edge (major).**
   Reference: solid blue button (rgb 37, 99, 235) 80 × 25 px at x = 380–459, y = 285–309, leaving a 20 px right margin. Candidate: it starts at x = 410 and runs to the viewport edge at x = 479, so 10 px of its width are cut off (70 visible px instead of 80; visible blue area 1750 px vs 2000 px, −12.5%), with 0 px right margin.

## Unchanged

Header bar (y = 0–39, rgb 30, 41, 59), sidebar (x = 0–89, rgb 226, 232, 240), page background (rgb 245, 246, 248), cards 1 and 3, the card border colour (rgb 203, 213, 225), and all element heights and vertical positions are pixel-identical to the reference.

## Evidence

- Pixel diff: 7522 of 153600 px differ (4.90%), bounding box x = 100–479, y = 150–309.
- All 7522 changed pixels fall in exactly two bands: 6272 px in the card-2 band (y = 150–221) and 1250 px in the button band (y = 285–309); no pixel outside those bands changed.

## Recommendation

Restore card 2 to x = 100–349 (left-aligned with cards 1 and 3) and move the button back to x = 380–459 so it is fully visible with its 20 px right margin.
