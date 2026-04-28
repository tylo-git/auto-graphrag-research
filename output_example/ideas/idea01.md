# Research Idea: Graph RAG-Enhanced Community Earthquake Governance

**Generated**: 2026-03-20
**Validated**: 2026-03-20
**Status**: Validated — passed deep search + GPT cross-review
**Target Journal**: Advanced Engineering Informatics (Q1)
**Innovation Type**: Application Innovation + Method Enhancement
**Paper Language**: English

## 1. Research Background

Earthquake disasters pose severe threats to community safety and socioeconomic stability. Effective community-level earthquake governance — spanning prevention, preparedness, response, and recovery — requires rapid access to structured, actionable knowledge drawn from national policies, technical standards, and practical case studies. However, existing knowledge resources in earthquake governance are fragmented across heterogeneous sources (government documents, academic literature, news reports, community records), making it difficult for grassroots community workers (neighborhood committees, community volunteers, property managers) to locate and apply relevant governance measures in a timely manner.

Recent advances in knowledge graph (KG) construction and retrieval-augmented generation (RAG) have shown promise in organizing domain-specific knowledge for question answering and decision support. Several studies have applied KG+RAG to earthquake emergency management at the macro level — constructing ontologies for general earthquake emergency cycles and building hybrid retrieval systems for emergency decision-making. However, these efforts focus on national or city-level emergency response and overlook the distinct needs of community-level governance, which involves different stakeholders, different types of measures (e.g., community drills, building vulnerability assessment, neighborhood evacuation planning), and different knowledge granularity.

Furthermore, existing earthquake ontologies are typically flat or single-layered, failing to capture the hierarchical relationship between macro-level policies and micro-level community actions. This policy-to-action gap means that even when relevant policies exist, community workers struggle to translate them into executable governance measures. There is a clear need for a hierarchical knowledge representation that bridges national policies, specific governance measures, and community-executable actions, combined with an intelligent retrieval system that can reason across these levels.

## 2. Core Research Question

**Primary RQ**: Can Graph RAG, combined with a hierarchical "Policy-Measure-Action" (P-M-A) ontology, significantly improve the accuracy, relevance, and actionability of Q&A responses for community-level earthquake governance compared to traditional vector-based RAG and pure LLM approaches?

**Sub-questions**:
- RQ1: How should a domain ontology be designed to capture the hierarchical relationship between earthquake governance policies, measures, and community actions across four governance phases?
- RQ2: How can multi-hop Graph RAG retrieval effectively traverse the P-M-A hierarchy to generate cross-level, contextually rich responses?
- RQ3: What is the comparative performance of Graph RAG vs. traditional RAG vs. pure LLM for community earthquake governance Q&A?
- RQ4: How do community workers perceive the usability and trustworthiness of the proposed system?

## 3. Innovation Points

- **Innovation 1 — Novel Application Scenario**: First application of Graph RAG to community-level earthquake governance. Existing KG+RAG earthquake research focuses on macro-level emergency response; this work targets grassroots community governance with distinct entity types (neighborhood committees, volunteer teams, community shelters, building vulnerability categories, local resources) and stakeholders. No existing paper addresses this specific granularity level.

- **Innovation 2 — Policy-Measure-Action (P-M-A) Hierarchical Ontology**: A three-layer ontology that formally maps:
  - **Policy Layer**: National/provincial earthquake laws, regulations, emergency plans → policy clauses → management requirements
  - **Measure Layer**: Specific governance measures → implementation standards → responsible entities → applicable conditions
  - **Action Layer**: Community-executable actions → execution steps → resource requirements → timelines
  This hierarchical design bridges the gap between abstract policies and concrete community actions, which is absent in existing earthquake ontologies.

- **Innovation 3 — Multi-Hop Graph RAG Retrieval**: A retrieval strategy that combines graph traversal with semantic search to support cross-level reasoning:
  1. Query analysis and level identification
  2. Entry node location at the appropriate ontology level
  3. Multi-hop traversal across P-M-A levels
  4. Cross-level context aggregation
  5. LLM generation with evidence path and confidence annotation
  This goes beyond single-hop retrieval used in existing earthquake KG+RAG systems.

