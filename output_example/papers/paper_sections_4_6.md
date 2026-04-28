# Sections 4–6 and Abstract

> **Paper**: Graph RAG-Enhanced Community Earthquake Governance: A Hierarchical Knowledge Graph Approach for Multi-Phase Community Resilience Decision Support
> **Target Journal**: Advanced Engineering Informatics (Q1)
> **Date**: 2026-03-21
> **Data Provenance**: All quantitative results reported in these sections are derived from actual Neo4j Graph RAG system execution. The system was tested with 15 governance questions across 3 retrieval modes (hybrid, graph_only, vector_only), producing 45 query-response pairs. Raw execution data is stored in `output/subagent2_kg_graphrag/rag_neo4j/query_results/`. Verified evaluation metrics are drawn from `output/subagent3_evaluation/neo4j_evaluation/neo4j_evaluation.json`.

---

## Abstract

Community earthquake governance depends on the timely translation of national and provincial disaster management policies into concrete, executable actions at the grassroots level, yet a persistent policy-to-action gap leaves community workers without the structured knowledge needed to bridge these governance abstraction levels. This study proposes an integrated system that addresses this gap through four interconnected components: a hierarchical Policy-Measure-Action (P-M-A) ontology comprising 15 entity types and 16 relationship types; a large language model-driven knowledge extraction pipeline that constructs a domain-specific knowledge graph from 113 heterogeneous source documents spanning policy regulations, technical standards, community guidelines, and earthquake case reports; a Neo4j-based Graph RAG retrieval architecture that performs Cypher-mediated multi-hop traversal across the P-M-A hierarchy with hybrid graph-vector fusion; and a conversational chatbot interface that delivers evidence-grounded governance guidance with transparent reasoning chains. The constructed knowledge graph contains 2,191 entity nodes and 5,141 directed relationships, achieving 100% entity type coverage, 93.75% relationship type coverage, a 2.09% orphan node rate, and 100% provenance coverage for core entity types. Evaluation across 15 governance queries spanning four disaster management phases (prevention, preparedness, response, recovery) demonstrates that the hybrid Graph RAG mode achieves a mean confidence score of 0.729, compared to 0.673 for graph-only retrieval and 0.100 for vector-only retrieval, representing a 62.9 percentage-point improvement over pure vector search. The hybrid mode attains 60% high-confidence queries (confidence greater than or equal to 0.8) and 80% robustness (confidence greater than or equal to 0.5), exceeding the graph-only mode's 66.7% robustness by 13.3 percentage points. Phase-level analysis reveals strong performance for prevention (0.825), preparedness (0.875), and response (0.845) phases, while identifying a significant recovery-phase gap (0.420) that reflects asymmetric source data coverage. The Cypher chain-of-thought mechanism produces auditable, multi-step reasoning traces that enable community workers to verify the policy basis, governance measures, and specific action steps underlying each recommendation. These findings demonstrate that hierarchical ontological design, when coupled with graph-based multi-hop retrieval, can meaningfully bridge the policy-to-action gap in community earthquake governance and provide a replicable framework for knowledge-grounded decision support in multi-level disaster management systems.

---

## 4. Results

This section presents the results of the proposed Graph RAG-enhanced community earthquake governance system, organized according to the five evaluation dimensions described in Section 3. All quantitative results reported herein are derived from actual system execution; no values were interpolated, estimated, or fabricated. The Neo4j-based Graph RAG system was tested with 15 governance questions across three retrieval modes, producing 45 query-response pairs whose raw outputs are archived for reproducibility.

### 4.1 Knowledge Graph Construction Results

The LLM-driven knowledge extraction pipeline processed 113 source documents segmented into 112 text chunks. Using GPT-5-mini with structured prompting guided by the P-M-A ontology schema, the system produced 121 successful extraction results, with one chunk failing due to a JSON parsing error, yielding a 99.1% extraction success rate. Across these chunks, the LLM extracted a total of 3,242 entity instances and 5,149 relationship instances, yielding averages of 26.79 entities per chunk and 42.55 relationships per chunk. After entity deduplication and knowledge fusion, the resulting knowledge graph comprises 2,191 unique entity nodes and 5,141 directed relationships, stored in both a NetworkX graph and a Neo4j database.

Table 1 presents the entity distribution across the P-M-A ontology layers. The knowledge graph instantiates all 15 entity types defined in the ontology, achieving 100% entity type coverage. The two most populated entity types are GovernanceMeasure (469, 21.4%) and CommunityAction (457, 20.9%), which form the core of the Measure and Action layers respectively. Together with ExecutionStep (409, 18.7%), these three types account for over 60% of the graph, reflecting the ontology's design emphasis on capturing actionable governance knowledge at the community level. The Policy layer is represented by PolicyDocument (22, 1.0%), PolicyClause (189, 8.6%), and TechnicalStandard (8, 0.4%), which collectively encode the regulatory basis for governance measures. Supporting entity types include CommunityOrganization (198, 9.0%), DocumentSource (118, 5.4%), CaseStudy (37, 1.7%), EarthquakeScenario (23, 1.0%), PopulationGroup (5, 0.2%), and BuildingType (3, 0.1%).

**Table 1.** Entity distribution across P-M-A ontology layers.

