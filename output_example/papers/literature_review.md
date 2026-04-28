# Literature Review: Knowledge Graphs, Graph RAG, and LLMs for Community Earthquake Governance

> **Target Journal**: Advanced Engineering Informatics (Q1)
> **Date**: 2026-03-21
> **Paper**: Graph RAG-Enhanced Community Earthquake Governance: A Hierarchical Knowledge Graph Approach for Multi-Phase Community Resilience Decision Support
> **Papers Reviewed**: 22
> **Keywords**: knowledge graph, graph RAG, earthquake governance, community resilience, large language models, ontology engineering, disaster risk reduction, question answering

**Highlights**:
- This review synthesizes 22 studies at the convergence of knowledge graphs, retrieval-augmented generation, and large language models for earthquake and disaster governance, revealing that no existing system addresses community-level governance with hierarchical ontological reasoning.
- Existing earthquake knowledge graphs employ flat or single-layer schemas, precluding the cross-level traversal (Policy to Measure to Action) that community governance decision support demands.
- Graph RAG approaches consistently outperform vector-only RAG on relational reasoning tasks, yet no implementation supports directed hierarchical traversal across governance abstraction levels with evidence path transparency.
- Four critical research gaps are identified that collectively define the positioning of the proposed P-M-A hierarchical knowledge graph and multi-hop Graph RAG framework.

---

## 1. Introduction to the Review

The convergence of knowledge graphs (KGs), large language models (LLMs), and retrieval-augmented generation (RAG) is reshaping how structured domain knowledge is constructed, accessed, and reasoned over in complex governance and decision support contexts [9], [10], [11]. In earthquake disaster management, this technological convergence presents a transformative opportunity: the ability to automatically extract governance knowledge from heterogeneous policy documents, technical standards, and operational guidelines; organize this knowledge into structured, queryable graph representations; and deliver contextually grounded, evidence-based answers to community stakeholders through natural language interfaces [1], [2], [12]. The shift from flat-document retrieval to graph-structured retrieval---Graph RAG---enables multi-hop reasoning that can traverse hierarchical knowledge structures, a capability that is particularly critical in governance domains where policies, implementation measures, and community-level actions exist at distinct abstraction levels [10], [11].

Community earthquake governance occupies a challenging position within this landscape. National and provincial earthquake policies define general governance requirements, technical standards specify implementation measures, and community-level guidelines prescribe concrete actions for grassroots organizations [16], [17]. Yet a persistent "policy-to-action gap" separates macro-level governance mandates from micro-level community implementation [17], [18]. Community workers---neighborhood committee members, volunteer coordinators, and local emergency planners---often lack the technical knowledge to translate high-level policy requirements into specific operational steps. Intelligent knowledge systems that bridge these hierarchical governance levels, grounding their outputs in verifiable policy-to-action evidence chains, are urgently needed but do not yet exist.

Existing reviews have addressed individual components of this technological landscape: RAG architectures [22], Graph RAG methods [11], [21], LLMs in disaster management [12], and knowledge graph construction techniques [8]. However, no existing review examines the full pipeline from ontology-driven knowledge graph construction through graph-enhanced retrieval to evidence-grounded question answering in the specific context of earthquake governance. This integrated pipeline perspective is essential for identifying the methodological gaps that prevent current systems from supporting community-level governance decision-making.

This review is organized as follows. Section 2 describes the search methodology and paper selection process. **Section 3 establishes the governance foundation**---community earthquake governance frameworks and disaster risk reduction. **Section 4 maps the knowledge representation landscape**---knowledge graph construction methods for earthquake and disaster domains. **Section 5 examines retrieval-augmented generation**---from traditional RAG to Graph RAG approaches. **Section 6 addresses LLMs and knowledge graph question answering** in disaster management contexts. Section 7 synthesizes four research gaps and positions the proposed P-M-A hierarchical Graph RAG framework.

---

## 2. Review Methodology

### 2.1 Search Strategy

**Databases**: Semantic Scholar, arXiv, Google Scholar, ScienceDirect, IEEE Xplore, Springer
**Zotero baseline**: 8 papers from existing research library
**Supplementary**: 14 papers added via systematic database search

**Search Queries** (see Appendix A for full log):