- **Innovation 4 — Evidence-Grounded Response with Confidence**: Each generated response includes the graph traversal path (evidence chain) and confidence score, enhancing trustworthiness for high-stakes disaster governance scenarios.

## 4. Proposed Methodology Overview

### 4.1 Data Collection Strategy

| Data Type | Source | Format | Expected Volume | Purpose |
|-----------|--------|--------|-----------------|---------|
| National policies | 《防震减灾法》, State Council emergency plans, provincial regulations | PDF/HTML | 30-50 documents | Policy Layer entities |
| Technical standards | Earthquake prevention technical standards, building codes | PDF | 20-30 documents | Measure Layer entities |
| Community guidelines | Community emergency plan templates, drill guidelines | PDF/DOC | 30-50 documents | Action Layer entities |
| Academic papers | CNKI, Web of Science (earthquake community governance) | PDF | 50-80 papers | Cross-layer knowledge |
| Case studies | Earthquake post-disaster reports (Wenchuan, Lushan, Jiuzhaigou, Jishishan, Dingri) | PDF/HTML | 10-20 cases | Practical governance evidence |
| News reports | Earthquake news from authoritative media | HTML | 100-200 articles | Supplementary evidence |

**Data languages**: Chinese (primary, for policies/community data) and English (for academic papers)

### 4.2 Ontology Design Direction — P-M-A Three-Layer Ontology

**Design approach**: Top-down (domain expert guided) + Bottom-up (data-driven refinement)

**Policy Layer**:
- Entities: Law, Regulation, EmergencyPlan, PolicyClause, ManagementRequirement
- Attributes: jurisdiction, effective_date, version, scope
- Relations: contains, supersedes, references

**Measure Layer**:
- Entities: GovernanceMeasure, ImplementationStandard, ResponsibleEntity, ApplicableCondition, GovernancePhase
- Attributes: phase (prevention/preparedness/response/recovery), priority, resource_requirement
- Relations: implements(Policy→Measure), requires, applies_to, belongs_to_phase

**Action Layer**:
- Entities: CommunityAction, ExecutionStep, ResourceNeed, Timeline, CommunityOrganization, BuildingType, PopulationGroup
- Attributes: difficulty_level, estimated_duration, required_personnel
- Relations: operationalizes(Measure→Action), performed_by, targets, requires_resource, has_step

**Cross-layer relations**:
- Policy *mandates* → Measure *operationalized_by* → Action
- Action *justified_by* → Measure *authorized_by* → Policy

**Four governance phases** (each with phase-specific entities):
1. Prevention (风险评估, 隐患排查, 抗震加固)
2. Preparedness (应急演练, 物资储备, 预案编制)
3. Response (疏散转移, 搜救协调, 信息上报)
4. Recovery (损失评估, 临时安置, 恢复重建)

### 4.3 Knowledge Graph Construction

- **Extraction method**: LLM-driven (prompt-based) entity and relation extraction guided by P-M-A ontology schema
- **LLM**: GPT-4 / Claude API with structured output (JSON schema constrained)
- **Graph database**: Neo4j (primary) or NetworkX (lightweight alternative)
- **Knowledge fusion**: Entity alignment via embedding similarity + LLM verification; duplicate removal; cross-source consistency check
- **Expected scale**: 2,000-5,000 entities, 5,000-15,000 relations

### 4.4 Graph RAG Strategy — Multi-Hop Retrieval

**Architecture**: Hybrid retrieval combining structured graph traversal + semantic vector search

**Retrieval pipeline**:
1. **Query Understanding**: LLM parses user query → identifies intent, governance phase, and target ontology level(s)
2. **Entity Linking**: Map query terms to KG entities via embedding matching + graph entity index
3. **Multi-Hop Graph Traversal**:
   - If query is at Action level: retrieve Action nodes → traverse up to Measure and Policy for context
   - If query is at Policy level: traverse down through Measure to Action for executable recommendations
   - If cross-level: bidirectional traversal with relevance-based pruning
4. **Semantic Augmentation**: Supplement graph results with vector-retrieved text chunks from source documents
5. **Context Assembly**: Merge graph-retrieved subgraph context + vector-retrieved passages, with source attribution
6. **LLM Generation**: Generate response with evidence path annotation and confidence score