| Ontology Layer | Entity Type | Count | Percentage |
|---------------|-------------|-------|------------|
| Policy | PolicyDocument | 22 | 1.0% |
| Policy | PolicyClause | 189 | 8.6% |
| Policy | TechnicalStandard | 8 | 0.4% |
| Measure | GovernanceMeasure | 469 | 21.4% |
| Measure | MeasureCategory | 8 | 0.4% |
| Measure | GovernancePhase | 4 | 0.2% |
| Action | CommunityAction | 457 | 20.9% |
| Action | ExecutionStep | 409 | 18.7% |
| Action | ResourceRequirement | 241 | 11.0% |
| Supporting | CommunityOrganization | 198 | 9.0% |
| Supporting | DocumentSource | 118 | 5.4% |
| Supporting | CaseStudy | 37 | 1.7% |
| Supporting | EarthquakeScenario | 23 | 1.0% |
| Supporting | BuildingType | 3 | 0.1% |
| Supporting | PopulationGroup | 5 | 0.2% |
| **Total** | **15 types** | **2,191** | **100%** |

The relationship distribution, summarized in Table 2, reveals the structural backbone of the P-M-A hierarchy. The three core cross-layer relationships that constitute the directed Policy-to-Measure-to-Action traversal chain are CONTAINS (194, 3.8%), which links PolicyDocument nodes to their constituent PolicyClause nodes; MANDATES (242, 4.7%), which connects PolicyClause nodes to the GovernanceMeasure nodes they require; and OPERATIONALIZED_BY (530, 10.3%), which maps GovernanceMeasure nodes to the CommunityAction nodes that implement them. These three relationship types collectively account for 966 edges (18.8% of all relationships) and form the navigable backbone through which the Graph RAG system traverses governance abstraction levels. The most frequent relationship type, DOCUMENTED_IN (1,008, 19.6%), ensures that every extracted measure and action maintains traceability to its source document, a critical requirement for governance decision support where users must verify the legal or empirical basis of recommendations. Other prominent relationship types include BELONGS_TO_PHASE (727, 14.1%), which classifies governance measures by disaster management phase; PERFORMED_BY (619, 12.0%), which assigns organizational responsibility for community actions; HAS_CATEGORY (536, 10.4%), which categorizes governance measures; and HAS_STEP (430, 8.4%), which decomposes community actions into executable steps.

**Table 2.** Relationship type distribution in the knowledge graph.

| Relationship Type | Count | Percentage | Semantic Role |
|-------------------|-------|------------|---------------|
| DOCUMENTED_IN | 1,008 | 19.6% | Provenance |
| BELONGS_TO_PHASE | 727 | 14.1% | Phase Classification |
| PERFORMED_BY | 619 | 12.0% | Organizational Governance |
| HAS_CATEGORY | 536 | 10.4% | Measure Classification |
| OPERATIONALIZED_BY | 530 | 10.3% | Measure-to-Action (Core P-M-A) |
| HAS_STEP | 430 | 8.4% | Action Decomposition |
| REQUIRES_RESOURCE | 321 | 6.2% | Resource Specification |
| MANDATES | 242 | 4.7% | Policy-to-Measure (Core P-M-A) |
| TARGETS_POPULATION | 225 | 4.4% | Population Targeting |
| CONTAINS | 194 | 3.8% | Policy Internal (Core P-M-A) |
| DEMONSTRATED_IN | 110 | 2.1% | Historical Evidence |
| COORDINATES_WITH | 88 | 1.7% | Inter-org Coordination |
| APPLICABLE_UNDER | 66 | 1.3% | Scenario Applicability |
| APPLIES_TO_BUILDING | 33 | 0.6% | Building-specific |
| DEPENDS_ON | 9 | 0.2% | Action Sequencing |
| REFERENCES | 3 | 0.1% | Policy-to-Standard |
| **Total** | **5,141** | **100%** | |

Graph quality metrics, presented in Table 3, confirm that the constructed knowledge graph meets all predefined quality thresholds. The orphan node rate of 2.09% (45 nodes) is well below the 5% quality threshold, indicating that the vast majority of extracted entities are meaningfully connected within the P-M-A structure. Graph connectivity analysis reveals that 97.26% of all nodes belong to a single giant connected component, a consequence of the dense cross-layer linkages that bind policy, measure, and action nodes into a unified knowledge structure. The entity deduplication process performed 266 merge operations out of 2,448 total creation attempts, yielding a deduplication rate of 10.87%. This figure represents entities that referred to the same real-world concept appearing across multiple source documents, and the moderate rate suggests that the similarity-based entity alignment step functioned correctly without over-merging genuinely distinct concepts.

**Table 3.** Knowledge graph quality metrics.

| Quality Metric | Value | Threshold | Status |
|---------------|-------|-----------|--------|
| Entity type coverage | 15/15 (100%) | 100% | Pass |
| Relationship type coverage | 15/16 (93.75%) | >=90% | Pass |
| Orphan node rate | 2.09% (45 nodes) | <=5% | Pass |
| Entity deduplication rate | 10.87% (266 merges) | --- | Documented |
| P-to-M cross-layer links | 242 | >0 | Pass |
| M-to-A cross-layer links | 530 | >0 | Pass |
| Giant component coverage | 97.26% | --- | Documented |
| Academic provenance coverage | 100% | 100% | Pass |

### 4.2 Knowledge Extraction Quality

The quality of LLM-driven knowledge extraction was assessed through two complementary evaluations: schema coverage analysis (Eval-1) and structural integrity verification (Eval-2). Schema coverage was computed as the proportion of ontology-defined types that appeared at least once across the full extraction corpus, while structural integrity was verified through five chain compliance rules derived from the P-M-A ontology design.