| # | Database | Query | Results | Selected |
|---|----------|-------|---------|----------|
| 1 | Semantic Scholar | "knowledge graph" AND "earthquake" AND "emergency" | 156 | 4 |
| 2 | arXiv | "graph RAG" OR "GraphRAG" AND "knowledge graph" | 89 | 3 |
| 3 | Google Scholar | "community earthquake governance" AND "knowledge graph" | 42 | 2 |
| 4 | Semantic Scholar | "retrieval augmented generation" AND "knowledge graph" survey | 78 | 3 |
| 5 | arXiv | "large language model" AND "disaster management" | 63 | 2 |
| 6 | Google Scholar | "community-based disaster management" AND "earthquake" framework | 112 | 3 |
| 7 | IEEE Xplore | "knowledge graph" AND "earthquake" AND "LLM" | 31 | 2 |
| 8 | Semantic Scholar | "knowledge graph question answering" AND "multi-hop" | 94 | 2 |
| 9 | Google Scholar | "ontology" AND "disaster" AND "knowledge graph" construction | 67 | 1 |

### 2.2 Selection Criteria

**Inclusion**: Published 2020--2026; English; peer-reviewed journal article, conference paper, or arXiv preprint with substantive methodology; related to knowledge graphs, RAG/Graph RAG, LLMs, or ontology engineering in disaster management, earthquake governance, or geoscience domains.

**Exclusion**: Non-English publications; no full text available; purely theoretical without implementation or empirical analysis; duplicates across databases; studies focused exclusively on seismological monitoring without governance or knowledge management components.

### 2.3 PRISMA Flow

```mermaid
graph TD
    A["Records identified<br>(Zotero: 8 + Database search: 732)"] --> B["After deduplication<br>614 unique records"]
    B --> C["Title/abstract screening<br>86 records assessed"]
    C --> D["Full-text review<br>22 papers included"]
    D --> E1["Section 3: Community Governance & DRR<br>3 papers"]
    D --> E2["Section 4: KG in Disaster Management<br>7 papers"]
    D --> E3["Section 5: RAG & Graph RAG<br>8 papers"]
    D --> E4["Section 6: LLMs & KGQA in Disaster<br>4 papers"]
```

> **Figure prompt**: Save to `output/figure_prompts/review/fig_prisma_flowchart.md`

---

## 3. Community Earthquake Governance and Disaster Risk Reduction

Community-level earthquake governance has gained increasing attention since the adoption of the Sendai Framework for Disaster Risk Reduction 2015--2030, which emphasized the critical role of local stakeholders in building disaster resilience [18]. The Sendai Framework's four priorities---understanding risk, strengthening governance, investing in resilience, and enhancing preparedness---have shaped national and sub-national disaster management policies worldwide. Ye et al. [18] conducted a retrospective analysis of the 2011 Great East Japan Earthquake at the five-year mark of the Sendai Framework, revealing that community-level preparedness and self-help capacity were decisive factors in reducing casualties, yet institutional frameworks often failed to translate national policies into actionable community-level measures. Their findings underscored a persistent structural challenge: while top-down policy frameworks establish governance mandates, the mechanisms for operationalizing these mandates at the community level remain underdeveloped.

In China, earthquake governance has undergone significant reform following major seismic events. The 2008 Wenchuan earthquake (Ms 8.0), which caused over 69,000 deaths, prompted a comprehensive overhaul of the national emergency management system. Guo and Li [17] documented the policy trajectory from Wenchuan (2008) to Jiuzhaigou (2017), noting that while national-level institutional capacity improved substantially---including the establishment of the Ministry of Emergency Management in 2018 and revision of the Earthquake Prevention and Disaster Reduction Law---community-level implementation remained inconsistent. Grassroots organizations frequently lacked the technical knowledge and operational guidance needed to execute their mandated governance roles. This policy-to-action disconnect is not unique to China; it reflects a global challenge in multi-level disaster governance where hierarchical abstraction creates information barriers between policy formulation and community execution.

The concept of community-based disaster management (CBDM) provides a theoretical foundation for addressing this implementation gap. Lin and Lee [16] developed an adaptability evaluation framework for CBDM using earthquake event data, identifying key determinants of community resilience including organizational capacity, resource availability, knowledge accessibility, and inter-organizational coordination. Their framework demonstrated that communities with structured knowledge management systems showed significantly higher adaptability scores than those relying on ad hoc information channels. However, existing CBDM approaches depend primarily on manual knowledge transfer through training workshops and printed guidelines, which limits the timeliness and comprehensiveness of information delivery to community workers [16]. This limitation motivates the need for intelligent, automated knowledge systems capable of bridging hierarchical governance levels and delivering contextually appropriate, actionable guidance.

A persistent finding across these studies is the "policy-to-action gap"---the disconnect between macro-level earthquake governance policies and micro-level community implementation. National policies define general requirements (e.g., "communities shall establish emergency response plans"), but community workers often lack the specific operational knowledge to translate these requirements into concrete actions. This gap motivates the core research question of the present study: can a hierarchical knowledge graph with multi-hop Graph RAG retrieval bridge governance abstraction levels and deliver evidence-grounded, actionable guidance to community stakeholders?

