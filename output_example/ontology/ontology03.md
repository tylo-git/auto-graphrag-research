# Ontology Design: Community Earthquake Governance P-M-A Ontology

**Generated**: 2026-03-20
**Domain**: Community-level earthquake disaster governance
**Based on**: idea01.md
**Methodology**: Top-down (domain expert guided) + Bottom-up (data-driven refinement), adapted from Methontology with reference to typhoon cascading disaster ontology patterns

## 1. Scope & Competency Questions

### 1.1 Ontology Scope

This ontology covers community-level earthquake governance across four phases (prevention, preparedness, response, recovery). It uses a three-layer P-M-A (Policy-Measure-Action) architecture to bridge national/provincial earthquake policies with community-executable actions.

**Coverage**:
- National and provincial earthquake laws, regulations, emergency plans
- Technical standards for building seismic fortification
- Specific governance measures for community earthquake management
- Community-level executable actions with steps, resources, and responsible organizations
- Historical earthquake case studies and their community governance lessons

**Boundaries**:
- Focuses on community-level governance (neighborhood committees, volunteers, property managers)
- Does NOT cover national/military emergency response operations
- Does NOT model seismological monitoring data or real-time sensor networks
- Geographic scope: primarily China (laws and regulations), with generalizable structure

### 1.2 Competency Questions

| # | Question | Answered By (traversal pattern) |
|---|---------|-------------------------------|
| CQ1 | 针对某类社区建筑（如老旧小区），有哪些适用的防震治理措施？ | BuildingType ←APPLIES_TO_BUILDING← GovernanceMeasure →OPERATIONALIZED_BY→ CommunityAction |
| CQ2 | 某项社区治理措施的法律/政策依据是什么？ | GovernanceMeasure ←MANDATES← PolicyClause ←CONTAINS← PolicyDocument |
| CQ3 | 社区应急演练应遵循哪些标准，具体执行步骤是什么？ | PolicyDocument→PolicyClause→GovernanceMeasure→CommunityAction→ExecutionStep |
| CQ4 | 地震发生后，社区应采取哪些紧急响应行动？按什么优先级？ | GovernancePhase(response)←BELONGS_TO_PHASE← GovernanceMeasure →OPERATIONALIZED_BY→ CommunityAction |
| CQ5 | 哪些组织/机构负责执行某项治理措施？ | CommunityAction →PERFORMED_BY→ CommunityOrganization |
| CQ6 | 某项治理措施需要哪些资源（人力、物资、资金）？ | CommunityAction →REQUIRES_RESOURCE→ ResourceRequirement |
| CQ7 | 历史地震案例中，某社区采取了哪些治理措施？效果如何？ | CaseStudy ←DEMONSTRATED_IN← CommunityAction |
| CQ8 | 某项政策在哪些地区/条件下适用？ | PolicyClause.applicable_scope attribute |
| CQ9 | 社区如何针对特殊人群（老年人、残障人员）制定差异化措施？ | CommunityAction →TARGETS_POPULATION→ PopulationGroup |
| CQ10 | 震后社区恢复重建有哪些阶段性任务和时间节点？ | GovernancePhase(recovery)←BELONGS_TO_PHASE← GovernanceMeasure →OPERATIONALIZED_BY→ CommunityAction (with estimated_duration) |
| CQ11 | 不同烈度等级的地震，社区治理措施有什么区别？ | EarthquakeScenario ←APPLICABLE_UNDER← GovernanceMeasure →OPERATIONALIZED_BY→ CommunityAction |
| CQ12 | 社区治理措施之间是否有先后依赖关系？ | CommunityAction →DEPENDS_ON→ CommunityAction |
| CQ13 | 某治理措施来自哪篇论文/哪份文件？（溯源） | GovernanceMeasure →DOCUMENTED_IN→ DocumentSource |
| CQ14 | 社区避难场所的选址标准和管理要求是什么？ | PolicyClause→GovernanceMeasure(shelter)→CommunityAction→ExecutionStep |
| CQ15 | 社区如何与外部救援力量进行协调联动？ | CommunityOrganization →COORDINATES_WITH→ CommunityOrganization |

## 2. Entity Design

### 2.1 Entity Summary

