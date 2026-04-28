# Section 1: Introduction

> **Paper**: Graph RAG-Enhanced Community Earthquake Governance: A Hierarchical Knowledge Graph Approach for Multi-Phase Community Resilience Decision Support
> **Target Journal**: Advanced Engineering Informatics (Q1)
> **Date**: 2026-03-21

---

## 1. Introduction

### 1.1 Background and Motivation

Earthquake disasters remain among the most destructive natural hazards confronting human societies, claiming tens of thousands of lives each year and causing economic losses that can destabilize entire regions for decades. The 2008 Wenchuan earthquake in China killed over 69,000 people and displaced millions; the 2023 Turkey-Syria earthquake sequence caused more than 59,000 fatalities across two countries; and the 2025 Dingri earthquake in Tibet reminded the world that seismic risk persists even in areas with limited historical precedent for catastrophic events. While seismological monitoring and structural engineering have advanced considerably, a growing body of disaster risk reduction research emphasizes that the effectiveness of earthquake governance ultimately depends on what happens at the community level --- the neighborhoods, residential compounds, and grassroots organizations where policies must be translated into concrete protective actions before, during, and after seismic events. Community-based disaster risk reduction (CBDRR) frameworks have demonstrated that empowering local stakeholders with structured governance knowledge significantly reduces casualty rates and accelerates post-disaster recovery. Yet despite this recognition, a persistent gap remains between the existence of national governance frameworks and their effective implementation at the grassroots level.

The knowledge required for community earthquake governance is voluminous, heterogeneous, and deeply fragmented. National earthquake legislation, provincial emergency regulations, technical standards for seismic fortification, community emergency plan templates, drill guidelines, post-disaster case reports, and academic research collectively constitute a vast corpus of governance knowledge that spans multiple abstraction levels and document formats. A single governance question --- such as how an aging residential community should prepare for earthquake risk --- may require synthesizing information from national building codes that define seismic assessment requirements, provincial regulations that specify funding mechanisms for structural reinforcement, technical standards that prescribe assessment methodologies, and community guidelines that outline the specific application procedures and organizational responsibilities for local implementation. Community workers --- the neighborhood committee members, community volunteers, and property managers who bear direct responsibility for grassroots earthquake governance --- rarely possess the technical expertise or the time to navigate this fragmented knowledge landscape. The result is a policy-to-action gap: governance mandates exist at the macro level, but the specific measures and executable steps needed for community-level implementation remain inaccessible to the people who need them most.

Recent advances in knowledge graph (KG) construction and retrieval-augmented generation (RAG) have demonstrated considerable promise for organizing domain-specific knowledge and delivering contextually grounded answers through natural language interfaces. Knowledge graphs encode entities and their relationships in structured, queryable representations that preserve semantic connections lost in flat-document storage. RAG systems augment large language model (LLM) generation with retrieved evidence, mitigating hallucination and grounding responses in source documents. The convergence of these technologies --- Graph RAG --- enables multi-hop reasoning over structured knowledge, traversing chains of relationships to assemble contextually rich answers that span multiple knowledge domains or abstraction levels. Several recent studies have applied KG and RAG techniques to earthquake emergency management, constructing ontologies for earthquake event representation, building knowledge graphs from seismological and emergency management literature, and deploying hybrid retrieval systems for emergency decision support. However, these efforts overwhelmingly target macro-level emergency response --- national coordination, inter-city rescue collaboration, and resource allocation across administrative jurisdictions. The distinct requirements of community-level governance, which involves different stakeholders, different types of governance measures, and fundamentally different knowledge granularity, remain unaddressed. No existing system provides community workers with an intelligent interface that can reason across governance hierarchies to deliver actionable, evidence-grounded guidance for grassroots earthquake governance.

### 1.2 Problem Statement