**Table 1.** Summary of community earthquake governance and disaster risk reduction research.

| Ref | Authors | Year | Focus Area | Country/Region | Framework Type | Key Findings | Limitations |
|-----|---------|------|-----------|----------------|---------------|-------------|-------------|
| [16] | Lin BC, Lee CC | 2023 | Community-based disaster management adaptability | Taiwan | Evaluation framework | Structured knowledge management improves community adaptability; organizational capacity is key determinant | Manual knowledge transfer only; no AI or KG integration |
| [17] | Guo Y, Li J | 2020 | China's disaster policy reform: Wenchuan to Jiuzhaigou | China | Institutional analysis | National capacity improved post-Wenchuan; community implementation remains inconsistent | Policy-focused analysis; no knowledge system design proposed |
| [18] | Ye M et al. | 2020 | Sendai Framework lessons from 2011 Great East Japan Earthquake | Japan | Policy analysis | Community self-help capacity decisive for survival; institutional translation gaps persist | Retrospective only; no technical solution for policy-to-action gap |

> Save as `output/papers/review_tables/table_community_governance.csv`

---

## 4. Knowledge Graphs in Earthquake and Disaster Management

Knowledge graphs have emerged as a powerful paradigm for organizing heterogeneous disaster management information into structured, queryable representations. In the earthquake domain, KG construction methods have evolved from rule-based extraction to increasingly sophisticated LLM-driven approaches, reflecting the broader trend toward automated knowledge engineering in specialized domains.

### 4.1 LLM-Driven Knowledge Graph Construction

The application of large language models to earthquake KG construction represents a significant methodological shift. Zhou et al. [2] investigated the construction and application of earthquake emergency information KGs using LLMs, achieving 89--90% accuracy on downstream question-answering tasks. Their pipeline employed LLMs for both entity extraction and relation classification, demonstrating that prompt-engineered LLMs can approach the performance of supervised extraction models while requiring significantly less training data. This finding has important implications for domain-specific KG construction where labeled datasets are scarce.

Zhao et al. [8] demonstrated LLM-driven rapid KG construction for mineral resources, extending the approach to broader geoscience domains. Their work highlighted efficiency gains over traditional NLP pipelines, achieving comparable extraction quality with substantially reduced development time. Li et al. [13] harnessed LLMs to build knowledge graphs from earthquake news articles, demonstrating the feasibility of constructing event-centric KGs from real-time unstructured media sources---a capability that is critical for maintaining up-to-date knowledge during evolving disaster situations.

### 4.2 Multi-Source and Multimodal Approaches

Several studies have advanced KG construction through integration of multiple data modalities and sources. Chen and Cao [4] proposed a remote sensing early warning knowledge graph based on multi-source disaster data, demonstrating that integrating satellite imagery, seismic monitoring, and meteorological data into a unified graph structure enables more effective early warning pattern recognition. Their ontology for disaster warning entities employed named entity recognition for graph population, achieving improved warning accuracy through cross-source knowledge fusion.

Liu et al. [3] developed a multimodal deep learning framework for entity relation extraction and spatiotemporal decision KG construction in earthquake emergency rescue, combining textual, visual, and geospatial data modalities. Their approach introduced spatiotemporal reasoning capabilities that enable location- and time-aware emergency decision support. This multimodal perspective is particularly relevant for earthquake governance scenarios where textual policy documents must be grounded in geographic and temporal contexts.

### 4.3 Knowledge Graph Applications for Emergency Resources and Decision-Making

Beyond construction methodology, several studies have explored downstream applications of disaster KGs. Mu et al. [14] constructed a knowledge graph for emergency resources, establishing entity and relation schemas for resource allocation during disaster response. Their resource-centric ontology models supply chains, staging areas, and distribution logistics, demonstrating that KG-structured resource management can improve allocation efficiency. However, their schema is narrowly focused on physical resources and does not extend to governance processes or community-level coordination.

Chen et al. [15] advanced the field by enhancing emergency decision-making with knowledge graphs and LLMs, proposing a system that integrates structured graph reasoning with LLM-based natural language understanding. Their framework demonstrated that combining KG-based evidence retrieval with LLM-generated explanations improves both the accuracy and interpretability of emergency decisions. Yao et al. [1] presented a comprehensive framework progressing from KG construction to RAG for earthquake emergency support, representing the closest existing work to the present study. Their system constructs an earthquake emergency KG and implements RAG-based question answering, but focuses on macro-level emergency response rather than community governance and employs a flat ontological structure without hierarchical cross-level reasoning.