| Entity | Category | Layer | Description | Key Properties | Source Type | Est. Volume |
|--------|----------|-------|-------------|---------------|-------------|-------------|
| PolicyDocument | Core | Policy | 法律、法规、应急预案 | title, document_type, jurisdiction, effective_date, issuing_authority | 政府网站 | 40-60 |
| PolicyClause | Core | Policy | 文件中具体条款 | clause_id, clause_text, topic, requirement_type | 从PolicyDocument提取 | 200-400 |
| TechnicalStandard | Core | Policy | 技术标准、建筑规范 | standard_code, title, version, effective_date, scope | 标准数据库 | 20-30 |
| GovernanceMeasure | Core | Measure | 具体治理措施 | name, description, measure_type, priority, resource_level | 政策+标准+论文+指南 | 150-300 |
| MeasureCategory | Taxonomy | Measure | 措施分类（8类固定） | name, description | 预定义 | 8 |
| GovernancePhase | Taxonomy | Measure | 治理阶段（4类固定） | name, description | 预定义 | 4 |
| CommunityAction | Core | Action | 社区可执行行动 | name, description, difficulty_level, estimated_duration, required_personnel | 指南+案例+新闻 | 300-500 |
| ExecutionStep | Detail | Action | 行动执行步骤 | step_number, description, responsible_role, duration | 从CommunityAction细化 | 500-1000 |
| ResourceRequirement | Detail | Action | 所需资源 | resource_type, resource_name, quantity, unit, source_channel | 指南+标准 | 200-400 |
| CommunityOrganization | Supporting | — | 参与治理的组织 | name, org_type, role, jurisdiction | 政策+指南 | 30-50 |
| EarthquakeScenario | Supporting | — | 地震场景 | scenario_name, magnitude_range, intensity, affected_area_type | 案例+标准 | 10-20 |
| CaseStudy | Supporting | — | 历史地震案例 | earthquake_name, date, magnitude, location, lessons_learned | 政府报告+新闻 | 10-20 |
| BuildingType | Taxonomy | — | 建筑类型（6类固定） | name, description, seismic_requirement | 预定义 | 6 |
| PopulationGroup | Taxonomy | — | 特殊人群（5类固定） | name, description, special_needs | 预定义 | 5 |
| DocumentSource | Provenance | — | 来源文档元数据 | title, source_type, date, url, doi, author | 所有来源 | 200-400 |

**Total estimated entities**: 1,500-3,000 nodes

### 2.2 Detailed Entity Definitions

#### PolicyDocument
```
Entity: PolicyDocument
Layer: Policy
Description: National or provincial earthquake governance laws, regulations, and emergency plans
Required Properties:
  - id: string (unique identifier)
  - title: string (document title, e.g., "中华人民共和国防震减灾法")
  - document_type: enum [law, regulation, emergency_plan, notice, guideline]
  - jurisdiction: string (e.g., "national", "Sichuan Province", "Beijing")
  - effective_date: date
  - issuing_authority: string (e.g., "全国人民代表大会常务委员会")
Optional Properties:
  - version: string
  - scope: string (applicable scope description)
  - url: string (source URL)
  - superseded_by: string (reference to newer version)
Data Source: Government websites (gov.cn portals)
```

#### PolicyClause
```
Entity: PolicyClause
Layer: Policy
Description: Specific articles, clauses, or requirements within a PolicyDocument
Required Properties:
  - id: string (unique identifier)
  - clause_id: string (e.g., "Article 45", "第四十五条")
  - clause_text: string (full text of the clause)
  - topic: string (e.g., "建筑抗震设防", "应急预案编制")
  - requirement_type: enum [mandatory, recommended, optional]
Optional Properties:
  - applicable_scope: string (geographic or conditional scope)
  - penalty: string (consequences for non-compliance)
  - keywords: list[string]
Data Source: LLM extraction from PolicyDocument text
```

#### TechnicalStandard
```
Entity: TechnicalStandard
Layer: Policy
Description: Building codes, seismic design standards, and technical specifications
Required Properties:
  - id: string
  - standard_code: string (e.g., "GB 50011-2010")
  - title: string (e.g., "建筑抗震设计规范")
  - version: string
  - effective_date: date
Optional Properties:
  - scope: string
  - superseded_by: string
  - issuing_body: string
Data Source: Standards databases, government portals
```

