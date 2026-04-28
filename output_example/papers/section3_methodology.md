## 3. Methodology

### 3.1 System Overview

This study proposes a Graph RAG-enhanced decision support system for community earthquake governance, grounded in a three-layer hierarchical knowledge graph that encodes the Policy–Measure–Action (P-M-A) ontological structure of China's earthquake governance framework. The system is designed to address the information fragmentation inherent in earthquake preparedness, where policy mandates, technical governance measures, and community-level actions are distributed across hundreds of documents from heterogeneous sources. By integrating structural graph traversal with semantic vector retrieval, the proposed system enables multi-hop reasoning across governance layers — retrieving not merely topically relevant text passages but structured, evidence-grounded response chains that trace the causal path from national policy to actionable community procedures.

The overall pipeline follows five sequential phases: (1) multi-source data collection and preprocessing, (2) LLM-based entity and relation extraction guided by a domain ontology, (3) knowledge graph construction and deduplication, (4) hybrid Graph RAG retrieval combining graph traversal and dense vector search, and (5) an interactive Streamlit chatbot interface for community governance practitioners. The result is a knowledge-grounded Q&A system capable of answering governance queries with structured, policy-traceable responses.

[Figure 1: System Architecture] → `output/figure_prompts/methodology/fig_system_architecture.md`

#### 3.1.1 Technology Stack

The technology stack was selected to balance performance, transparency, and deployment flexibility. Neo4j was selected as the graph database backend to enable native Cypher querying, which provides an auditable chain-of-thought for each retrieval operation — a critical requirement for governance decision support where users need to verify the reasoning behind recommendations. OpenAI's GPT-5-mini (accessed through a proxy endpoint) was selected for both entity extraction and response generation due to its strong multilingual Chinese performance and structured JSON output capability. FAISS provides efficient inner-product similarity search with cosine normalization for the vector retrieval component.

**Table 1.** Technology stack components, versions, and design justification.

| Component | Technology | Version | Justification |
|-----------|-----------|---------|---------------|
| Knowledge Graph Backend | Neo4j Graph Database | 5.x | Native Cypher querying; visual graph exploration; transparent reasoning chains |
| Graph Prototyping | NetworkX MultiDiGraph | 3.x | Intermediate graph construction and serialization before Neo4j export |
| LLM (Extraction + Generation) | OpenAI GPT-5-mini (proxy) | API | Strong Chinese NLP; structured JSON output; configurable via config.yaml |
| LLM (Query Understanding) | OpenAI GPT-5-mini (proxy) | API | Semantic query parsing and retrieval planning |
| Embedding Model | OpenAI text-embedding-3-small | API | 1536-dimensional dense embeddings; strong cross-lingual semantic alignment |
| Vector Store | FAISS IndexFlatIP | 1.7.x | Exact cosine search appropriate for 112-chunk corpus; no quantization loss |
| Orchestration | Python 3.13 + PyYAML | — | Config-driven pipeline; all parameters in config.yaml, no hardcoded values |
| Chatbot Interface | Streamlit | 1.x | Rapid prototyping; real-time RAG integration; session state management |
| Data Format | JSON-LD / JSONL | — | UTF-8 encoded; ontology-tagged; streaming-compatible for large corpora |

---

### 3.2 Ontology Design

The P-M-A ontology was designed using a competency-question-driven methodology, wherein the schema was iteratively refined against 15 governance competency questions (CQs) derived from the four phases of China's earthquake governance cycle: prevention, preparedness, response, and recovery. This approach, consistent with established knowledge engineering practices (Gruber, 1993; Noy & McGuinness, 2001), ensures that the ontology is not merely a conceptual taxonomy but a query-enabling schema that directly supports the retrieval templates required by the Graph RAG layer.

The ontology distinguishes three governance layers. The Policy Layer encodes normative instruments — national laws, provincial regulations, emergency plans, technical standards, and specific policy clauses — that establish legal authority for earthquake governance activities. The Measure Layer captures governance measures as intermediate constructs that translate policy mandates into observable governance programs, categorized by measure type and linked to governance phases. The Action Layer represents the most granular level: concrete community actions, execution steps, resource requirements, and responsible organizations.