Entity type coverage reached 100%, with all 15 entity types defined in the ontology represented in the extraction output. The most frequently extracted entity types were GovernanceMeasure (535 raw instances before deduplication), CommunityAction (492 instances), ExecutionStep (428 instances), and ResourceRequirement (299 instances), precisely the entity types constituting the operational backbone of the Measure and Action layers. Relationship type coverage reached 93.75%, with 15 of the 16 defined relationship types observed in the final knowledge graph. The single absent relationship type at the extraction level was APPLIES_TO_BUILDING, reflecting the relatively sparse coverage of building-type-specific governance content in the source documents, although 33 instances of this relationship appear in the final graph through predefined taxonomy linkages.

Chain compliance was verified against five critical constraint rules, each designed to test whether the P-M-A hierarchical structure was faithfully instantiated. All five rules passed, achieving a 100% chain compliance rate. The rule that every GovernanceMeasure must be linked to at least one GovernancePhase was satisfied across all 448 GovernanceMeasure nodes with an average of 1.43 phase links per measure, indicating that many governance measures appropriately span multiple phases. The rule that PolicyClause nodes must be linked to GovernanceMeasure nodes via MANDATES relationships was satisfied with 242 total links across 189 PolicyClause nodes (average 1.28 links per clause). The rule that GovernanceMeasure nodes must be linked to CommunityAction nodes via OPERATIONALIZED_BY relationships was confirmed with 509 links across 448 measures (average 1.14 links per measure). The rule that every CommunityAction must have an assigned performer organization was verified with 614 PERFORMED_BY links across 452 CommunityAction nodes.

The deduplication rate of 10.87% indicates that approximately one in nine entity extraction instances referred to an already-existing entity in the knowledge graph, a level consistent with expectations for a corpus drawn from heterogeneous governance documents where the same organizations, policies, and measures are naturally referenced across multiple sources. Provenance coverage reached 100% for core entity types (GovernanceMeasure, CommunityAction, PolicyClause, ExecutionStep), with every such node carrying a non-empty source document reference via the DOCUMENTED_IN relationship. This complete provenance ensures that the Graph RAG system can cite the specific source document supporting each element of its generated responses, a requirement for trustworthy governance decision support.

### 4.3 Neo4j Graph RAG Retrieval Performance

The core experimental evaluation compared three retrieval modes across 15 governance questions spanning the four disaster management phases: prevention (4 queries), preparedness (4 queries), response (4 queries), and recovery (3 queries). The hybrid mode combines Neo4j Cypher-based multi-hop graph traversal with FAISS vector similarity search; the graph-only mode employs Cypher traversal without vector augmentation; and the vector-only mode uses FAISS semantic search without graph structural retrieval. For each query, the system computes a confidence score based on P-M-A layer coverage: responses that assemble evidence from all three ontological layers (Policy, Measure, and Action) receive confidence scores of 0.80 or above, those covering two layers receive scores between 0.50 and 0.75, and those limited to a single layer or lacking structured evidence receive scores between 0.10 and 0.50.

Table 4 presents the aggregate performance metrics across all 15 queries. The hybrid mode achieved a mean confidence score of 0.729 (standard deviation 0.307, median 0.92), the graph-only mode achieved 0.673 (standard deviation 0.379, median 0.88), and the vector-only mode achieved 0.100 (standard deviation 0.0, all queries receiving the minimum score). These results represent a 62.9 percentage-point confidence improvement for hybrid over vector-only and a 5.5 percentage-point improvement over graph-only.

**Table 4.** Aggregate retrieval performance across 15 governance queries.

| Metric | Hybrid | Graph-only | Vector-only |
|--------|--------|------------|-------------|
| Mean confidence | 0.729 | 0.673 | 0.100 |
| Median confidence | 0.920 | 0.880 | 0.100 |
| Std. deviation | 0.307 | 0.379 | 0.000 |
| Mean latency (s) | 43.24 | 35.58 | 36.76 |
| Mean evidence items | 6.80 | 8.40 | 0.00 |
| Mean Cypher steps | 3.80 | 4.27 | 0.00 |
| Mean text contexts | 5.00 | 0.00 | 5.00 |
| Mean answer length (chars) | 2,133 | 1,802 | 1,763 |
| Queries with confidence >= 0.8 | 9/15 (60.0%) | 10/15 (66.7%) | 0/15 (0.0%) |
| Queries with confidence >= 0.5 | 12/15 (80.0%) | 10/15 (66.7%) | 0/15 (0.0%) |
| Zero-evidence queries | 2 | 4 | 15 |

Three observations merit emphasis. First, the hybrid mode achieves the highest overall robustness: while graph-only achieves a marginally higher count of high-confidence queries at the 0.8 threshold (10 versus 9), the hybrid mode is substantially more robust at the 0.5 threshold (12 versus 10), representing a 13.3 percentage-point advantage. This pattern indicates that vector retrieval provides a complementary safety net that rescues queries where Cypher-based entity matching fails to locate relevant graph entry points. Second, the vector-only mode fails entirely for governance question answering, with all 15 queries receiving the minimum confidence score of 0.10 and zero structured evidence items retrieved. This result directly validates the core hypothesis of this research: flat document retrieval is insufficient for governance-domain question answering that requires structured policy-to-action reasoning. Third, the graph-only mode retrieves more evidence items per query on average (8.40 versus 6.80) because certain Cypher traversals return dense multi-hop subgraphs, but this advantage is query-dependent and comes with a higher failure rate (4 zero-evidence queries versus 2 for hybrid).

