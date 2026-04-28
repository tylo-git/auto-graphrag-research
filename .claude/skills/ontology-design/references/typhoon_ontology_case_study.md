# Reference Case: Typhoon Cascading Disaster Ontology

> Source: <EXTERNAL_REF>\graphbuilder_schema.md
> Domain: Typhoon Cascading Disaster Management in Hong Kong
> Purpose: Demonstrates a complete ontology design for Graph RAG in disaster governance

---

## 1. Design Pattern Summary

This ontology serves a Graph RAG system for typhoon disaster decision support. Key design patterns:

- **Three-layer entity architecture**: Domain events → Taxonomy classification → Response measures
- **Dual data source integration**: Official reports (PDF) + Academic literature (CSV)
- **Chain-rule constraints**: Mandatory causal links enforced at extraction time
- **LLM-based semantic linkage**: Measures linked to hazard concepts via LLM matching
- **Full provenance**: Every measure traces back to paper DOI, author, journal

---

## 2. Entity Design (12 Node Types in 3 Categories)

### Category A: Disaster Chain Entities (9 types)

| Entity | Description | Key Properties |
|--------|-------------|----------------|
| `Typhoon` | Main triggering event | name, event_time, typhoon_grade, max_wind_speed, landfall_location |
| `Hazard` | Primary hazards from typhoon | hazard_type, hazard_concept, intensity |
| `SecondaryHazard` | Hazards triggered by primary hazards | hazard_type, hazard_concept, triggered_by_hazard |
| `Impact` | Direct impacts on infrastructure/people | impact_type, affected_target, severity |
| `CascadingImpact` | Secondary effects from impacts | impact_type, triggered_by_impact |
| `Location` | Geographic locations | name, location_type, coordinates |
| `Infrastructure` | Affected infrastructure | name, infrastructure_type, owner_organization |
| `Sector` | Economic/social sectors | name, sector_type |
| `Organization` | Response organizations | name, org_type, role |

### Category B: Taxonomy Entities (2 types)

| Entity | Count | Purpose |
|--------|-------|---------|
| `HazardConcept` | 5 fixed | Predefined hazard classification |
| `MeasureCategory` | 7 fixed | Predefined response measure classification |

### Category C: Measure Entities (2 types)

| Entity | Description | Key Properties |
|--------|-------------|----------------|
| `ResponseMeasure` | Measures from literature | name, measure_text, paper_doi, paper_title, journal_name, author_institution, publication_date |
| `DocumentSource` | Source metadata | title, file_path, document_type |

---

## 3. Taxonomy Design

### Hazard Concepts (5 Categories)

| # | Category | Examples |
|---|----------|----------|
| 1 | Flooding & Inundation | Floods, storm surge, waterlogging |
| 2 | Structural/Physical Failure | Building collapse, bridge damage |
| 3 | Geotechnical Hazard | Landslide, debris flow, ground subsidence |
| 4 | Lifeline Disruption | Power outage, traffic paralysis, water supply cut |
| 5 | Social/Health Crisis | Epidemic, public health crisis |

### Measure Categories (7 Categories)

| # | Category |
|---|----------|
| 1 | Detection and Early Warning |
| 2 | Engineering Protection |
| 3 | Emergency Response |
| 4 | Post-Disaster Recovery and Reconstruction |
| 5 | Policy and Management |
| 6 | Digital Technology and Information Dissemination |
| 7 | Other Measures |

---

## 4. Relationship Design (13 Types)

| Relationship | Source → Target | Purpose |
|-------------|-----------------|---------|
| `CAUSES_HAZARD` | Typhoon → Hazard | Causal: typhoon causes hazard |
| `TRIGGERS_SECONDARY_HAZARD` | Hazard → SecondaryHazard | Causal: chain propagation |
| `LEADS_TO_IMPACT` | Hazard/SecondaryHazard → Impact | Consequence |
| `TRIGGERS_CASCADING_IMPACT` | Impact → CascadingImpact | Chain propagation |
| `AFFECTS_LOCATION` | Event → Location | Spatial |
| `AFFECTS_SECTOR` | Impact → Sector | Domain |
| `AFFECTS_INFRASTRUCTURE` | Impact → Infrastructure | Domain |
| `BELONGS_TO` | Hazard → HazardConcept | Classification |
| `HAS_MEASURE` | MeasureCategory → ResponseMeasure | Taxonomy |
| `MITIGATES` | ResponseMeasure → HazardConcept | **Core linkage**: measure ↔ hazard |
| `MANAGED_BY` | Infrastructure → Organization | Governance |
| `RESPONDS_TO` | Organization → Event | Governance |
| `DOCUMENTED_IN` | Entity → DocumentSource | Provenance |

---

## 5. Chain Structure

```
Typhoon ─[CAUSES_HAZARD]─▶ Hazard ─[BELONGS_TO]─▶ HazardConcept
                              │                         ▲
                              ├─[TRIGGERS_SECONDARY]─▶ SecondaryHazard─[BELONGS_TO]─┘
                              │
                              └─[LEADS_TO_IMPACT]─▶ Impact ─[TRIGGERS_CASCADING]─▶ CascadingImpact

MeasureCategory ─[HAS_MEASURE]─▶ ResponseMeasure ─[MITIGATES]─▶ HazardConcept
```

---

## 6. Constraint Rules

| Rule | Entity | Constraint |
|------|--------|-----------|
| Chain integrity | SecondaryHazard | MUST have triggering Hazard via `triggered_by_hazard` |
| Chain integrity | CascadingImpact | MUST have triggering Impact via `triggered_by_impact` |
| Uniqueness | All major types | Unique `id` property |
| Taxonomy | HazardConcept | Fixed 5 categories, unique `name` |
| Taxonomy | MeasureCategory | Fixed 7 categories, unique `name` |

---

## 7. Design Lessons for New Projects

1. **Separate event data from solution data**: Disaster events (from reports) and response measures (from papers) are modeled independently, then linked semantically
2. **Use fixed taxonomy nodes**: Predefined categories act as stable anchors connecting dynamic data
3. **Enforce chain rules**: Mandatory causal chains prevent orphan entities and ensure logical integrity
4. **Provenance first**: Every measure carries full paper metadata (DOI, journal, date) for academic traceability
5. **LLM as linker**: Use LLM semantic matching to connect measures ↔ hazard concepts rather than manual mapping
6. **Dual retrieval**: Graph queries for structured paths + vector store for semantic text search = hybrid RAG