Cross-layer relationships are the ontology's defining architectural feature. The MANDATES relationship links PolicyClause nodes to GovernanceMeasure nodes, while the OPERATIONALIZED_BY relationship connects GovernanceMeasure to CommunityAction, establishing the P-M-A traversal backbone. These relationships enable the Graph RAG system to trace complete evidence paths from policy citation to executable community procedure in a single multi-hop query.

**Table 2.** Entity types in the P-M-A domain ontology (derived from ontology03.md).

| Entity Type | Layer | Description | Key Properties | Count in KG |
|-------------|-------|-------------|----------------|-------------|
| PolicyDocument | Policy | National laws, regulations, emergency plans | title, jurisdiction, issue_date | 22 |
| PolicyClause | Policy | Specific enforceable clauses within policy documents | clause_id, clause_text, mandate_type | 189 |
| TechnicalStandard | Policy | Engineering codes and governance guidelines | standard_code, version | 8 |
| GovernanceMeasure | Measure | Governance programs bridging policy and action | name, measure_type, priority | 448 |
| CommunityAction | Action | Concrete community-executable activities | name, difficulty_level, estimated_duration | 452 |
| ExecutionStep | Action | Step-by-step sub-procedures of actions | description, step_order | 409 |
| ResourceRequirement | Action | Material/personnel inputs for actions | resource_name, quantity, resource_type | 241 |
| CommunityOrganization | Action | Responsible executing entities | name, org_type | 205 |
| GovernancePhase | Taxonomy | Four-phase governance cycle taxonomy | name, name_en | 4 |
| MeasureCategory | Taxonomy | Eight functional categories of measures | name | 8 |
| BuildingType | Taxonomy | Six building structural/usage categories | name | 6 |
| PopulationGroup | Taxonomy | Five vulnerable population classifications | name | 5 |
| EarthquakeScenario | Taxonomy | Four earthquake scenario contexts | name | 4 |
| CaseStudy | Supporting | Earthquake event case studies | earthquake_name, magnitude, location | 37 |
| DocumentSource | Supporting | Source document metadata | title, source_type | 118 |

**Table 3.** Primary relationship types in the P-M-A ontology.

| Relationship | Source → Target | Semantic Meaning | Cardinality | Count in KG |
|-------------|----------------|------------------|-------------|-------------|
| MANDATES | PolicyClause → GovernanceMeasure | Policy clause authorizes a governance measure | 1:N | 242 |
| OPERATIONALIZED_BY | GovernanceMeasure → CommunityAction | Measure is operationalized through community actions | 1:N | 509 |
| HAS_STEP | CommunityAction → ExecutionStep | Action comprises ordered execution steps | 1:N | 429 |
| REQUIRES_RESOURCE | CommunityAction → ResourceRequirement | Action requires specific resources | 1:N | 319 |
| PERFORMED_BY | CommunityAction → CommunityOrganization | Action is performed by a responsible organization | N:M | 614 |
| BELONGS_TO_PHASE | GovernanceMeasure → GovernancePhase | Measure belongs to a governance phase | N:1 | 643 |
| HAS_CATEGORY | GovernanceMeasure → MeasureCategory | Measure classified by functional category | N:1 | 452 |
| DOCUMENTED_IN | Entity → DocumentSource | Entity provenance traced to source document | N:1 | 997 |
| DEMONSTRATED_IN | CommunityAction → CaseStudy | Action evidenced in earthquake case study | N:M | 110 |
| CONTAINS | PolicyDocument → PolicyClause | Document contains policy clause | 1:N | 194 |
| TARGETS_POPULATION | CommunityAction → PopulationGroup | Action targets specific population group | N:M | 207 |
| APPLIES_TO_BUILDING | GovernanceMeasure → BuildingType | Measure applicable to specific building type | N:M | 28 |
| COORDINATES_WITH | CommunityOrganization → CommunityOrganization | Inter-organizational coordination link | N:M | 92 |
| DEPENDS_ON | GovernanceMeasure → GovernanceMeasure | Sequential or conditional dependency | N:M | 9 |
| REFERENCES | Entity → Entity | Generic cross-reference link | N:M | 3 |

