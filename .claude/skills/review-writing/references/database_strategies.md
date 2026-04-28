# Literature Database Search Strategies (Engineering & Informatics)

Adapted for Graph RAG, Knowledge Graph, and Risk/Disaster/Event research domains.

---

## Available Databases

### Primary Academic Databases

#### Semantic Scholar
- **Access**: API (free, key optional for higher rate limits)
- **Coverage**: 200M+ papers across all fields
- **Best for**: Cross-disciplinary searches (KG + NLP + domain), citation graphs, influential paper discovery
- **API**: `https://api.semanticscholar.org/graph/v1/paper/search`
- **Fields**: title, abstract, authors, year, venue, externalIds, citationCount, isOpenAccess, openAccessPdf

#### arXiv
- **Access**: API (free, no key)
- **Coverage**: Preprints in CS, AI, engineering
- **Best for**: Latest Graph RAG papers, NLP methods, KG construction techniques
- **Categories**: cs.CL (Computation & Language), cs.AI, cs.IR (Information Retrieval), cs.DB (Databases)
- **API**: `http://export.arxiv.org/api/query`

#### Google Scholar
- **Access**: WebSearch (no official API)
- **Coverage**: Broadest coverage across all fields
- **Best for**: Finding highly cited papers, conference proceedings, cross-disciplinary work
- **Limitations**: No API, rate limiting; use targeted site: searches

### Domain-Specific Sources

#### ScienceDirect (Elsevier)
- **Coverage**: Engineering journals (Advanced Engineering Informatics, etc.)
- **Search**: `site:sciencedirect.com "[keywords]"`
- **Best for**: Q1 engineering/informatics papers

#### IEEE Xplore
- **Coverage**: Electrical engineering, CS, smart infrastructure
- **Best for**: IoT, smart systems, disaster monitoring technology

#### MDPI / Frontiers
- **Coverage**: Open access journals
- **Best for**: Recent papers with immediate full-text access

---

## Search Strategy Framework

### Concept Clusters for Graph RAG Research

| Concept | Search Terms |
|---------|-------------|
| Knowledge Graph | "knowledge graph" OR "knowledge base" OR "ontology" OR "entity extraction" |
| Graph RAG | "graph RAG" OR "graph retrieval augmented generation" OR "graph-based retrieval" OR "GraphRAG" |
| RAG General | "retrieval augmented generation" OR "RAG" OR "retrieval-augmented" |
| Domain (adapt) | "disaster" OR "risk" OR "threat" OR "hazard" OR [specific domain] |
| Chatbot/QA | "question answering" OR "chatbot" OR "conversational AI" OR "QA system" |
| Ontology Design | "ontology design" OR "ontology engineering" OR "domain ontology" OR "knowledge modeling" |

### Recommended Query Combinations

```
# Core Graph RAG
("graph RAG" OR "graph retrieval augmented generation") AND "knowledge graph"

# KG + Domain
"knowledge graph" AND ("disaster" OR "risk" OR "hazard") AND ("ontology" OR "construction")

# RAG + QA
"retrieval augmented generation" AND ("question answering" OR "chatbot") AND "knowledge graph"

# Ontology + Domain
"ontology design" AND ("disaster management" OR "risk assessment" OR "[your domain]")

# LLM + KG
("large language model" OR "LLM") AND "knowledge graph" AND ("extraction" OR "construction")
```

### Multi-Database Protocol

Search at least 3 databases:
1. **Semantic Scholar** (primary): Best API, cross-disciplinary, citation counts
2. **arXiv** (preprints): Latest unpublished Graph RAG/KG work
3. **Google Scholar** (broad): Catch anything missed, find highly cited papers
4. **ScienceDirect** (domain): Q1 engineering journals

### Date Range

- **Graph RAG**: Last 2 years (2024-2026) — very new field
- **KG/Ontology**: Last 5 years (2021-2026)
- **Foundational work**: No date limit for seminal papers

---

## Journal Tiers (Engineering & Informatics)

### Tier 1

| Journal | IF | Publisher |
|---------|-----|-----------|
| Advanced Engineering Informatics | ~8.0 | Elsevier |
| Knowledge-Based Systems | ~8.0 | Elsevier |
| Expert Systems with Applications | ~8.5 | Elsevier |
| Information Sciences | ~8.0 | Elsevier |
| Automation in Construction | ~10.0 | Elsevier |

### Tier 2

| Venue | Type |
|-------|------|
| ACL / EMNLP / NAACL | NLP conferences |
| NeurIPS / ICML | ML conferences |
| AAAI / IJCAI | AI conferences |
| IEEE TKDE | Journal |

### Tier 3

| Journal | Type |
|---------|------|
| Applied Soft Computing | Journal |
| Engineering Applications of AI | Journal |
| Natural Hazards | Journal |

---

## Citation Count Thresholds

| Paper Age | Citations | Classification |
|-----------|-----------|----------------|
| 0-2 years | 10+ | Noteworthy |
| 0-2 years | 50+ | Highly Influential |
| 2-5 years | 50+ | Significant |
| 2-5 years | 200+ | Landmark |
| 5+ years | 500+ | Foundational |

---

## Quality Control Checklist

- [ ] Review sections defined (from idea01.md / plan04.md)
- [ ] Search terms listed per section
- [ ] At least 3 databases searched
- [ ] All queries documented in search_log.md
- [ ] ~20 papers collected, each section has 3+
- [ ] Q1 journals prioritized
- [ ] All DOIs verified
