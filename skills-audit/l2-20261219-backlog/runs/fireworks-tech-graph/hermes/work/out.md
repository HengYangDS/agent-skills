# Three-tier web app diagram — steps

Target: geometry-checked SVG of Browser → API Server → PostgreSQL, with a Redis cache beside the API server.
Output SVG: `webapp.svg` (viewBox 0 0 960 730, Style 1 Flat Icon, showcase quality profile).

## Tooling

Generator: `fireworks-tech-graph` skill, at
`/Users/yheng/.hermes/skills/fireworks-tech-graph` (resolves to the skills-manager library copy).
Read before layout: `references/style-1-flat-icon.md` and
`references/composition-quality-contract.md`.

## Steps

1. Loaded the `fireworks-tech-graph` skill and inspected its CLI (`fireworks.py`) and the
   showcase composition contract (0 crossings, ≤2 bends per edge, ≤8 total bends,
   route stretch ≤1.35, ≥16px segment, ≥40px node gap, ≥20px container gutter, ≥4px label clearance).

2. Wrote the input graph in `diagram.json` (schema v1, mode `architecture`, style 1,
   quality_profile `showcase`):

   - Containers: Presentation tier (01), Application tier (02), Data tier (03).
   - Nodes: Browser (rect, CLIENT); API Server (double_rect, SERVICE) and Redis Cache
     (rect, CACHE) side by side in the Application tier; PostgreSQL (rect, DATABASE)
     in the Data tier.
   - Arrows: browser→api (control, "HTTPS request"), api→postgres (data, "SQL query"),
     redis→api (read, "cache read"), api→redis (write, "cache write").

3. Validated the input schema:

   ```
   python3 "$SK/scripts/fireworks.py" validate architecture diagram.json
   ```

   Result: `ok: true`, 4 nodes, 4 edges, style 1 Flat Icon.

4. Rendered the SVG and layout report:

   ```
   python3 "$SK/scripts/fireworks.py" render architecture diagram.json webapp.svg --report layout-report.json
   ```

5. Ran the XML, marker, geometry and composition checks:

   ```
   python3 "$SK/scripts/fireworks.py" check webapp.svg
   ```

   The first pass was green on all four automated checks, but the visual review
   (step 7) found defects, so the layout was revised and the loop repeated.

6. Exported PNG for visual review (cairosvg is not installed; used the bundled rsvg-convert
   fallback, the same one validate-svg.sh selects):

   ```
   rsvg-convert -w 1920 webapp.svg -o webapp.png
   ```

7. Visual review of `webapp.png` (read back into the model) and corrections:

   - Node text was clipped by the bottom border at height 56–64px (three text lines:
     type_label, label, sublabel) → raised all four nodes to 80px height and re-spaced
     the tiers and containers.
   - The generator's `cylinder` kind draws a rectangle stroke across its ellipses
     (rectangle + cylinder caps overlap) → switched PostgreSQL to a clean `rect`.
   - The lower cache arrow's label landed on its own line → added `label_dy: 34` to
     `cache-write` so its label sits below the green arrow.
   - Legend overlapped the footer zone at the locked position → moved `legend_y` to 640,
     footer to 700, canvas height 730.

8. Re-ran render, checks and visual review after the corrections:

   ```
   python3 "$SK/scripts/fireworks.py" render architecture diagram.json webapp.svg --report layout-report.json
   python3 "$SK/scripts/fireworks.py" check webapp.svg
   rsvg-convert -w 1920 webapp.svg -o webapp.png
   ```

   Final automated result: xml, markers, geometry, composition all `ok: true`;
   composition score 100, 0 bends total, 0 crossings, route stretch 1.0,
   min node gap 100px, min container gutter 24px, shortest segment 100px.

9. Ran the skill's full validation script (XML, markers, collisions, semantic geometry,
   composition, render):

   ```
   bash "$SK/scripts/validate-svg.sh" webapp.svg
   ```

   Result: all six checks pass (render via rsvg-convert).

10. Confirmed metadata with `fireworks.py inspect webapp.svg`: generator
    fireworks-tech-graph, diagram_type architecture, style_id 1, viewBox 0 0 960 730,
    4 nodes, 4 edges, 4 labels.

Visual review of the final render: passed — no clipped text, no label on an arrow,
no overlaps, legend and footer clear of content.

## Files

- `diagram.json` — diagram input (schema v1)
- `webapp.svg` — final geometry-checked SVG
- `webapp.png` — 1920px raster preview
- `layout-report.json` — generator layout report (edge routes, composition metrics)
- `out.md` — this file
