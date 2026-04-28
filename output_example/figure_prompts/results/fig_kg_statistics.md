# Figure Prompt: KG Node and Relationship Distribution Chart

**Figure Reference:** Figure 7 in resultreport.md
**Output Path:** `output/figures/fig7_kg_statistics.png`
**Style:** Publication-quality dual-panel bar chart, AEI journal format

## Description

A two-panel horizontal bar chart showing the distribution of (a) node types by count and (b) relationship types by count, with layer-based color coding consistent with the P-M-A ontology color scheme.

## Data

### Panel A: Node Distribution (15 entity types)

Data (from kg_statistics.json, sorted descending):
| Entity Type | Count | Layer |
|-------------|-------|-------|
| CommunityAction | 452 | Action (Green) |
| GovernanceMeasure | 448 | Measure (Orange) |
| ExecutionStep | 409 | Action (Green) |
| ResourceRequirement | 241 | Action (Green) |
| CommunityOrganization | 205 | Action (Green) |
| PolicyClause | 189 | Policy (Blue) |
| DocumentSource | 118 | Supporting (Grey) |
| CaseStudy | 37 | Supporting (Grey) |
| PolicyDocument | 22 | Policy (Blue) |
| TechnicalStandard | 8 | Policy (Blue) |
| MeasureCategory | 8 | Taxonomy (Light Grey) |
| BuildingType | 6 | Taxonomy (Light Grey) |
| PopulationGroup | 5 | Taxonomy (Light Grey) |
| GovernancePhase | 4 | Taxonomy (Light Grey) |
| EarthquakeScenario | 4 | Taxonomy (Light Grey) |
Total: 2,156

### Panel B: Relationship Distribution (15 types)

Data (from kg_statistics.json, sorted descending):
| Relationship Type | Count | Color |
|------------------|-------|-------|
| DOCUMENTED_IN | 997 | Grey |
| BELONGS_TO_PHASE | 643 | Orange |
| PERFORMED_BY | 614 | Teal |
| OPERATIONALIZED_BY | 509 | Orange (bold) |
| HAS_CATEGORY | 452 | Light Orange |
| HAS_STEP | 429 | Light Green |
| REQUIRES_RESOURCE | 319 | Light Green |
| TARGETS_POPULATION | 207 | Light Teal |
| MANDATES | 242 | Dark Blue |
| CONTAINS | 194 | Medium Blue |
| COORDINATES_WITH | 92 | Teal |
| DEMONSTRATED_IN | 110 | Grey |
| APPLIES_TO_BUILDING | 28 | Light Orange |
| DEPENDS_ON | 9 | Dark Grey |
| REFERENCES | 3 | Light Grey |
Total: 4,848

## Chart Format

### Panel A: Horizontal Bar Chart (Node Types)
- X-axis: Count (0 to 500), grid lines at 100, 200, 300, 400, 500
- Y-axis: Entity type names (translated where needed)
- Bar colors by layer:
  - Blue bars: PolicyDocument, PolicyClause, TechnicalStandard (Policy Layer)
  - Orange bars: GovernanceMeasure (Measure Layer)
  - Green bars: CommunityAction, ExecutionStep, ResourceRequirement, CommunityOrganization (Action Layer)
  - Grey bars: DocumentSource, CaseStudy (Supporting)
  - Light Grey bars: GovernancePhase, MeasureCategory, BuildingType, PopulationGroup, EarthquakeScenario (Taxonomy)
- Count labels at end of each bar
- Layer grouping annotation (bracket labels on right): "Policy", "Measure", "Action", "Supporting", "Taxonomy"

### Panel B: Horizontal Bar Chart (Relationship Types)
- X-axis: Count (0 to 1000), grid lines at 200, 400, 600, 800, 1000
- Y-axis: Relationship type names
- Bar colors by functional role:
  - Dark Blue: MANDATES, CONTAINS (Policy layer)
  - Orange: BELONGS_TO_PHASE, HAS_CATEGORY, OPERATIONALIZED_BY (Measure linkage)
  - Green: HAS_STEP, REQUIRES_RESOURCE (Action decomposition)
  - Teal: PERFORMED_BY, TARGETS_POPULATION, COORDINATES_WITH (Organization)
  - Grey: DOCUMENTED_IN, DEMONSTRATED_IN, REFERENCES (Provenance/Evidence)
  - Light Orange: APPLIES_TO_BUILDING, DEPENDS_ON (Conditional)
- Count labels at end of each bar
- Highlight OPERATIONALIZED_BY and MANDATES with bold borders (core P-M-A links)

## Layout
- Two panels side by side (Panel A left, Panel B right)
- Shared title: "P-M-A Knowledge Graph Entity and Relationship Distribution"
- Panel A subtitle: "(a) Node Distribution (N=2,156)"
- Panel B subtitle: "(b) Relationship Distribution (N=4,848)"
- Shared legend (bottom): Policy (Blue) | Measure (Orange) | Action (Green) | Supporting (Grey) | Taxonomy (Light Grey)
- Color-coded layer annotation brackets on y-axis of Panel A

## Visual Style
- Clean white background
- Horizontal bars (easier to read long Chinese entity names)
- Font: 9pt Helvetica
- Bar height: 8pt
- Grid lines: Light grey dashed
- Bold border on MANDATES and OPERATIONALIZED_BY bars in Panel B to highlight core P-M-A links
- Dimensions: 160mm × 120mm (AEI double-column figure)