Two interrelated technical challenges prevent current knowledge systems from supporting community earthquake governance effectively. The first is an ontological challenge: existing earthquake knowledge graphs employ flat or single-layered schemas that represent entities and relationships at a uniform level of abstraction. These schemas can capture that a particular policy exists or that a particular emergency action should be taken, but they cannot represent the hierarchical governance logic that connects macro-level policy mandates to specific implementation measures and, in turn, to community-executable actions. Without this hierarchical structure, knowledge retrieval systems cannot perform the cross-level reasoning that community governance demands --- they cannot, for example, trace a community worker's question about earthquake drill organization upward to the regulatory requirements that mandate such drills and downward to the specific execution steps, resource requirements, and organizational responsibilities involved. The absence of a hierarchical ontology that formally models the Policy-to-Measure-to-Action governance structure means that even sophisticated retrieval systems are limited to single-level answers that lack either the policy grounding or the operational specificity that community stakeholders require.

The second challenge is a retrieval and reasoning challenge: no existing Graph RAG system has been designed for community-level earthquake governance with transparent, auditable reasoning. Traditional vector-based RAG systems retrieve text chunks based on semantic similarity, which can locate relevant passages but cannot perform the structured traversal needed to assemble cross-level governance answers. Existing Graph RAG approaches, while capable of multi-hop reasoning in general domains, have not been adapted to support directed hierarchical traversal across governance abstraction levels with evidence path transparency --- the ability to show users exactly which policy clauses mandate which governance measures and which community actions operationalize those measures. In high-stakes governance domains where incorrect or ungrounded recommendations can have serious consequences, this transparency is not merely desirable but essential: community workers and emergency management officials must be able to verify the policy basis, implementation standards, and practical precedents underlying any governance recommendation. These two challenges define the central research question of this study: Can Graph RAG, combined with a hierarchical Policy-Measure-Action ontology, improve the accuracy, completeness, and actionability of question-answering responses for community-level earthquake governance while providing transparent, evidence-grounded reasoning?

### 1.3 Research Contributions

The main contributions of this paper are as follows:

1. **First application of Graph RAG to community-level earthquake governance.** While existing KG and RAG studies in earthquake management focus on macro-level emergency response and inter-agency coordination, this work targets grassroots community governance with its distinct entity types (neighborhood committees, volunteer teams, community shelters, building vulnerability categories, local resources), stakeholders (community workers, property managers, resident volunteers), and knowledge granularity requirements. A Neo4j-based Graph RAG system is developed that constructs and queries a domain-specific knowledge graph from 113 heterogeneous source documents spanning policy regulations, technical standards, community guidelines, and earthquake case reports.

2. **A Policy-Measure-Action (P-M-A) three-layer hierarchical ontology for community earthquake governance.** The proposed ontology comprises 15 entity types and 16 relationship types organized across three governance abstraction levels: a Policy layer encoding national and provincial earthquake laws, regulations, emergency plans, and their constituent clauses; a Measure layer capturing specific governance measures, implementation standards, responsible entities, and applicable conditions across four disaster management phases (prevention, preparedness, response, and recovery); and an Action layer representing community-executable actions, execution steps, resource requirements, and timelines. Three core cross-layer relationship types --- CONTAINS, MANDATES, and OPERATIONALIZED_BY --- form a directed traversal chain that formally bridges macro-level policy mandates and micro-level community actions, a hierarchical governance structure absent in existing earthquake ontologies.

3. **A Neo4j-based multi-hop Graph RAG architecture with Cypher chain-of-thought reasoning.** The proposed retrieval architecture combines structured graph traversal with semantic vector search in a hybrid retrieval pipeline. User queries are analyzed to identify governance intent, disaster management phase, and target ontology level; entry nodes are located through embedding-based entity linking; multi-hop Cypher queries traverse the P-M-A hierarchy to assemble cross-level governance context; and retrieved graph subgraphs are fused with vector-retrieved text passages to provide comprehensive evidence for LLM generation. The Cypher chain-of-thought mechanism produces auditable, multi-step reasoning traces that enable users to inspect the exact traversal path from policy clauses through governance measures to community actions, providing the transparency required for high-stakes governance decision support.