#### GovernanceMeasure
```
Entity: GovernanceMeasure
Layer: Measure
Description: Specific earthquake governance measures that bridge policy requirements and community actions
Required Properties:
  - id: string
  - name: string (e.g., "社区地震风险评估")
  - description: string (detailed description of the measure)
  - measure_type: string (e.g., "风险评估", "应急演练", "建筑加固")
  - priority: enum [high, medium, low]
Optional Properties:
  - resource_level: enum [high, medium, low] (resource intensity)
  - applicable_conditions: string (when this measure applies)
  - effectiveness: string (known effectiveness from literature)
  - implementation_frequency: string (e.g., "annually", "once", "quarterly")
Data Source: Policy documents, technical standards, academic papers, community guidelines
```

#### MeasureCategory (Taxonomy — 8 Fixed Categories)
```
Entity: MeasureCategory
Layer: Measure (Taxonomy)
Description: Predefined classification of governance measures
Fixed Instances:
  1. Risk Assessment & Monitoring (风险评估与监测)
  2. Building Seismic Fortification (建筑抗震设防)
  3. Emergency Planning & Drilling (应急预案与演练)
  4. Resource & Supply Management (物资与资源管理)
  5. Evacuation & Shelter Management (疏散与避难管理)
  6. Search, Rescue & Medical Response (搜救与医疗响应)
  7. Information & Communication (信息与通讯)
  8. Post-Disaster Recovery (灾后恢复与重建)
Properties:
  - name: string
  - description: string
```

#### GovernancePhase (Taxonomy — 4 Fixed Categories)
```
Entity: GovernancePhase
Layer: Measure (Taxonomy)
Description: Four phases of earthquake governance lifecycle
Fixed Instances:
  1. Prevention (预防) — risk assessment, hazard investigation, seismic reinforcement, public education
  2. Preparedness (准备) — emergency planning, drills, supplies, shelter designation, volunteer training
  3. Response (响应) — evacuation, search & rescue, information reporting, temporary shelter, medical aid
  4. Recovery (恢复) — damage assessment, temporary resettlement, reconstruction, psychological support, lessons learned
Properties:
  - name: string
  - description: string
```

#### CommunityAction
```
Entity: CommunityAction
Layer: Action
Description: Concrete, executable actions at the community level
Required Properties:
  - id: string
  - name: string (e.g., "组织社区地震应急演练")
  - description: string (what to do and how)
  - difficulty_level: enum [easy, moderate, difficult]
  - estimated_duration: string (e.g., "2 hours", "1 week", "ongoing")
Optional Properties:
  - required_personnel: integer (number of people needed)
  - cost_estimate: string
  - preconditions: string (what must be in place before this action)
  - success_criteria: string
Data Source: Community guidelines, case reports, news articles
```

#### ExecutionStep
```
Entity: ExecutionStep
Layer: Action (Detail)
Description: Individual steps within a CommunityAction
Required Properties:
  - id: string
  - step_number: integer (ordered, starting from 1)
  - description: string (what to do in this step)
  - responsible_role: string (who does this step)
Optional Properties:
  - duration: string
  - prerequisites: string
  - tools_needed: string
Data Source: Refined from CommunityAction descriptions
```

#### ResourceRequirement
```
Entity: ResourceRequirement
Layer: Action (Detail)
Description: Resources needed to execute a CommunityAction
Required Properties:
  - id: string
  - resource_type: enum [personnel, material, equipment, funding, facility]
  - resource_name: string (e.g., "应急帐篷", "志愿者", "急救包")
  - quantity: string (e.g., "50个", "10人", "5万元")
Optional Properties:
  - unit: string
  - source_channel: string (where to obtain)
  - cost: string
Data Source: Community guidelines, technical standards
```

#### CommunityOrganization
```
Entity: CommunityOrganization
Layer: Supporting
Description: Organizations involved in community earthquake governance
Required Properties:
  - id: string
  - name: string (e.g., "社区居民委员会", "社区志愿者救援队")
  - org_type: enum [government, community_committee, volunteer_team, property_management, medical, fire_department, external_rescue]
  - role: string (primary role in earthquake governance)
Optional Properties:
  - jurisdiction: string
  - contact: string
  - capacity: string (personnel count, equipment)
Data Source: Policy documents, community guidelines
```

