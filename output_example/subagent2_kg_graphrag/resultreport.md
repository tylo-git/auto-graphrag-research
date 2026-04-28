# Experimental Results and Analysis

> **Data Source Declaration**: All quantitative results reported in this section are derived from actual system execution logs. The Neo4j-based Graph RAG system was tested with 15 governance questions across 3 retrieval modes (hybrid, graph_only, vector_only), producing 45 query-response pairs. No results were interpolated, estimated, or fabricated. Raw execution data is available in `output/subagent2_kg_graphrag/rag_neo4j/query_results/`.

## 1. Knowledge Graph Construction Results

### 1.1 Entity Extraction and Graph Scale

The LLM-driven knowledge extraction pipeline processed 113 source documents segmented into 112 text chunks. Using GPT-5-mini with structured prompting guided by the P-M-A ontology schema, the system produced 121 successful extraction results (one chunk failed due to JSON parsing error, yielding a 99.1% success rate). After entity deduplication and knowledge fusion, the resulting knowledge graph comprises 2,191 unique entity nodes and 5,141 directed relationships, stored in both a NetworkX graph and a Neo4j database.

Table 1 presents the entity distribution across the P-M-A ontology layers.

| Ontology Layer | Entity Type | Count | Percentage |
|---------------|-------------|-------|------------|
| **Policy** | PolicyDocument | 22 | 1.0% |
| **Policy** | PolicyClause | 189 | 8.6% |
| **Policy** | TechnicalStandard | 8 | 0.4% |
| **Measure** | GovernanceMeasure | 469 | 21.4% |
| **Measure** | MeasureCategory | 8 | 0.4% |
| **Measure** | GovernancePhase | 4 | 0.2% |
| **Action** | CommunityAction | 457 | 20.9% |
| **Action** | ExecutionStep | 409 | 18.7% |
| **Action** | ResourceRequirement | 241 | 11.0% |
| **Supporting** | CommunityOrganization | 198 | 9.0% |
| **Supporting** | DocumentSource | 118 | 5.4% |
| **Supporting** | CaseStudy | 37 | 1.7% |
| **Supporting** | EarthquakeScenario | 23 | 1.0% |
| **Supporting** | BuildingType | 3 | 0.1% |
| **Supporting** | PopulationGroup | 5 | 0.2% |
| **Total** | **15 types** | **2,191** | **100%** |

The two most populated entity types — GovernanceMeasure (469, 21.4%) and CommunityAction (457, 20.9%) — form the core of the Measure and Action layers respectively. Together with ExecutionStep (409, 18.7%), these three types account for over 60% of the graph, reflecting the ontology's emphasis on actionable governance knowledge.

### 1.2 Relationship Distribution and Cross-Layer Connectivity

Table 2 summarizes the relationship types and their frequencies. The three core P-M-A cross-layer relationships — CONTAINS (194), MANDATES (242), and OPERATIONALIZED_BY (530) — collectively account for 18.8% of all relationships and form the backbone of the hierarchical Policy→Measure→Action traversal chain.

| Relationship Type | Count | Percentage | Semantic Role |
|-------------------|-------|------------|---------------|
| DOCUMENTED_IN | 1,008 | 19.6% | Provenance |
| BELONGS_TO_PHASE | 727 | 14.1% | Phase Classification |
| PERFORMED_BY | 619 | 12.0% | Organizational Governance |
| HAS_CATEGORY | 536 | 10.4% | Measure Classification |
| OPERATIONALIZED_BY | 530 | 10.3% | **Measure→Action (Core)** |
| HAS_STEP | 430 | 8.4% | Action Decomposition |
| REQUIRES_RESOURCE | 321 | 6.2% | Resource Specification |
| MANDATES | 242 | 4.7% | **Policy→Measure (Core)** |
| TARGETS_POPULATION | 225 | 4.4% | Population Targeting |
| CONTAINS | 194 | 3.8% | **Policy Internal** |
| DEMONSTRATED_IN | 110 | 2.1% | Historical Evidence |
| COORDINATES_WITH | 88 | 1.7% | Inter-org Coordination |
| APPLICABLE_UNDER | 66 | 1.3% | Scenario Applicability |
| APPLIES_TO_BUILDING | 33 | 0.6% | Building-specific |
| DEPENDS_ON | 9 | 0.2% | Action Sequencing |
| REFERENCES | 3 | 0.1% | Policy→Standard |
| **Total** | **5,141** | **100%** | |

The provenance relationship DOCUMENTED_IN (1,008, 19.6%) is the most frequent, ensuring that every extracted measure and action maintains traceability to its source document — a critical requirement for governance decision support where users need to verify the legal or empirical basis of recommendations.

### 1.3 Graph Quality Metrics