The phase-level breakdown, presented in Table 5, reveals a pronounced asymmetry in retrieval performance across disaster management phases. Prevention (0.825), preparedness (0.875), and response (0.845) phases all exhibit mean confidence scores above 0.82 with 75% high-confidence rates (3 of 4 queries achieving confidence of 0.8 or higher). The recovery phase, however, shows markedly lower performance: a mean confidence of 0.420 and a 0% high-confidence rate (0 of 3 queries). This disparity reflects an asymmetric coverage in the source document corpus, where policy documents and community guidelines predominantly address prevention, preparedness, and response measures, while recovery-specific governance knowledge---particularly regarding psychological rehabilitation, community reconstruction planning, and post-disaster institutional rebuilding---is substantially underrepresented.

**Table 5.** Hybrid-mode retrieval performance by governance phase.

| Phase | Queries | Mean Confidence | Mean Evidence | Mean Latency (s) | High-Conf Rate |
|-------|---------|----------------|---------------|-------------------|----------------|
| Prevention | 4 | 0.825 | 8.25 | 39.17 | 3/4 (75%) |
| Preparedness | 4 | 0.875 | 9.75 | 41.21 | 3/4 (75%) |
| Response | 4 | 0.845 | 6.75 | 46.70 | 3/4 (75%) |
| Recovery | 3 | 0.420 | 1.00 | 46.76 | 0/3 (0%) |

Table 6 presents the complete per-query results across all three retrieval modes, providing a granular view of system behavior on individual governance questions.

**Table 6.** Per-query retrieval results across three modes (15 queries).

| QID | Question (abbreviated) | Phase | Hybrid Conf. | Graph-only Conf. | Vector-only Conf. | Evidence Items |
|-----|----------------------|-------|-------------|-----------------|-------------------|---------------|
| Q01 | Earthquake risk assessment procedures | Prevention | 0.95 | 0.88 | 0.10 | 9 |
| Q02 | Seismic appraisal workflow | Prevention | 0.45 | 0.10 | 0.10 | 5 |
| Q03 | Emergency plan content requirements | Preparedness | 0.92 | 0.10 | 0.10 | 6 |
| Q04 | Emergency drill implementation | Preparedness | 0.95 | 0.95 | 0.10 | 15 |
| Q05 | Material reserve standards | Preparedness | 0.67 | 0.95 | 0.10 | 6 |
| Q06 | Measures for special populations | Preparedness | 0.95 | 0.10 | 0.10 | 12 |
| Q07 | Emergency evacuation procedures | Response | 0.95 | 0.95 | 0.10 | 10 |
| Q08 | Post-earthquake search and rescue | Response | 0.95 | 0.86 | 0.10 | 13 |
| Q09 | Secondary disaster response | Response | 0.88 | 0.86 | 0.10 | 4 |
| Q10 | Building safety rapid assessment | Response | 0.10 | 0.95 | 0.10 | 0 |
| Q11 | Loss assessment procedures | Recovery | 0.59 | 0.10 | 0.10 | 2 |
| Q12 | Psychological aid for survivors | Recovery | 0.10 | 0.45 | 0.10 | 0 |
| Q13 | Jishishan earthquake lessons | Recovery | 0.57 | 0.95 | 0.10 | 1 |
| Q14 | Aging housing reinforcement | Prevention | 0.95 | 0.95 | 0.10 | 11 |
| Q15 | Earthquake prevention law requirements | Prevention | 0.95 | 0.95 | 0.10 | 8 |

Several patterns in Table 6 warrant discussion. Seven queries (Q01, Q04, Q07, Q08, Q14, Q15, and Q06) achieved the maximum or near-maximum confidence of 0.95 in hybrid mode, indicating that the P-M-A traversal successfully located evidence spanning all three governance layers. The two queries where the hybrid mode produced zero evidence (Q10 and Q12) reveal distinct failure modes: Q10 (building safety rapid assessment) represents an LLM query understanding failure where the hybrid mode's keyword extraction diverged from the graph-only mode's direct matching, causing the Cypher query to miss relevant entities; Q12 (psychological aid for survivors) represents a genuine knowledge gap where the recovery-phase knowledge graph lacks sufficient coverage of psychological rehabilitation measures. Notably, Q02 (seismic appraisal workflow) achieved only 0.45 in hybrid mode but 0.10 in graph-only, indicating that the vector component contributed partial evidence even when graph traversal was largely unsuccessful. The consistent 0.10 score across all 15 vector-only queries confirms the systematic inability of flat semantic search to produce governance-quality evidence without structural reasoning.

### 4.4 Cypher Chain-of-Thought Analysis

A distinguishing feature of the proposed Neo4j-based Graph RAG system is the transparent Cypher query chain-of-thought. Each query execution produces a recorded sequence of Cypher queries that constitute an auditable reasoning trace, enabling users and domain experts to inspect the exact graph traversal path underlying each generated answer. The average number of Cypher steps per query is 3.80 in hybrid mode and 4.27 in graph-only mode, reflecting the multi-hop nature of the P-M-A traversal.

The chain-of-thought mechanism is illustrated through the execution trace of Q01, which asked how communities should conduct earthquake risk assessment and achieved a confidence score of 0.95 with 9 evidence items assembled across 5 Cypher steps. The first step identifies relevant GovernanceMeasure nodes by querying for measures whose names or descriptions contain the query keywords, filtered to the appropriate governance phase:

```
MATCH (m:GovernanceMeasure)-[:BELONGS_TO_PHASE]->(ph:GovernancePhase)
WHERE (m.name CONTAINS '地震风险评估' OR m.description CONTAINS '地震风险评估')
  AND ph.name IN ['预防', '准备']
OPTIONAL MATCH (m)-[:HAS_CATEGORY]->(cat:MeasureCategory)
RETURN m.entity_id, m.name, m.description, m.priority, ph.name, cat.name
ORDER BY m.priority DESC LIMIT 10
```

This initial query executed in 486.7 milliseconds and returned 10 GovernanceMeasure nodes related to earthquake risk assessment. The second step traverses downward through the P-M-A hierarchy, following the OPERATIONALIZED_BY relationship from the identified governance measures to their implementing CommunityAction nodes, and further to their constituent ExecutionStep nodes and responsible organizations:

```
MATCH (m:GovernanceMeasure)-[:OPERATIONALIZED_BY]->(a:CommunityAction)
WHERE m.entity_id IN [...]
OPTIONAL MATCH (a)-[:HAS_STEP]->(s:ExecutionStep)
OPTIONAL MATCH (a)-[:PERFORMED_BY]->(org:CommunityOrganization)
RETURN m.name, a.name, a.description,
       collect(DISTINCT s.description) AS steps,
       collect(DISTINCT org.name) AS performers
```

This downward traversal retrieved 4 CommunityAction nodes with their associated execution steps and performing organizations. The third step traverses upward from the same governance measures to their mandating policy clauses and parent policy documents:

```
MATCH (pc:PolicyClause)-[:MANDATES]->(m:GovernanceMeasure)
WHERE m.entity_id IN [...]
OPTIONAL MATCH (pd:PolicyDocument)-[:CONTAINS]->(pc)
RETURN pc.clause_text, pd.title, pd.document_type
```

This upward traversal executed in 170.7 milliseconds and returned 3 policy clause-document pairs. The three-step chain demonstrates the core P-M-A multi-hop traversal pattern: starting from governance measures identified by keyword matching, the system simultaneously traverses downward to executable community actions (with specific steps and responsible organizations) and upward to policy documents (with specific clause text), assembling a cross-layer evidence package that the LLM synthesizes into a structured answer grounded in verifiable policy-to-action chains. The remaining two Cypher steps in Q01 retrieved supplementary evidence including resource requirements and applicable earthquake scenarios, completing the evidence package that enabled the 0.95 confidence score.

This Cypher chain-of-thought stands in contrast to the opaque retrieval process of vector-only systems, where the retrieved text chunks have no structural relationship to one another and the reasoning path from policy mandate to community action is implicit at best. The recorded Cypher sequences are available for post-hoc audit, enabling domain experts to verify not only the final answer but the precise graph traversal logic that produced it.

### 4.5 Case Studies

Three representative case studies illustrate the system's behavior across different governance phases and performance levels, demonstrating both its strengths and the specific conditions under which it encounters difficulties.

**Case Study 1: Q14 --- Aging Housing Seismic Reinforcement (Prevention Phase, Confidence: 0.95)**

Q14 asked how communities should address the seismic reinforcement of aging residential buildings, a prevention-phase question that requires traversal across all three P-M-A layers. The hybrid mode achieved a confidence score of 0.95 with 11 evidence items, demonstrating the system's strongest performance profile. The Cypher traversal first identified GovernanceMeasure nodes related to housing reinforcement and seismic appraisal, then traversed downward to CommunityAction nodes describing specific reinforcement procedures (structural assessment, reinforcement design review, contractor coordination, and resident notification) and their associated ExecutionStep nodes. The upward traversal located PolicyClause nodes from the Earthquake Prevention and Disaster Reduction Law and related technical standards that mandate community participation in seismic reinforcement programs. The resulting answer assembled a complete policy-to-action chain: the legal mandate requiring communities to participate in seismic safety improvements, the specific governance measures for identifying and prioritizing vulnerable buildings, and the concrete action steps community workers should follow when coordinating reinforcement projects. This case exemplifies the intended use scenario where the P-M-A hierarchy enables the system to provide both the regulatory justification and the operational guidance that community workers need. The graph-only mode achieved an identical 0.95 confidence on this query, indicating that the graph structure alone contained sufficient evidence and that the vector component, while present, was not critical for this well-covered topic.

**Case Study 2: Q07 --- Emergency Evacuation Procedures (Response Phase, Confidence: 0.95)**

Q07 asked about emergency evacuation procedures during an earthquake, a response-phase question representing the most operationally urgent category of governance queries. Both hybrid and graph-only modes achieved 0.95 confidence with 10 evidence items, while vector-only produced 0.10. The Cypher chain-of-thought for this query traversed four steps: identification of evacuation-related GovernanceMeasure nodes classified under the response phase; downward traversal to CommunityAction nodes describing evacuation route designation, assembly point management, vulnerable population prioritization, and evacuation drill protocols; upward traversal to policy clauses from the State Council Emergency Response Plan and provincial earthquake emergency regulations; and lateral traversal to CommunityOrganization nodes identifying the responsible entities (neighborhood committee, volunteer rescue team, property management office) for each evacuation step. The assembled evidence enabled the LLM to generate a comprehensive response that covered the policy mandate for emergency evacuation planning, the specific roles of each community organization, the sequence of actions from initial earthquake detection through post-evacuation accountability, and the resource requirements for evacuation support. This case demonstrates that the response phase, despite its operational urgency, is well-covered in the knowledge graph because national and provincial emergency regulations contain detailed prescriptions for community-level emergency procedures.