---

### 3.3 Data Collection and Preprocessing

The data collection strategy targeted four source types aligned with the P-M-A ontology layers: policy documents (Policy Layer), technical standards and governance guidelines (Measure Layer), earthquake case reports (Action Layer supporting evidence), and academic papers (cross-layer knowledge). This multi-source approach was motivated by the insight that no single source type adequately covers all three governance layers: policy documents provide the normative mandate but rarely specify community-level procedures, while case reports contain rich action-level evidence but lack explicit policy references.

A total of 113 documents were collected and formatted into ontology-tagged JSON structures, covering all four governance phases and all three P-M-A layers. The formatted documents were then subjected to sentence-boundary-aware text chunking (chunk size: 2,000 characters, overlap: 200 characters), yielding 112 processable text chunks — a corpus size appropriate for a research prototype demonstrating the Graph RAG approach on a domain-specific corpus.

**Table 4.** Data source summary showing coverage by ontology layer and governance phase.

| Source Type | Count | Format | Primary Ontology Layer | Governance Phases Covered |
|-------------|-------|--------|----------------------|--------------------------|
| Policy Documents | 18 | JSON | Policy | Prevention, Preparedness, Response, Recovery |
| Technical Standards | 8 | JSON | Policy / Measure | Prevention, Preparedness |
| Governance Guidelines | 6 | JSON | Measure / Action | All four phases |
| Academic Papers (English) | 30 | JSON | Measure / Action | All four phases |
| Academic Papers (Chinese) | 20 | JSON | Measure / Action | All four phases |
| Earthquake Case Reports | 8 | JSON | Action (Supporting) | Response, Recovery |
| News Articles | 23 | JSON | Action (Supporting) | All four phases |
| **Total** | **113** | **JSON** | **All three layers** | **All four phases** |

---

### 3.4 Knowledge Extraction

LLM-based extraction was selected over rule-based approaches for two reasons. First, the P-M-A ontology requires extracting complex relational structures (e.g., a PolicyClause mandating a specific GovernanceMeasure, which is operationalized through multiple CommunityActions with their execution steps and resource requirements) — a task that exceeds the capability of pattern-matching rules. Second, the multilingual, domain-specific nature of the corpus (mixing legal Chinese regulatory text, technical engineering standards, and community governance narratives) benefits from the semantic understanding provided by large language models.

#### 3.4.1 Text Preprocessing

Source documents were chunked using a sentence-boundary-aware algorithm with parameters chunk_size=2,000 characters and chunk_overlap=200 characters. These parameters were selected to balance extraction completeness (sufficiently large chunks to capture multi-sentence relational structures) against LLM context constraints and API cost efficiency. Each chunk was tagged with document metadata including source_type, ontology_layer, governance_phases, and doc_id for downstream provenance tracking. The preprocessing pipeline produced 112 valid text chunks from 113 source documents, stored as JSONL at `output/subagent2_kg_graphrag/kg/chunks.jsonl`.

#### 3.4.2 LLM-Based Entity and Relationship Extraction

The extraction prompt was generated programmatically from ontology03.md rather than manually authored, ensuring complete coverage of all 15 entity types and 15 relationship types without human omission error. The prompt instructs the LLM to output a structured JSON array of entities and relationships, with entity types constrained to the ontology schema, attribute fields mapped to ontology-specified properties, and relationship types restricted to ontology-defined predicates. GPT-5-mini was selected for extraction with temperature=0.0 to maximize determinism, and max_tokens=400,000 to accommodate the full ontology schema in the system context.

The extraction was executed in batch mode (batch_size=5 documents per LLM call) with max_retries=3 for API fault tolerance. A total of 121 extraction results were collected from 112 chunks, with some chunks producing multiple extraction passes. The extraction prompt itself is preserved verbatim at `output/subagent2_kg_graphrag/kg/extraction_prompt_used.txt` to support multi-LLM comparison experiments in the evaluation phase.

#### 3.4.3 Chain Rule Validation