#### EarthquakeScenario
```
Entity: EarthquakeScenario
Layer: Supporting
Description: Earthquake scenarios for contextualizing governance measures
Required Properties:
  - id: string
  - scenario_name: string (e.g., "中等地震 (M5.0-5.9)")
  - magnitude_range: string (e.g., "5.0-5.9")
  - intensity: string (e.g., "VI-VII度")
Optional Properties:
  - affected_area_type: string (e.g., "urban", "rural", "mixed")
  - typical_damage: string
  - response_level: string
Data Source: Seismological standards, case reports
```

#### CaseStudy
```
Entity: CaseStudy
Layer: Supporting
Description: Historical earthquake events with community governance records
Required Properties:
  - id: string
  - earthquake_name: string (e.g., "2008年汶川地震")
  - date: date
  - magnitude: float
  - location: string
Optional Properties:
  - affected_communities: string
  - casualties: string
  - economic_loss: string
  - lessons_learned: string
  - response_quality: string
Data Source: Government post-disaster reports, news articles
```

#### BuildingType (Taxonomy — 6 Fixed Categories)
```
Entity: BuildingType
Layer: Supporting (Taxonomy)
Fixed Instances:
  1. Old Residential (老旧住宅) — priority for seismic assessment and reinforcement
  2. Modern High-Rise (现代高层住宅) — elevator emergency, high-floor evacuation
  3. Public Facility (公共设施: 学校、医院) — higher seismic fortification standard
  4. Commercial Building (商业建筑) — crowd management
  5. Industrial Facility (工业设施) — hazardous material leak prevention
  6. Historical Structure (历史文化建筑) — protective reinforcement
Properties:
  - name: string
  - description: string
  - seismic_requirement: string
```

#### PopulationGroup (Taxonomy — 5 Fixed Categories)
```
Entity: PopulationGroup
Layer: Supporting (Taxonomy)
Fixed Instances:
  1. Elderly (老年人) — mobility assistance, medication continuity
  2. Children (儿童/未成年人) — school evacuation, parent notification
  3. Disabled (残障人员) — accessible evacuation, assistive devices
  4. Pregnant Women (孕妇) — medical priority, special shelter
  5. General Population (一般居民) — standard measures
Properties:
  - name: string
  - description: string
  - special_needs: string
```

#### DocumentSource
```
Entity: DocumentSource
Layer: Provenance
Description: Source document metadata for knowledge traceability
Required Properties:
  - id: string
  - title: string
  - source_type: enum [policy, standard, paper, case_report, news, guideline]
  - date: date
Optional Properties:
  - url: string
  - doi: string (for academic papers)
  - author: string
  - journal: string (for academic papers)
  - publisher: string
Data Source: All collected documents
```

## 3. Taxonomy Design

### 3.1 GovernancePhase (4 Categories)

| # | Phase | Chinese | Description | Typical Measures |
|---|-------|---------|-------------|-----------------|
| 1 | Prevention | 预防 | Proactive risk reduction before earthquakes | 风险评估, 隐患排查, 抗震加固, 宣传教育, 风险档案建立 |
| 2 | Preparedness | 准备 | Capacity building for earthquake response | 应急预案编制, 应急演练, 物资储备, 避难场所设置, 志愿者培训, 通讯系统建立 |
| 3 | Response | 响应 | Immediate actions during/after earthquake | 紧急疏散, 搜救, 信息上报, 临时安置, 医疗急救, 次生灾害防范, 治安维护 |
| 4 | Recovery | 恢复 | Post-earthquake restoration and learning | 损失评估, 临时安置, 房屋修缮, 心理援助, 恢复重建, 经验总结, 预案修订 |

### 3.2 MeasureCategory (8 Categories)

| # | Category | Chinese | Scope | Typical Phases |
|---|----------|---------|-------|---------------|
| 1 | Risk Assessment & Monitoring | 风险评估与监测 | 地震风险评估, 前兆监测配合, 风险档案 | Prevention |
| 2 | Building Seismic Fortification | 建筑抗震设防 | 抗震鉴定, 加固改造, 设防标准执行 | Prevention |
| 3 | Emergency Planning & Drilling | 应急预案与演练 | 预案编制修订, 演练组织实施 | Preparedness |
| 4 | Resource & Supply Management | 物资与资源管理 | 应急物资储备, 资金管理, 设备维护 | Preparedness |
| 5 | Evacuation & Shelter Management | 疏散与避难管理 | 疏散路线, 避难场所选址标识管理 | Preparedness, Response |
| 6 | Search, Rescue & Medical Response | 搜救与医疗响应 | 社区搜救, 伤员转运, 医疗急救 | Response |
| 7 | Information & Communication | 信息与通讯 | 信息上报, 居民通知, 心理安抚, 舆情管理 | Response, Recovery |
| 8 | Post-Disaster Recovery | 灾后恢复与重建 | 损失评估, 房屋修缮, 重建规划, 经验总结 | Recovery |