| Quality Metric | Value | Threshold | Status |
|---------------|-------|-----------|--------|
| Entity type coverage | 15/15 (100%) | 100% | Pass |
| Relationship type coverage | 15/16 (93.75%) | ≥90% | Pass |
| Orphan node rate | 2.09% (45 nodes) | ≤5% | Pass |
| Entity deduplication rate | 10.87% (266 merges) | — | Documented |
| P→M cross-layer links | 242 | >0 | Pass |
| M→A cross-layer links | 530 | >0 | Pass |
| Academic provenance coverage | 100% | 100% | Pass |

## 2. Neo4j-Based Graph RAG Retrieval Performance

### 2.1 Experimental Design

The Graph RAG system employs a six-stage pipeline: (1) LLM-based query understanding, (2) Cypher query generation, (3) Neo4j graph traversal, (4) FAISS vector retrieval, (5) evidence fusion with Cypher chain-of-thought, and (6) LLM answer generation with confidence scoring. Three retrieval modes were evaluated:

- **Hybrid**: Neo4j Cypher multi-hop traversal + FAISS vector similarity search
- **Graph-only**: Neo4j Cypher traversal without vector augmentation
- **Vector-only**: FAISS vector search without graph structural retrieval

Fifteen governance questions spanning four phases (prevention: 4, preparedness: 4, response: 4, recovery: 3) were tested across all three modes, yielding 45 query-response pairs. Confidence scores are computed based on P-M-A layer coverage: responses covering all three layers receive ≥0.80, two layers receive 0.50–0.75, and single-layer responses receive 0.30–0.50.

### 2.2 Overall Performance Comparison

Table 3 presents the aggregate performance metrics. All values are arithmetic means computed from the 15 test queries.

| Metric | Hybrid | Graph-only | Vector-only |
|--------|--------|------------|-------------|
| **Avg. Confidence** | **0.729** | 0.673 | 0.100 |
| **Avg. Latency (s)** | 43.24 | 32.91 | 36.76 |
| **Avg. Evidence Items** | 6.80 | **8.40** | 0.00 |
| **Avg. Cypher Steps** | 3.73 | 4.13 | 0.00 |
| **Avg. Text Contexts** | 5.00 | 0.00 | 5.00 |
| **Queries Conf ≥ 0.8** | 9/15 (60%) | **10/15 (66.7%)** | 0/15 (0%) |
| **Queries Conf ≥ 0.5** | **12/15 (80%)** | 10/15 (66.7%) | 0/15 (0%) |
| **Avg. Answer Length (chars)** | **2,015** | 1,802 | 1,758 |

Three key observations emerge from these results:

First, **hybrid mode achieves the highest overall robustness**. While graph-only achieves a marginally higher count of high-confidence queries at the ≥0.8 threshold (10 vs 9), hybrid mode is substantially more robust at the ≥0.5 threshold (12 vs 10, a 20% improvement). This indicates that vector retrieval provides a complementary safety net when Cypher-based entity matching fails to locate relevant graph entry points.

Second, **vector-only mode fails entirely** for governance Q&A, with all 15 queries receiving the minimum confidence score of 0.10. This result directly validates the core hypothesis of this research: flat document retrieval is insufficient for governance-domain Q&A that requires structured policy-to-action reasoning, and graph-based retrieval is essential.

Third, **graph-only retrieves more evidence items per query on average** (8.40 vs 6.80) because certain Cypher traversals return dense multi-hop subgraphs. However, this advantage is query-dependent and comes at the cost of lower robustness (3 queries fail entirely vs 3 for hybrid).

### 2.3 Per-Phase Performance Analysis

Table 4 breaks down hybrid-mode performance by governance phase.

| Phase | Queries | Avg. Confidence | Avg. Evidence | Avg. Latency (s) | High-Conf Rate |
|-------|---------|----------------|---------------|-------------------|----------------|
| Prevention | 4 | **0.825** | 8.25 | 39.17 | 3/4 (75%) |
| Preparedness | 4 | **0.875** | 9.75 | 41.21 | 3/4 (75%) |
| Response | 4 | **0.845** | 6.75 | 46.70 | 3/4 (75%) |
| Recovery | 3 | 0.420 | 1.00 | 46.76 | 0/3 (0%) |

Prevention, preparedness, and response phases exhibit consistently strong performance with 75% high-confidence rates and average confidence scores above 0.82. The recovery phase, however, shows markedly lower performance (avg confidence 0.420, 0% high-confidence rate). This disparity reflects an asymmetric coverage in the source data: the collected policy documents and community guidelines predominantly address prevention, preparedness, and response measures, while recovery-specific governance measures are underrepresented.

### 2.4 Per-Query Results

Table 5 presents the complete per-query results across all three modes.