**Key design choices**:
- Maximum hop depth: 3 (Policy→Measure→Action)
- Relevance pruning at each hop to control context size
- Source attribution for every claim in the response

### 4.5 Chatbot / Q&A System

- **Target users**: Community workers (居委会工作人员), community volunteers (社区志愿者), property managers (物业管理人员)
- **Interface**: Web-based chat interface (Streamlit or Gradio)
- **Interaction design**:
  - Natural language input in Chinese
  - Structured response with: answer + policy basis + recommended actions + evidence path
  - Follow-up capability for clarification
- **Example interaction**:
  - User: "老旧小区如何进行防震准备？" (How should old residential communities prepare for earthquakes?)
  - System: Retrieves from KG → Policy basis (building code requirements) → Measures (seismic assessment, reinforcement standards) → Actions (community申报流程, assessment checklist, reinforcement funding application) → Generates structured response with evidence chain

### 4.6 Evaluation Plan

#### Automatic Evaluation

**Ablation study** (5 configurations, if subagent-executable):
| Config | Description |
|--------|-------------|
| C1: Pure LLM | Direct LLM generation without retrieval |
| C2: Vector RAG | Traditional chunk-based vector retrieval + LLM |
| C3: Graph RAG (flat) | Single-layer KG retrieval + LLM |
| C4: Graph RAG + P-M-A | Hierarchical KG retrieval + LLM |
| C5: Graph RAG + P-M-A + Multi-hop | Full proposed system |

**Simplified comparison** (fallback if ablation too complex):
| Config | Description |
|--------|-------------|
| Baseline 1 | Pure LLM (no retrieval) |
| Baseline 2 | Traditional Vector RAG |
| Proposed | Graph RAG + P-M-A + Multi-hop |

**Metrics**:
- Accuracy: correctness of factual claims (expert-judged)
- Relevance: relevance to the query and governance phase
- Completeness: coverage of policy basis + measures + actions
- Faithfulness: consistency with source documents (no hallucination)
- Citation correctness: accuracy of evidence path references
- Response latency

#### Gold QA Benchmark (Mock Version — to be supplemented by user)

A mock dataset of 50 community earthquake governance questions across 4 phases:

**Prevention phase (12 questions)**:
1. 社区如何开展地震风险评估？ (How should a community conduct earthquake risk assessment?)
2. 老旧小区建筑抗震鉴定的流程是什么？ (What is the procedure for seismic assessment of old buildings?)
3. 社区地震隐患排查应包含哪些内容？ (What should community earthquake hazard investigation cover?)
4. 社区建筑加固的申报流程和资金来源？ (Application process and funding for community building reinforcement?)
5. 哪些类型的建筑需要优先进行抗震加固？ (Which building types need priority seismic reinforcement?)
6. 社区如何建立地震风险档案？ (How to establish community earthquake risk files?)
7. 社区防震减灾宣传教育如何开展？ (How to conduct community earthquake prevention education?)
8. 地震重点监视防御区的社区有什么特殊要求？ (Special requirements for communities in earthquake monitoring zones?)
9. 社区如何配合地震部门开展地震前兆监测？ (How to cooperate with seismological agencies for precursor monitoring?)
10. 新建社区建筑的抗震设防标准是什么？ (Seismic fortification standards for new community buildings?)
11. 社区如何组织居民参与防震知识竞赛？ (How to organize residents for earthquake knowledge competitions?)
12. 社区防震减灾示范创建的标准和流程？ (Standards and process for earthquake prevention demonstration community?)

**Preparedness phase (13 questions)**:
13. 社区应急预案应包含哪些核心内容？ (Core content of community emergency plan?)
14. 社区地震应急演练如何组织和实施？ (How to organize community earthquake drills?)
15. 社区应急物资储备的种类和数量标准？ (Types and quantity standards for emergency supplies?)
16. 社区应急避难场所如何选址和标识？ (How to select and mark community emergency shelters?)
17. 社区志愿者救援队伍如何组建和培训？ (How to form and train community volunteer rescue teams?)
18. 社区应急通讯系统如何建立？ (How to establish community emergency communication systems?)
19. 社区老年人和残障人员的应急准备措施？ (Emergency preparedness for elderly and disabled residents?)
20. 社区如何制定地震疏散路线图？ (How to develop community earthquake evacuation route maps?)
21. 社区应急预案多久进行一次修订？ (How often should community emergency plans be revised?)
22. 社区如何与周边医院、消防站建立联动机制？ (How to establish coordination with nearby hospitals and fire stations?)
23. 社区地震应急包应该包含哪些物品？ (What should a community earthquake emergency kit contain?)
24. 学校和幼儿园所在社区的特殊应急准备？ (Special preparedness for communities with schools and kindergartens?)
25. 社区如何组织夜间地震应急演练？ (How to organize nighttime earthquake emergency drills?)