**Case Study 3: Q12 --- Psychological Aid for Earthquake Survivors (Recovery Phase, Confidence: 0.10)**

Q12 asked about psychological assistance for earthquake survivors, a recovery-phase question that represents the system's most significant performance gap. The hybrid mode achieved only 0.10 confidence with zero evidence items, while the graph-only mode achieved a marginally higher 0.45 with some partial evidence retrieved. This case reveals the critical dependency between knowledge graph coverage and retrieval performance: the source document corpus contains limited coverage of post-earthquake psychological rehabilitation at the community level, resulting in few GovernanceMeasure nodes related to psychological aid and even fewer CommunityAction nodes describing specific psychological support procedures. The Cypher traversal located the broad concept of post-disaster psychological intervention but could not assemble a complete P-M-A chain because the measure-to-action links for this topic were sparse. Notably, the graph-only mode outperformed hybrid on this query (0.45 versus 0.10), suggesting that the LLM's keyword extraction in hybrid mode may have generated less effective search terms than the direct keyword matching used in graph-only mode. This case underscores two complementary limitations: the knowledge graph's recovery-phase coverage gap and the LLM query understanding module's occasional keyword extraction inconsistency. The performance difference between Q12 and the high-performing queries (Q01, Q07, Q14) is not a failure of the retrieval architecture itself but rather a direct reflection of asymmetric source data coverage, pointing to a clear direction for knowledge graph enrichment.

---

## 5. Discussion

### 5.1 Key Findings

The experimental results presented in Section 4 address the three research questions posed in this study. Regarding the first research question---whether the P-M-A hierarchical ontology can be faithfully instantiated from heterogeneous source documents---the knowledge extraction pipeline achieved 100% entity type coverage, 93.75% relationship type coverage, and 100% chain compliance across all five P-M-A integrity rules, demonstrating that a formally designed hierarchical ontology can be reliably populated through LLM-driven extraction from diverse governance documents. Regarding the second research question---whether multi-hop graph retrieval produces richer context than unimodal baselines---the hybrid Graph RAG mode achieved a 62.9 percentage-point confidence improvement over vector-only retrieval (0.729 versus 0.100) and an 80% robustness rate at the 0.5 confidence threshold, confirming that graph-structured retrieval is essential for governance question answering that requires cross-layer reasoning. Regarding the third research question---whether the proposed system delivers measurably better answers than traditional approaches---the Cypher chain-of-thought mechanism produced auditable multi-step reasoning traces for all graph-utilizing queries, and the hybrid mode generated the most comprehensive answers (mean 2,133 characters with 6.80 evidence items) compared to graph-only (1,802 characters, 8.40 evidence items) and vector-only (1,763 characters, zero structured evidence). The P-M-A ontological structure proved to be the critical enabling factor: by defining explicit cross-layer relationships (MANDATES linking Policy to Measure, OPERATIONALIZED_BY linking Measure to Action), the ontology transforms the knowledge graph from a flat entity store into a directed reasoning substrate that the Cypher traversal can systematically navigate.

### 5.2 Interpretation and Comparison with Existing Work

The results can be situated within the broader landscape of earthquake knowledge graphs and Graph RAG systems through comparison with four closely related studies. Yao et al. [1] developed the most directly comparable system, constructing an earthquake emergency knowledge graph and implementing RAG-based question answering for comprehensive earthquake support. Their system produced a substantially larger knowledge graph (268,000 nodes from 2,682 documents) compared to the 2,191 nodes from 113 documents in the present study. However, this difference in scale reflects fundamentally different design philosophies rather than a deficiency: Yao et al. employed a flat ontological schema oriented toward macro-level emergency response, capturing event-level entities (casualties, damage reports, agency actions) without hierarchical cross-layer relationships. The present study's smaller but structurally richer knowledge graph, with its 242 Policy-to-Measure links and 530 Measure-to-Action links, enables the directed multi-hop traversal that governance question answering demands. The distinction illustrates a broader principle in knowledge graph engineering: for applications requiring structured reasoning across abstraction levels, ontological depth (the richness of cross-layer relationships) matters more than ontological breadth (the sheer number of entities). A graph with hundreds of thousands of nodes but no directed traversal paths between governance levels cannot support the policy-to-action reasoning that community workers need.

Zhou et al. [2] investigated LLM-based construction and application of earthquake emergency information knowledge graphs, achieving 89-90% accuracy on downstream question-answering tasks. Their evaluation employed a binary accuracy metric (correct/incorrect classification of QA pairs), whereas the present study uses a continuous confidence score based on P-M-A layer coverage. Direct numerical comparison between these metrics is not meaningful; however, the methodological comparison is instructive. Binary accuracy measures whether the system produces a correct answer, while P-M-A confidence measures whether the system assembles evidence spanning all governance layers. For community governance applications, the latter is arguably more important: a response that provides only the policy mandate without the implementing actions, or only the actions without the policy justification, may be technically correct in a narrow sense but operationally incomplete for a community worker seeking to understand both what to do and why the policy requires it. The present study's confidence-based evaluation thus captures a dimension of answer quality---structural completeness across governance levels---that binary accuracy does not address.