Following extraction, a validation step enforced the P-M-A chain integrity constraints derived from ontology03.md. The key chain rule requires that every GovernanceMeasure must be connected to at least one node through BELONGS_TO_PHASE, HAS_CATEGORY, or OPERATIONALIZED_BY relationships, and that every CommunityAction must be reachable from at least one GovernanceMeasure via the OPERATIONALIZED_BY path. Entities failing these chain integrity checks were classified as orphan nodes and flagged (though retained in the graph for completeness). The validation identified 45 orphan nodes (2.09% of total nodes), which is below the 5% quality threshold specified in the project requirements.

---

### 3.5 Knowledge Graph Construction

The knowledge graph was constructed through a 9-step pipeline implemented in `scripts/kg_construction/build_graph.py`. The pipeline follows an initialization-extraction-construction-linking architecture, proceeding from schema initialization through taxonomy seeding, text chunking, LLM extraction, MERGE-based deduplication, structured data import, semantic linking, and finally vector store construction.

[Figure 2: KG Construction Pipeline] → `output/figure_prompts/methodology/fig_kg_pipeline.md`

#### 3.5.1 Pipeline Implementation

The initialization phase (Steps 1–3) establishes the graph schema by creating taxonomy nodes for all predefined categories (GovernancePhase: 4 nodes, MeasureCategory: 8 nodes, BuildingType: 6 nodes, PopulationGroup: 5 nodes, EarthquakeScenario: 4 nodes) using the taxonomy_initializer.py module. This ensures that taxonomy nodes exist before entity extraction begins, enabling immediate linkage of extracted entities to their categorical anchors.

The extraction phase (Steps 4–5) processed 112 text chunks through the LLM extraction pipeline, yielding extraction results for all chunks. The graph construction phase (Step 6) applied MERGE semantics to all node and edge insertions, producing 2,182 CREATE operations for new entities and 266 MERGE operations for deduplicated entities (instances where multiple extraction passes yielded the same entity). The structured data import (Step 7) ingested paper metadata and case study entities from CSV files. The semantic linking step (Step 8) created cross-layer MANDATES and OPERATIONALIZED_BY relationships through an LLM-assisted linking procedure, contributing 242 policy-measure links and 509 measure-action links.

#### 3.5.2 Entity Deduplication Strategy

