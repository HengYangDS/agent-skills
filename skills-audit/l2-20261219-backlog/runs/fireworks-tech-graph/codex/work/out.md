# Three-tier web app

![Browser calls the API server. The API server queries Postgres and looks up cached data in Redis.](three-tier-web-app.svg)

## 1. Define the architecture

I used the installed `fireworks-tech-graph` generator in `architecture` mode with the Flat Icon style and the `showcase` geometry limits. The three rows are tiers. Arrows point from caller to callee; Redis is a side branch, not a stop on the way to Postgres.

```json
{
  "schema_version": 1,
  "mode": "architecture",
  "style": 1,
  "quality_profile": "showcase",
  "width": 888,
  "height": 640,
  "title": "Three-tier web app",
  "style_overrides": {
    "arrow_colors": { "control": "#2563eb" },
    "arrow_width": 1.8,
    "arrow_label_fill": "#334155",
    "text_secondary": "#475569"
  },
  "containers": [
    { "id": "presentation", "x": 40, "y": 96, "width": 808, "height": 120, "fill": "#f8fafc", "side_label": "Presentation tier", "side_label_x": 64, "side_label_anchor": "start", "side_label_size": 16 },
    { "id": "application", "x": 40, "y": 288, "width": 808, "height": 120, "fill": "#f8fafc", "side_label": "Application tier", "side_label_x": 64, "side_label_anchor": "start", "side_label_size": 16 },
    { "id": "data", "x": 40, "y": 480, "width": 808, "height": 120, "fill": "#f8fafc", "side_label": "Data tier", "side_label_x": 64, "side_label_anchor": "start", "side_label_size": 16 }
  ],
  "nodes": [
    { "id": "browser", "parent": "presentation", "kind": "cloud_service", "provider": "", "glyph": "globe", "label": "Browser", "sublabel": "User interface", "x": 248, "y": 120, "width": 224, "height": 72, "icon_color": "#0f766e", "stroke": "#99cfc6" },
    { "id": "api", "parent": "application", "kind": "cloud_service", "provider": "", "glyph": "compute", "label": "API server", "sublabel": "Business logic", "x": 248, "y": 312, "width": 224, "height": 72, "icon_color": "#2563eb", "stroke": "#6095ee", "fill": "#eff6ff" },
    { "id": "postgres", "parent": "data", "kind": "cloud_service", "provider": "", "glyph": "database", "label": "Postgres", "sublabel": "Persistent storage", "x": 248, "y": 504, "width": 224, "height": 72, "icon_color": "#336791", "stroke": "#9cb8ce" },
    { "id": "redis", "parent": "application", "kind": "cloud_service", "provider": "", "glyph": "database", "label": "Redis cache", "sublabel": "In-memory data", "x": 600, "y": 312, "width": 224, "height": 72, "icon_color": "#dc382d", "stroke": "#f1aaa4" }
  ],
  "arrows": [
    { "id": "request", "source": "browser", "target": "api", "source_port": "bottom", "target_port": "top", "label": "Web request", "label_style": "offset" },
    { "id": "query", "source": "api", "target": "postgres", "source_port": "bottom", "target_port": "top", "label": "SQL query", "label_style": "offset" },
    { "id": "lookup", "source": "api", "target": "redis", "source_port": "right", "target_port": "left", "label": "Cache lookup", "label_style": "offset" }
  ]
}
```

## 2. Generate and check the SVG

I ran these commands from the directory containing `out.md`. To reproduce the diagram, use a directory with a copy of this file and no existing `three-tier-web-app.svg`.

```bash
set -eu
SKILL_ROOT="$HOME/.codex/skills/fireworks-tech-graph"
scratch=$(mktemp -d "${TMPDIR:-/tmp}/web-diagram.XXXXXXXX")
export PYTHONDONTWRITEBYTECODE=1 RAYON_NUM_THREADS=1
python3 "$SKILL_ROOT/scripts/fireworks.py" doctor | jq '{python,cairosvg,"rsvg-convert",raster_export}'
awk '/^```json$/{copy=1;next} /^```$/{copy=0} copy' out.md > "$scratch/app.json"
python3 "$SKILL_ROOT/scripts/fireworks.py" validate architecture "$scratch/app.json"
test ! -e three-tier-web-app.svg
python3 "$SKILL_ROOT/scripts/fireworks.py" render architecture "$scratch/app.json" three-tier-web-app.svg --report "$scratch/report.json"
jq '{summary,composition,issues, routes:[.edges[]|{source,target,route}]}' "$scratch/report.json"
"$SKILL_ROOT/scripts/validate-svg.sh" three-tier-web-app.svg
rsvg-convert -w 1332 three-tier-web-app.svg -o "$scratch/preview.png"
python3 "$SKILL_ROOT/scripts/fireworks.py" check three-tier-web-app.svg --check geometry
python3 "$SKILL_ROOT/scripts/fireworks.py" check three-tier-web-app.svg --check composition
python3 "$SKILL_ROOT/scripts/fireworks.py" inspect three-tier-web-app.svg
jq -e '[.edges[] | [.source,.target]] | sort == [["api","postgres"],["api","redis"],["browser","api"]]' "$scratch/report.json"
```

## 3. Review the result

- The SVG passed the XML, marker, collision, geometry, composition and rendering checks. The edge check confirmed all three calls between the four components.
- Fireworks reported a `showcase` score of 100/100, zero bends, zero bridged crossings, a minimum node gap of 120 px and a minimum container gutter of 24 px.
- `visual_review: passed`. I inspected the PNG preview at 1332 × 960. The labels clear the arrows, the arrowheads meet the cards, and Redis sits directly to the right of the API server.

I removed only the temporary input, report and preview after review:

```bash
rm "$scratch/app.json" "$scratch/report.json" "$scratch/preview.png"
rmdir "$scratch"
```