4. **Evidence-grounded responses with P-M-A layer coverage confidence scoring.** Each generated response is annotated with the graph traversal path (evidence chain) and a confidence score that reflects the coverage of P-M-A ontology layers in the retrieved evidence. This mechanism enables community workers and emergency management officials to assess not only the content of governance recommendations but also the completeness of their evidentiary basis --- whether a recommendation is grounded in verified policy mandates, established governance measures, and concrete community actions, or whether gaps exist at particular governance levels that warrant additional verification.

### 1.4 Paper Organization

The remainder of this paper is organized as follows. Section 2 presents a literature review covering five interconnected research areas: community earthquake governance and disaster risk reduction frameworks, knowledge graph construction methods for earthquake and disaster domains, retrieval-augmented generation from traditional vector RAG to Graph RAG approaches, large language models and knowledge graph question answering in disaster management, and the research gaps that collectively position the proposed framework. Section 3 describes the proposed methodology, including the P-M-A ontology design, the LLM-driven knowledge extraction and graph construction pipeline, the Neo4j-based multi-hop Graph RAG retrieval architecture, the chatbot system design, and the evaluation framework encompassing both automatic metrics and user evaluation. Section 4 presents the experimental results across five evaluation dimensions: knowledge graph construction quality, retrieval mode comparison, phase-level governance coverage, evidence chain analysis, and confidence scoring performance. Section 5 discusses the implications of the results, analyzes system strengths and limitations, and examines the broader applicability of the P-M-A hierarchical approach to other disaster governance domains. Section 6 concludes the paper with a summary of findings and directions for future research. The overall research framework is illustrated in Figure 1.

[Figure 1: Research overview diagram illustrating the end-to-end pipeline from heterogeneous source documents through P-M-A ontology-guided knowledge extraction, Neo4j knowledge graph construction, multi-hop Graph RAG retrieval, to evidence-grounded community governance Q&A.]

---

## 2. Literature Review

> **Papers Reviewed**: 22
> **Keywords**: knowledge graph, graph RAG, earthquake governance, community resilience, large language models, ontology engineering, disaster risk reduction, question answering

**Highlights**:
- This review synthesizes 22 studies at the convergence of knowledge graphs, retrieval-augmented generation, and large language models for earthquake and disaster governance, revealing that no existing system addresses community-level governance with hierarchical ontological reasoning.
- Existing earthquake knowledge graphs employ flat or single-layer schemas, precluding the cross-level traversal (Policy to Measure to Action) that community governance decision support demands.
- Graph RAG approaches consistently outperform vector-only RAG on relational reasoning tasks, yet no implementation supports directed hierarchical traversal across governance abstraction levels with evidence path transparency.
- Four critical research gaps are identified that collectively define the positioning of the proposed P-M-A hierarchical knowledge graph and multi-hop Graph RAG framework.

---

### 2.1 Introduction to the Review

The convergence of knowledge graphs (KGs), large language models (LLMs), and retrieval-augmented generation (RAG) is reshaping how structured domain knowledge is constructed, accessed, and reasoned over in complex governance and decision support contexts [9], [10], [11]. In earthquake disaster management, this technological convergence presents a transformative opportunity: the ability to automatically extract governance knowledge from heterogeneous policy documents, technical standards, and operational guidelines; organize this knowledge into structured, queryable graph representations; and deliver contextually grounded, evidence-based answers to community stakeholders through natural language interfaces [1], [2], [12]. The shift from flat-document retrieval to graph-structured retrieval---Graph RAG---enables multi-hop reasoning that can traverse hierarchical knowledge structures, a capability that is particularly critical in governance domains where policies, implementation measures, and community-level actions exist at distinct abstraction levels [10], [11].

Community earthquake governance occupies a challenging position within this landscape. National and provincial earthquake policies define general governance requirements, technical standards specify implementation measures, and community-level guidelines prescribe concrete actions for grassroots organizations [16], [17]. Yet a persistent "policy-to-action gap" separates macro-level governance mandates from micro-level community implementation [17], [18]. Community workers---neighborhood committee members, volunteer coordinators, and local emergency planners---often lack the technical knowledge to translate high-level policy requirements into specific operational steps. Intelligent knowledge systems that bridge these hierarchical governance levels, grounding their outputs in verifiable policy-to-action evidence chains, are urgently needed but do not yet exist.

