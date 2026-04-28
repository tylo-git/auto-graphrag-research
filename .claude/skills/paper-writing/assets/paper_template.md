# [Paper Title — selected by user from candidate titles in idea01.md]

**Authors**: [Names and Affiliations]
**Target Journal**: Advanced Engineering Informatics (or similar Q1)
**Date**: [date]
**Title Options** (from idea01.md, user selects one before writing begins):
1. [Candidate title 1]
2. [Candidate title 2]
3. [Candidate title 3]
**Selected Title**: [user's choice]

---

## Abstract

[≤400 words. Single flowing paragraph. Written LAST. Context → Approach → Key Results (with numbers) → Significance.]

**Keywords**: [5-8 keywords]

---

## 1. Introduction

> **Source**: Framework from `idea01.md`, refined by skill-6
> **Figure**: [Figure 1: Research overview / problem context diagram] → `output/figure_prompts/paper/fig_introduction_overview.md`

### 1.1 Background and Motivation
[From idea01.md Section 1: Why this problem matters. Broader context. 2-3 paragraphs.]

### 1.2 Problem Statement
[From idea01.md Section 2: Core research question. What gap exists. 1-2 paragraphs.]

### 1.3 Research Contributions
[From idea01.md Section 3: Innovation points, rewritten as contribution statements.]

The main contributions of this paper are as follows:
1. [Contribution 1: e.g., A domain ontology for...]
2. [Contribution 2: e.g., A Graph RAG system that...]
3. [Contribution 3: e.g., A comparative evaluation showing...]

### 1.4 Paper Organization
[1 paragraph: "The remainder of this paper is organized as follows..."]

---

## 2. Literature Review

> **Source**: Directly integrated from `output/papers/literature_review.md` (skill-5 output)
> **Tables**: All review summary tables embedded here
> **Figures**: [Figure 2: PRISMA flowchart], [Figure 3: Research taxonomy] → figure prompts from skill-5

[Paste full content from literature_review.md Sections 3-7, renumbered as 2.1-2.5]

---

## 3. Methodology

> **Source**: Integrated from `output/subagent2_kg_graphrag/methodology.md`
> **Figures**: [Figure 4: System architecture], [Figure 5: KG pipeline], [Figure 6: Retrieval architecture] → figure prompts from SubAgent2
> **Tables**: Ontology entity/relationship tables from `ontology03.md`

### 3.1 System Overview
[System architecture. Pipeline description. From methodology.md Section 1.]

### 3.2 Ontology Design
[From methodology.md Section 2 + ontology03.md. Include entity table, relationship table.]

**Table X.** Entity types in the domain ontology.
| Entity | Category | Description | Properties | Source |
|--------|----------|-------------|------------|--------|

**Table X.** Relationship types.
| Relationship | Source → Target | Description | Cardinality |
|-------------|-----------------|-------------|-------------|

### 3.3 Data Collection
[From methodology.md Section 3. Brief summary of data sources, volumes.]

**Table X.** Data source summary.
| Source | Type | Records | Format | Purpose |
|--------|------|---------|--------|---------|

### 3.4 Knowledge Graph Construction
[From methodology.md Section 4. 9-step pipeline, extraction prompt, MERGE dedup, chain validation.]

### 3.5 Graph RAG Design
[From methodology.md Section 5. Hybrid retrieval architecture, Cypher templates, evidence fusion.]

### 3.6 Chatbot Interface
[From methodology.md Section 6. Streamlit design, interaction flow.]

---

## 4. Results

> **Source**: Integrated from `output/subagent2_kg_graphrag/resultreport.md` + `output/subagent3_evaluation/evaluation.md`
> **Tables**: KG statistics, extraction quality, retrieval comparison, QA metrics, LLM comparison — all from eval CSV files
> **Figures**: [Figure 7: KG visualization], [Figure 8: Retrieval comparison chart], [Figure 9: LLM comparison] → figure prompts from SubAgent2+3

### 4.1 Knowledge Graph Statistics
[From resultreport.md Section 1. Node/relationship counts, taxonomy coverage.]

**Table X.** Knowledge graph statistics.
| Metric | Value |
|--------|-------|

**Table X.** Node distribution by type.
| Node Type | Count | Percentage |
|-----------|-------|------------|

### 4.2 Knowledge Extraction Quality
[From evaluation.md Section 2. P/R/F1 scores.]

**Table X.** Entity extraction performance.
| Entity Type | Precision | Recall | F1 |
|-------------|-----------|--------|----|

**Table X.** Relationship extraction performance.
| Relationship Type | Precision | Recall | F1 |
|-------------------|-----------|--------|----|

### 4.3 Graph RAG Retrieval Comparison
[From evaluation.md Section 4. Graph vs Vector vs Hybrid.]

**Table X.** Retrieval strategy comparison (Precision@5).
| Question Type | Graph-Only | Vector-Only | Hybrid |
|--------------|------------|-------------|--------|

### 4.4 Q&A Quality Evaluation
[From evaluation.md Section 5. ROUGE, METEOR, LLM judge.]

**Table X.** End-to-end QA quality metrics.
| Metric | Score |
|--------|-------|

### 4.5 Multi-LLM Comparison
[From evaluation.md Section 6.]

**Table X.** LLM extraction comparison.
| Metric | LLM-A | LLM-B | LLM-C |
|--------|-------|-------|-------|

### 4.6 Chatbot Demonstration
[From resultreport.md Section 4. Sample Q&A pairs.]

---

## 5. Discussion

> **Source**: Written by skill-6 based on results + evaluation + idea
> **Reference**: Follow `references/discussion_conclusion_guide.md`

### 5.1 Key Findings
[Restate main findings. 1 paragraph.]

### 5.2 Interpretation and Insights
[Interpret each major result. Compare with literature. Explain why. Extract insights. 3-4 paragraphs.]

### 5.3 Practical Implications
[What this means for practitioners in [domain]. 1-2 paragraphs.]

### 5.4 Strengths and Limitations
[Specific, honest assessment. 1 paragraph.]

### 5.5 Future Research Directions
[Specific, actionable. 1 paragraph.]

---

## 6. Conclusion

> **Source**: Written by skill-6
> **Reference**: Follow `references/discussion_conclusion_guide.md`

[Paragraph 1: Research summary — objective, approach, key finding]
[Paragraph 2: Specific contributions (numbered)]
[Paragraph 3: Limitations (brief)]
[Paragraph 4: Future outlook and closing statement]

---

## Acknowledgments

[Funding, contributors, tools used]

---

## References

[Merged from all sources: review citations + methodology technical refs + evaluation metric refs. Numbered sequentially. Consistent style (Nature/Vancouver for engineering journals).]

[1] ...
[2] ...

---

## Template Notes — DELETE FROM FINAL PAPER

### Section Sources

| Section | Source File | Written By |
|---------|-----------|------------|
| Abstract | (generated last) | skill-6 |
| Introduction | `idea01.md` framework | skill-6 (refines) |
| Literature Review | `literature_review.md` | skill-5 (integrated) |
| Methodology | `methodology.md` + `ontology03.md` | SubAgent2 (integrated) |
| Results | `resultreport.md` + `evaluation.md` | SubAgent2+3 (integrated) |
| Discussion | (new content) | skill-6 (writes) |
| Conclusion | (new content) | skill-6 (writes) |

### Tables to Embed

| From | Tables |
|------|--------|
| skill-5 review | Summary tables per review section (from `review_tables/` CSVs) |
| SubAgent2 methodology | Ontology entity/relationship tables, data source table |
| SubAgent2 results | KG statistics, node/edge distribution |
| SubAgent3 evaluation | Extraction P/R/F1, retrieval comparison, QA metrics, LLM comparison |

### Figures (Placeholders Only)

All figures are `[Figure N: description]` placeholders. Actual generation by skill-8 from `output/figure_prompts/`.

### Checklist

- [ ] All sections present (Abstract through References)
- [ ] All tables from review/results/evaluation embedded
- [ ] All figures have placeholders + figure prompts generated
- [ ] Discussion written with insights (not just result repetition)
- [ ] Conclusion includes contributions, limitations, future work
- [ ] Abstract written last, ≤400 words, flowing paragraph
- [ ] References merged and numbered consistently
- [ ] Full flowing prose — no bullet points in main text
- [ ] plan04.md updated (Phase H tasks)