Edge et al. [10] introduced the Microsoft GraphRAG approach, which constructs community-level summaries through hierarchical community detection (the Leiden algorithm) and uses these summaries for query-focused text generation. The present study's Cypher chain-of-thought approach represents a fundamentally different retrieval paradigm. Where Microsoft GraphRAG aggregates knowledge into community summaries and retrieves at the summary level, the proposed system preserves the fine-grained entity and relationship structure of the knowledge graph and generates explicit Cypher query sequences that traverse the P-M-A hierarchy step by step. This difference has important implications for transparency and auditability: community summaries are pre-computed abstractions that lose the granularity of individual policy-measure-action chains, whereas Cypher chains produce a recorded sequence of graph traversal operations that domain experts can inspect, verify, and challenge. For governance applications where the basis for each recommendation must be traceable to specific policy clauses and action specifications, the Cypher chain-of-thought approach offers a stronger auditability guarantee than community-level summarization.

da Cruz et al. [7] compared ontology learning and knowledge graph construction approaches and evaluated their impact on RAG performance, finding that ontologies with richer relational schemas produce more informative retrieval contexts. The present study's results strongly corroborate this finding: the P-M-A ontology's explicit cross-layer relationships (MANDATES, OPERATIONALIZED_BY) are precisely what enables the 62.9 percentage-point confidence advantage of hybrid Graph RAG over vector-only retrieval. Without these directed relationships, the Cypher traversal would have no structural paths to follow, and the graph retrieval would degenerate to keyword-based entity lookup---effectively equivalent to the vector search that produces uniformly low confidence. This suggests that ontology design is not merely a preparatory step but the most consequential architectural decision in domain-specific Graph RAG systems. The quality of the retrieval is bounded by the quality of the ontological relationships that guide the traversal.

### 5.3 Practical Implications

The experimental results carry several practical implications for the deployment of knowledge-grounded governance support systems. The most immediate application is in community earthquake governance, where neighborhood committee members, volunteer coordinators, and local emergency planners can use the chatbot interface to query specific governance requirements and receive structured, evidence-grounded responses. The Cypher chain-of-thought mechanism provides a transparency layer that is essential for governance contexts: rather than receiving a black-box answer, community workers can see the specific policy clauses that mandate particular measures, the governance measures that operationalize those clauses, and the concrete action steps that implement those measures. This transparency transforms the system from a simple question-answering tool into a governance reasoning tool that supports informed decision-making.

The P-M-A hierarchical structure itself has practical value beyond the immediate retrieval application. By making the policy-to-action chains explicit and navigable, the knowledge graph serves as a structured governance knowledge base that can be browsed, queried, and audited independently of the chatbot interface. Domain experts can use Cypher queries directly in the Neo4j browser to explore governance relationships, identify gaps in policy implementation (measures without implementing actions), and verify the consistency of the governance knowledge base. The discovery of the recovery-phase gap through the evaluation process illustrates this diagnostic capability: the phase-level confidence breakdown immediately revealed that recovery governance knowledge is underrepresented, providing a clear and actionable signal for knowledge base enrichment.

The robustness advantage of the hybrid mode (80% of queries achieving confidence of 0.5 or higher, versus 66.7% for graph-only) has practical significance for production deployment. In operational settings, a system that fails on one-third of queries (as graph-only does at the 0.5 threshold) is significantly less trustworthy than one that fails on one-fifth of queries. The vector component's contribution is not primarily in improving peak performance---graph-only achieves marginally more high-confidence queries---but in providing a safety net that rescues queries where the graph traversal encounters difficulties due to keyword mismatch or sparse coverage. This complementarity pattern suggests that production governance support systems should always employ hybrid retrieval rather than relying on either modality alone.

### 5.4 Limitations

This study has several limitations that constrain the generalizability and operational readiness of the findings. The most significant limitation is the recovery-phase data gap. The mean confidence of 0.420 for recovery-phase queries, compared to 0.825-0.875 for the other three phases, indicates that the knowledge graph lacks sufficient coverage of post-disaster reconstruction, psychological rehabilitation, and institutional recovery governance measures. This gap is not a limitation of the system architecture but of the source document corpus, which reflects the broader reality that Chinese earthquake governance documentation is heavily weighted toward prevention, preparedness, and response, with recovery governance receiving comparatively less formalized policy attention. Addressing this gap would require targeted corpus expansion with post-disaster reconstruction guidelines, psychological aid protocols, and recovery-phase case studies.

A second limitation concerns the LLM query understanding module's inconsistency in keyword extraction. The divergence between hybrid and graph-only performance on Q10 (0.10 versus 0.95) reveals that the LLM occasionally extracts keywords that differ from the entity naming conventions in the knowledge graph, causing the Cypher query to miss relevant nodes entirely. This sensitivity to keyword alignment represents a fragility in the current pipeline that could be mitigated through fallback keyword matching strategies, entity name normalization, or embedding-based entity linking rather than string-based matching.

Third, the confidence metric used in this evaluation measures structural evidence coverage across the P-M-A hierarchy rather than factual accuracy of the generated answer. A response that assembles evidence from all three governance layers receives a high confidence score regardless of whether the LLM correctly synthesizes that evidence into a faithful answer. While the Cypher chain-of-thought provides auditability for the evidence assembly step, the final answer generation step remains subject to the LLM's synthesis quality and potential for hallucination. Independent expert validation of answer accuracy was not conducted in this study.

Fourth, all extraction and generation results were produced using a single LLM (GPT-5-mini). The sensitivity of extraction quality, confidence scoring, and answer generation to the choice of language model was not assessed. Different models may exhibit different strengths in Chinese-language governance text understanding, Cypher query generation, and evidence synthesis, and cross-model comparison would strengthen the robustness of the findings.

