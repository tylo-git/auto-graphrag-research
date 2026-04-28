# Figure Prompt: KG Construction Pipeline

**Figure Reference:** Figure 2 in methodology.md
**Output Path:** `output/figures/fig2_kg_pipeline.png`
**Style:** Publication-quality, numbered step flowchart, AEI journal format

## Description

A 9-step knowledge graph construction pipeline diagram showing the sequential build process from schema initialization to vector store construction, with actual execution statistics annotated on key steps.

## Layout

Vertical top-to-bottom flow with 9 numbered step boxes, grouped into 4 phases:

### Phase Group 1: Initialization (Steps 1–3, Blue background)
Step 1: "Schema Initialization"
  - Create graph structure (NetworkX MultiDiGraph)
  - Define entity type labels and relationship types
  - Configure MERGE-based deduplication
  - Result: Empty typed graph

Step 2: "Taxonomy Init — Category A"
  - Create GovernancePhase nodes (4): Prevention, Preparedness, Response, Recovery
  - Create MeasureCategory nodes (8): Risk Assessment, Building Seismic, Emergency Planning...
  - Create BuildingType nodes (6), PopulationGroup nodes (5)

Step 3: "Taxonomy Init — Category B"
  - Create EarthquakeScenario nodes (4)
  - Create DocumentSource scaffolding
  - Result: 27 taxonomy nodes seeded

### Phase Group 2: Extraction (Steps 4–5, Orange background)
Step 4: "Data Ingestion & Chunking"
  - Load 113 documents from output/subagent1_data_collection/
  - Sentence-boundary-aware chunking: size=2000 chars, overlap=200
  - Result: 112 text chunks → chunks.jsonl
  - Annotation: "112 chunks, 143 KB"

Step 5: "LLM Entity & Relation Extraction"
  - GPT-5-mini, temperature=0.0, batch_size=5
  - Domain-specific prompt from ontology03.md
  - JSON output: entities[] + relationships[]
  - Retry: max_retries=3, exponential backoff
  - Result: 121 extraction results
  - Annotation: "100% success rate"

### Phase Group 3: Construction (Steps 6–8, Green background)
Step 6: "Graph Construction (MERGE + Dedup)"
  - Deterministic IDs: MD5(entity_type + name)
  - MERGE semantics: 2,182 CREATE + 266 MERGE
  - Link entities to taxonomy nodes
  - Provenance: source_docs field on every node
  - Result: 2,156 nodes, 4,848 edges

Step 7: "Structured Data Import"
  - Import CaseStudy entities from earthquake case reports
  - Import PolicyDocument metadata from CSV
  - Import paper metadata (DOI, journal, authors)
  - Link to taxonomy categories
  - Annotation: "37 case studies, 22 policy docs"

Step 8: "Semantic Cross-Layer Linking"
  - LLM-assisted: link GovernanceMeasure → PolicyClause (MANDATES, 242)
  - LLM-assisted: link GovernanceMeasure → CommunityAction (OPERATIONALIZED_BY, 509)
  - Batch processing
  - Annotation: "751 cross-layer links"

### Phase Group 4: Vector Store (Step 9, Purple background)
Step 9: "Vector Store Construction"
  - Embed 112 chunks: text-embedding-3-small (1536-dim)
  - FAISS IndexFlatIP with cosine normalization
  - Save: vector_store.pkl
  - Result: 112 vectors indexed
  - Annotation: "4.8 seconds build time"

## Quality Gate (between Steps 6 and 7)
Box: "Chain Rule Validation"
  - Check P-M-A connectivity constraints
  - Remove orphan entities: 45 found (2.09%)
  - Pass threshold: < 5% ✓

## Final Output Box
"Knowledge Graph: 2,156 nodes | 4,848 edges | 15 types | 2.09% orphan rate"

## Visual Style
- 4 phase color bands: Blue, Orange, Green, Purple
- Step numbers in filled circles (1-9)
- Actual result statistics in grey annotation boxes beside each step
- Quality gate in diamond shape with pass/fail indicators
- Font: 10pt Helvetica
- Dimensions: 80mm × 200mm (AEI column-width figure)