**Response phase (13 questions)**:
26. 地震发生后社区应如何组织紧急疏散？ (How to organize emergency evacuation after earthquake?)
27. 社区如何开展震后初步搜救？ (How to conduct initial post-earthquake search and rescue?)
28. 社区震后信息收集和上报流程？ (Post-earthquake information collection and reporting process?)
29. 社区临时避难场所如何管理和运营？ (How to manage temporary shelters?)
30. 震后社区如何进行建筑安全快速评估？ (Rapid building safety assessment after earthquake?)
31. 社区如何组织震后医疗急救和转运伤员？ (How to organize post-earthquake medical care and casualty transport?)
32. 震后社区治安维护和秩序管理？ (Post-earthquake community security and order management?)
33. 社区如何应对地震引发的次生灾害（火灾、燃气泄漏）？ (How to handle secondary disasters: fire, gas leaks?)
34. 震后社区如何发布信息和安抚居民情绪？ (Post-earthquake information release and psychological support?)
35. 社区如何协调外部救援力量的进入和对接？ (How to coordinate external rescue forces?)
36. 震后社区供水、供电、通讯中断时的应急措施？ (Emergency measures when water/power/communication is cut?)
37. 余震期间社区应采取哪些持续防护措施？ (Protective measures during aftershocks?)
38. 社区如何做好受灾群众的临时生活保障？ (Temporary living support for affected residents?)

**Recovery phase (12 questions)**:
39. 社区震后损失评估如何开展？ (How to conduct post-earthquake damage assessment?)
40. 社区居民临时安置方案有哪些？ (Temporary resettlement options for residents?)
41. 震后社区房屋维修加固的组织流程？ (Process for post-earthquake building repair and reinforcement?)
42. 社区如何帮助居民申请灾后救助和保险理赔？ (Helping residents apply for disaster relief and insurance claims?)
43. 震后社区心理援助和危机干预如何开展？ (Post-earthquake psychological support and crisis intervention?)
44. 社区恢复重建规划应考虑哪些因素？ (Factors in community reconstruction planning?)
45. 社区如何总结地震应对经验教训？ (How to summarize earthquake response lessons learned?)
46. 震后社区如何恢复正常生活秩序？ (How to restore normal community life after earthquake?)
47. 社区如何防止震后疫情发生？ (How to prevent epidemic outbreaks after earthquake?)
48. 震后社区基础设施修复的优先级排序？ (Priority ranking for post-earthquake infrastructure repair?)
49. 社区如何组织灾后互助和捐赠管理？ (How to organize post-disaster mutual aid and donation management?)
50. 社区如何根据震害经验修订应急预案？ (How to revise emergency plans based on earthquake experience?)

**Benchmark format** (each question):
```
{
  "id": "Q01",
  "question": "...",
  "phase": "prevention|preparedness|response|recovery",
  "difficulty": "single-hop|multi-hop|cross-level",
  "expected_levels": ["Policy", "Measure", "Action"],
  "reference_answer": "[TO BE FILLED BY DOMAIN EXPERT]",
  "evidence_sources": ["[TO BE FILLED]"],
  "evaluation_criteria": {
    "accuracy": "[TO BE FILLED]",
    "completeness": "[TO BE FILLED]",
    "actionability": "[TO BE FILLED]"
  }
}
```

> **Note**: Reference answers, evidence sources, and evaluation criteria are to be supplemented by the user with domain expertise. The question set and structure above serve as the scaffold.

#### User Evaluation

- Participants: 5-10 community workers (if available)
- Tasks: Answer 10 representative questions using C1/C2/Proposed, rate on 5-point Likert scale
- Dimensions: usefulness, accuracy, clarity, trustworthiness, willingness to use
- Fallback: If real community workers unavailable, use expert evaluation by researchers with earthquake governance knowledge