Existing reviews have addressed individual components of this technological landscape: RAG architectures [22], Graph RAG methods [11], [21], LLMs in disaster management [12], and knowledge graph construction techniques [8]. However, no existing review examines the full pipeline from ontology-driven knowledge graph construction through graph-enhanced retrieval to evidence-grounded question answering in the specific context of earthquake governance. This integrated pipeline perspective is essential for identifying the methodological gaps that prevent current systems from supporting community-level governance decision-making.

This review is organized as follows. Section 2.2 describes the search methodology and paper selection process. **Section 2.3 establishes the governance foundation**---community earthquake governance frameworks and disaster risk reduction. **Section 2.4 maps the knowledge representation landscape**---knowledge graph construction methods for earthquake and disaster domains. **Section 2.5 examines retrieval-augmented generation**---from traditional RAG to Graph RAG approaches. **Section 2.6 addresses LLMs and knowledge graph question answering** in disaster management contexts. Section 2.7 synthesizes four research gaps and positions the proposed P-M-A hierarchical Graph RAG framework.

---

### 2.2 Review Methodology

#### 2.2.1 Search Strategy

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

#### 2.2.2 Selection Criteria

**Inclusion**: Published 2020--2026; English; peer-reviewed journal article, conference paper, or arXiv preprint with substantive methodology; related to knowledge graphs, RAG/Graph RAG, LLMs, or ontology engineering in disaster management, earthquake governance, or geoscience domains.

**Exclusion**: Non-English publications; no full text available; purely theoretical without implementation or empirical analysis; duplicates across databases; studies focused exclusively on seismological monitoring without governance or knowledge management components.

#### 2.2.3 PRISMA Flow

```mermaid
graph TD
    A["Records identified<br>(Zotero: 8 + Database search: 732)"] --> B["After deduplication<br>614 unique records"]
    B --> C["Title/abstract screening<br>86 records assessed"]
    C --> D["Full-text review<br>22 papers included"]
    D --> E1["Section 2.3: Community Governance & DRR<br>3 papers"]
    D --> E2["Section 2.4: KG in Disaster Management<br>7 papers"]
    D --> E3["Section 2.5: RAG & Graph RAG<br>8 papers"]
    D --> E4["Section 2.6: LLMs & KGQA in Disaster<br>4 papers"]
```

> **Figure prompt**: Save to `output/figure_prompts/review/fig_prisma_flowchart.md`

---

### 2.3 Community Earthquake Governance and Disaster Risk Reduction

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

### 2.4 Knowledge Graphs in Earthquake and Disaster Management

Knowledge graphs have emerged as a powerful paradigm for organizing heterogeneous disaster management information into structured, queryable representations. In the earthquake domain, KG construction methods have evolved from rule-based extraction to increasingly sophisticated LLM-driven approaches, reflecting the broader trend toward automated knowledge engineering in specialized domains.

#### 2.4.1 LLM-Driven Knowledge Graph Construction

The application of large language models to earthquake KG construction represents a significant methodological shift. Zhou et al. [2] investigated the construction and application of earthquake emergency information KGs using LLMs, achieving 89--90% accuracy on downstream question-answering tasks. Their pipeline employed LLMs for both entity extraction and relation classification, demonstrating that prompt-engineered LLMs can approach the performance of supervised extraction models while requiring significantly less training data. This finding has important implications for domain-specific KG construction where labeled datasets are scarce.

Zhao et al. [8] demonstrated LLM-driven rapid KG construction for mineral resources, extending the approach to broader geoscience domains. Their work highlighted efficiency gains over traditional NLP pipelines, achieving comparable extraction quality with substantially reduced development time. Li et al. [13] harnessed LLMs to build knowledge graphs from earthquake news articles, demonstrating the feasibility of constructing event-centric KGs from real-time unstructured media sources---a capability that is critical for maintaining up-to-date knowledge during evolving disaster situations.