### 3.3 BuildingType (6 Categories)

| # | Type | Chinese | Seismic Requirement |
|---|------|---------|-------------------|
| 1 | Old Residential | 老旧住宅 | 优先鉴定加固，可能不满足现行标准 |
| 2 | Modern High-Rise | 现代高层住宅 | 符合现行标准，需关注电梯和高层疏散 |
| 3 | Public Facility | 公共设施（学校、医院） | 重点设防类，标准高于一般建筑 |
| 4 | Commercial Building | 商业建筑 | 人员密集，需特殊疏散方案 |
| 5 | Industrial Facility | 工业设施 | 需防范危化品泄漏等次生灾害 |
| 6 | Historical Structure | 历史文化建筑 | 保护性加固，不可破坏原貌 |

### 3.4 PopulationGroup (5 Categories)

| # | Group | Chinese | Special Needs |
|---|-------|---------|--------------|
| 1 | Elderly | 老年人 | 行动辅助、用药保障、优先转移 |
| 2 | Children | 儿童/未成年人 | 学校疏散预案、家长联络机制 |
| 3 | Disabled | 残障人员 | 无障碍疏散通道、辅助设备 |
| 4 | Pregnant Women | 孕妇 | 医疗优先、特殊安置条件 |
| 5 | General Population | 一般居民 | 标准措施适用 |

## 4. Relationship Design

### 4.1 Relationship Summary

| # | Relationship | Source → Target | Type | Cardinality | Required |
|---|-------------|-----------------|------|-------------|----------|
| 1 | CONTAINS | PolicyDocument → PolicyClause | Structural | 1:N | Yes |
| 2 | MANDATES | PolicyClause → GovernanceMeasure | P-M-A Core | N:M | Yes |
| 3 | OPERATIONALIZED_BY | GovernanceMeasure → CommunityAction | P-M-A Core | 1:N | Yes |
| 4 | BELONGS_TO_PHASE | GovernanceMeasure → GovernancePhase | Classification | N:1 | Yes |
| 5 | HAS_CATEGORY | GovernanceMeasure → MeasureCategory | Classification | N:1 | Yes |
| 6 | APPLIES_TO_BUILDING | GovernanceMeasure → BuildingType | Classification | N:M | No |
| 7 | TARGETS_POPULATION | CommunityAction → PopulationGroup | Classification | N:M | No |
| 8 | HAS_STEP | CommunityAction → ExecutionStep | Structural | 1:N (ordered) | No |
| 9 | REQUIRES_RESOURCE | CommunityAction → ResourceRequirement | Detail | 1:N | No |
| 10 | DEPENDS_ON | CommunityAction → CommunityAction | Dependency | N:M | No |
| 11 | PERFORMED_BY | CommunityAction → CommunityOrganization | Governance | N:M | Yes |
| 12 | COORDINATES_WITH | CommunityOrganization → CommunityOrganization | Governance | N:M | No |
| 13 | APPLICABLE_UNDER | GovernanceMeasure → EarthquakeScenario | Scenario | N:M | No |
| 14 | DEMONSTRATED_IN | CommunityAction → CaseStudy | Evidence | N:M | No |
| 15 | DOCUMENTED_IN | GovernanceMeasure/CommunityAction → DocumentSource | Provenance | N:M | Conditional |
| 16 | REFERENCES | PolicyDocument → TechnicalStandard | Reference | N:M | No |

**Total estimated relationships**: 4,000-10,000 edges

### 4.2 Relationship Diagram