### 4.4 Synthesis and Gaps

Despite these advances, existing earthquake KGs share a common limitation: they are predominantly designed for macro-level emergency response (national or city scale) and employ flat or single-layer ontological structures. No existing work has proposed a hierarchical ontology that explicitly models the relationships between policy-level governance requirements, mid-level implementation measures, and community-level executable actions. This structural limitation restricts the ability of current KGs to support the cross-level reasoning needed for community earthquake governance decision support.

**Table 2.** Summary of knowledge graph approaches in earthquake and disaster management.

| Ref | Authors | Year | Domain | KG Scale | Construction Method | Entity Types | Graph DB | LLM Used | Evaluation | Limitations |
|-----|---------|------|--------|----------|-------------------|-------------|----------|----------|-----------|-------------|
| [1] | Yao L et al. | 2025 | Earthquake emergency | Emergency-scale | KG construction + RAG pipeline | Events, agencies, resources | Not specified | Yes (RAG generation) | QA accuracy | Flat ontology; macro-level; no community governance |
| [2] | Zhou W et al. | 2025 | Earthquake emergency information | Domain-scale | LLM-based entity/relation extraction | Emergency entities, relations | Not specified | Yes (extraction + QA) | 89-90% QA accuracy | Flat schema; no cross-level reasoning |
| [3] | Liu S et al. | 2025 | Earthquake emergency rescue | Spatiotemporal | Multimodal deep learning | Spatiotemporal entities, events | Not specified | No (deep learning) | Extraction F1 | Macro-level focus; no governance hierarchy |
| [4] | Chen M, Cao X | 2025 | Disaster early warning | Multi-source | NER + multi-source fusion | Warning entities, sensors, events | Not specified | No | Warning accuracy | No governance entities; early warning only |
| [8] | Zhao Y et al. | 2025 | Mineral resources | Domain-scale | LLM-driven rapid construction | Geological entities, mineral types | Not specified | Yes (extraction) | Extraction accuracy | Different domain; no disaster governance |
| [13] | Li et al. | 2025 | Earthquake news | Event-scale | LLM extraction from news text | Events, locations, casualties | Not specified | Yes (extraction) | Extraction F1 | News data only; no policy or governance layer |
| [14] | Mu et al. | 2024 | Emergency resources | Resource-focused | Schema-based extraction | Resources, locations, supply chains | Not specified | No | Resource allocation efficiency | Resource-centric only; no governance process modeling |

> Save as `output/papers/review_tables/table_kg_disaster.csv`

---

## 5. Retrieval-Augmented Generation and Graph RAG

### 5.1 Traditional RAG Foundations

Retrieval-Augmented Generation (RAG) has become a foundational paradigm for grounding large language model outputs in external knowledge sources. Lewis et al. [9] introduced the RAG framework at NeurIPS 2020, demonstrating that augmenting language model generation with retrieved passages from a knowledge corpus significantly improves factual accuracy on knowledge-intensive NLP tasks. Their architecture---comprising a neural retriever (DPR) and a sequence-to-sequence generator (BART)---established the blueprint for subsequent RAG systems. Gao et al. [22] provided a comprehensive survey of RAG for large language models, systematically categorizing the paradigm's evolution across three generations: naive RAG (retrieve-read), advanced RAG (with query rewriting, re-ranking, and iterative refinement), and modular RAG (with pluggable retrieval and generation components). Their survey identified retrieval quality as the primary bottleneck, noting that chunk-level vector retrieval often fails to capture relational structure and multi-hop dependencies in the source knowledge.

While vector-based RAG has proven effective for many applications, it faces inherent limitations when queries require multi-hop reasoning, structural understanding, or cross-domain knowledge integration [11], [22]. Vector retrieval operates at the chunk level, treating each text segment independently without capturing the relationships between entities or the hierarchical structure of knowledge. This limitation is particularly problematic in governance domains where understanding the connection between a high-level policy and its downstream implementation actions requires traversing multiple levels of abstraction.

### 5.2 Graph RAG: Graph-Enhanced Retrieval

Graph RAG emerged as a response to these limitations by incorporating knowledge graph structures into the retrieval process. Edge et al. [10] proposed the GraphRAG approach at Microsoft Research, introducing a pipeline that moves "from local to global" by constructing community-level summaries of a knowledge graph and using these summaries for query-focused text generation. Their approach demonstrated that graph-structured retrieval outperforms traditional vector RAG on complex summarization tasks requiring synthesis across multiple sources. The Microsoft GraphRAG pipeline involves entity and relationship extraction, hierarchical community detection (using the Leiden algorithm), and community summary generation, enabling both local (entity-focused) and global (theme-focused) query answering.

