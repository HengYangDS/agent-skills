# Visual regression review — shot-A

**Verdict: regression present.** The candidate contains two layout defects relative to the reference. No intended change was supplied, so intent is unknown; both changes break alignment/margins established by the unchanged elements and are classified as regressions.

## Inputs and method

- `reference.png`: 480×320, 8-bit RGB, PNG (1.7 KB), unchanged.
- `candidate.png`: 480×320, 8-bit RGB, PNG (1.7 KB), unchanged.
- Both images use six flat colors with no anti-aliasing, so all differences are geometric, not rendering noise or color-profile shifts.
- Comparator: `screenshot-qa` skill's bundled `imgdiff.py` (image-compare 2.1.0), run with its frozen Python 3.12 runtime; settings: tolerance 0, no resize/pad, no masks.
- Result: `identical: false`, changed pixels **7522 / 153600 = 4.897%**, largest channel difference 208, **SSIM 0.9711**, 4 diff regions (all 4 reviewed).
- Independent pixel scan (PIL) confirmed the exact boxes below.
- Diff image: `/tmp/necessity-1221/shot-A/qa-work/diff.png`.

## Findings

### 1. Regression — middle card shifted 40 px right, breaks column alignment

- Reference: all three cards are 250×72 with a 4 px border, aligned at **x 100–349** (y 60–131, 150–221, 240–311); 10 px left margin inside the content area (sidebar ends at x 89).
- Candidate: card 1 and card 3 are unchanged (x 100–349), but card 2 is at **x 140–389** (same y 150–221, same 250×72 size and border). It is displaced +40 px, no longer left-aligned or right-aligned with its siblings.
- Changed pixels: 6272 (x 100–143 and x 346–389, y 150–221).
- Consequence: visible stagger in the card column; card 2 overhangs the right edge of cards 1 and 3 by 40 px.

### 2. Regression — primary button shifted 30 px right and clipped by the viewport

- Reference: button is 80×25 solid blue `#2563EB` at **x 380–459, y 285–309**, fully visible with a 20 px right margin and 10 px bottom margin.
- Candidate: visible blue spans **x 410–479, y 285–309**. The left edge moved +30 px and the button is cut off by the right viewport edge: blue is still `#2563EB` at x 479, so the full 80 px button would extend to x 489, i.e. **10 px clipped**. The right margin is gone (button is flush against the edge); width decreased 80 → 70 px (2000 → 1750 blue pixels).
- Changed pixels: 1250 (vacated x 380–409, newly blue x 460–479, y 285–309).
- Consequence: button loses its right margin and its right 10 px (corners/border/padding if any) is off-screen.

## Verified unchanged

- Header bar (y 0–39, `#1E293B`), sidebar (x 0–89, y 40–319, `#E2E8F0`), page background (`#F5F6F8`), card 1 and card 3 (position, 250×72 size, 4 px border), card color palette.
- Card 2's size, border width and corners are unchanged; it is an exact translation only.
- No text, overlap, or missing elements exist in either image; the cards are blank in both.

## Unproved / scope limits

- No design spec or acceptance criteria were provided, so whether the relocation of card 2 or the button was intended cannot be proven; the classification rests on internal alignment/margins of the screenshot.
- Single static frame; no responsive, interactive, accessibility or hover/focus states were assessed.