```mermaid
graph TD
    subgraph "Policy Layer"
        PD[PolicyDocument]
        PC[PolicyClause]
        TS[TechnicalStandard]
    end

    subgraph "Measure Layer"
        GM[GovernanceMeasure]
        MC[MeasureCategory]
        GP[GovernancePhase]
    end

    subgraph "Action Layer"
        CA[CommunityAction]
        ES[ExecutionStep]
        RR[ResourceRequirement]
    end

    subgraph "Supporting"
        CO[CommunityOrganization]
        EQ[EarthquakeScenario]
        CS[CaseStudy]
        BT[BuildingType]
        PG[PopulationGroup]
        DS[DocumentSource]
    end

    PD -->|CONTAINS| PC
    PD -->|REFERENCES| TS
    PC -->|MANDATES| GM
    GM -->|OPERATIONALIZED_BY| CA

    GM -->|BELONGS_TO_PHASE| GP
    GM -->|HAS_CATEGORY| MC
    GM -->|APPLIES_TO_BUILDING| BT
    GM -->|APPLICABLE_UNDER| EQ

    CA -->|HAS_STEP| ES
    CA -->|REQUIRES_RESOURCE| RR
    CA -->|DEPENDS_ON| CA
    CA -->|PERFORMED_BY| CO
    CA -->|TARGETS_POPULATION| PG
    CA -->|DEMONSTRATED_IN| CS

    GM -->|DOCUMENTED_IN| DS
    CA -->|DOCUMENTED_IN| DS
    CO -->|COORDINATES_WITH| CO
```

### 4.3 P-M-A Core Chain

```
PolicyDocument ─[CONTAINS]─▶ PolicyClause ─[MANDATES]─▶ GovernanceMeasure ─[OPERATIONALIZED_BY]─▶ CommunityAction ─[HAS_STEP]─▶ ExecutionStep
                                                              │                                         │
                                                              ├─[BELONGS_TO_PHASE]─▶ GovernancePhase    ├─[REQUIRES_RESOURCE]─▶ ResourceRequirement
                                                              ├─[HAS_CATEGORY]─▶ MeasureCategory        ├─[PERFORMED_BY]─▶ CommunityOrganization
                                                              ├─[APPLIES_TO_BUILDING]─▶ BuildingType     ├─[TARGETS_POPULATION]─▶ PopulationGroup
                                                              ├─[APPLICABLE_UNDER]─▶ EarthquakeScenario  ├─[DEPENDS_ON]─▶ CommunityAction
                                                              └─[DOCUMENTED_IN]─▶ DocumentSource         └─[DEMONSTRATED_IN]─▶ CaseStudy
```

## 5. Constraint Rules

| # | Rule | Entity | Constraint | Enforcement |
|---|------|--------|-----------|-------------|
| R1 | Phase required | GovernanceMeasure | Every GovernanceMeasure MUST have BELONGS_TO_PHASE to at least one GovernancePhase | Import validation |
| R2 | Category required | GovernanceMeasure | Every GovernanceMeasure MUST have HAS_CATEGORY to exactly one MeasureCategory | Import validation |
| R3 | Upward link required | CommunityAction | Every CommunityAction MUST have at least one GovernanceMeasure via OPERATIONALIZED_BY (reverse) | Import validation |
| R4 | Performer required | CommunityAction | Every CommunityAction MUST have PERFORMED_BY to at least one CommunityOrganization | Import validation |
| R5 | Taxonomy fixed | GovernancePhase, MeasureCategory, BuildingType, PopulationGroup | Predefined categories are NOT extensible without explicit user authorization | Schema constraint |
| R6 | Academic provenance | GovernanceMeasure (from papers) | GovernanceMeasure extracted from academic papers MUST have DOCUMENTED_IN linking to DocumentSource with DOI | Extraction validation |
| R7 | Unique ID | All entities | Every entity instance has a unique `id` property | Neo4j UNIQUE constraint |
| R8 | No orphans | All entities | No entity without at least one relationship | Post-import cleanup |
| R9 | Step ordering | ExecutionStep | step_number must be sequential (1, 2, 3...) within parent CommunityAction | Import validation |
| R10 | Clause-Document integrity | PolicyClause | Every PolicyClause MUST link to exactly one PolicyDocument via CONTAINS (reverse) | Import validation |

## 6. Graph RAG Alignment

### 6.1 Retrieval Path Analysis