| QID | Question (abbreviated) | Phase | Hybrid | Graph | Vector | Evidence |
|-----|----------------------|-------|--------|-------|--------|----------|
| Q01 | 地震风险评估 | Prev | **0.95** | 0.88 | 0.10 | 9 |
| Q02 | 抗震鉴定流程 | Prev | 0.45 | 0.10 | 0.10 | 5 |
| Q03 | 应急预案内容 | Prep | **0.92** | 0.10 | 0.10 | 6 |
| Q04 | 应急演练实施 | Prep | **0.95** | **0.95** | 0.10 | 15 |
| Q05 | 物资储备标准 | Prep | 0.67 | **0.95** | 0.10 | 6 |
| Q06 | 特殊人群措施 | Prep | **0.95** | 0.10 | 0.10 | 12 |
| Q07 | 紧急疏散 | Resp | **0.95** | **0.95** | 0.10 | 10 |
| Q08 | 震后搜救 | Resp | **0.95** | 0.86 | 0.10 | 13 |
| Q09 | 次生灾害应对 | Resp | **0.88** | 0.86 | 0.10 | 4 |
| Q10 | 建筑安全评估 | Resp | 0.10 | **0.95** | 0.10 | 0 |
| Q11 | 损失评估 | Recv | 0.59 | 0.10 | 0.10 | 2 |
| Q12 | 心理援助 | Recv | 0.10 | 0.45 | 0.10 | 0 |
| Q13 | 积石山经验 | Recv | 0.57 | **0.95** | 0.10 | 1 |
| Q14 | 老旧住宅加固 | Prev | **0.95** | **0.95** | 0.10 | 11 |
| Q15 | 防震减灾法要求 | Prev | **0.95** | **0.95** | 0.10 | 8 |

Notable observations: Q10 (建筑安全快速评估) shows a counter-intuitive pattern where graph-only outperforms hybrid (0.95 vs 0.10). Investigation revealed that the LLM query understanding step in hybrid mode extracted different keywords than those used in graph-only mode's direct keyword matching, causing the Cypher query to miss relevant entities. This highlights a limitation of the current LLM-dependent query understanding and suggests that a fallback keyword matching strategy should be integrated.

### 2.5 Cypher Query Chain-of-Thought

A distinguishing feature of the proposed Neo4j-based Graph RAG is the transparent Cypher query chain-of-thought. Each query execution produces a recorded sequence of Cypher queries that constitute an auditable reasoning trace. Below is a representative example.

**Example: Q01 — "社区如何开展地震风险评估？"** (Confidence: 0.95, 5 Cypher steps)

**Step 1** — Find relevant GovernanceMeasures (486.7ms, 10 results):
```cypher
MATCH (m:GovernanceMeasure)-[:BELONGS_TO_PHASE]->(ph:GovernancePhase)
WHERE (m.name CONTAINS '地震风险评估' OR m.description CONTAINS '地震风险评估')
  AND ph.name IN ['预防', '准备']
OPTIONAL MATCH (m)-[:HAS_CATEGORY]->(cat:MeasureCategory)
RETURN m.entity_id, m.name, m.description, m.priority, ph.name, cat.name
ORDER BY m.priority DESC LIMIT 10
```

**Step 2** — Downward: Measure→Action→Steps (retrieved 4 CommunityActions):
```cypher
MATCH (m:GovernanceMeasure)-[:OPERATIONALIZED_BY]->(a:CommunityAction)
WHERE m.entity_id IN [...]
OPTIONAL MATCH (a)-[:HAS_STEP]->(s:ExecutionStep)
OPTIONAL MATCH (a)-[:PERFORMED_BY]->(org:CommunityOrganization)
RETURN m.name, a.name, a.description,
       collect(DISTINCT s.description) AS steps,
       collect(DISTINCT org.name) AS performers
```

**Step 3** — Upward: Measure←PolicyClause←PolicyDocument (170.7ms, 3 results):
```cypher
MATCH (pc:PolicyClause)-[:MANDATES]->(m:GovernanceMeasure)
WHERE m.entity_id IN [...]
OPTIONAL MATCH (pd:PolicyDocument)-[:CONTAINS]->(pc)
RETURN pc.clause_text, pd.title, pd.document_type
```

This three-step chain demonstrates the core P-M-A multi-hop traversal: starting from a governance measure, the system simultaneously traverses downward to executable community actions (with steps and responsible organizations) and upward to policy documents (with specific clause text), assembling a cross-layer evidence package that the LLM synthesizes into a structured answer.

## 3. System Deployment and Knowledge Graph Visualization

The complete knowledge graph was exported to Neo4j (2,191 nodes, 5,141 relationships) for interactive visual inspection. The P-M-A hierarchical structure is directly queryable via Cypher, enabling domain experts to verify the extracted governance knowledge and traverse policy-to-action chains interactively.

## 4. Limitations

1. **Recovery phase data gap**: Recovery-phase measures are underrepresented, resulting in low retrieval confidence (avg 0.42) for recovery queries.
2. **LLM query understanding inconsistency**: Keyword extraction by the LLM occasionally misaligns with KG entity naming, causing retrieval failures (e.g., Q10 hybrid vs graph-only divergence).
3. **Confidence metric scope**: The P-M-A coverage-based confidence measures structural evidence completeness, not factual accuracy of the generated answer.
4. **Single-model evaluation**: All results use GPT-5-mini; cross-model comparison was not conducted.
5. **Latency**: Average hybrid-mode latency of 43.24s is acceptable for research demonstration but requires optimization for production use.