## 5. Expected Results & Contributions

### Theoretical contributions:
1. A formal P-M-A (Policy-Measure-Action) three-layer ontology for community earthquake governance, bridging macro policy and micro community action
2. A multi-hop Graph RAG retrieval framework for cross-level knowledge reasoning in governance domains
3. An evidence-grounded response generation approach with graph path annotation for high-stakes Q&A

### Practical contributions:
1. A functional chatbot prototype for community earthquake governance decision support
2. A reusable earthquake community governance knowledge graph
3. A gold QA benchmark dataset for community earthquake governance (with expert annotations)

### Expected findings:
- Graph RAG + P-M-A outperforms traditional RAG by 15-25% on multi-hop and cross-level queries
- Hierarchical ontology improves action-level recommendation completeness
- Evidence path annotation increases user trust in system recommendations

## 6. Data Requirements

| Data Type | Source | Format | Volume | Purpose |
|-----------|--------|--------|--------|---------|
| National earthquake laws | Government websites | PDF/HTML | 5-10 | Policy Layer |
| Provincial regulations | Government websites | PDF/HTML | 10-20 | Policy Layer |
| Emergency plans | Government/community portals | PDF/DOC | 20-30 | Policy + Measure Layer |
| Technical standards | Standards databases | PDF | 15-25 | Measure Layer |
| Community guidelines | Community governance portals | PDF/DOC | 20-40 | Measure + Action Layer |
| Academic papers | CNKI, WoS, Scopus | PDF | 50-80 | All Layers |
| Earthquake case reports | Government reports, USGS, CENC | PDF/HTML | 10-20 | All Layers |
| News reports | Xinhua, People's Daily, etc. | HTML | 100-200 | Supplementary |

## 7. Technical Feasibility

### Tools & APIs:
- LLM: OpenAI GPT-4 API or Claude API (for extraction + generation)
- Graph DB: Neo4j Community Edition (free) or NetworkX (Python)
- Vector DB: FAISS or ChromaDB
- RAG framework: LangChain or LlamaIndex
- Frontend: Streamlit or Gradio
- Evaluation: Custom scripts + human evaluation forms

### Compute requirements:
- LLM API costs: estimated $50-200 for full pipeline
- Local compute: standard machine sufficient (no GPU training needed)
- Storage: < 10GB for full KG + vector store

### Risks:
| Risk | Likelihood | Mitigation |
|------|-----------|------------|
| Community-level data scarcity | Medium | Supplement with policy documents + academic guidelines |
| Knowledge extraction errors | Medium | Ontology-guided prompting + human verification sample |
| Multi-hop retrieval noise | Medium | Relevance pruning + maximum hop depth limit |
| Policy temporal validity | Low | Version metadata in ontology |
| Evaluation participant recruitment | Medium | Fallback to expert evaluation |

## 8. Literature Review Framework

Topics to cover in the literature review:

1. **Earthquake disaster management and community governance**
   - Community resilience frameworks
   - Multi-phase disaster governance models
   - Community-based disaster risk reduction (CBDRR)

2. **Knowledge graphs in disaster management**
   - Earthquake KG construction methods
   - Disaster ontology design
   - Emergency resource and event KGs

3. **Retrieval-augmented generation (RAG)**
   - Traditional vector RAG
   - Graph RAG approaches (Microsoft GraphRAG, LightRAG, etc.)
   - Multi-hop retrieval and reasoning
   - Ontology-driven RAG

4. **LLMs in disaster management**
   - LLM-based information extraction for disaster domains
   - LLM-powered decision support systems
   - Hallucination and reliability in high-stakes domains

5. **Knowledge graph-based question answering (KGQA)**
   - KGQA methods and benchmarks
   - Chatbot systems with KG backends
   - User evaluation of KG-based Q&A systems

## 9. Significance & Impact

**Who benefits**:
- **Community workers**: Direct access to structured, actionable earthquake governance knowledge without needing to search through fragmented policy documents
- **Emergency management departments**: Improved community-level preparedness reduces response burden
- **Researchers**: Reusable ontology, KG, and benchmark for community disaster governance research
- **Other disaster domains**: P-M-A ontology and multi-hop Graph RAG approach are transferable to flood, fire, typhoon, and other disaster governance scenarios