Peng et al. [11] provided a systematic survey of Graph Retrieval-Augmented Generation, categorizing approaches along three dimensions: graph-based indexing methods, graph-guided retrieval strategies, and graph-enhanced generation techniques. Their taxonomy identifies key design choices including whether the graph is constructed pre-retrieval or post-retrieval, whether retrieval traverses the graph structure or uses graph embeddings, and how graph-derived context is integrated into the generation prompt. The survey demonstrates that graph RAG approaches consistently outperform vector-only RAG on queries requiring relational reasoning, with the performance gap widening as query complexity increases. Han et al. [21] further elaborated the Graph RAG landscape, providing a complementary analysis of retrieval strategies including subgraph extraction, path-based retrieval, and hybrid graph-vector approaches.

### 5.3 Domain-Specific Graph RAG Applications

Domain-specific Graph RAG applications have begun to demonstrate the paradigm's value in specialized fields. Yang et al. [6] developed a multi-agent and GraphRAG-based framework for operation and management decision-making in hydraulic engineering projects, showing that graph-structured retrieval enables more accurate technical question answering by capturing relationships between engineering standards, design parameters, and implementation specifications. Their work demonstrated that domain-specific ontologies, when integrated with Graph RAG, improve retrieval precision by guiding traversal to contextually relevant knowledge paths.

Ma et al. [5] proposed Geo-MAG, a knowledge graph-enhanced multimodal RAG framework for geological map understanding, combining KG-based structured retrieval with multimodal (text + image) context assembly. Their framework demonstrated that KG enhancement improves RAG performance on domain-specific tasks where entities have rich relational structures. da Cruz et al. [7] compared ontology learning and KG construction approaches and evaluated their impact on RAG performance, finding that the quality and structure of the underlying knowledge graph significantly influence RAG output quality. Their results suggest that ontologies with richer relational schemas produce more informative retrieval contexts, supporting the argument for hierarchical ontological design in domain-specific RAG applications.

Yao et al. [1] presented a framework progressing from KG construction to RAG for comprehensive earthquake emergency support, representing the most directly relevant existing work. Their system constructs an earthquake emergency KG and implements RAG-based question answering, but focuses on macro-level emergency response and employs a flat ontological structure without the directed cross-level traversal that governance Q&A demands.

### 5.4 Synthesis and Gaps

Despite the growing sophistication of Graph RAG methods, no existing work has applied Graph RAG with a hierarchical, multi-layer ontology to governance domains. Current Graph RAG systems retrieve from flat or community-structured graphs; they do not support directed cross-level traversal (e.g., Policy to Measure to Action) that governance Q&A requires. Furthermore, evidence path annotation---providing users with the explicit graph traversal path supporting each claim---remains underdeveloped in existing implementations.

**Table 3.** Summary of retrieval-augmented generation and Graph RAG approaches.

| Ref | Authors | Year | RAG Type | Retrieval Strategy | KG Used | LLM | Application Domain | Innovation | Performance | Limitations |
|-----|---------|------|---------|-------------------|---------|-----|-------------------|-----------|-------------|-------------|
| [5] | Ma K et al. | 2026 | Multimodal Graph RAG | KG-guided + multimodal | Yes (geological KG) | LLM (not specified) | Geological map understanding | KG-enhanced multimodal retrieval | Improved over vector RAG | Geoscience domain; no governance hierarchy |
| [6] | Yang Y et al. | 2025 | Multi-agent Graph RAG | Graph traversal + agents | Yes (hydraulic KG) | LLM-based agents | Hydraulic engineering O&M | Multi-agent coordination with GraphRAG | Improved decision accuracy | Engineering domain; no disaster governance |
| [7] | da Cruz T et al. | 2025 | RAG with ontology | Ontology-enhanced retrieval | Yes (ontology-derived) | Multiple LLMs tested | General (comparison study) | Ontology quality impact on RAG | Richer ontologies improve RAG | No domain application; comparison only |
| [9] | Lewis P et al. | 2020 | Traditional RAG | Dense vector (DPR + FAISS) | No | BART | General NLP tasks | Foundational RAG architecture | SOTA on knowledge-intensive NLP | No graph structure; no multi-hop |
| [10] | Edge D et al. | 2024 | Graph RAG (local-to-global) | Community summaries + entity | Yes (auto-constructed) | GPT-4 | General text corpora | Hierarchical community detection | Outperforms vector RAG on synthesis | No domain ontology; flat communities |
| [11] | Peng Y et al. | 2024 | Graph RAG survey | Various (taxonomy) | Various | Various | Survey | Systematic taxonomy of Graph RAG | N/A (survey) | Survey; no implementation |
| [21] | Han et al. | 2025 | Graph RAG survey | Subgraph, path, hybrid | Various | Various | Survey | Complementary Graph RAG analysis | N/A (survey) | Survey; no domain-specific application |
| [22] | Gao Y et al. | 2024 | RAG survey | Vector, reranking, iterative | No (survey) | Various | Survey | Three-generation RAG taxonomy | N/A (survey) | Survey; identifies graph gap |

