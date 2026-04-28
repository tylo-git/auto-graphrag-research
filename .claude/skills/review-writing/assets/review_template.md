# Literature Review: [Title]

> **Target Journal**: Advanced Engineering Informatics (or similar Q1)
> **Date**: [date]
> **Paper**: Part of [research paper title from idea01.md]
> **Papers Reviewed**: ~20
> **Keywords**: [5-8 keywords]

**Highlights**:
- [Highlight 1: Key scope/contribution of this review]
- [Highlight 2: Main finding or synthesis result]
- [Highlight 3: Identified research gap]
- [Highlight 4: Future direction or trend]

---

## 1. Introduction to the Review

> **Writing guidance**: Do NOT start by listing papers. First frame the broader context — the technological convergence, domain transformation, or societal need that makes this review timely. Establish "why this review matters" before "what it reviews." Similar to how "AI and smart vision for building and construction 4.0" frames AI/BIM/IoT as part of an industry-wide transformation before entering specifics.

[2-3 paragraphs: The broader context. Describe the convergence of technologies (LLMs, knowledge graphs, RAG, ontology engineering) within the target domain. Frame it as part of a larger shift.]

[1 paragraph: Why an integrated review is needed — existing reviews cover individual components but miss the full pipeline perspective (ontology → KG → Graph RAG → chatbot).]

[1 paragraph: Scope and organization. Tell the reader how the review is structured:]

> This review is organized as follows: Section 2 describes the search methodology. **Sections 3-4 establish the methodological foundations** — knowledge representation and retrieval-augmented generation. **Sections 5-6 map the application landscape** — domain-specific applications and system implementations. Section 7 synthesizes gaps and positions this research.

> **Figure prompt**: Graphical abstract / review structure overview diagram → `output/figure_prompts/review/fig_review_structure_overview.md`

---

## 2. Review Methodology

### 2.1 Search Strategy

**Databases**: Semantic Scholar, arXiv, Google Scholar, ScienceDirect
**Zotero**: [N] papers from existing library as baseline
**Supplementary**: [N] papers added via database search

**Search Queries** (see Appendix A for full log):

| # | Database | Query | Results | Selected |
|---|----------|-------|---------|----------|
| 1 | Semantic Scholar | "graph RAG" AND "knowledge graph" | [N] | [N] |
| 2 | arXiv | "knowledge graph" AND "retrieval augmented" | [N] | [N] |
| 3 | Google Scholar | ... | [N] | [N] |

### 2.2 Selection Criteria

**Inclusion**: Published 2021-2026; English; peer-reviewed or arXiv preprint; related to KG, RAG, ontology, or chatbot/QA in relevant domains.

**Exclusion**: Non-English; no full text available; purely theoretical without implementation; duplicates.

### 2.3 PRISMA Flow

```mermaid
graph TD
    A["Records identified<br>(Zotero: N + Database: N)"] --> B["After deduplication<br>N unique papers"]
    B --> C["Title/abstract screening<br>N remaining"]
    C --> D["Full review<br>N papers included"]
    D --> E1["Section 3: KG foundations<br>N papers"]
    D --> E2["Section 4: RAG foundations<br>N papers"]
    D --> E3["Section 5: Domain apps<br>N papers"]
    D --> E4["Section 6: Systems<br>N papers"]
```

> **Figure prompt**: Save to `output/figure_prompts/review/fig_prisma_flowchart.md`

---

## 3. Knowledge Representation: Ontology and Knowledge Graphs

> **Writing guidance**: This is the "method foundation" section. Establish shared terminology and technical landscape before entering applications. Reader must know "what tools exist" before "where they are used."

### 3.1 Ontology Engineering Methodologies

[2-3 paragraphs: Overview of ontology design approaches (Methontology, NeOn, competency-question-driven, etc.), how domain ontologies are designed, comparison of approaches. Synthesize across papers, not study-by-study.]