**Broader impact**:
- Bridges the "last mile" gap between national earthquake policies and community-level implementation
- Demonstrates Graph RAG's value in governance domains beyond general knowledge Q&A
- Contributes to community resilience building through AI-powered knowledge services

## 10. Validation Record

### Deep Search Results

| # | Paper/Source | Year | Venue | Overlap | Differentiation |
|---|-------------|------|-------|---------|-----------------|
| 1 | From KG construction to RAG: earthquake emergency support | 2025 | Geo-Information Science | High | Macro emergency vs. our community governance; no hierarchical ontology |
| 2 | Ontology-Driven Graph RAG for Legal Norms | 2025 | arxiv | Medium | Legal domain vs. earthquake governance; similar hierarchical approach but completely different domain |
| 3 | Earthquake event KG construction and reasoning | 2024 | Geomatics, NHR | Low | KG only, no RAG/chatbot |
| 4 | Urban agglomeration rescue collaboration KG | 2025 | ScienceDirect | Low | Inter-city rescue, not community governance |
| 5 | Emergency resources KG | 2024 | IJIS | Low | Resources only, no Graph RAG |
| 6 | Disaster management ontology | 2023 | Scientific Reports | Low | General disaster ontology, no RAG |
| 7 | LLM-empowered KG for building health resilience | 2025 | AEI | Low | Building health domain, not earthquake governance |
| 8 | HopRAG: Multi-Hop Reasoning RAG | 2025 | arxiv | Low | General multi-hop RAG method, not disaster domain |
| 9 | LLMs for disaster management survey | 2025 | arxiv | Low | Survey paper, identifies gaps we address |
| 10 | Multimodal earthquake KG with spatiotemporal decision | 2025 | Scientific Reports | Low | Multimodal + spatiotemporal, not community governance |

### GPT Cross-Review

- Scores: Novelty 6/10, Feasibility 7/10, Significance 8/10, Methodology 6/10, Data 6/10
- Verdict: REVISE (major revision)
- Key feedback: Strengthen ablation design, build gold QA benchmark, add governance-grade robustness (confidence + evidence path)
- Actions taken: All 3 suggestions incorporated into final idea design

### Modifications During Validation

| Issue | Source | Change Made | User Approved |
|-------|--------|-------------|---------------|
| Technical contribution insufficient | GPT review + Claude assessment | Added P-M-A hierarchical ontology from Idea B | Yes |
| Evaluation too weak | GPT review | Added ablation study design (5 configs, with fallback to 3) | Yes |
| No benchmark dataset | GPT review | Added gold QA benchmark (50 questions, mock version) | Yes |
| Reliability concern for high-stakes domain | GPT review | Added evidence path + confidence annotation in responses | Yes |
| Ablation complexity concern | User feedback | Made ablation conditional on subagent executability | Yes |
| Gold QA needs expert input | User feedback | Mock version provided; user will supplement | Yes |

## 11. Idea Development Log

| Date | Event | Detail |
|------|-------|--------|
| 2026-03-20 | Skill-1: Idea Generation | Generated 3 candidate ideas (Application / Method / System innovation) |
| 2026-03-20 | User Selection | User selected Idea A (Application Innovation) for completeness and feasibility |
| 2026-03-20 | Idea Strengthening | Merged elements from Idea B (P-M-A ontology + multi-hop retrieval) into Idea A |
| 2026-03-20 | User Confirmation | User approved strengthened Idea A |
| 2026-03-20 | Skill-2: Deep Search | 10 search groups, ~20 papers reviewed, status: WARNING (partial overlap with macro-level earthquake KG+RAG, but community focus is novel) |
| 2026-03-20 | Skill-2: GPT Review | Verdict: REVISE; Scores: Nov 6, Feas 7, Sig 8, Method 6, Data 6 |
| 2026-03-20 | Modifications | 4 modifications applied based on GPT + Claude feedback |
| 2026-03-20 | User Final Approval | User approved all modifications with specific feedback on ablation and mock QA dataset |
| 2026-03-20 | idea01.md Output | Final validated idea document produced |
