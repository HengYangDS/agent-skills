# Screenshot QA: shot.png (login screen)

Input: `shot.png`, 900 × 600 px, RGB, opaque, static single frame. No reference design or baseline was supplied, so this review reports only what is visible: layout fit, clipping, overlap, contrast and clarity. Coordinates are pixels from the top-left corner.

## Summary

The screen renders inside the frame without clipping or pixel overlap, and the title has good contrast. The main problems are: a duplicated status line, three text colours that fall far below readable contrast, a button label that nearly disappears into its fill, and a layout whose right edges and spacing do not line up (header 821 px wide, form 461 px wide, helper text floating beside the button).

## Findings (most consequential first)

### 1. Duplicated text line (content/rendering error)
- Anchor: right of the button, x 521–607, y 362–371 and y 378–387.
- "Sign in to continue" is rendered twice, one line directly below the other, with identical text, width and styling.
- Visible consequence: the block reads as three lines ("Forgot password?", then the same status sentence twice); the repetition looks like a template or binding bug and wastes the only space the block has.

### 2. Button label is effectively illegible
- Anchor: button rectangle (40, 340) to (500, 400); label "Sign in" at (61, 362)–(92, 371).
- Fill is #999999; the label is about #AAAAAA–#A9A9A9. Contrast ratio is about 1.2 : 1 (WCAG formulas on the sampled colours: fill (153,153,153), label peak (170,170,170), 1.23 : 1).
- Visible consequence: the label can barely be distinguished from the button surface. The muted grey fill also looks like a disabled state, but a static image cannot confirm whether the button is disabled or enabled; either way the text itself is hard to read.
- Note: the label is the same cap height (about 10 px) and left inset (21 px) as other text; only colour separates it from the fill.

### 3. Placeholder-only labels have very low contrast and small type
- Anchors: "Email" at (61, 202)–(85, 209); "Password" at (61, 282)–(100, 289).
- Colour is about #BBBBBB–#BFBFBF on white: contrast about 1.9 : 1 (sampled (187,187,187) on (255,255,255) = 1.92 : 1).
- Cap height is about 8 px (roughly 11 px type) inside 60 px-tall fields — small and faint for the only visible field labels.
- Minor: the placeholder text sits slightly above the vertical centre of the field (text band centre y ≈ 205.5 vs field centre y = 210).
- Visible consequence: each field's only identifying text is the faint placeholder; there is no darker, persistent label visible in the frame.

### 4. Right-side helper text: low contrast and no distinction between link and status
- Anchor: x 521–607, y 342–387: "Forgot password?" (y 342–351), "Sign in to continue" (y 362–371), "Sign in to continue" (y 378–387).
- Colour is about #9A9A9A–#9F9F9F on white: contrast about 2.8 : 1 (sampled darkest (154,154,154) on (255,255,255) = 2.81 : 1).
- All three lines share the same size (cap height about 10 px), weight and colour, so "Forgot password?" has no visible affordance (underline, weight, accent colour) separating it from the two plain sentences.
- Line gaps are uneven: 11 px between line 1 and line 2, 7 px between line 2 and line 3, so the three lines do not look like one rhythmically spaced block.

### 5. Form controls have very faint outlines
- Anchor: Email field (40, 180)–(500, 240), Password field (40, 260)–(500, 320).
- Border is a 1 px line of #CCCCCC on white: contrast about 1.6 : 1 (1.61 : 1).
- Visible consequence: the field boundaries are barely visible hairlines; the rectangle shape of each input is easy to miss on a bright display.

### 6. Misaligned right edges and oversized, oddly weighted header
- Measurements: header bar spans x 40–860 (821 px wide, 81 px tall, fill #E8E8E8); the inputs and button span x 40–500 (461 px wide); the right-side text ends at x 608.
- Visible consequence: the page has three different right edges (860, 608, 500); the header overhangs the form column by 360 px to the right while the helper text occupies only the 108 px strip immediately beside the button.
- Header title "Sign in" occupies x 61–92, y 62–71: cap height about 10 px (the same pixel size as the button label and helper text, distinguished only by bold weight and dark colour #272727). Contrast is good (about 12 : 1 on #E8E8E8). In an 81 px-tall bar the title sits 22 px from the top and about 13.5 px above the bar's vertical midline, leaving a large empty area below it.

### 7. Helper text is crowded against the button and detached from its field
- Anchor: helper text starts at x 520, 20 px right of the button edge (x 500); its vertical span (y 342–387) matches the button band (y 340–400), so the block reads as belonging to the button row.
- "Forgot password?" (y 342–351) sits 22 px below the Password field (bottom y 320) and beside the button instead of with the Password field, while the 400 px of page to the right of the text is empty. The association between the link and the password field is weak.

### 8. Vertical rhythm is uneven
- Measured gaps: header bottom (y 120) to first input top (y 180) = 60 px; Email bottom (y 240) to Password top (y 260) = 20 px; Password bottom (y 320) to button top (y 340) = 20 px.
- Visible consequence: the gap after the header is three times the gap between controls, so the header appears detached from the form.
- The content ends at y 400, leaving 200 px (one third of the 600 px canvas) blank at the bottom.

## Checked and fine
- No element is clipped by the frame: all content is inside with 40 px margins on top, left and right; the rightmost text ends at x 608.
- No pixel overlap between elements (helper text clears the button by 20 px).
- Left alignment is consistent: the header title, both placeholders and the button label all start at x 61 (21 px inset inside their containers at x 40).
- Title contrast is adequate (about 12 : 1).
- Buttons and inputs share the same width (461 px) and height (60 px), and the two inputs are vertically aligned at x 40.

## Limits
- Single static frame; no baseline, no interaction, keyboard, focus or responsive state was supplied or evaluated.
- Whether the button is disabled, whether "Forgot password?" and "Sign in to continue" are links, and what triggers the duplicate line cannot be determined from the image.
- Contrast ratios are computed from sampled pixel colours of the flat fills and the peak text colour (anti-aliased edges make the perceived text lighter, not darker), using the WCAG relative-luminance formula.
