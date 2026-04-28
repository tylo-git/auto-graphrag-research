# Data Requirements Document

**Generated**: 2026-03-20
**Based on**: ontology03.md
**Purpose**: Guide @data-collection-agent (SubAgent1) with exact specifications for data collection

## 1. Data Source Overview

| # | Source Name | Type | URL/Platform | Target Entities | Format | Est. Volume | Priority |
|---|------------|------|-------------|-----------------|--------|-------------|----------|
| 1 | 国家防震减灾法规 | Policy | gov.cn, npc.gov.cn | PolicyDocument, PolicyClause | PDF/HTML | 5-10 docs | P0 |
| 2 | 省级地震法规/条例 | Policy | Provincial gov portals | PolicyDocument, PolicyClause | PDF/HTML | 15-20 docs | P0 |
| 3 | 应急预案 (国家+地方+社区) | Policy | gov.cn, community portals | PolicyDocument, PolicyClause | PDF/DOC | 20-30 docs | P0 |
| 4 | 建筑抗震技术标准 | Standard | standards.gov.cn | TechnicalStandard | PDF | 10-15 docs | P1 |
| 5 | 社区防震减灾指南 | Guideline | gov.cn, 应急管理部 | GovernanceMeasure, CommunityAction | PDF/DOC | 15-25 docs | P0 |
| 6 | 学术论文 (中文) | Paper | CNKI, Wanfang | GovernanceMeasure, CommunityAction | PDF | 30-40 papers | P1 |
| 7 | 学术论文 (英文) | Paper | Semantic Scholar, Google Scholar | GovernanceMeasure, CommunityAction | PDF | 20-30 papers | P1 |
| 8 | 地震灾后报告 | Case Report | gov.cn, CENC | CaseStudy, CommunityAction | PDF/HTML | 10-15 reports | P1 |
| 9 | 地震新闻报道 | News | Xinhua, People's Daily, China News | CommunityAction, CaseStudy | HTML | 100-150 articles | P2 |
| 10 | 社区防震案例/经验 | Case | gov.cn, community portals | CommunityAction, ExecutionStep | HTML | 20-30 articles | P1 |

## 2. Policy Document Data Specification

### 2.1 Source: 国家防震减灾法律法规

- **URL / Search Strategy**:
  - 全国人大网 (npc.gov.cn): 搜索 "防震减灾"
  - 国务院法规库: 搜索 "地震" "应急"
  - 应急管理部官网 (mem.gov.cn): 法规政策栏目
- **Target Documents**:
  - 《中华人民共和国防震减灾法》(2008年修订)
  - 《中华人民共和国突发事件应对法》
  - 《国家地震应急预案》
  - 《地震安全性评价管理条例》
  - 《建设工程抗震管理条例》
- **Target Period**: All currently effective versions
- **Language**: Chinese
- **Collection Method**: WebSearch + WebFetch (download PDF/HTML)

- **Target Entities to Extract**:

| Entity | Properties to Extract | Extraction Method |
|--------|----------------------|-------------------|
| PolicyDocument | title, document_type, jurisdiction, effective_date, issuing_authority, url | Metadata extraction |
| PolicyClause | clause_id, clause_text, topic, requirement_type | LLM extraction from document text |

- **Expected Fields per Record**:

| Field | Type | Required | Example |
|-------|------|----------|---------|
| doc_title | string | Yes | "中华人民共和国防震减灾法" |
| doc_type | enum | Yes | "law" |
| jurisdiction | string | Yes | "national" |
| effective_date | date | Yes | "2009-05-01" |
| issuing_authority | string | Yes | "全国人民代表大会常务委员会" |
| doc_url | string | Yes | "https://..." |
| full_text | string | Yes | [complete document text] |

- **Output Format**: JSON (one file per document with metadata + full text)
- **Output Path**: `output/subagent1_data_collection/policy/national/`

### 2.2 Source: 省级地震法规与条例

- **URL / Search Strategy**:
  - Target provinces (high seismic zones): 四川、云南、甘肃、新疆、西藏、青海、河北、山东、福建、广东、台湾
  - Provincial government legal databases
  - Search: "[省名] 防震减灾条例" "[省名] 地震应急预案"
- **Target Period**: Currently effective versions
- **Language**: Chinese
- **Collection Method**: WebSearch + WebFetch
- **Target Volume**: 15-20 documents (1-2 per target province)

- **Expected Fields per Record**: Same as 2.1, with jurisdiction = province name

- **Output Path**: `output/subagent1_data_collection/policy/provincial/`

### 2.3 Source: 应急预案（国家+地方+社区级）

- **URL / Search Strategy**:
  - 国家级: 国务院应急管理办公室
  - 地方级: 省/市应急管理局网站
  - 社区级: 搜索 "社区地震应急预案 模板" "社区防震减灾应急预案"