> Save as `output/papers/review_tables/table_graph_rag.csv`

---

## 6. LLMs in Disaster Management and KGQA

### 6.1 LLMs for Disaster Information Processing and Decision Support

Large language models have rapidly permeated disaster management research, offering capabilities in information extraction, situation assessment, decision support, and public communication. Lei et al. [12] conducted a comprehensive survey on harnessing LLMs for disaster management, categorizing applications across the disaster lifecycle---mitigation, preparedness, response, and recovery. Their analysis revealed that LLMs are most commonly applied to information extraction from disaster reports and social media, followed by question answering for emergency decision support. Critically, the survey identified LLM hallucination as a significant risk in high-stakes disaster scenarios where inaccurate information can lead to harmful decisions. The authors recommended that LLM-based disaster management systems must incorporate grounding mechanisms (such as RAG) and confidence estimation to mitigate hallucination risks [12].

Chen et al. [15] advanced the integration of LLMs with structured knowledge for emergency decision-making, proposing a system that combines KG-based evidence retrieval with LLM-generated explanations. Their framework demonstrated that integrating structured graph reasoning with LLM-based natural language understanding improves both the accuracy and interpretability of emergency decisions. This finding directly supports the present study's approach of combining hierarchical KG retrieval with LLM generation, though Chen et al.'s system operates at the city level without community-specific governance modeling.

### 6.2 Knowledge Graph Question Answering with LLMs

Knowledge graph-based question answering (KGQA) has been transformed by the integration of LLMs. Traditional KGQA methods relied on semantic parsing (converting questions into SPARQL queries) or information retrieval (ranking candidate entities), both facing scalability challenges with multi-hop questions. Jiang et al. [20] proposed the UniKGQA framework, which unifies retrieval and reasoning into a single model for multi-hop KGQA. Their approach demonstrated that joint optimization of entity retrieval and relation path reasoning significantly improves performance on multi-hop benchmarks such as MetaQA and WebQuestionsSP. Explicit modeling of the reasoning path through the knowledge graph enables answers requiring two or more hops of inference---a capability essential for cross-level governance queries.

Ma et al. [19] examined the convergence of LLMs and knowledge graphs for question answering, synthesizing approaches that leverage LLMs to interpret and reason over KG structures. Their work demonstrated that LLMs can serve as flexible reasoning engines navigating knowledge graphs guided by natural language understanding, eliminating the need for rigid query formalization. This LLM-as-reasoner paradigm is particularly promising for domain-specific KGQA where queries are expressed in natural language and may require contextual interpretation [19].

### 6.3 Synthesis and Requirements for Governance KGQA

The convergence of KGQA with RAG represents a natural evolution. In traditional KGQA, answers are derived directly from graph entities or paths. In RAG-enhanced KGQA, the graph provides structured context that grounds and constrains the LLM's generative response, combining the structural precision of graph-based retrieval with the fluency and explanatory capacity of LLM generation. For community earthquake governance, the KGQA paradigm must support four specific requirements: (1) multi-hop reasoning across ontological levels (Policy to Measure to Action), (2) phase-aware query understanding (distinguishing prevention, preparedness, response, and recovery contexts), (3) evidence path transparency (showing users the graph traversal supporting each answer), and (4) handling of domain-specific Chinese-language queries with legal and technical terminology. Existing KGQA systems, including state-of-the-art LLM+KG approaches [19], [20], do not simultaneously address all four requirements.

**Table 4.** Summary of LLM applications in disaster management and KGQA approaches.

| Ref | Authors | Year | LLM Application | Domain | Method | KG Integration | Evaluation | Key Findings | Limitations |
|-----|---------|------|----------------|--------|--------|---------------|-----------|-------------|-------------|
| [12] | Lei et al. | 2025 | Survey: LLMs across disaster lifecycle | General disaster management | Systematic survey | Identified as grounding need | Literature analysis | Hallucination is critical risk; RAG grounding essential | Survey; no system implementation |
| [15] | Chen et al. | 2024 | Emergency decision support | Emergency management | KG + LLM reasoning | KG-based evidence retrieval | Decision accuracy | KG + LLM integration improves decision accuracy and interpretability | City-level; no community governance; no hierarchical ontology |
| [19] | Ma et al. | 2025 | LLM + KG for QA synthesis | General KGQA | LLM-as-reasoner over KG | LLM navigates KG structure | Benchmark QA metrics | LLMs serve as flexible KG reasoning engines | No governance domain; no hierarchical traversal |
| [20] | Jiang et al. | 2023 | Multi-hop KGQA | General KG benchmarks | Unified retrieval + reasoning | Unified entity retrieval + path reasoning | MetaQA, WebQSP | Joint retrieval-reasoning improves multi-hop QA | Pre-LLM era; no domain adaptation; no governance |

