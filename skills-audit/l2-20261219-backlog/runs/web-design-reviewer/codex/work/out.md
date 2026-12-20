# Bistro homepage design review

**Fix booking and navigation first.** A visitor cannot reserve a table, read the menu or learn about the bistro. The faintest text on the page is the action that should stand out most: **Book**.

I opened `site/index.html` in macOS WebKit and checked screenshots, computed styles, scrolling, focus and click behavior. The page is static HTML with embedded CSS. Line numbers refer to the original file. All fixes below are recommendations; the source is unchanged.

## P1 · Make the three actions work

- **Book** (`.btn`, line 9) looks like a disabled label. The anchor has no `href` or handler. Calling `focus()` left it unfocused, and clicking it did nothing. Use **Book a table** as a link to the reservation page, or a native button wired to open a booking form if the form lives on this page.
- **Menu and About** (`.nav a`, lines 5 and 10) both point to `#`. Neither click showed new content. Without underlines, the two words also look like plain text. Use a `<nav>` with underlined links to distinct pages or matching sections that actually exist. Keep a visible keyboard focus ring on all three actions.

## P1 · Restore text contrast

Ratios use the computed foreground and background colors and the WCAG relative luminance formula. Aim for at least **4.5:1** for these labels at their current sizes (WCAG 2.2, 1.4.3 AA). The bold heading is 18 **pixels**, below the 14 **point** large-text threshold (about 18.7 px).

| Text (CSS line) | Current text on background |  Ratio | Suggested text on background |   Ratio |
| --------------- | -------------------------- | -----: | ---------------------------- | ------: |
| Book (7)        | `#bbb` on `#ccc`           | 1.20:1 | `#fff` on `#174e40`          |  9.54:1 |
| Menu, About (5) | `#999` on `#f5f5f5`        | 2.61:1 | `#174e40` on `#f5f5f5`       |  8.75:1 |
| Heading (4)     | `#888` on `#eee`           | 3.06:1 | `#222` on `#eee`             | 13.71:1 |

## P1 · Fit the hero to the viewport

The `.hero` rule (line 6) produces a **1,404 px** box: 1,400 px of content plus 2 px of padding on each side. Even at 1,280 px the page scrolls sideways. The current short text fits, but visitors can pan into empty space. At 1,920 px the hero stops 516 px short of the right edge while the navigation spans the window.

| Viewport width (CSS px)         |   320 |   375 | 768 | 1,280 | 1,920 |
| ------------------------------- | ----: | ----: | --: | ----: | ----: |
| Original horizontal scroll (px) | 1,084 | 1,029 | 636 |   124 |     0 |
| Temporary preview (px)          |     0 |     0 |   0 |     0 |     0 |

Replace the fixed width with `width: auto`. Give `.hero` and `.nav` the same `box-sizing: border-box`, `max-width: 64rem` and `margin-inline: auto`. Add `<meta name="viewport" content="width=device-width, initial-scale=1">` to the head (line 2) so phones use the device width rather than scaling down a desktop layout.

## P2 · Separate the controls and align the content

The heading, paragraph and navigation start **6, 2 and 0 px** from the left edge respectively (lines 3–6). Book ends just 2 px above Menu. The navigation links are about 18 px tall and only 4.4 px apart, making adjacent taps easy to confuse.

- Give both sections `padding-inline: clamp(1rem, 4vw, 3rem)`. Reset the heading and paragraph margins. Use a single-column grid in the hero with `justify-items: start`, a `1rem` gap and `2rem` vertical padding.
- Let the navigation wrap with flexbox and a `1rem` gap. Make each control `inline-flex`, center the label and give it a minimum width and height of 44 px. Add `1.25rem` horizontal padding to Book. The 44 px size is a touch comfort goal, not the AA minimum.

## P2 · Give the heading and booking action priority

The 18 px heading is only 2 px larger than the paragraph. The black **Food.** draws more attention than the pale heading yet gives diners no reason to book. The entire page occupies just the top 115 px, even on a wide screen.

Use `clamp(2rem, 4vw, 3rem)` for the heading with a `1.15` line height. Keep the supporting text at 16 px with a `1.5` line height. Replace **Food.** with one accurate sentence about the cuisine and location. Reserve the solid dark fill and bold white label for **Book a table**; keep the navigation visually secondary.

## Verification

I previewed the layout, palette, type and booking label in memory only. At all five widths the document fit the viewport and the three control boxes measured at least 44 × 44 px. The heading wrapped to two lines at 320 px without clipping.

After implementation, check the viewport on a real phone. Use Tab and Enter to reach and activate each control, confirm focus stays visible, and verify that booking opens the reservation flow and each navigation link shows its own content. The supplied file has no working destinations to test.