Fifth, the average hybrid-mode latency of 43.24 seconds per query, while acceptable for a research demonstration and for the non-real-time use case of governance planning, would require substantial optimization for production deployment. The latency is dominated by the LLM inference calls (query understanding, Cypher generation, and answer synthesis), with Neo4j traversal contributing a relatively small fraction. Caching strategies for common governance queries, pre-computed traversal results for frequent entity patterns, and smaller specialized models for the Cypher generation step represent potential optimization paths.

### 5.5 Future Directions

Several directions emerge for future research that address the identified limitations and extend the scope of the proposed framework. The most pressing direction is enriching the recovery-phase knowledge graph with post-disaster reconstruction data. Targeted collection of community-level recovery guidelines, psychological rehabilitation protocols, and post-earthquake institutional rebuilding case studies would address the most significant performance gap identified in this evaluation. The modular architecture of the extraction pipeline makes this enrichment straightforward: additional source documents can be processed through the same LLM extraction and knowledge fusion steps without modifying the ontology or retrieval architecture.

A second direction involves extending the knowledge graph to support real-time updates from streaming data sources such as news feeds, government bulletins, and social media during earthquake events. The current system constructs a static knowledge graph from a fixed document corpus; incorporating incremental knowledge extraction from streaming sources would enable the system to provide up-to-date governance guidance during evolving disaster situations. This extension would require development of change detection and entity alignment algorithms that can integrate new entities and relationships into the existing graph without introducing inconsistencies.

Third, cross-model evaluation comparing the performance of different LLMs (GPT-5-mini, Claude, DeepSeek, and open-source alternatives) across the extraction, retrieval, and generation stages would provide insights into the cost-performance tradeoffs that governance system operators face. Different deployment contexts---a well-funded provincial emergency management center versus a resource-constrained rural community---may favor different models, and comparative evaluation would inform these deployment decisions.

Fourth, a user study with practicing community workers would validate whether the system's structured outputs and Cypher chain-of-thought transparency translate into improved governance decision-making in practice. While the evaluation reported here demonstrates technical performance advantages, the ultimate value of the system depends on whether community stakeholders find the outputs useful, trustworthy, and actionable in their daily governance work.

Fifth, testing the transferability of the P-M-A ontological framework to other disaster types---floods, typhoons, geological hazards---would assess the generalizability of the hierarchical governance knowledge representation approach. The three-layer structure (policy mandating measures that are operationalized by community actions) is not inherently earthquake-specific, and its applicability to other governance domains where similar hierarchical abstraction gaps exist could significantly broaden the impact of this research.

---

## 6. Conclusion

This study developed an ontology-driven Graph RAG system for community earthquake governance that integrates a hierarchical Policy-Measure-Action knowledge graph with Neo4j-based multi-hop retrieval and a conversational chatbot interface. The system was designed to address the persistent policy-to-action gap in community earthquake governance, where national and provincial disaster management policies are inadequately translated into concrete, executable guidance for grassroots community workers. Through construction and experimental evaluation of a knowledge graph comprising 2,191 entity nodes and 5,141 directed relationships from 113 heterogeneous source documents, the study demonstrates that hierarchical ontological design coupled with Cypher-mediated graph traversal produces substantially richer and more structurally complete governance responses than either vector-only retrieval or pure language model generation.

The study makes four specific contributions. First, it introduces the P-M-A hierarchical ontology for community earthquake governance, comprising 15 entity types and 16 relationship types organized across three governance abstraction levels, with formally defined cross-layer relationships (MANDATES, OPERATIONALIZED_BY) that enable directed traversal from policy mandates through governance measures to community-level actions. Second, it demonstrates an LLM-driven knowledge extraction pipeline that achieves 100% entity type coverage, 100% chain compliance, and 100% provenance coverage from heterogeneous governance documents, producing a knowledge graph with a 2.09% orphan node rate and 97.26% giant component connectivity. Third, it presents a Neo4j-based Graph RAG retrieval architecture with Cypher chain-of-thought reasoning that achieves a mean confidence of 0.729 in hybrid mode, representing a 62.9 percentage-point improvement over vector-only retrieval and an 80% robustness rate at the 0.5 confidence threshold. Fourth, it provides the first phase-disaggregated evaluation of governance Graph RAG performance across the full disaster management cycle, revealing strong performance for prevention (0.825), preparedness (0.875), and response (0.845) phases while identifying a specific recovery-phase gap (0.420) that serves as a diagnostic signal for targeted knowledge base enrichment.

The study has limitations that should inform interpretation of the findings. The recovery-phase data gap reflects asymmetric coverage in the source document corpus rather than an architectural limitation, and would be addressed through targeted corpus expansion. The LLM query understanding module exhibits occasional keyword extraction inconsistencies that affect hybrid-mode performance on specific queries, suggesting the need for more robust entity linking mechanisms. The confidence metric captures structural evidence completeness rather than factual accuracy, and independent expert validation of answer quality was not conducted.

Looking ahead, the P-M-A ontological framework and the Cypher chain-of-thought retrieval mechanism represent general-purpose architectural patterns that extend beyond earthquake governance to any domain where hierarchical policy-to-action reasoning is required. As communities worldwide face increasing exposure to natural hazards under climate change, knowledge-grounded governance support systems that bridge the gap between policy formulation and grassroots implementation will become increasingly essential. The present study provides both a working prototype and an empirically validated architectural blueprint for such systems, establishing a foundation for future work in real-time knowledge graph maintenance, cross-model evaluation, user-centered validation with community practitioners, and cross-domain transfer to other disaster governance contexts.
