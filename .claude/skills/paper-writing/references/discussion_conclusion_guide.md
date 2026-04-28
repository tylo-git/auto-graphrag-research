# Discussion & Conclusion Writing Guide for Q1 Engineering Journals

Synthesized from best practices for journals like Advanced Engineering Informatics, Expert Systems with Applications, and Knowledge-Based Systems.

---

## Part 1: Discussion Section

### Purpose

The discussion interprets your results, explains what they mean in context, and argues for their significance. It is NOT a repeat of results — it is where you add insight.

### Structure (Inverted Pyramid: Specific → General)

**Paragraph 1: Restate Main Findings (1 paragraph)**
- Briefly restate the primary objective
- Summarize the most important findings in 2-3 sentences
- State whether the hypothesis / research question was supported
- Do NOT repeat numbers — refer to results section

**Paragraphs 2-4: Interpretation & Context (3-4 paragraphs)**

For each major finding:
1. **What does this finding mean?** — Interpret, don't just describe
2. **How does it compare to existing work?** — Cite related papers, explain agreements/disagreements
3. **Why?** — Propose mechanisms or explanations
4. **What's the insight?** — What non-obvious conclusion can be drawn?

Example pattern for Graph RAG papers:
- "The hybrid retrieval strategy outperformed graph-only by X%. This aligns with [Author et al.] who found similar improvements in [domain]. However, our results diverge from [Author et al.] who reported no benefit from graph integration, likely because their KG lacked the structured ontology that enables multi-hop reasoning in our approach."
- "An unexpected finding was that vector-only retrieval performed comparably for factual questions. This suggests that graph structure is most valuable for causal-chain and multi-hop queries, where the graph's relational paths provide context that flat document retrieval cannot capture."

**Paragraph 5: Insights & Implications (1-2 paragraphs)**

This is what distinguishes Q1 papers from average papers:
- What do your results **teach us** about Graph RAG / KG / the domain?
- What **principles** emerge from the findings?
- What are the **practical implications** for practitioners?
- What are the **theoretical contributions** to the field?

Example insights:
- "Our findings suggest that ontology quality is the most critical factor in Graph RAG performance — a well-designed ontology with explicit chain rules produces more accurate retrieval than simply increasing graph size."
- "The multi-LLM comparison reveals a cost-performance tradeoff: while GPT-4o achieves the highest extraction F1, DeepSeek reaches 90% of that performance at 20% of the cost, making it viable for large-scale KG construction."

**Paragraph 6: Strengths & Limitations (1 paragraph)**

Be specific, not generic:
- ✗ "Our sample size was small" (too vague)
- ✓ "The KG was constructed from 200 news articles covering Hong Kong typhoons from 2018-2023, which may not generalize to other geographic regions or disaster types. However, the ontology design methodology is domain-agnostic and could be adapted."

**Paragraph 7: Future Directions (1 paragraph)**

Specific, actionable suggestions:
- "Future work should explore real-time KG updates from streaming news feeds to maintain graph currency."
- "Cross-domain transfer of the ontology framework to earthquake or flood scenarios would test the generalizability of our approach."

### Length

- 30-40% of total paper length
- Typically 5-8 paragraphs
- For a 6000-word paper: ~2000-2500 words

### Key Principles for Q1 Engineering Journals

1. **Every claim backed by evidence** — cite your results or literature
2. **Distinguish findings from speculation** — use hedging language ("suggests", "may indicate") for interpretations
3. **Address ALL results** — including negative or unexpected ones
4. **Connect back to introduction** — show you addressed the stated gap
5. **Add value beyond results** — readers should learn something new from the discussion that isn't obvious from the tables alone

---

## Part 2: Conclusion Section

### Purpose

A concise integration of the entire paper. NOT a second discussion — no new arguments, no new evidence.

### Structure

**Paragraph 1: Research Summary (3-4 sentences)**
- Restate the research objective (refined, not copied from introduction)
- Summarize the approach in 1 sentence
- State the key finding in 1-2 sentences

Example:
"This study developed an ontology-driven Graph RAG system for [domain] disaster management, integrating knowledge graphs from news reports and academic literature with hybrid retrieval-augmented generation. The system demonstrates that structured ontological knowledge significantly enhances retrieval accuracy and answer quality compared to traditional flat-document RAG."

**Paragraph 2: Key Findings & Contributions (4-6 sentences)**

Numbered or bulleted list of specific contributions:
1. "A domain ontology with [N] entity types and [N] relationship types that captures [domain] knowledge..."
2. "A 9-step KG construction pipeline achieving [X]% extraction F1..."
3. "A hybrid Graph RAG system where graph-based retrieval improves P@5 by [X]% over vector-only..."
4. "A comparative evaluation showing [finding]..."

**Paragraph 3: Limitations (2-3 sentences)**

Brief, honest, specific:
"This study has several limitations. First, [limitation 1]. Second, [limitation 2]. These constraints suggest that [how they affect interpretation]."

**Paragraph 4: Future Outlook (2-3 sentences)**

Forward-looking, connected to limitations:
"Future research should address [limitation-derived direction]. Additionally, [broader direction] could expand the applicability of this framework to [new domains/scenarios]."

### Length

- 1-2 pages maximum
- Typically 3-4 paragraphs
- For a 6000-word paper: ~400-600 words

### Do's and Don'ts

| Do | Don't |
|------|-------|
| Restate findings in refined language | Copy-paste from abstract or introduction |
| List specific contributions | Make vague claims ("we contributed to the field") |
| Acknowledge limitations honestly | Be defensive about limitations |
| Propose specific future directions | Say "more research is needed" without specifics |
| End with a strong closing statement | Introduce new results or arguments |
| Keep it concise | Repeat the entire discussion |

---

## Part 3: Abstract (Written Last)

### Purpose

A standalone summary that allows readers to decide if the paper is relevant.

### Structure (Single Flowing Paragraph, ≤400 words)

1. **Context & Problem** (2-3 sentences): Domain background, why this matters
2. **Approach** (2-3 sentences): What you did — ontology, KG, Graph RAG, chatbot
3. **Key Results** (3-4 sentences): Specific numbers — extraction F1, retrieval P@K, QA scores
4. **Significance** (1-2 sentences): What this means for the field

### Rules

- Write LAST after all sections are complete
- ≤400 words
- No citations in abstract
- Include key quantitative results
- Flowing paragraph — NOT labeled sections (unless journal requires it)

---

## References

- Elsevier. "6 Steps to Write an Excellent Discussion in Your Manuscript." https://scientific-publishing.webshop.elsevier.com
- PLOS. "How to Write Discussions and Conclusions." https://plos.org/resource/how-to-write-conclusions/
- USC Libraries. "Organizing Your Social Sciences Research Paper: The Discussion." https://libguides.usc.edu/writingguide/discussion
- SciScribe. "How to Write a Conclusion for a Research Paper." https://sciscribe.dev/blog/how-to-write-a-conclusion-for-a-research-paper/
- Cambridge Proofreading. "How to Frame Limitations and Future Research Directions." https://proofreading.org/learning-center/how-to-frame-limitations-and-future-research-directions/