- **Target Volume**: 20-30 documents (5 national, 10 provincial/city, 10-15 community)
- **Language**: Chinese
- **Collection Method**: WebSearch + WebFetch

- **Expected Fields per Record**: Same structure as 2.1

- **Output Path**: `output/subagent1_data_collection/policy/emergency_plans/`

## 3. Technical Standards Data Specification

### 3.1 Source: 建筑抗震技术标准

- **URL / Search Strategy**:
  - 国家标准全文公开系统 (openstd.samr.gov.cn)
  - 住建部标准定额网
  - Search: "抗震设计规范" "抗震鉴定标准" "抗震加固技术规程"
- **Target Standards**:
  - GB 50011 建筑抗震设计规范
  - GB 50023 建筑抗震鉴定标准
  - GB 50367 混凝土结构加固设计规范
  - JGJ 116 建筑抗震加固技术规程
  - GB 21734 地震应急避难场所 场址及配套设施
  - GB/T 33744 社区应急避难场所建设规范
- **Target Volume**: 10-15 standards
- **Language**: Chinese
- **Collection Method**: WebSearch + WebFetch (public versions)

- **Target Entities to Extract**:

| Entity | Properties to Extract | Extraction Method |
|--------|----------------------|-------------------|
| TechnicalStandard | standard_code, title, version, effective_date, scope | Metadata extraction |
| GovernanceMeasure | name, description, measure_type | LLM extraction from standard content |

- **Expected Fields per Record**:

| Field | Type | Required | Example |
|-------|------|----------|---------|
| standard_code | string | Yes | "GB 50011-2010" |
| standard_title | string | Yes | "建筑抗震设计规范" |
| version | string | Yes | "2016年修订版" |
| effective_date | date | Yes | "2016-08-01" |
| scope | string | Yes | "适用于抗震设防烈度为6~9度地区的建筑抗震设计" |
| full_text | string | No | [available sections] |

- **Output Format**: JSON
- **Output Path**: `output/subagent1_data_collection/standards/`

## 4. Community Guidelines Data Specification

### 4.1 Source: 社区防震减灾指南与手册

- **URL / Search Strategy**:
  - 应急管理部 (mem.gov.cn): 防震减灾科普
  - 中国地震局 (cea.gov.cn): 社区防震指南
  - Search: "社区防震减灾指南" "社区地震应急手册" "社区防灾减灾工作指南"
  - "防震减灾示范社区创建标准"
- **Target Volume**: 15-25 documents
- **Language**: Chinese
- **Collection Method**: WebSearch + WebFetch

- **Target Entities to Extract**:

| Entity | Properties to Extract | Extraction Method |
|--------|----------------------|-------------------|
| GovernanceMeasure | name, description, measure_type, priority | LLM extraction |
| CommunityAction | name, description, difficulty_level, estimated_duration | LLM extraction |
| ExecutionStep | step_number, description, responsible_role | LLM extraction |
| ResourceRequirement | resource_type, resource_name, quantity | LLM extraction |
| CommunityOrganization | name, org_type, role | LLM extraction |

- **Expected Fields per Record**:

| Field | Type | Required | Example |
|-------|------|----------|---------|
| doc_title | string | Yes | "社区防震减灾工作指南" |
| doc_type | string | Yes | "guideline" |
| source | string | Yes | "应急管理部" |
| doc_url | string | Yes | "https://..." |
| full_text | string | Yes | [complete text] |
| governance_phase | string | No | "preparedness" |

- **Output Format**: JSON
- **Output Path**: `output/subagent1_data_collection/guidelines/`

## 5. Academic Paper Data Specification

### 5.1 Source: 中文学术论文 (CNKI/万方)

- **Search Queries** (exact strings):
  1. "社区防震减灾" OR "社区地震治理"
  2. "社区应急管理" AND "地震"
  3. "社区韧性" AND "地震"
  4. "社区应急预案" AND "地震"
  5. "社区应急演练" AND "地震"
  6. "地震" AND "社区治理措施"
- **Filters**: year ≥ 2018, CSSCI/核心期刊优先
- **Target Volume**: 30-40 papers
- **Collection Method**: WebSearch for metadata + abstracts; PDF download where available
- **Language**: Chinese

- **Target Entities to Extract**:

| Entity | Properties to Extract | Extraction Method |
|--------|----------------------|-------------------|
| GovernanceMeasure | name, description, effectiveness | LLM extraction from abstract/full text |
| CommunityAction | name, description | LLM extraction |
| DocumentSource | title, doi, authors, journal, date | Metadata |

- **Expected Fields per Paper Record**:

| Field | Type | Required | Example |
|-------|------|----------|---------|
| paper_title | string | Yes | "社区防震减灾能力评估研究" |
| authors | string | Yes | "张三, 李四" |
| journal_name | string | Yes | "自然灾害学报" |
| publication_date | date | Yes | "2023-06-01" |
| doi | string | Preferred | "10.xxxx/xxxxx" |
| abstract | string | Yes | [abstract text] |
| keywords | string | Yes | "社区, 防震减灾, 能力评估" |
| full_text | string | Preferred | [if downloadable] |

- **Output Format**: CSV with columns above + separate PDF directory
- **Output Path**: `output/subagent1_data_collection/papers/chinese/`

### 5.2 Source: 英文学术论文 (Semantic Scholar / Google Scholar)

- **Search Queries** (exact strings):
  1. "community earthquake governance" OR "community earthquake preparedness"
  2. "community resilience" AND "earthquake" AND "governance measures"
  3. "community-based disaster risk reduction" AND "earthquake"
  4. "earthquake" AND "community" AND "knowledge graph"
  5. "graph RAG" AND "disaster" OR "earthquake"
  6. "earthquake emergency" AND "ontology" AND "knowledge graph"
- **Filters**: year ≥ 2020, English, peer-reviewed
- **Target Volume**: 20-30 papers
- **Collection Method**: Semantic Scholar API (api.semanticscholar.org) + WebSearch
- **Language**: English

- **Expected Fields per Paper Record**: Same as 5.1 but in English

- **Output Format**: CSV + PDF directory
- **Output Path**: `output/subagent1_data_collection/papers/english/`

## 6. Case Report Data Specification

### 6.1 Source: 地震灾后报告与社区响应案例

- **URL / Search Strategy**:
  - 中国地震局 (cea.gov.cn): 震情速报 + 灾害评估报告
  - 应急管理部: 灾害应急响应报告
  - Search: "[地震名] 灾后评估报告" "[地震名] 社区响应"
- **Target Earthquakes**:
  1. 2008年汶川地震 (M8.0)
  2. 2010年玉树地震 (M7.1)
  3. 2013年芦山地震 (M7.0)
  4. 2014年鲁甸地震 (M6.5)
  5. 2017年九寨沟地震 (M7.0)
  6. 2021年漾濞地震 (M6.4)
  7. 2022年泸定地震 (M6.8)
  8. 2023年积石山地震 (M6.2)
  9. 2025年定日地震 (M6.8)
- **Target Volume**: 10-15 case reports
- **Language**: Chinese
- **Collection Method**: WebSearch + WebFetch

- **Target Entities to Extract**:

| Entity | Properties to Extract | Extraction Method |
|--------|----------------------|-------------------|
| CaseStudy | earthquake_name, date, magnitude, location, lessons_learned | Metadata + LLM |
| CommunityAction | name, description (actions taken in the case) | LLM extraction |
| CommunityOrganization | name, role (organizations involved) | LLM extraction |

- **Expected Fields per Record**:

| Field | Type | Required | Example |
|-------|------|----------|---------|
| earthquake_name | string | Yes | "2008年汶川地震" |
| magnitude | float | Yes | 8.0 |
| date | date | Yes | "2008-05-12" |
| location | string | Yes | "四川省汶川县" |
| report_title | string | Yes | "汶川地震灾后恢复重建评估报告" |
| report_url | string | Yes | "https://..." |
| full_text | string | Yes | [report text] |

- **Output Format**: JSON
- **Output Path**: `output/subagent1_data_collection/cases/`

## 7. News Article Data Specification

### 7.1 Source: 权威媒体地震新闻

- **URL / Search Strategy**:
  - 新华网 (xinhuanet.com): 搜索 "地震 社区"
  - 人民网 (people.com.cn): 搜索 "地震 社区治理" "防震减灾 社区"
  - 中国新闻网 (chinanews.com): 搜索 "地震 社区应急"
  - 中国地震台网 (ceic.ac.cn): 震情新闻
- **Target Period**: 2018-2026
- **Language**: Chinese
- **Collection Method**: WebSearch + WebFetch
- **Relevance Filter**: Must mention community-level governance/response measures (not just earthquake occurrence reports)
- **Target Volume**: 100-150 articles

- **Target Entities to Extract**:

| Entity | Properties to Extract | Extraction Method |
|--------|----------------------|-------------------|
| CommunityAction | name, description | LLM extraction from article text |
| CaseStudy | earthquake_name, date, location | LLM extraction |
| CommunityOrganization | name, role | LLM extraction |

- **Expected Fields per Record**:

| Field | Type | Required | Example |
|-------|------|----------|---------|
| article_title | string | Yes | "汶川地震十年：社区防震能力显著提升" |
| article_url | string | Yes | "https://..." |
| publish_date | date | Yes | "2024-05-12" |
| source_name | string | Yes | "新华网" |
| article_text | string | Yes | [full article text] |
| related_earthquake | string | No | "2008年汶川地震" |
| governance_phase | string | No | "preparedness" |

- **Output Format**: CSV
- **Output Path**: `output/subagent1_data_collection/news/`

## 8. Entity-to-Source Traceability Matrix

| Entity | Policy Docs | Standards | Guidelines | Papers (CN) | Papers (EN) | Cases | News | Primary Source |
|--------|------------|-----------|------------|-------------|-------------|-------|------|---------------|
| PolicyDocument | ✓ | | | | | | | Policy Docs |
| PolicyClause | ✓ | | | | | | | Policy Docs |
| TechnicalStandard | | ✓ | | | | | | Standards |
| GovernanceMeasure | ✓ | ✓ | ✓ | ✓ | ✓ | | | Guidelines + Papers |
| MeasureCategory | | | | | | | | Predefined |
| GovernancePhase | | | | | | | | Predefined |
| CommunityAction | | | ✓ | ✓ | | ✓ | ✓ | Guidelines + Cases |
| ExecutionStep | | | ✓ | | | ✓ | | Guidelines |
| ResourceRequirement | | ✓ | ✓ | | | | | Guidelines + Standards |
| CommunityOrganization | ✓ | | ✓ | | | ✓ | ✓ | Policy + Guidelines |
| EarthquakeScenario | | ✓ | | | | ✓ | | Standards + Cases |
| CaseStudy | | | | | | ✓ | ✓ | Case Reports |
| BuildingType | | ✓ | | | | | | Predefined + Standards |
| PopulationGroup | | | ✓ | | | | | Predefined + Guidelines |
| DocumentSource | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | All Sources |

## 9. Data Collection Priority

| Priority | Data | Reason | Blocks |
|----------|------|--------|--------|
| **P0** (must have) | 国家防震减灾法规 (Source 1) | Policy Layer核心实体，P-M-A链路起点 | KG construction |
| **P0** (must have) | 应急预案 (Source 3) | 覆盖四个治理阶段的核心文件 | KG construction |
| **P0** (must have) | 社区防震减灾指南 (Source 5) | Measure+Action Layer主要数据来源 | KG construction |
| **P1** (important) | 省级法规 (Source 2) | 补充Policy Layer地方性法规 | Full evaluation |
| **P1** (important) | 技术标准 (Source 4) | TechnicalStandard实体来源 | Full evaluation |
| **P1** (important) | 学术论文 (Source 6, 7) | GovernanceMeasure学术来源 + 文献综述 | Full evaluation |
| **P1** (important) | 地震案例报告 (Source 8) | CaseStudy实体 + 实践验证 | Full evaluation |
| **P1** (important) | 社区防震案例 (Source 10) | Action Layer实践数据 | Full evaluation |
| **P2** (nice to have) | 新闻报道 (Source 9) | 补充CommunityAction实例 + 时效性数据 | Non-blocking |

## 10. Data Quality Requirements

| Requirement | Standard |
|-------------|----------|
| **Deduplication** | No duplicate documents by URL/title; no duplicate papers by DOI |
| **Completeness** | All P0 required fields must be non-null |
| **Recency** | Policies: currently effective versions; Papers: ≥2018; News: ≥2018 |
| **Language** | Chinese for policy/standards/guidelines/news/cases; Chinese + English for papers |
| **Encoding** | UTF-8 for all text files |
| **Format** | JSON for structured documents; CSV for tabular data (papers, news) |
| **Minimum volumes** | P0 sources must meet ≥80% of target volume; P1 ≥60%; P2 ≥40% |
| **Text quality** | Extracted text must be readable (no garbled characters, no truncation) |
| **Metadata completeness** | Every document must have: title, source_type, date, URL/DOI |
| **Phase coverage** | All four governance phases must have data representation |
| **Layer coverage** | All three P-M-A layers must have data from at least 2 source types |

## 11. Output Directory Structure

```
output/subagent1_data_collection/
├── policy/
│   ├── national/          # 国家法律法规 (JSON)
│   ├── provincial/        # 省级法规条例 (JSON)
│   └── emergency_plans/   # 应急预案 (JSON)
├── standards/             # 技术标准 (JSON)
├── guidelines/            # 社区指南手册 (JSON)
├── papers/
│   ├── chinese/           # 中文论文 (CSV + PDFs)
│   └── english/           # 英文论文 (CSV + PDFs)
├── cases/                 # 地震案例报告 (JSON)
├── news/                  # 新闻报道 (CSV)
├── logs/                  # 收集执行日志
└── data_collection_report.md  # 最终数据报告
```
