# Auto-Graphrag-Research Project

## Project Overview

**Automated Graph RAG research pipeline** for risk/disaster/threat/event-type problems. The system finds solutions, methods, and mechanisms from academic papers and news, then builds an automated Q&A chatbot using ontology design, knowledge graph construction, and Graph RAG.

Orchestrated through **8 Skills** (`.claude/skills/`) and **3 SubAgents** (`.claude/agents/`).

For full architecture, data flow, MCP configuration, prerequisites, and output naming — see `Introduction.md`.

---

## Core Rules

1. **Update Introduction.md** whenever any skill/agent is created, modified, or produces output.
2. **Q1 journal standard** (target: Advanced Engineering Informatics).
3. **Graph RAG alignment** — every idea must be implementable via ontology → KG → Graph RAG → chatbot.
4. **Academic citations** required in all review and paper sections.
5. **Incremental development** — changes reflected in Introduction.md.
6. **Data provenance** — all data must have clear source attribution.
7. **Reproducibility** — all code in `scripts/` must be executable.
8. **plan04.md auto-update (MANDATORY)** — every skill/agent updates task status upon completion.
9. **plan04.md is single source of truth** for progress tracking.
10. **No task without dependency** — every task has explicit `Depends on`.
11. **Code first, report last** — reports (methodology.md, resultreport.md, evaluation.md) ONLY after code executes with real results.
12. **Unified output folders** — each SubAgent writes to `output/subagent{1,2,3}_*/`.
13. **Figure prompts → `output/figure_prompts/{category}/`** — skill-7 reads these.
14. **AEI writing style** — flowing prose before every table, design justifications, result interpretation.
15. **⚠️ ZERO TOLERANCE FOR FAKE SOURCES** — every DOI/arXiv/URL verified. Unverified → DISCARDED. 5 verified > 20 unverified.
16. **⚠️ ACADEMIC INTEGRITY** — all numbers/tables/findings MUST come from actual code execution. methodology.md mirrors code logic. evaluation.md mirrors script output.
17. **Reproducibility manual** — SubAgent2 produces `manual_evaluation.md` with traceability map (claim → source file → verification command).
18. **Literature review MUST use `/review-writing` skill** — never bypass.
19. **⚠️ USER INTERACTION PER TASK (MANDATORY)** — after completing EACH task in plan04.md, STOP and report: (a) what was done, (b) output produced, (c) brief result, (d) next task preview. Wait for user "continue" before starting the next task. NEVER execute multiple tasks in sequence without user checkpoint. Applies to ALL skills and SubAgents.

---

## Plan Auto-Update Protocol

After completing any task in plan04.md:

```
1. READ plan04.md
2. UPDATE task: [ ]/[~] → [✓], add completion timestamp + output path
3. UPDATE dashboard: increment done count, recalc progress %
4. UNBLOCK downstream: [!] → [ ] if dependencies met
5. UPDATE "Recently Completed" table (last 5)
6. WRITE plan04.md
7. REPORT to user, WAIT for "continue" (per Rule #19)
```

**Task Status**: `[ ]` Pending | `[~]` In Progress | `[✓]` Completed | `[!]` Blocked

---

## Execution Order

```
skill-1 (Idea) → skill-2 (Check) → idea01.md
  → skill-3 (Plan) → plan04.md (ontology as Phase O task)
    → skill-4 (Ontology, Phase O) → ontology03.md + data_requirements03.md
      → plan04.md auto-refines Phase A
    → SubAgent1 (Data, Phase A)
    → SubAgent2 (KG+RAG+Chatbot, Phase B-D-F, 4-stage)
    → SubAgent3 (Evaluation, Phase E)
  → skill-5 (Review, Phase G) [parallel with A-E]
  → skill-6 (Paper, Phase H) → paper_draft.md
    → skill-7 (Figures) → output/figures/
      → skill-8 (Doc) → final_paper.docx
```

---

## Skill Descriptions

### skill-1: `/initial-idea-generation` ✅
- **Input**: User's raw idea
- **Process**: Validate Graph RAG alignment → Landscape survey → Generate 3 candidate ideas (application/method/system innovation, each with 2-3 title options) → Q1 evaluation → Dialogue refinement
- **Output**: User-approved idea in dialogue (file written by skill-2)

### skill-2: `/idea-checking` ✅
- **Input**: User-approved idea from skill-1
- **Process**: Claude deep search (8+ queries) → fix issues with user consent → GPT-4.5 one-shot review via Codex MCP → user final approval
- **Output**: `output/ideas/idea01.md` (validated, with candidate paper titles)