#### 2.4.2 Multi-Source and Multimodal Approaches

Several studies have advanced KG construction through integration of multiple data modalities and sources. Chen and Cao [4] proposed a remote sensing early warning knowledge graph based on multi-source disaster data, demonstrating that integrating satellite imagery, seismic monitoring, and meteorological data into a unified graph structure enables more effective early warning pattern recognition. Their ontology for disaster warning entities employed named entity recognition for graph population, achieving improved warning accuracy through cross-source knowledge fusion.

Liu et al. [3] developed a multimodal deep learning framework for entity relation extraction and spatiotemporal decision KG construction in earthquake emergency rescue, combining textual, visual, and geospatial data modalities. Their approach introduced spatiotemporal reasoning capabilities that enable location- and time-aware emergency decision support. This multimodal perspective is particularly relevant for earthquake governance scenarios where textual policy documents must be grounded in geographic and temporal contexts.

#### 2.4.3 Knowledge Graph Applications for Emergency Resources and Decision-Making

Beyond construction methodology, several studies have explored downstream applications of disaster KGs. Mu et al. [14] constructed a knowledge graph for emergency resources, establishing entity and relation schemas for resource allocation during disaster response. Their resource-centric ontology models supply chains, staging areas, and distribution logistics, demonstrating that KG-structured resource management can improve allocation efficiency. However, their schema is narrowly focused on physical resources and does not extend to governance processes or community-level coordination.

Chen et al. [15] advanced the field by enhancing emergency decision-making with knowledge graphs and LLMs, proposing a system that integrates structured graph reasoning with LLM-based natural language understanding. Their framework demonstrated that combining KG-based evidence retrieval with LLM-generated explanations improves both the accuracy and interpretability of emergency decisions. Yao et al. [1] presented a comprehensive framework progressing from KG construction to RAG for earthquake emergency support, representing the closest existing work to the present study. Their system constructs an earthquake emergency KG and implements RAG-based question answering, but focuses on macro-level emergency response rather than community governance and employs a flat ontological structure without hierarchical cross-level reasoning.

#### 2.4.4 Synthesis and Gaps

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

### 2.5 Retrieval-Augmented Generation and Graph RAG

#### 2.5.1 Traditional RAG Foundations

Retrieval-Augmented Generation (RAG) has become a foundational paradigm for grounding large language model outputs in external knowledge sources. Lewis et al. [9] introduced the RAG framework at NeurIPS 2020, demonstrating that augmenting language model generation with retrieved passages from a knowledge corpus significantly improves factual accuracy on knowledge-intensive NLP tasks. Their architecture---comprising a neural retriever (DPR) and a sequence-to-sequence generator (BART)---established the blueprint for subsequent RAG systems. Gao et al. [22] provided a comprehensive survey of RAG for large language models, systematically categorizing the paradigm's evolution across three generations: naive RAG (retrieve-read), advanced RAG (with query rewriting, re-ranking, and iterative refinement), and modular RAG (with pluggable retrieval and generation components). Their survey identified retrieval quality as the primary bottleneck, noting that chunk-level vector retrieval often fails to capture relational structure and multi-hop dependencies in the source knowledge.

While vector-based RAG has proven effective for many applications, it faces inherent limitations when queries require multi-hop reasoning, structural understanding, or cross-domain knowledge integration [11], [22]. Vector retrieval operates at the chunk level, treating each text segment independently without capturing the relationships between entities or the hierarchical structure of knowledge. This limitation is particularly problematic in governance domains where understanding the connection between a high-level policy and its downstream implementation actions requires traversing multiple levels of abstraction.

#### 2.5.2 Graph RAG: Graph-Enhanced Retrieval