| CQ | Query Direction | Traversal Path | Hops | Complexity |
|----|----------------|---------------|------|-----------|
| CQ1 | Filtered traversal | BuildingType ←APPLIES_TO_BUILDING← GM →OPERATIONALIZED_BY→ CA | 2 | Single-hop with filter |
| CQ2 | Bottom-up | GM ←MANDATES← PC ←CONTAINS← PD | 2 | Multi-hop upward |
| CQ3 | Full P-M-A down | PD→PC→GM→CA→ES | 4 | Multi-hop cross-level |
| CQ4 | Phase filter + down | GP(response)←BELONGS_TO_PHASE← GM →OPERATIONALIZED_BY→ CA | 2 | Single-hop with filter |
| CQ5 | Direct | CA →PERFORMED_BY→ CO | 1 | Single-hop |
| CQ6 | Direct | CA →REQUIRES_RESOURCE→ RR | 1 | Single-hop |
| CQ7 | Direct | CS ←DEMONSTRATED_IN← CA | 1 | Single-hop |
| CQ8 | Attribute | PC.applicable_scope | 0 | Attribute lookup |
| CQ9 | Filter + down | PG ←TARGETS_POPULATION← CA | 1 | Single-hop with filter |
| CQ10 | Phase filter + down | GP(recovery)←BELONGS_TO_PHASE← GM →OPERATIONALIZED_BY→ CA | 2 | Single-hop with filter |
| CQ11 | Scenario + down | EQ ←APPLICABLE_UNDER← GM →OPERATIONALIZED_BY→ CA | 2 | Multi-hop |
| CQ12 | Self-referential | CA →DEPENDS_ON→ CA | 1 | Single-hop (may chain) |
| CQ13 | Direct | GM →DOCUMENTED_IN→ DS | 1 | Single-hop |
| CQ14 | Full P-M-A down | PC→GM(shelter)→CA→ES | 3 | Multi-hop cross-level |
| CQ15 | Org link | CO →COORDINATES_WITH→ CO | 1 | Single-hop |

**Conclusion**: All 15 CQs answerable within ≤4 hops. Maximum hop depth of 3 (P-M-A chain) is sufficient for most queries. No dead-end entity types.

### 6.2 Subgraph Extraction Strategy

For Graph RAG retrieval, subgraphs are extracted based on query type:

**Type 1: Action-centric subgraph** (CQ1, CQ4, CQ9, CQ11)
- Start from filter node (BuildingType/GovernancePhase/PopulationGroup/EarthquakeScenario)
- Traverse to GovernanceMeasure → CommunityAction → ExecutionStep + ResourceRequirement
- Include DOCUMENTED_IN edges for provenance

**Type 2: Policy-tracing subgraph** (CQ2, CQ3, CQ14)
- Start from GovernanceMeasure or CommunityAction
- Traverse upward to PolicyClause → PolicyDocument
- Include TechnicalStandard references

**Type 3: Evidence-enriched subgraph** (CQ7, CQ13)
- Start from target entity
- Include DEMONSTRATED_IN → CaseStudy and DOCUMENTED_IN → DocumentSource
- Provides evidence and historical context

**Type 4: Organizational subgraph** (CQ5, CQ15)
- Start from CommunityAction or CommunityOrganization
- Include PERFORMED_BY and COORDINATES_WITH edges
- Shows governance responsibility network

### 6.3 Query Mapping Examples

**Example 1**: "老旧小区如何进行防震准备？"
```
Query Analysis:
  - BuildingType: "老旧住宅" (Old Residential)
  - GovernancePhase: "预防" (Prevention) + "准备" (Preparedness)
Graph Traversal:
  1. Match BuildingType(name="老旧住宅")
  2. Traverse ←APPLIES_TO_BUILDING← GovernanceMeasure
  3. Filter by BELONGS_TO_PHASE → GovernancePhase(name IN ["预防", "准备"])
  4. Traverse →OPERATIONALIZED_BY→ CommunityAction
  5. Optionally: →HAS_STEP→ ExecutionStep, →REQUIRES_RESOURCE→ ResourceRequirement
  6. Traverse →DOCUMENTED_IN→ DocumentSource (for evidence)
Context Assembly:
  - Measures: [抗震鉴定, 加固改造, 应急预案编制, ...]
  - Actions with steps and resources
  - Policy basis from upward traversal
  - Source citations
```