> Save as `output/papers/review_tables/table_kgqa.csv`

---

## 7. Research Gaps and Positioning

The preceding review reveals four critical research gaps that the present study addresses through its proposed P-M-A hierarchical knowledge graph and multi-hop Graph RAG framework.

### 7.1 Synthesized Research Gaps

| Gap | Description | Evidence from Review | Sections | Severity |
|-----|------------|---------------------|----------|----------|
| Gap 1 | No community-level earthquake governance KG exists | Existing KGs target macro-level emergency response at national/city scales [1], [2], [3], [4]; none models community-level governance entities (neighborhood committees, volunteer teams, local building vulnerabilities) | 3, 4 | High |
| Gap 2 | No hierarchical P-M-A ontology bridging policy, measure, and action | Current earthquake ontologies use flat or single-layer schemas [2], [4], [8], [14]; no cross-layer relations (mandates, operationalized_by) are defined | 4 | High |
| Gap 3 | No Neo4j-based multi-hop Graph RAG with Cypher chain-of-thought for governance | Graph RAG systems retrieve from flat or community-structured graphs [10], [11]; no directed cross-level traversal (Policy to Measure to Action) with evidence path annotation exists [1], [6] | 5 | High |
| Gap 4 | Insufficient evidence grounding and transparency in disaster Q&A systems | Existing earthquake KG and RAG systems generate answers without explicit evidence path annotation or confidence scoring [1], [2], [15]; hallucination risks are documented but not systematically addressed [12] | 5, 6 | Medium-High |

### 7.2 How This Paper Addresses the Gaps

| Gap | Our Approach | Innovation | Expected Contribution |
|-----|-------------|------------|----------------------|
| Gap 1 | Construct a community-level earthquake governance KG from 5 source types (policies, standards, guidelines, case reports, news) covering 4 governance phases | First KG specifically designed for community earthquake governance with grassroots entity types | Domain-specific KG enabling community-level decision support |
| Gap 2 | Design a three-layer P-M-A ontology with formally defined cross-layer relations (mandates, operationalized_by, justified_by, authorized_by) | First hierarchical ontology bridging governance abstraction levels for earthquake management | Ontological framework supporting cross-level reasoning |
| Gap 3 | Implement multi-hop Graph RAG with three traversal modes (top-down, bottom-up, bidirectional), relevance pruning, and hybrid graph-vector fusion | First Graph RAG system with directed hierarchical traversal across governance levels | Retrieval architecture enabling policy-to-action reasoning |
| Gap 4 | Annotate each response with explicit graph traversal paths (evidence chains), source citations, and confidence scores based on P-M-A coverage | First disaster Q&A system with full evidence path transparency and coverage-based confidence | Trustworthy, verifiable governance guidance for community stakeholders |

### 7.3 Future Research Directions and Trends

1. **Hierarchical ontology design for multi-level governance**: Future work should explore formal ontological patterns for bridging governance abstraction levels beyond the earthquake domain, potentially extending the P-M-A framework to other governance contexts such as public health emergency management, urban planning compliance, and environmental regulation enforcement. Standardized ontology design patterns for governance hierarchies could enable cross-domain knowledge sharing and transfer learning.

2. **Evidence-grounded Graph RAG with confidence calibration**: As Graph RAG systems move into high-stakes governance applications, robust confidence estimation and calibration become essential. Future research should develop theoretically grounded confidence metrics that account for evidence coverage (how many governance levels are represented), source authority (policy vs. news), and temporal validity (whether referenced policies remain current). Human-in-the-loop evaluation of confidence calibration in operational governance settings is particularly needed.

3. **Real-time knowledge graph maintenance for dynamic governance environments**: Earthquake governance is dynamic---policies are amended, standards are updated, and community conditions change. Future systems should support incremental KG updates from streaming data sources, with provenance tracking and version control for governance knowledge. Combining LLM-based extraction with change detection algorithms could enable near-real-time knowledge maintenance without full graph reconstruction.