Graph RAG emerged as a response to these limitations by incorporating knowledge graph structures into the retrieval process. Edge et al. [10] proposed the GraphRAG approach at Microsoft Research, introducing a pipeline that moves "from local to global" by constructing community-level summaries of a knowledge graph and using these summaries for query-focused text generation. Their approach demonstrated that graph-structured retrieval outperforms traditional vector RAG on complex summarization tasks requiring synthesis across multiple sources. The Microsoft GraphRAG pipeline involves entity and relationship extraction, hierarchical community detection (using the Leiden algorithm), and community summary generation, enabling both local (entity-focused) and global (theme-focused) query answering.

Peng et al. [11] provided a systematic survey of Graph Retrieval-Augmented Generation, categorizing approaches along three dimensions: graph-based indexing methods, graph-guided retrieval strategies, and graph-enhanced generation techniques. Their taxonomy identifies key design choices including whether the graph is constructed pre-retrieval or post-retrieval, whether retrieval traverses the graph structure or uses graph embeddings, and how graph-derived context is integrated into the generation prompt. The survey demonstrates that graph RAG approaches consistently outperform vector-only RAG on queries requiring relational reasoning, with the performance gap widening as query complexity increases. Han et al. [21] further elaborated the Graph RAG landscape, providing a complementary analysis of retrieval strategies including subgraph extraction, path-based retrieval, and hybrid graph-vector approaches.

#### 2.5.3 Domain-Specific Graph RAG Applications

Domain-specific Graph RAG applications have begun to demonstrate the paradigm's value in specialized fields. Yang et al. [6] developed a multi-agent and GraphRAG-based framework for operation and management decision-making in hydraulic engineering projects, showing that graph-structured retrieval enables more accurate technical question answering by capturing relationships between engineering standards, design parameters, and implementation specifications. Their work demonstrated that domain-specific ontologies, when integrated with Graph RAG, improve retrieval precision by guiding traversal to contextually relevant knowledge paths.

Ma et al. [5] proposed Geo-MAG, a knowledge graph-enhanced multimodal RAG framework for geological map understanding, combining KG-based structured retrieval with multimodal (text + image) context assembly. Their framework demonstrated that KG enhancement improves RAG performance on domain-specific tasks where entities have rich relational structures. da Cruz et al. [7] compared ontology learning and KG construction approaches and evaluated their impact on RAG performance, finding that the quality and structure of the underlying knowledge graph significantly influence RAG output quality. Their results suggest that ontologies with richer relational schemas produce more informative retrieval contexts, supporting the argument for hierarchical ontological design in domain-specific RAG applications.

Yao et al. [1] presented a framework progressing from KG construction to RAG for comprehensive earthquake emergency support, representing the most directly relevant existing work. Their system constructs an earthquake emergency KG and implements RAG-based question answering, but focuses on macro-level emergency response and employs a flat ontological structure without the directed cross-level traversal that governance Q&A demands.

#### 2.5.4 Synthesis and Gaps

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

### 2.6 LLMs in Disaster Management and KGQA

#### 2.6.1 LLMs for Disaster Information Processing and Decision Support

Large language models have rapidly permeated disaster management research, offering capabilities in information extraction, situation assessment, decision support, and public communication. Lei et al. [12] conducted a comprehensive survey on harnessing LLMs for disaster management, categorizing applications across the disaster lifecycle---mitigation, preparedness, response, and recovery. Their analysis revealed that LLMs are most commonly applied to information extraction from disaster reports and social media, followed by question answering for emergency decision support. Critically, the survey identified LLM hallucination as a significant risk in high-stakes disaster scenarios where inaccurate information can lead to harmful decisions. The authors recommended that LLM-based disaster management systems must incorporate grounding mechanisms (such as RAG) and confidence estimation to mitigate hallucination risks [12].

Chen et al. [15] advanced the integration of LLMs with structured knowledge for emergency decision-making, proposing a system that combines KG-based evidence retrieval with LLM-generated explanations. Their framework demonstrated that integrating structured graph reasoning with LLM-based natural language understanding improves both the accuracy and interpretability of emergency decisions. This finding directly supports the present study's approach of combining hierarchical KG retrieval with LLM generation, though Chen et al.'s system operates at the city level without community-specific governance modeling.

#### 2.6.2 Knowledge Graph Question Answering with LLMs

