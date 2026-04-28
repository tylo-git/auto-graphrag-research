# Academic Figure Style Guide

Standard visual style for all figures generated in this project.

---

## Default Academic Color Palette

Primary palette for all figures unless specified otherwise. Based on Nature/Elsevier publication standards, colorblind-safe.

| Role | Color | Hex | Usage |
|------|-------|-----|-------|
| Primary Blue | Steel Blue | `#4A90A4` | Main elements, primary data series |
| Secondary Blue | Navy | `#1E3A5F` | Headers, borders, emphasis |
| Accent Orange | Warm Orange | `#E69F00` | Highlights, secondary data series |
| Accent Green | Teal Green | `#009E73` | Tertiary data, positive indicators |
| Accent Red | Vermillion | `#D55E00` | Alerts, negative indicators |
| Light Fill | Light Blue | `#A8D5E2` | Background fills, light areas |
| Neutral Gray | Medium Gray | `#888888` | Labels, minor elements |
| Text | Dark Charcoal | `#333333` | All body text |
| Background | White | `#FFFFFF` | Figure background |

## Typography

| Element | Font | Size | Weight |
|---------|------|------|--------|
| Figure Title | Sans-serif (Arial/Helvetica) | 14pt | Bold |
| Section Labels | Sans-serif | 12pt | Bold |
| Body Text | Sans-serif | 10pt | Regular |
| Axis Labels | Sans-serif | 10pt | Regular |
| Annotations | Sans-serif | 9pt | Italic |
| Source/Note | Sans-serif | 8pt | Regular |

## Layout Rules

- **White background** — always, no gradients or textures
- **Single column width**: 85mm (~3.35 inches, ~1000px at 300dpi)
- **Double column width**: 170mm (~6.7 inches, ~2000px at 300dpi)
- **Minimum 300 DPI** for print quality
- **Margins**: Adequate whitespace, no elements touching edges
- **Border**: Thin (#CCCCCC) border optional, never heavy

## Figure Type Specifications

### Flowchart / Pipeline Diagram
- Boxes: rounded corners (8px radius), light fill with colored border
- Arrows: solid, dark gray (#555555), medium weight
- Direction: top→bottom or left→right
- Group related steps with dashed boundary boxes
- Number steps if sequential

### Architecture / System Diagram
- Layered horizontal or vertical layout
- Components as rounded rectangles with icons
- Data flow arrows labeled
- Color-code by module type (data=blue, processing=orange, output=green)
- Legend in corner

### Bar Chart / Comparison
- Grouped bars for comparison
- Colors from palette above
- Y-axis labeled with units
- X-axis category labels horizontal (or 45° if long)
- Value labels on top of bars
- Grid lines: light gray, horizontal only

### Radar / Spider Chart
- Maximum 6-8 axes
- Filled area with transparency (30%)
- Multiple series with distinct colors
- Axis labels at edge
- Scale values on one axis

### Knowledge Graph Visualization
- Nodes: colored by entity type, sized by degree
- Edges: labeled, directed
- Layout: force-directed or hierarchical
- Legend mapping colors to entity types
- Keep readable — max ~30 nodes per figure

### PRISMA Flow Diagram
- Top→bottom flow
- Boxes for each stage (identification, screening, included)
- Numbers inside or beside boxes
- Exclusion reasons branching to the right
- Use official PRISMA 2020 layout

## PNG Output Requirements (Nano Banana Pro)

All figures are generated as publication-quality PNG via Gemini 3 Pro Image:
- **Resolution**: 2K (2048px) default, 4K (4096px) for key figures
- **Aspect ratio**: 16:9 default; 1:1 for compact diagrams; 21:9 for wide architecture diagrams
- **Colors**: specified in prompt as hex codes from the palette above
- **Text**: all labels in English, serif font (Times New Roman style)
- **Background**: pure white, no textures
- **Output path**: `output/figures/{section}/{figure_id}.png`

## Colorblind Safety Checklist

- [ ] No red-green only distinctions
- [ ] All data series distinguishable in grayscale
- [ ] Patterns/shapes used alongside colors
- [ ] Labels directly on elements (not just in legend)
- [ ] Sufficient contrast ratio (>4.5:1 for text)