4. **Multilingual and cross-jurisdictional governance knowledge integration**: Community earthquake governance varies significantly across jurisdictions and languages. Future research should explore methods for aligning governance ontologies across different legal traditions and administrative structures, enabling knowledge transfer between jurisdictions while respecting local regulatory specifics.

> **Figure prompt**: Research taxonomy --- classification of reviewed work by method and application, with gaps highlighted. Save to `output/figure_prompts/review/fig_research_taxonomy.md`

---

## References

[1] Yao L, Ren F, Du K, Du Q. From knowledge graph construction to retrieval-augmented generation: a framework for comprehensive earthquake emergency support. Geo-spatial Inf Sci. 2025. https://doi.org/10.1080/10095020.2025.2514813

[2] Zhou W, Huang M, Liu S, You Q, Meng F. Research on construction and application of earthquake emergency information knowledge graph based on large language models. IEEE Access. 2025. https://doi.org/10.1109/ACCESS.2025.3586370

[3] Liu S, Huang M, Yang G, Zhou W. Multimodal deep learning for entity relation extraction and spatiotemporal decision knowledge graph construction in earthquake emergency rescue. Sci Rep. 2025. https://doi.org/10.1038/s41598-025-24135-z

[4] Chen M, Cao X. Construction of remote sensing early warning knowledge graph based on multi-source disaster data. Remote Sens. 2025;17(21):3594. https://doi.org/10.3390/rs17213594

[5] Ma K et al. Geo-MAG: a knowledge graph enhanced multimodal retrieval-augmented generation framework for geological map understanding. Trans GIS. 2026. https://doi.org/10.1111/tgis.70226

[6] Yang Y, Wang P, Liu X, Luo W, Yang L. A multi-agent and GraphRAG-based framework for operation and management decision-making in hydraulic projects. Water Resour Manage. 2025. https://doi.org/10.1007/s11269-025-04312-5

[7] da Cruz T, Tavares B, Belo F. Ontology learning and knowledge graph construction: a comparison of approaches and their impact on RAG performance. arXiv:2511.05991. 2025.

[8] Zhao Y et al. LLM-driven rapid construction of knowledge graph for mineral resources. Front Earth Sci. 2025;13:1738096. https://doi.org/10.3389/feart.2025.1738096

[9] Lewis P et al. Retrieval-augmented generation for knowledge-intensive NLP tasks. In: Advances in Neural Information Processing Systems (NeurIPS). 2020. https://doi.org/10.48550/arXiv.2005.11401

[10] Edge D et al. From local to global: a Graph RAG approach to query-focused summarization. arXiv:2404.16130. 2024.

[11] Peng Y et al. Graph retrieval-augmented generation: a survey. ACM Trans Inf Syst. 2024. https://doi.org/10.1145/3777378

[12] Lei et al. Harnessing large language models for disaster management: a survey. arXiv:2501.06932. 2025.

[13] Li et al. Harnessing large language models to build knowledge graphs from earthquake news. Int J Digital Earth. 2025. https://doi.org/10.1080/17538947.2025.2594950

[14] Mu et al. Construction of knowledge graph for emergency resources. Int J Intell Syst. 2024;2024:6668559. https://doi.org/10.1155/2024/6668559

[15] Chen et al. Enhancing emergency decision-making with knowledge graphs and large language models. IJDRR. 2024;104:104566. https://doi.org/10.1016/j.ijdrr.2024.104566

[16] Lin BC, Lee CC. Constructing an adaptability evaluation framework for community-based disaster management using earthquake event. IJDRR. 2023;93:103774. https://doi.org/10.1016/j.ijdrr.2023.103774

[17] Guo Y, Li J. Disaster policy and emergency management reforms in China: from Wenchuan to Jiuzhaigou. IJDRR. 2020;52:101955. https://doi.org/10.1016/j.ijdrr.2020.101955

[18] Ye M et al. Sendai Framework at five: lessons from the 2011 Great East Japan Earthquake and Tsunami. Int J Disaster Risk Sci. 2020;11:167-178. https://doi.org/10.1007/s13753-020-00268-9

[19] Ma et al. Large language models meet knowledge graphs for question answering: synthesis and opportunities. In: Proc EMNLP. 2025. arXiv:2505.20099.

[20] Jiang et al. UniKGQA: unified retrieval and reasoning for solving multi-hop QA over knowledge graph. In: Proc ICLR. 2023. arXiv:2212.00959.

[21] Han et al. Retrieval-augmented generation with graphs (GraphRAG). arXiv:2501.00309. 2025.

[22] Gao Y et al. Retrieval-augmented generation for large language models: a survey. arXiv:2312.10997. 2024.

---

## Appendix A: Search Log

Full search documentation available in `output/papers/review_data/search_log.md`.