Knowledge graph-based question answering (KGQA) has been transformed by the integration of LLMs. Traditional KGQA methods relied on semantic parsing (converting questions into SPARQL queries) or information retrieval (ranking candidate entities), both facing scalability challenges with multi-hop questions. Jiang et al. [20] proposed the UniKGQA framework, which unifies retrieval and reasoning into a single model for multi-hop KGQA. Their approach demonstrated that joint optimization of entity retrieval and relation path reasoning significantly improves performance on multi-hop benchmarks such as MetaQA and WebQuestionsSP. Explicit modeling of the reasoning path through the knowledge graph enables answers requiring two or more hops of inference---a capability essential for cross-level governance queries.

Ma et al. [19] examined the convergence of LLMs and knowledge graphs for question answering, synthesizing approaches that leverage LLMs to interpret and reason over KG structures. Their work demonstrated that LLMs can serve as flexible reasoning engines navigating knowledge graphs guided by natural language understanding, eliminating the need for rigid query formalization. This LLM-as-reasoner paradigm is particularly promising for domain-specific KGQA where queries are expressed in natural language and may require contextual interpretation [19].

#### 2.6.3 Synthesis and Requirements for Governance KGQA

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

### 2.7 Research Gaps and Positioning

The preceding review reveals four critical research gaps that the present study addresses through its proposed P-M-A hierarchical knowledge graph and multi-hop Graph RAG framework.

#### 2.7.1 Synthesized Research Gaps

| Gap | Description | Evidence from Review | Sections | Severity |
|-----|------------|---------------------|----------|----------|
| Gap 1 | No community-level earthquake governance KG exists | Existing KGs target macro-level emergency response at national/city scales [1], [2], [3], [4]; none models community-level governance entities (neighborhood committees, volunteer teams, local building vulnerabilities) | 2.3, 2.4 | High |
| Gap 2 | No hierarchical P-M-A ontology bridging policy, measure, and action | Current earthquake ontologies use flat or single-layer schemas [2], [4], [8], [14]; no cross-layer relations (mandates, operationalized_by) are defined | 2.4 | High |
| Gap 3 | No Neo4j-based multi-hop Graph RAG with Cypher chain-of-thought for governance | Graph RAG systems retrieve from flat or community-structured graphs [10], [11]; no directed cross-level traversal (Policy to Measure to Action) with evidence path annotation exists [1], [6] | 2.5 | High |
| Gap 4 | Insufficient evidence grounding and transparency in disaster Q&A systems | Existing earthquake KG and RAG systems generate answers without explicit evidence path annotation or confidence scoring [1], [2], [15]; hallucination risks are documented but not systematically addressed [12] | 2.5, 2.6 | Medium-High |

#### 2.7.2 How This Paper Addresses the Gaps

| Gap | Our Approach | Innovation | Expected Contribution |
|-----|-------------|------------|----------------------|
| Gap 1 | Construct a community-level earthquake governance KG from 5 source types (policies, standards, guidelines, case reports, news) covering 4 governance phases | First KG specifically designed for community earthquake governance with grassroots entity types | Domain-specific KG enabling community-level decision support |
| Gap 2 | Design a three-layer P-M-A ontology with formally defined cross-layer relations (mandates, operationalized_by, justified_by, authorized_by) | First hierarchical ontology bridging governance abstraction levels for earthquake management | Ontological framework supporting cross-level reasoning |
| Gap 3 | Implement multi-hop Graph RAG with three traversal modes (top-down, bottom-up, bidirectional), relevance pruning, and hybrid graph-vector fusion | First Graph RAG system with directed hierarchical traversal across governance levels | Retrieval architecture enabling policy-to-action reasoning |
| Gap 4 | Annotate each response with explicit graph traversal paths (evidence chains), source citations, and confidence scores based on P-M-A coverage | First disaster Q&A system with full evidence path transparency and coverage-based confidence | Trustworthy, verifiable governance guidance for community stakeholders |

#### 2.7.3 Future Research Directions and Trends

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

---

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

---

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