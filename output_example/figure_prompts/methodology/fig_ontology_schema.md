# Figure Prompt: Ontology Entity-Relationship Diagram

**Figure Reference:** Figure 5 in methodology.md
**Output Path:** `output/figures/fig5_ontology_schema.png`
**Style:** Publication-quality ER diagram, AEI journal format

## Description

A formal entity-relationship diagram of the P-M-A ontology showing all 15 entity types, their layer assignments, key attributes, and the 15 relationship types with cardinality indicators. The diagram emphasizes the three-layer hierarchical structure and cross-layer connectivity.

## Layout

Three horizontal layers (top to bottom = Policy → Measure → Action):

### Layer 1: Policy Layer (top, Blue background band)
Entities (rectangles):
  1. PolicyDocument
     Attributes: title, jurisdiction, issue_date, doc_type
  2. PolicyClause
     Attributes: clause_id, clause_text, mandate_type, enforcement_level
  3. TechnicalStandard
     Attributes: standard_code, version, issuing_body

Internal relationships:
  PolicyDocument --[CONTAINS 1:N]--> PolicyClause (solid line with "1:N" label)

### Layer 2: Measure Layer (middle, Orange background band)
Entities (rectangles):
  4. GovernanceMeasure (central hub, larger box)
     Attributes: name, measure_type, priority, description

Cross-layer relationships (from Layer 1):
  PolicyClause --[MANDATES N:M]--> GovernanceMeasure (thick arrow, blue-to-orange)

Taxonomy linkages:
  GovernanceMeasure --[BELONGS_TO_PHASE]--> GovernancePhase (taxonomy, grey diamond)
  GovernanceMeasure --[HAS_CATEGORY]--> MeasureCategory (taxonomy, grey diamond)
  GovernanceMeasure --[APPLIES_TO_BUILDING]--> BuildingType (taxonomy, grey diamond)

Taxonomy entities (light grey diamonds):
  - GovernancePhase (4): Prevention | Preparedness | Response | Recovery
  - MeasureCategory (8): Risk Assessment | Building Seismic | Emergency Planning | Resource Supply | Evacuation | Rescue Medical | Information | Recovery
  - BuildingType (6): Old Residential | Modern Highrise | Public Facility | Commercial | Industrial | Historical

### Layer 3: Action Layer (bottom, Green background band)
Entities (rectangles):
  5. CommunityAction (central hub, larger box)
     Attributes: name, difficulty_level, estimated_duration, description
  6. ExecutionStep
     Attributes: description, step_order, step_type
  7. ResourceRequirement
     Attributes: resource_name, quantity, resource_type, unit
  8. CommunityOrganization
     Attributes: name, org_type, admin_level

Cross-layer relationships (from Layer 2):
  GovernanceMeasure --[OPERATIONALIZED_BY 1:N]--> CommunityAction (thick arrow, orange-to-green)

Internal Layer 3 relationships:
  CommunityAction --[HAS_STEP 1:N]--> ExecutionStep
  CommunityAction --[REQUIRES_RESOURCE 1:N]--> ResourceRequirement
  CommunityAction --[PERFORMED_BY N:M]--> CommunityOrganization
  CommunityAction --[TARGETS_POPULATION N:M]--> PopulationGroup (taxonomy)

Taxonomy:
  - PopulationGroup (5): Elderly | Children | Disabled | Pregnant | General

### Supporting Entities (bottom-right, Grey background)
  9. CaseStudy (earthquake event case studies)
     Attributes: earthquake_name, magnitude, location, date
  10. DocumentSource (provenance metadata)
     Attributes: title, source_type, url

Supporting relationships:
  CommunityAction --[DEMONSTRATED_IN N:M]--> CaseStudy
  All entities --[DOCUMENTED_IN N:1]--> DocumentSource

### Inter-layer Utility Relationships
  CommunityOrganization --[COORDINATES_WITH N:M]--> CommunityOrganization
  GovernanceMeasure --[DEPENDS_ON N:M]--> GovernanceMeasure

## Edge Annotation Style
- MANDATES: Blue dashed arrow, label: "242 instances"
- OPERATIONALIZED_BY: Orange solid arrow, label: "509 instances"
- HAS_STEP: Green solid arrow, label: "429 instances"
- PERFORMED_BY: Dark green arrow, label: "614 instances"
- BELONGS_TO_PHASE: Orange → grey, label: "643 instances"
- DOCUMENTED_IN: Thin grey arrow, label: "997 instances"

## Legend Box (bottom left)
  ■ Policy Layer (Blue)
  ■ Measure Layer (Orange)
  ■ Action Layer (Green)
  ◆ Taxonomy Node (Grey diamond)
  □ Supporting Entity (Grey)
  → Mandatory relationship
  ⇢ Optional relationship
  1:N / N:M Cardinality labels

## Visual Style
- Entity boxes: Rounded rectangles
- Attribute text: 8pt inside box
- Layer bands: Light pastel background colors
- Relationship arrows: Color-coded by source layer
- Cardinality notation: Crow's foot or text label (1:N, N:M)
- Font: 9pt Helvetica
- Dimensions: 180mm × 140mm (AEI figure)