Entity deduplication employed deterministic ID generation using MD5 hashing of the concatenated entity_type and normalized entity_name strings. This approach, consistent with the idempotent MERGE pattern (analogous to Neo4j's MERGE clause in the NetworkX implementation), ensures that re-running the extraction pipeline with the same data produces an identical graph. The deduplication process resulted in 266 MERGE operations, reducing the naive extraction entity count and ensuring that entities referenced by multiple documents are represented as single nodes with merged provenance information (source_docs field concatenated with pipe delimiters).

#### 3.5.3 Semantic Linking

The semantic linking step used LLM-assisted resolution to create cross-layer relationships between entities identified in different source documents. This step is critical for establishing the P-M-A traversal paths that define the system's query architecture. Specifically, the linker identified 242 MANDATES relationships connecting PolicyClause nodes to GovernanceMeasure nodes, and confirmed 509 OPERATIONALIZED_BY relationships between GovernanceMeasures and CommunityActions. These cross-layer links represent the system's most valuable structural information, enabling the policy-tracing and phase-to-action retrieval templates that distinguish Graph RAG from flat vector retrieval.

---

### 3.6 Neo4j-Based Graph RAG Design

The Graph RAG system follows a six-stage pipeline architecture: (1) LLM-based query understanding, (2) Cypher query generation, (3) Neo4j graph traversal, (4) FAISS vector retrieval, (5) evidence fusion with Cypher chain-of-thought recording, and (6) LLM answer generation with confidence scoring. This architecture is implemented in `scripts/kg_construction/graph_rag_neo4j.py` and supports three retrieval modes: hybrid (graph + vector), graph_only, and vector_only.

[Figure 3: Neo4j Graph RAG Architecture] → `output/figure_prompts/methodology/fig_retrieval_architecture.md`

#### 3.6.1 Stage 1: LLM-Based Query Understanding

Unlike keyword-based query classification used in conventional RAG systems, the proposed approach employs GPT-5-mini to semantically parse each user query into a structured retrieval plan. The LLM receives the query and outputs a JSON object specifying:

- **intent**: the query type (action_seeking, policy_tracing, scenario_based, organization_query, or general)
- **governance_phases**: which of the four phases (prevention, preparedness, response, recovery) are relevant
- **target_layers**: which P-M-A layers to search (Policy, Measure, Action)
- **traversal_direction**: top_down (Policy→Action), bottom_up (Action→Policy), or bidirectional
- **key_entities**: domain concepts extracted from the query for Cypher matching
- **building_types** and **population_groups**: if mentioned

This semantic understanding enables adaptive retrieval — the system generates different Cypher query sequences depending on the query's intent and target layers, rather than applying a fixed template to every query.

#### 3.6.2 Stage 2–3: Cypher Query Generation and Neo4j Execution

Based on the query understanding output, the system generates and executes a sequence of Cypher queries against the Neo4j database. Each query and its results are recorded in a CypherChain object, forming an auditable reasoning trace. The system employs the following traversal strategies:

**Downward traversal (Measure→Action)**: For action-seeking queries, the system first identifies relevant GovernanceMeasure nodes by matching key_entities against node properties, then traverses OPERATIONALIZED_BY relationships to CommunityAction nodes, collecting HAS_STEP, PERFORMED_BY, and REQUIRES_RESOURCE information:

```cypher
MATCH (m:GovernanceMeasure)-[:BELONGS_TO_PHASE]->(ph:GovernancePhase)
WHERE m.name CONTAINS $keyword AND ph.name IN $target_phases
OPTIONAL MATCH (m)-[:HAS_CATEGORY]->(cat:MeasureCategory)
RETURN m.entity_id, m.name, m.description, m.priority, ph.name, cat.name
ORDER BY m.priority DESC LIMIT 10
```

```cypher
MATCH (m:GovernanceMeasure)-[:OPERATIONALIZED_BY]->(a:CommunityAction)
WHERE m.entity_id IN $measure_ids
OPTIONAL MATCH (a)-[:HAS_STEP]->(s:ExecutionStep)
OPTIONAL MATCH (a)-[:PERFORMED_BY]->(org:CommunityOrganization)
OPTIONAL MATCH (a)-[:REQUIRES_RESOURCE]->(r:ResourceRequirement)
RETURN m.name, a.name, a.description,
       collect(DISTINCT s.description) AS steps,
       collect(DISTINCT org.name) AS performers,
       collect(DISTINCT r.resource_name) AS resources
```

**Upward traversal (Measure→Policy)**: For policy-tracing queries, the system traverses MANDATES relationships from GovernanceMeasure to PolicyClause and CONTAINS relationships to PolicyDocument:

```cypher
MATCH (pc:PolicyClause)-[:MANDATES]->(m:GovernanceMeasure)
WHERE m.entity_id IN $measure_ids
OPTIONAL MATCH (pd:PolicyDocument)-[:CONTAINS]->(pc)
RETURN pc.clause_text, pc.clause_id, pd.title, pd.document_type
```

**Specialized traversals**: Additional Cypher queries target building-specific measures (APPLIES_TO_BUILDING), population-specific actions (TARGETS_POPULATION), and historical case evidence (DEMONSTRATED_IN).

#### 3.6.3 Stage 4: Vector Retrieval

The vector store was constructed from 112 text chunks using OpenAI's text-embedding-3-small model (1,536-dimensional embeddings), stored in a FAISS IndexFlatIP index with cosine normalization. At query time, the user question is embedded with the same model, and the top-5 most similar chunks are retrieved by inner product similarity. Vector retrieval operates independently from graph traversal, providing complementary semantic evidence that may contain relevant information not explicitly encoded as graph entities.

#### 3.6.4 Stage 5: Evidence Fusion and Cypher Chain-of-Thought

The evidence fusion module combines graph-retrieved evidence and vector-retrieved text chunks into a structured context for LLM generation. Critically, the complete Cypher query chain is included in the context, enabling the generation LLM to understand not only what evidence was retrieved but how it was retrieved. The context is organized into labeled sections:

- **Cypher Query Chain**: each step with its Cypher query text, result count, and execution time
- **Policy Layer evidence**: retrieved PolicyDocument → PolicyClause → mandate relationships
- **Measure→Action evidence**: GovernanceMeasure → CommunityAction chains with steps and performers
- **Specialized evidence**: building-specific, population-specific, and historical case evidence
- **Vector text contexts**: semantically similar text passages with similarity scores

#### 3.6.5 Stage 6: LLM Generation with Confidence Scoring

The generation LLM (GPT-5-mini) receives the fused evidence context and produces a structured Chinese response organized into four sections: 【政策依据】(Policy Basis), 【治理措施】(Governance Measures), 【社区行动】(Community Actions), and 【执行步骤】(Execution Steps). Each claim in the response is required to cite its evidence source.

#### 3.6.6 Chatbot Interface

The Streamlit-based chatbot interface was designed to demonstrate the full Graph RAG pipeline in an interactive format accessible to community governance practitioners without technical backgrounds. The design follows a three-panel layout: a left sidebar displaying real-time knowledge graph statistics (node counts, edge counts, entity type breakdown, and a P-M-A layer progress visualization), a main chat panel with conversation history and structured response display, and an expandable evidence panel showing the raw graph traversal paths and vector chunk sources.

The interface supports three retrieval modes (hybrid, graph_only, vector_only) selectable via a sidebar dropdown, enabling comparison of response quality across modes. A phase filter allows users to restrict queries to specific governance phases (prevention, preparedness, response, recovery). A set of five pre-configured example questions provides immediate demonstration capability without requiring user knowledge of the domain.

Each chatbot response is automatically augmented with: (a) a confidence score displayed with color coding (green >70%, orange 40–70%, red <40%), (b) graph path count and vector chunk count, (c) response latency in seconds, and (d) an expandable evidence panel with three tabs showing graph paths, text sources, and query classification results. This structured presentation follows the evidence transparency principles advocated in the RAG evaluation literature (Es et al., 2023; Gao et al., 2023).

[Figure 4: Chatbot Interface] → `output/figure_prompts/methodology/fig_chatbot_interface.md`

[Figure 5: P-M-A Ontology Schema] → `output/figure_prompts/methodology/fig_ontology_schema.md`

---

### 3.7 Evaluation Metrics

The system's retrieval and generation quality is assessed using the following metrics:

**Confidence Score** — A P-M-A layer coverage metric computed as follows: for each query response, the system checks which ontology layers are represented in the retrieved evidence (Policy, Measure, Action, Evidence/Case). The confidence score is computed as:

$$\text{Confidence} = \min(0.95,\ \text{base}(n_{\text{layers}}) + \min(0.15,\ 0.02 \times n_{\text{evidence}}))$$

where $\text{base}(n)$ equals 0.80 for $n \geq 3$ layers, 0.55 for $n = 2$, 0.35 for $n = 1$, and 0.10 for $n = 0$. This metric measures structural completeness of evidence rather than factual accuracy — a high confidence indicates that the response is grounded in multiple P-M-A layers, while a low confidence signals sparse evidence coverage.

**Evidence Count** — The number of structured evidence items retrieved via Cypher queries. Each Cypher query result record (e.g., a Measure→Action chain, a PolicyClause→Measure link) counts as one evidence item. Vector-only mode produces zero evidence items because vector retrieval does not extract structured graph evidence.

**Text Context Count** — The number of text passages retrieved via FAISS vector similarity search. Fixed at top_k=5 for hybrid and vector_only modes, and 0 for graph_only mode.

**Cypher Steps** — The number of Cypher queries executed during a single retrieval operation. Each step corresponds to a traversal operation (e.g., finding measures by phase, traversing to actions, tracing policy basis). More steps indicate deeper multi-hop reasoning.

**Latency** — Wall-clock execution time in seconds from query submission to answer generation, measured via Python's `time.time()`. Latency includes LLM query understanding (~3–5s), Neo4j Cypher execution (~0.2–1s per query), FAISS vector search (~0.1s), and LLM answer generation (~20–40s). The LLM API call dominates total latency.