### skill-3: `/research-planning` ✅
- **Input**: `idea01.md` (Stage 1). After skill-4: + `ontology03.md` + `data_requirements03.md` (Stage 2 refinement)
- **Process**: Decompose into phases (Phase O for ontology) → assign subagents → dashboard. After ontology: refine Phase A → regenerate project CLAUDE.md
- **Output**: `output/plans/plan04.md` + updated `CLAUDE.md`

### skill-4: `/ontology-design` ✅ (executes as Phase O)
- **Input**: `idea01.md`
- **Process**: Read references → Competency questions → Core/Extended entity design → Data feasibility probe (WebSearch) → Simplify LOW-feasibility → Graph RAG alignment → Data requirements
- **Output**: `output/ontology/ontology03.md` + `data_requirements03.md`
- **Feedback loop**: SubAgent1 reports Extended entities without data → user decides to drop

### skill-5: `/review-writing` ✅
- **Input**: `idea01.md` Section 8 + `plan04.md` Phase G
- **Process**: Zotero baseline → multi-DB supplement (Semantic Scholar, arXiv, Google Scholar) → ~20 papers → thematic synthesis with summary tables + PRISMA/taxonomy figures → citation verification
- **Output**: `output/papers/literature_review.md` + review_tables/ + figure_prompts/review/

### skill-6: `/paper-writing` ✅
- **Input**: All upstream outputs + CSV tables
- **Process**: User selects title from candidates → integrate sections → embed tables → write Discussion (insights per Q1) + Conclusion (contributions/limitations/future) → write Abstract last (≤400 words) → merge references → apply watermark
- **Output**: `output/papers/paper_draft.md` + figure_prompts/paper/

### skill-7: `/figure-generation` ✅
- **Input**: `output/figure_prompts/` (all prompt files)
- **Process**: Claude polishes prompts (serif font, academic palette, no legend) → match reference example PNGs → Nano Banana Pro (Gemini 3 Pro Image, `gemini-3-pro-image-preview`) via REST API → direct PNG generation
- **Output**: `output/figures/{review,methodology,results,paper}/*.png` (2K default)

### skill-8: `/paper-doc` ✅
- **Input**: `paper_draft.md` + `output/figures/**/*.png`
- **Process**: `python generate_docx.py` → academic formatting (Times New Roman 12pt, 1.5 spacing) → embed PNG figures → format tables → page numbers → preserve `[N]` citations
- **Output**: `output/papers/final_paper.docx`

---

## SubAgent Descriptions

### SubAgent1: `@data-collection-agent` ✅
- **Input**: `plan04.md` Phase A + `data_requirements03.md`
- **Process**: Code-driven collection → DOI/CrossRef verification (fake sources DISCARDED) → Paper PDF download + full-text extraction → News WebFetch full text → Open data → Preprocessing → Validation
- **Output**: `output/subagent1_data_collection/` (all data + report + ontology coverage feedback)

### SubAgent2: `@kg-graphrag-builder-agent` ✅
- **Input**: `ontology03.md` + `subagent1_data_collection/`
- **Process**: **4-stage execution with user checkpoints:**
  - Stage 1: KG Construction (9-step pipeline, 8-worker parallel extraction, verbatim measure text ≥50 chars) → STOP
  - Stage 2: Neo4j visualization + user inspection → STOP → user approves KG
  - Stage 3: Graph RAG + case study Q&A (8-10 questions × 3 modes, 3-5 showcase cases with Cypher/subgraph analysis) → STOP
  - Stage 4: Streamlit chatbot + methodology.md + resultreport.md + manual_evaluation.md → DONE
- **Output**: `output/subagent2_kg_graphrag/`

### SubAgent3: `@evaluation-agent` ✅
- **Input**: `output/subagent2_kg_graphrag/` + `ontology03.md`
- **Process**: 5 evaluations — Extraction P/R/F1, KG quality, RAG retrieval comparison (graph vs vector vs hybrid), Q&A quality (ROUGE/METEOR/BERTScore + LLM judge), Multi-LLM extraction comparison
- **Output**: `output/subagent3_evaluation/` (per-eval JSON + CSV tables + evaluation.md)

---

## Note on This CLAUDE.md

**Initial framework template.** skill-3 `/research-planning` regenerates a project-specific version after plan04.md is created, with all 8 skills/3 agents customized to the actual research, plus project context section (domain, research question, innovation points).