### 3.2 Knowledge Graph Construction Techniques

[2-3 paragraphs: LLM-based entity extraction, rule-based extraction, hybrid approaches. Text chunking strategies. Graph databases (Neo4j, etc.). Entity deduplication. Synthesize across papers.]

[1 paragraph: Trends and open challenges.]

**Table 1.** Summary of ontology and KG construction approaches.

| Ref | Authors (Year) | Methodology | Domain | KG Scale | Construction Method | Entity Types | Graph DB | Validation | Limitations |
|-----|---------------|-------------|--------|----------|--------------------|-----------  |----------|------------|-------------|
| [1] | ... | ... | ... | ... | ... | ... | ... | ... | ... |

> Save as `output/papers/review_tables/table_kg_construction.csv`

> **Figure prompt**: Taxonomy/evolution of KG construction methods → `output/figure_prompts/review/fig_kg_methods_taxonomy.md`

---

## 4. Retrieval-Augmented Generation: From Traditional RAG to Graph RAG

> **Writing guidance**: Another "method foundation" section. Build from general RAG to Graph RAG so the reader understands the progression.

### 4.1 Traditional RAG Fundamentals

[1-2 paragraphs: How RAG works (retrieve → augment → generate), why it matters for LLMs, core architectures. Brief — just enough as baseline.]

### 4.2 Graph RAG: Graph-Enhanced Retrieval

[2-3 paragraphs: How Graph RAG differs from flat-document RAG. Subgraph retrieval, path-based retrieval, hybrid graph+vector. Advantages: multi-hop reasoning, structured context, provenance. Synthesize across papers.]

### 4.3 Retrieval Strategy Comparison

[1-2 paragraphs: Graph-only vs vector-only vs hybrid. When each works best.]

**Table 2.** Comparison of RAG and Graph RAG approaches.

| Ref | Authors (Year) | RAG Type | Retrieval Strategy | KG Used | LLM | Innovation | Evaluation | Performance | Limitations |
|-----|---------------|----------|-------------------|---------|-----|------------|------------|-------------|-------------|
| [6] | ... | Graph RAG | Subgraph + vector | Yes | GPT-4 | Multi-hop | ROUGE, F1 | 0.72 | ... |

> Save as `output/papers/review_tables/table_rag_approaches.csv`

> **Figure prompt**: Conceptual diagram comparing Traditional RAG vs Graph RAG → `output/figure_prompts/review/fig_rag_vs_graphrag.md`

---

## 5. Knowledge Graphs and Graph RAG for [Domain] Applications

> **Writing guidance**: Now enter the "application landscape." Use taxonomy-driven synthesis — group by sub-domain/application type, not by individual papers.

### 5.1 [Sub-domain A — e.g., Disaster Event Modeling / Risk Assessment]

[2 paragraphs: How KGs and Graph RAG have been applied in this sub-area. Cite papers.]

### 5.2 [Sub-domain B — e.g., Decision Support / Emergency Response]

[2 paragraphs: Applications in decision support, Q&A, chatbot for this domain.]

### 5.3 [Sub-domain C — e.g., Multi-source Data Integration]

[1-2 paragraphs: Integrating news, reports, academic literature into unified KGs.]

**Table 3.** Knowledge graph and Graph RAG applications in [domain].

| Ref | Authors (Year) | Application | KG Content | Data Sources | RAG Type | System Type | Key Contribution | Limitations |
|-----|---------------|-------------|-----------|-------------|----------|------------|-----------------|-------------|
| [11] | ... | ... | ... | ... | ... | ... | ... | ... |

> Save as `output/papers/review_tables/table_domain_applications.csv`

---

## 6. Chatbot and Q&A System Implementations

> **Writing guidance**: Focus on end-to-end system implementations, not just algorithms. Include architecture, user interface, and evaluation.

### 6.1 KG-Enhanced Chatbot Architectures