**Example 2**: "地震后社区如何组织紧急疏散？"
```
Query Analysis:
  - GovernancePhase: "响应" (Response)
  - MeasureCategory: "疏散与避难管理"
Graph Traversal:
  1. Match GovernancePhase(name="响应") + MeasureCategory(name="疏散与避难管理")
  2. Traverse ←BELONGS_TO_PHASE← GovernanceMeasure + ←HAS_CATEGORY←
  3. Intersection of results
  4. Traverse →OPERATIONALIZED_BY→ CommunityAction
  5. →HAS_STEP→ ExecutionStep (ordered)
  6. →PERFORMED_BY→ CommunityOrganization
  7. Upward: ←MANDATES← PolicyClause for policy basis
Context Assembly:
  - Evacuation measures with priority ordering
  - Step-by-step execution plan
  - Responsible organizations
  - Policy/legal basis
  - Historical case evidence if available
```

**Example 3**: "社区应急演练的政策依据和具体执行步骤是什么？" (Cross-level, CQ3)
```
Query Analysis:
  - Full P-M-A traversal needed
  - Topic: "应急演练"
Graph Traversal:
  1. Match GovernanceMeasure(name CONTAINS "应急演练")
  2. Upward: ←MANDATES← PolicyClause ←CONTAINS← PolicyDocument (policy basis)
  3. Downward: →OPERATIONALIZED_BY→ CommunityAction →HAS_STEP→ ExecutionStep
  4. Side: →REQUIRES_RESOURCE→ ResourceRequirement
  5. Side: →PERFORMED_BY→ CommunityOrganization
Context Assembly:
  - Policy layer: relevant laws and regulations
  - Measure layer: drill standards and requirements
  - Action layer: step-by-step execution with resources and responsible parties
  - Evidence path annotation for each claim
```

## 7. Design Rationale

### Methodology
This ontology follows a **top-down + bottom-up hybrid approach** adapted from Methontology:
- Top-down: P-M-A three-layer architecture derived from the research innovation design in idea01.md
- Bottom-up: Entity types refined based on actual data source analysis and competency question requirements

### Key Design Decisions

| Decision | Rationale |
|----------|----------|
| Three-layer P-M-A architecture | Core innovation of the research; bridges policy-to-action gap identified in literature survey |
| Fixed taxonomy categories | Provides stable anchor points for classification, following typhoon case study pattern |
| Separate ExecutionStep entity | Enables fine-grained step-by-step retrieval for actionable guidance |
| DocumentSource as separate entity | Enables provenance tracking across all knowledge sources, critical for trustworthiness |
| EarthquakeScenario entity | Enables scenario-based retrieval (different measures for different earthquake intensities) |
| CaseStudy entity | Enables evidence-based retrieval with historical validation |
| DEPENDS_ON self-referential relation | Captures sequential dependencies between community actions |

### References Consulted
1. Typhoon cascading disaster ontology case study (reference file) — three-layer architecture, taxonomy anchors, chain rules, provenance patterns
2. Disaster Management Ontology (DMO) — responsibility matrix pattern adapted for community organizations
3. Earthquake event KG ontology (Geo-Information Science, 2025) — earthquake emergency cycle coverage
4. HIP Ontology — hierarchical organization of disaster-related terms

## 8. Design Log

| Date | Decision | Rationale |
|------|----------|----------|
| 2026-03-20 | Adopted P-M-A three-layer architecture | Core innovation from idea01.md; bridges policy-action gap |
| 2026-03-20 | Defined 15 entity types in 4 categories | Covers all 15 competency questions with minimal entity set |
| 2026-03-20 | Fixed 4 taxonomy types (23 total categories) | Stable classification anchors following typhoon case study pattern |
| 2026-03-20 | Designed 16 relationship types | Covers P-M-A core chain, classification, detail, governance, scenario, and provenance |
| 2026-03-20 | Added EarthquakeScenario entity | Enables CQ11 (scenario-based measure differentiation) |
| 2026-03-20 | Added CaseStudy entity | Enables CQ7 (historical evidence retrieval) |
| 2026-03-20 | Set max traversal depth to 4 hops | All CQs answerable within 4 hops; most within 2 |
| 2026-03-20 | Defined 10 constraint rules | Ensures graph integrity and prevents orphan entities |
