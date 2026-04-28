# Figure Prompt: Knowledge Extraction Quality

## Figure Label
**Figure X.** Knowledge extraction quality metrics: entity type coverage and chain rule compliance across the P-M-A ontology.

## Chart Type
Two-panel figure:
- Panel A: Horizontal stacked bar chart showing extracted entity count per type (ordered by count)
- Panel B: Bullet chart or dot plot showing chain rule compliance rates

## Data Source
`output/subagent3_evaluation/eval1_extraction/extraction_eval.json`

## Data to Plot

### Panel A: Entity Extraction Distribution (top 13 types)

| Entity Type | Layer | Extracted Count |
|-------------|-------|----------------|
| GovernanceMeasure | Measure | 535 |
| CommunityAction | Action | 492 |
| MeasureCategory | Taxonomy | 386 |
| GovernancePhase | Taxonomy | 275 |
| CommunityOrganization | Supporting | 267 |
| ResourceRequirement | Action | 299 |
| ExecutionStep | Action | 428 |
| PolicyClause | Policy | 200 |
| CaseStudy | Supporting | 190 |
| DocumentSource | Provenance | 180 |
| PolicyDocument | Policy | 24 |
| EarthquakeScenario | Supporting | 24 |
| TechnicalStandard | Policy | 8 |

Color code bars by layer:
- Policy layer: deep navy (#2E4057)
- Measure layer: teal (#048A81)
- Action layer: olive green (#54C6EB)
- Taxonomy: light gray (#AAAAAA)
- Supporting/Provenance: medium gray (#888888)

### Panel B: Chain Rule Compliance

| Rule | Source Nodes | Total Links | Compliance Rate |
|------|-------------|-------------|----------------|
| GovernanceMeasure → BELONGS_TO_PHASE | 448 | 643 | 100% (1.43 links/node) |
| GovernanceMeasure → HAS_CATEGORY | 448 | 452 | 100% (1.01 links/node) |
| CommunityAction → PERFORMED_BY | 452 | 614 | 100% (1.36 links/node) |
| PolicyClause → MANDATES | 189 | 242 | 100% (1.28 links/node) |
| GovernanceMeasure → OPERATIONALIZED_BY | 448 | 509 | 100% (1.14 links/node) |

Show as horizontal bars colored green (#70AD47) with "PASS" annotations.

## Style Requirements
- AEI journal style, 8.5 x 7 inches total, two-panel layout
- Panel A: horizontal bar chart, sorted descending by count
- Panel B: lollipop or horizontal bar chart with compliance rate (all 100%)
- Add vertical line at x=100% in Panel B
- Serif font, 10pt labels, 12pt panel titles
- Figure caption: "Knowledge extraction quality. (a) Distribution of extracted entities across P-M-A ontology types (121 chunks, 3,242 total entities). (b) Chain rule compliance for five critical P-M-A integrity constraints."

## Key Numbers to Display
- Total chunks: 121
- Total entities: 3,242
- Entity type coverage: 100% (15/15 types)
- Chain compliance: 100% (5/5 rules)
- Deduplication rate: 10.9%
- Orphan rate: 2.09%

## Key Message
The extraction pipeline achieves complete coverage of all 15 ontology-defined entity types and 100% compliance with all P-M-A chain integrity constraints, demonstrating that the LLM extraction prompts faithfully operationalize the hierarchical ontology schema.