[2 paragraphs: How chatbots integrate KGs, system architectures (LangChain, LlamaIndex, custom), interaction patterns.]

### 6.2 Evaluation and User Studies

[1-2 paragraphs: How chatbot quality is evaluated, user satisfaction studies, deployment experiences.]

**Table 4.** Chatbot/QA systems leveraging knowledge graphs.

| Ref | Authors (Year) | Architecture | Domain | KG Integration | RAG Type | Interface | User Study | Key Metric | Limitations |
|-----|---------------|-------------|--------|---------------|----------|-----------|-----------|-----------|-------------|
| [17] | ... | LangChain Agent | ... | ... | Hybrid | Streamlit | 50 users | 4.2/5 | ... |

> Save as `output/papers/review_tables/table_chatbot_systems.csv`

---

## 7. Research Gaps, Positioning, and Future Directions

> **Writing guidance**: Not just a summary. Convert the review into a research agenda — gaps, positioning, and actionable future directions. Similar to how the reference paper ends with "conclusions + trends + research opportunities" rather than repeating prior content.

### 7.1 Synthesized Research Gaps

| Gap | Evidence from Review | Sections | Severity |
|-----|---------------------|----------|----------|
| Gap 1: [e.g., No ontology-driven Graph RAG for [domain]] | [Which sections show this] | 3, 4, 5 | High |
| Gap 2: [e.g., Lack of hybrid retrieval evaluation] | ... | 4, 6 | Medium |
| Gap 3: [e.g., No end-to-end pipeline] | ... | 3-6 | High |

### 7.2 How This Paper Addresses the Gaps

| Gap | Our Approach | Innovation | Expected Contribution |
|-----|-------------|------------|----------------------|
| Gap 1 | [Specific approach] | [What's new] | [What it adds] |
| Gap 2 | ... | ... | ... |

### 7.3 Future Research Directions and Trends

> **Writing guidance**: Provide specific, actionable directions — not "more research is needed."

1. **[Direction 1]**: [Description, why it matters, suggested approach]
2. **[Direction 2]**: [Description, why it matters, suggested approach]
3. **[Direction 3]**: [Description, why it matters, suggested approach]

> **Figure prompt**: Research taxonomy — classification of reviewed work by method × application, with gaps highlighted → `output/figure_prompts/review/fig_research_taxonomy.md`

> **Figure prompt**: Research positioning map — where this paper sits relative to existing literature → `output/figure_prompts/review/fig_research_positioning.md`

---

## References

[1] Author A, Author B. Title. *Journal Name*. Year;Vol:Pages. doi:10.xxxx/...
[2] ...

---

## Appendix A: Search Log

[Full search documentation from `output/papers/review_data/search_log.md`]

---

## Template Usage Notes — DELETE FROM FINAL REVIEW

### Writing Style (from reference: "AI and smart vision for building and construction 4.0")

1. **Big picture first**: Section 1 frames the technological convergence, not literature
2. **Method foundations before applications**: Sections 3-4 establish technical landscape, then 5-6 map applications
3. **Taxonomy-driven synthesis**: Group by theme/sub-domain, not study-by-study
4. **Full pipeline perspective**: Emphasize the end-to-end chain (ontology→KG→RAG→chatbot)
5. **Visual-first**: Highlights, graphical overview, summary tables — lower cognitive burden
6. **Ending = agenda**: Section 7 converts review into future research directions, not repetition

### Checklist

- [ ] Highlights at top (4 bullet points)
- [ ] Summary table per section (columns adapted to topic)
- [ ] At least 3 figure prompts (PRISMA, taxonomy, positioning)
- [ ] Save all tables as CSV to `output/papers/review_tables/`
- [ ] Thematic synthesis, NOT study-by-study
- [ ] Every claim cited
- [ ] All DOIs verified: `python scripts/verify_citations.py literature_review.md`
- [ ] Target: ~20 papers, ~3-5 per section
