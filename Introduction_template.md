# Auto-Graphrag-Research: Project Introduction

> **Last Updated**: 2026-03-21
> **Status**: Framework Complete — 8 Skills + 3 SubAgents created, pending execution

---

## 1. What Is This Project?

This project automates the full lifecycle of a Graph RAG research paper, targeting **risk, disaster, threat, and event-type problems**. It combines:

- **News & academic data collection** → structured datasets
- **Ontology design** → domain knowledge modeling
- **Knowledge Graph (KG) construction** → structured knowledge representation
- **Graph RAG** → retrieval-augmented generation over knowledge graphs
- **Chatbot** → interactive Q&A system for end users
- **Academic paper** → publishable research output

The entire pipeline is orchestrated through **8 Skills** (slash commands) and **3 SubAgents**, each handling a specific stage of the research process.

---

## 2. Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                        USER INPUT (Raw Idea)                        │
└─────────────────────┬───────────────────────────────────────────────┘
                      ▼
            ┌─────────────────┐
            │  skill-1        │
            │  Idea Generation│
            └────────┬────────┘
                     ▼
            ┌─────────────────┐
            │  skill-2        │
            │  Idea Checking  │──── Web Search + Codex MCP (GPT-4.5)
            └────────┬────────┘
                     │ → idea01.md
                     ▼
            ┌──────────────────────┐
            │  skill-3             │
            │  Research Planning   │──→ plan04.md (high-level, with Phase O)
            └──────────┬───────────┘
                       │
                       ▼ Phase O
              ┌─────────────────┐
              │  skill-4        │
              │  Ontology Design│──→ ontology03.md + data_requirements03.md
              └────────┬────────┘       │
                       │                ▼
                       │      plan04.md auto-refines (Phase A gets data specs)
                       │
    ┌────────┼────────────────────────┼──────────────┐
    ▼        ▼                        ▼              ▼
┌────────┐ ┌────────────┐ ┌────────────┐  ┌──────────────────┐
│SubAgt1 │ │  SubAgt2   │ │  SubAgt3   │  │  skill-5         │
│Data    │→│  KG+RAG+   │→│  Evaluation│  │  Review Writing   │
│Collect │ │  Chatbot   │ │  & Valid.  │  │  (Zotero + DB)   │
└────────┘ └──────┬─────┘ └─────┬──────┘  └────────┬─────────┘
 subagent1/       │              │                   │
                  ▼              ▼                   ▼
          ┌─────────────┐ ┌──────────┐     ┌────────────────┐
          │methodology  │ │evaluation│     │literature_     │
          │.md          │ │.md       │     │review.md       │
          │resultreport │ │(AEI std) │     │+ tables + figs │
          │.md (AEI std)│ │          │     │                │
          └──────┬──────┘ └────┬─────┘     └───────┬────────┘
                 │             │                   │
          ───────┴─────────────┴───────────────────┘
                               │
                  ┌────────────┴────────────────┐
                  ▼                              ▼
    ┌──────────────────────────┐  ┌──────────────────────────┐
    │  skill-6: Paper Writing  │  │  All figure_prompts      │
    │  (Assembles + writes     │  │  from S5, SA2, SA3, S6   │
    │   Discussion/Conclusion) │  └────────────┬─────────────┘
    └──────────────┬───────────┘               │
                   │                           ▼
                   │              ┌──────────────────────────┐
                   │              │  skill-7: Figure Gen     │
                   │              │  (Gemini → PNG)          │
                   │              └────────────┬─────────────┘
                   │                           │
                   └───────────┬───────────────┘
                               ▼
                  ┌──────────────────────────┐
                  │  skill-8: Paper Doc      │
                  │  (paper_draft + figures   │
                  │   → final_paper.docx)    │
                  └──────────────────────────┘
```

---

## 3. Component Status Table

| ID | Component | Type | Status | Input | Output | Dependencies |
|---|---|---|---|---|---|---|
| S1 | `/initial-idea-generation` | Skill | **Created** ✅ | User idea | User-approved idea (no file) | None |
| S2 | `/idea-checking` | Skill | **Created** ✅ | Idea from S1 dialogue | `idea01.md` (validated) | S1 |
| S3 | `/research-planning` | Skill | **Created** ✅ | Stage 1: `idea01.md`; Stage 2: + `ontology03.md` | `plan04.md` + updated `CLAUDE.md` | S2 |
| S4 | `/ontology-design` | Skill | **Created** ✅ | `idea01.md` + references | `ontology03.md` + `data_requirements03.md` | S2 (executes as Phase O in plan04) |
| S5 | `/review-writing` | Skill | **Created** ✅ | `idea01.md` + `plan04.md` (Phase G) | `literature_review.md` + tables (CSV) + figures | S2, S3 |
| S6 | `/paper-writing` | Skill | **Created** ✅ | All upstream outputs + CSV tables | `paper_draft.md` (single file) | S5, SA2, SA3 |
| S7 | `/figure-generation` | Skill | **Created** ✅ | `figure_prompts/` + reference PNGs | `output/figures/` (PNG, 2K) | S5, SA2, SA3, S6 |
| S8 | `/paper-doc` | Skill | **Created** ✅ | `paper_draft.md` + `figures/*.png` | `final_paper.docx` | S6, S7 |
| SA1 | `@data-collection-agent` | SubAgent | **Created** ✅ | `plan04.md` + `data_requirements03.md` | `subagent1_data_collection/` (all in one folder) | S3 |
| SA2 | `@kg-graphrag-builder-agent` | SubAgent | **Created** ✅ | `ontology03.md` + `subagent1_data_collection/` | `subagent2_kg_graphrag/` (all in one folder) | S4, SA1 |
| SA3 | `@evaluation-agent` | SubAgent | **Created** ✅ | `subagent2_kg_graphrag/` + `ontology03.md` | `subagent3_evaluation/` (all in one folder) | SA2 |

**Status Legend:**
- **Defined**: Planned but SKILL.md not yet written
- **Created** ✅: SKILL.md written with full specification
- **Implemented**: Code logic complete and tested
- **Producing**: Actively generating output artifacts

---

## 4. Dependency Graph (Mermaid)

```mermaid
graph TD
    USER[User Input] --> S1[skill-1: Idea Generation]
    S1 --> S2[skill-2: Idea Checking]
    S2 --> S3[skill-3: Research Planning]
    S3 -->|plan04.md Phase O| S4[skill-4: Ontology Design]
    S4 -->|ontology03.md → plan refine| S3
    S3 -->|plan04.md Phase A| SA1[SubAgent1: Data Collection]
    S4 -->|ontology03.md| SA2[SubAgent2: KG + GraphRAG + Chatbot]
    SA1 -->|subagent1_data_collection/| SA2
    SA2 -->|subagent2_kg_graphrag/| SA3[SubAgent3: Evaluation]
    S2 --> S5[skill-5: Review Writing]
    S3 --> S5
    SA2 -->|methodology.md + resultreport.md| S6[skill-6: Paper Writing]
    SA3 -->|evaluation.md| S6
    S5 -->|literature_review.md| S6
    S5 -->|figure_prompts/review/| S7[skill-7: Figure Generation]
    SA2 -->|figure_prompts/methodology+results/| S7
    SA3 -->|figure_prompts/results/| S7
    S6 -->|figure_prompts/paper/| S7
    S6 -->|paper_draft.md| S8[skill-8: Paper Doc Export]
    S7 -->|output/figures/| S8

    style S1 fill:#4CAF50,color:#fff
    style S2 fill:#4CAF50,color:#fff
    style S3 fill:#2196F3,color:#fff
    style S4 fill:#FF9800,color:#fff
    style S5 fill:#9C27B0,color:#fff
    style S6 fill:#F44336,color:#fff
    style S7 fill:#E91E63,color:#fff
    style S8 fill:#607D8B,color:#fff
    style SA1 fill:#00BCD4,color:#fff
    style SA2 fill:#00BCD4,color:#fff
    style SA3 fill:#00BCD4,color:#fff
```

---

## 5. How Skills and SubAgents Connect

### Data Flow

1. **User** provides a raw research idea
2. **skill-1** validates it against Graph RAG direction, generates 3 refined candidates
3. **skill-2** deep-checks novelty via web search, Codex MCP, and GPT-4.5 → outputs `idea01.md`
4. **skill-3** reads `idea01.md` → produces high-level `plan04.md` with task dashboard (ontology is Phase O within the plan)
5. **skill-4** executes as Phase O → Core/Extended entity design → data feasibility probe (WebSearch) → simplify LOW-feasibility entities → `ontology03.md` + `data_requirements03.md` → triggers plan refinement
6. **SubAgent1** (`@data-collection-agent`) executes code-driven collection → downloads PDFs + **extracts full text** (not just metadata) → CSVs + fulltext files + compliance report + ontology coverage feedback
7. **SubAgent2** (`@kg-graphrag-builder-agent`) executes in **4 stages with user checkpoints**: Stage 1 (KG construction, 8 parallel workers) → STOP → Stage 2 (user inspects Neo4j) → STOP → Stage 3 (Graph RAG + case study Q&A) → STOP → Stage 4 (chatbot + docs + `manual_evaluation.md` reproducibility guide) → DONE
8. **SubAgent3** (`@evaluation-agent`) runs 5 evaluations: extraction P/R/F1, KG quality, RAG retrieval comparison, Q&A metrics, multi-LLM comparison → all to `subagent3_evaluation/`
9. **skill-5** Zotero baseline → database supplementation → ~20 papers → thematic synthesis with summary tables per section + figures → `literature_review.md`
10. **skill-6** integrates all upstream outputs into single `paper_draft.md`; writes Discussion (insights per Q1) + Conclusion + Abstract (last, ≤400 words); embeds review/result/eval tables
11. **skill-7** polishes figure prompts → matches reference PNGs → Nano Banana Pro (Gemini 3 Pro Image) via REST API → direct PNG generation → `output/figures/`
12. **skill-8** converts paper_draft.md + figures to `.docx` format

### Key Principles

- **No output without traceability**: Every artifact links back to the original idea
- **Ontology-first design**: The ontology (skill-4) must be defined before KG construction
- **Plan-driven execution**: SubAgents operate according to `plan04.md` with auto-updating dashboard
- **Code first, report last**: All SubAgent reports written only after code execution with real data
- **AEI writing standard**: Reports written in flowing academic prose per Q1 journal standards
- **Figure prompt pipeline**: All skills/agents produce figure prompts → skill-7 generates PNG via Nano Banana Pro
- **Academic rigor**: Citations, reproducible experiments, proper evaluation metrics
- **Ontology feasibility**: Ontology uses Core/Extended tiers; data probe before finalization; SubAgent1 feeds back coverage gaps; Extended entities dropped if no data
- **Zero tolerance for fake sources**: Every DOI verified via CrossRef, every arXiv ID verified, every URL HTTP-checked. Unverified sources discarded. Quality over quantity — always.
- **Academic integrity**: All results, metrics, and findings must come from actual code execution. methodology.md mirrors code logic. evaluation.md mirrors script output. `manual_evaluation.md` enables independent verification of every claim.
- **Mandatory skill usage**: Literature review MUST use `/review-writing` skill (Zotero + multi-DB + summary tables + citation verification). Never bypass this skill.

---

## 6. Definitions

| Term | Definition |
|---|---|
| **Skill** | A slash command (`/command_name`) that Claude Code executes as a structured prompt. Skills produce specific output artifacts. |
| **SubAgent** | An autonomous agent spawned by Claude Code to handle complex, multi-step tasks. SubAgents run independently and return results. |
| **Ontology** | A formal representation of domain concepts, relationships, and properties that structures the knowledge graph. |
| **Knowledge Graph (KG)** | A graph-structured database where nodes represent entities and edges represent relationships, built from extracted data. |
| **Graph RAG** | Retrieval-Augmented Generation that uses a knowledge graph as its retrieval source instead of flat document stores. |
| **Chatbot** | An interactive Q&A interface that leverages Graph RAG to answer user queries about risk/disaster/threat topics. |
| **idea01.md** | The finalized research idea document containing the complete paper concept. |
| **plan04.md** | The executable research plan with task dashboard, dependency graph, and auto-update protocol. |
| **ontology03.md** | The domain ontology specification including concepts, relations, and data mappings. |
| **data_requirements03.md** | Concrete data acquisition plan mapped to ontology entities, specifying sources, fields, formats. |
| **paper_draft.md** | Complete paper in a single markdown file (all sections + embedded tables + figure placeholders). |
| **figure_prompts/** | Unified directory of figure description files, read by skill-7 to generate PNG figures via Nano Banana Pro. |
| **resultreport.md** | Report of KG construction and GraphRAG execution results, formatted for academic presentation. |
| **methodology.md** | Detailed methodology framework describing the technical approach. |
| **evaluation.md** | Evaluation results with metrics, tables, and comparative analysis. |
| **literature_review.md** | Structured literature review (~20 papers) with proper citations. |

---

## 7. Codex MCP Configuration Guide

This project uses Codex MCP to call GPT-4.5 as an independent reviewer (used in skill-2 `/idea-checking`). Below is how to configure it.

### 7.1 What Is Codex MCP?

Codex MCP is an MCP (Model Context Protocol) server that allows Claude Code to call external LLMs (e.g., OpenAI GPT-4.5) within a conversation. It provides two tools:

| Tool | Purpose |
|------|---------|
| `mcp__codex__codex` | Start a new conversation with an external LLM |
| `mcp__codex__codex-reply` | Continue an existing conversation (using threadId) |

### 7.2 Configuration Steps

**Step 1: Install Codex MCP server**

Codex MCP needs to be registered in your Claude Code MCP settings. Add the following to your MCP configuration (`.claude/settings.json` or global settings):

```json
{
  "mcpServers": {
    "codex": {
      "command": "npx",
      "args": ["-y", "@anthropic/codex-mcp"],
      "env": {
        "OPENAI_API_KEY": "your-openai-api-key-here"
      }
    }
  }
}
```

> **Note**: You need a valid OpenAI API key with access to the GPT-4.5 model.

**Step 2: Verify the MCP server is running**

After configuration, restart Claude Code. You should see `codex` listed as an available MCP server. The tools `mcp__codex__codex` and `mcp__codex__codex-reply` should appear in the tool list.

**Step 3: Test with a simple call**

```
mcp__codex__codex:
  model: gpt-4.5
  prompt: "Hello, please confirm you are GPT-4.5."
```

If you receive a response, the configuration is correct.

### 7.3 How This Project Uses Codex MCP

| Skill | Usage | Model | Purpose |
|-------|-------|-------|---------|
| skill-2 `/idea-checking` | `mcp__codex__codex` | GPT-4.5 | One-shot independent review of research idea |

**Key principle**: GPT-4.5 is used as a **guard**, not a generator. It reviews what Claude produced to catch context-drift bias. No review loops — one submission, one response.

### 7.4 Usage Pattern in Skill-2

```
# Step 1: Submit idea for review
mcp__codex__codex:
  model: gpt-4.5
  prompt: |
    [Full idea description + review instructions]

# Step 2 (optional): Follow up on a specific concern
mcp__codex__codex-reply:
  threadId: [from step 1]
  prompt: |
    [Follow-up question about a specific concern]
```

### 7.5 Troubleshooting

| Problem | Solution |
|---------|----------|
| `mcp__codex__codex` tool not found | Check MCP server config, restart Claude Code |
| API key error | Verify `OPENAI_API_KEY` is set correctly in env |
| GPT-4.5 model not available | Check your OpenAI API plan supports GPT-4.5 |
| Timeout | GPT-4.5 reviews can take 30-60s; this is normal |

---

## 8. Zotero MCP Configuration Guide

This project uses Zotero MCP to access the user's Zotero library directly from Claude Code (used in skill-5 `/review-writing`).

### 8.1 What Is Zotero MCP?

Zotero MCP is an MCP server that connects Claude Code to your local Zotero library. It allows Claude to search, read, and export references without manual JSON exports.

### 8.2 Prerequisites

1. **Zotero 6 or 7** installed and running on your machine
2. **Better BibTeX plugin** installed in Zotero (recommended for citation key generation)
3. Zotero must be **running** when you use this MCP

### 8.3 Configuration Steps

**Step 1: Install Zotero MCP server**

Add to your MCP configuration (`.claude/settings.json` or global settings):

```json
{
  "mcpServers": {
    "zotero": {
      "command": "npx",
      "args": ["-y", "@anthropic/zotero-mcp"],
      "env": {
        "ZOTERO_API_KEY": "your-zotero-api-key",
        "ZOTERO_USER_ID": "your-zotero-user-id"
      }
    }
  }
}
```

> **How to get Zotero API Key:**
> 1. Go to https://www.zotero.org/settings/keys
> 2. Click "Create new private key"
> 3. Grant "Allow library access" — Read only is sufficient
> 4. Copy the key

> **How to get User ID:**
> 1. Go to https://www.zotero.org/settings/keys
> 2. Your user ID is shown at the top: "Your userID for use in API calls is XXXXXXX"

**Step 2: Verify connection**

After configuration, restart Claude Code. The Zotero MCP tools should appear in the tool list.

**Step 3: Test**

Try searching your library:
```
Search Zotero for: "knowledge graph"
```

### 8.4 How This Project Uses Zotero MCP

| Skill | Usage | Purpose |
|-------|-------|---------|
| skill-5 `/review-writing` | Search & retrieve papers | Build baseline paper collection from user's existing Zotero library before database supplementation |

**Workflow in skill-5:**
1. Search user's Zotero library for papers related to the review topic
2. Retrieve metadata: title, authors, year, DOI, journal, abstract, tags
3. Classify papers into review sections
4. Identify coverage gaps → supplement via Semantic Scholar, arXiv, etc.

### 8.5 Alternative: Manual Export

If Zotero MCP is not configured, skill-5 will fall back to asking the user for a manual export:
```
Zotero → File → Export Library → Format: "CSL JSON"
Save to: output/papers/review_data/zotero_export.json
```

### 8.6 Troubleshooting

| Problem | Solution |
|---------|----------|
| Zotero MCP tools not found | Check MCP config, ensure Zotero is running, restart Claude Code |
| API key error | Verify key at https://www.zotero.org/settings/keys |
| Empty search results | Check Zotero library has papers; try broader search terms |
| Connection timeout | Ensure Zotero desktop app is open and not blocked by firewall |

---

## 9. Parallel Extraction Strategy

### 9.1 Problem

LLM-based entity extraction is the most time-consuming step in the KG construction pipeline. Each text chunk takes ~3 minutes to process. With hundreds of chunks, sequential processing takes hours and causes SubAgent timeout.

### 9.2 Solution: 8-Worker Parallel Background Execution

```
400 chunks ÷ 8 workers = 50 chunks per worker
50 chunks × 3 min = ~150 min per worker (running in parallel)
Total time: ~150 min instead of ~1200 min (8× speedup)
```

### 9.3 Architecture

```
extract_parallel.py (orchestrator)
  │
  ├─ Split chunks into 8 batch files
  │
  ├─ Launch 8 × extract_worker.py (background subprocesses)
  │   ├─ worker_0: batch_0.jsonl → results_0.json
  │   ├─ worker_1: batch_1.jsonl → results_1.json
  │   ├─ ...
  │   └─ worker_7: batch_7.jsonl → results_7.json
  │
  ├─ Monitor progress (worker_progress.json per worker)
  │
  └─ Merge all results → extraction_results.json
       └─ Chain rule validation → remove orphan entities
```

### 9.4 Key Features

| Feature | Description |
|---------|-------------|
| **Background execution** | Workers run as background processes; user can do other work |
| **Crash recovery** | Each worker saves progress incrementally; re-run skips completed batches |
| **Independent workers** | Each worker has its own LLM client, error handling, and output file |
| **Progress monitoring** | Per-worker progress JSON files; orchestrator reports overall status |
| **Configurable** | `extraction_workers: 8` and `extraction_batch_size: 50` in config.yaml |

### 9.5 User Experience

When SubAgent2 starts Step 5, it notifies the user:
```
⚠️ Starting parallel entity extraction.
   Total chunks: [N] | Workers: 8 | Est. time: ~[X] minutes
   Running in BACKGROUND — you can do other work.
   I will notify you when extraction is complete.
```

---

## 10. Figure Prompt Convention

All skills and subagents that produce figures must output **figure prompt files** to a unified location. **Skill-7 `/figure-generation`** reads these prompts, polishes them (serif font, academic palette, no legend), and generates publication-quality PNG figures via Nano Banana Pro (Gemini 3 Pro Image, REST API).

### 9.1 Output Location

All figure prompts go to: `output/figure_prompts/`

```
output/figure_prompts/
├── review/                          # From skill-5 (review-writing)
│   ├── fig_prisma_flowchart.md
│   ├── fig_research_taxonomy.md
│   └── ...
├── methodology/                     # From SubAgent2 (kg-graphrag-builder)
│   ├── fig_system_architecture.md
│   ├── fig_kg_pipeline.md
│   ├── fig_retrieval_architecture.md
│   └── ...
├── results/                         # From SubAgent2 + SubAgent3
│   ├── fig_kg_visualization.md
│   ├── fig_retrieval_comparison.md
│   ├── fig_llm_comparison.md
│   └── ...
└── paper/                           # From skill-6 (paper-writing)
    ├── fig_introduction_overview.md
    └── ...
```

### 9.2 Figure Prompt File Format

Each `.md` file contains a structured prompt for skill-7 to generate the figure:

```markdown
---
figure_id: fig_XX
title: "Figure title for paper"
source_skill: skill-5 / SubAgent2 / SubAgent3
section: Review / Methodology / Results / Introduction
priority: high / medium / low
---

## Description
[What the figure should show — content, structure, data]

## Data Source
[Which file(s) contain the data for this figure]

## Style Requirements
- Publication quality, clean design
- Color scheme: [colorblind-friendly / grayscale / custom]
- Size: [single column / double column / full page]

## Content Details
[Detailed description of elements, labels, layout]

## Reference Example
[Optional: "Similar to Figure X in [paper name]"]
```

### 9.3 Which Components Produce Figure Prompts

| Component | Figures | Saved To |
|-----------|---------|----------|
| skill-5 `/review-writing` | PRISMA flow, research taxonomy, timeline | `output/figure_prompts/review/` |
| SubAgent2 `@kg-graphrag-builder-agent` | System architecture, KG pipeline, retrieval architecture, KG visualization | `output/figure_prompts/methodology/` + `results/` |
| SubAgent3 `@evaluation-agent` | Retrieval comparison chart, LLM comparison chart, metric tables as figures | `output/figure_prompts/results/` |
| skill-6 `/paper-writing` | Introduction overview diagram | `output/figure_prompts/paper/` |
| skill-7 `/figure-generation` ✅ | Polishes prompts → matches reference PNGs → generates PNG via Nano Banana Pro | Reads `output/figure_prompts/`, outputs `output/figures/*.png` |

---

## 11. Prerequisites Checklist — Before Running the Project

Before starting any skill, ensure the following are prepared. Not all are needed from the start — each is marked with the skill that first requires it.

### 10.1 Required from the Beginning (skill-1/2)

| Item | Purpose | How to Prepare | First Used By |
|------|---------|---------------|---------------|
| **OpenAI API Key** | Codex MCP calls GPT-4.5 for idea review | Get key from https://platform.openai.com/api-keys | skill-2 |
| **Codex MCP configured** | Cross-LLM idea validation | See Section 7 above | skill-2 |

### 10.2 Required Before Data Collection (SubAgent1)

| Item | Purpose | How to Prepare | First Used By |
|------|---------|---------------|---------------|
| **Apify API Key** (optional) | Third-party web scraping for news/blog data | Get key from https://apify.com | SubAgent1 (if needed) |

### 10.3 Required Before KG Construction (SubAgent2)

| Item | Purpose | How to Prepare | First Used By |
|------|---------|---------------|---------------|
| **Neo4j Database** | Knowledge graph storage and visualization | Install Neo4j Desktop → Start database → Note URI/username/password. Default: `bolt://localhost:7687` | SubAgent2 |
| **LLM API Key** (for extraction) | LLM-based entity extraction from text | Choose provider (OpenAI/DeepSeek/Anthropic/Gemini) and get API key | SubAgent2 |
| **Neo4j must be RUNNING** | SubAgent2 writes to Neo4j | Open Neo4j Desktop → Start your database before running | SubAgent2 |

### 10.4 Required Before Literature Review (skill-5)

| Item | Purpose | How to Prepare | First Used By |
|------|---------|---------------|---------------|
| **Zotero running** | Access existing paper library via MCP | Open Zotero Desktop app | skill-5 |
| **Zotero MCP configured** | Claude searches Zotero library directly | See Section 8 above; need API key + User ID | skill-5 |

### 10.5 Required Before Figure Generation (skill-7)

| Item | Purpose | How to Prepare | First Used By |
|------|---------|---------------|---------------|
| **Gemini API access** | Generate figures via Nano Banana Pro | Configure in `scripts/config.yaml`: API URL, API Key, Model | skill-7 |
| **Reference example PNGs** | Style references for figure generation | Place PNG files in `.claude/skills/figure-generation/references/examples/{review,methodology,results,paper}/` | skill-7 |
| **cairosvg** (optional) | SVG→PNG conversion for docx embedding | `pip install cairosvg` | skill-7 |

### 10.6 Required Before Doc Export (skill-8)

| Item | Purpose | How to Prepare | First Used By |
|------|---------|---------------|---------------|
| **python-docx** | Generate Word document | `pip install python-docx` | skill-8 |

### 10.7 Quick Start Checklist

```
Before skill-1/2 (Idea):
  [ ] OpenAI API key set
  [ ] Codex MCP configured in .claude/settings.json

Before SubAgent2 (KG):
  [ ] Neo4j installed and database RUNNING
  [ ] LLM API key for extraction (OpenAI/DeepSeek/Anthropic/Gemini)

Before skill-5 (Review):
  [ ] Zotero desktop app RUNNING
  [ ] Zotero MCP configured (API key + User ID)

Before skill-7 (Figures):
  [ ] Gemini API configured in scripts/config.yaml
  [ ] Reference example PNGs placed in references/examples/
  [ ] pip install cairosvg (for SVG→PNG)

Before skill-8 (Docx):
  [ ] pip install python-docx
```

---

## 12. Change Log

| Date | Change | Author |
|---|---|---|
| 2026-03-19 | Initial framework created: CLAUDE.md, Introduction.md, 7 skills, 3 subagents defined | Claude |
| 2026-03-19 | skill-1 `/initial-idea-generation` SKILL.md created; directory restructured from `commands/` to `skills/` | Claude |
| 2026-03-19 | skill-2 `/idea-checking` SKILL.md created; skill-1 updated (no file output, deferred to skill-2); Codex MCP guide added to Introduction | Claude |
| 2026-03-19 | skill-4 `/ontology-design` SKILL.md created with references; outputs `ontology03.md` + `data_requirements03.md`; output numbering convention established (01/03/04) | Claude |
| 2026-03-19 | skill-3 `/research-planning` SKILL.md created; fine-grained task system (4-level status, dashboard, auto-update, dependency graph); outputs `plan04.md` + regenerated `CLAUDE.md` | Claude |
| 2026-03-19 | SubAgent1 `@data-collection-agent` created; code-driven collection, PDF download (threshold:20), third-party API support, compliance validation against requirements | Claude |
| 2026-03-19 | SubAgent2 `@kg-graphrag-builder-agent` created; 9-step KG pipeline, hybrid Graph RAG, Streamlit chatbot; unified output folder; reports ONLY after code execution | Claude |
| 2026-03-19 | Output folder convention: each SubAgent has unified `output/subagentN_xxx/` folder for all code outputs + reports | Claude |
| 2026-03-19 | SubAgent3 `@evaluation-agent` created; 5 evals (extraction, KG quality, RAG comparison, QA metrics, LLM comparison); code-first reporting | Claude |
| 2026-03-19 | skill-5 `/review-writing` created; Zotero baseline + multi-DB supplement; summary tables per section (Graph RAG style); PRISMA + taxonomy figures; references/scripts from claude-scientific-writer adapted | Claude |
| 2026-03-19 | Zotero MCP guide added (Section 8); Figure prompt convention added (Section 9); SubAgent2/3 + skill-5 updated with figure prompt output rules; database_strategies.md rewritten for engineering/informatics; review_template.md rewritten with summary table structure | Claude |
| 2026-03-19 | skill-6 `/paper-writing` created; integrates all outputs into single paper_draft.md; writes Discussion/Conclusion/Abstract; embeds review+result+eval tables; references: discussion_conclusion_guide, imrad_structure, writing_principles, figures_tables | Claude |
| 2026-03-19 | skill-7 `/figure-generation` created; Gemini Nano Banana Pro via third-party API; Claude polishes prompts before generation; reference example images per figure type; SVG+XML output; academic palette enforcement; skill numbering shifted (old skill-7 doc export → skill-8) | Claude |
| 2026-03-19 | SubAgent2+3 reports upgraded to AEI journal writing standard: flowing prose before every table, design justifications, result interpretation, figure placeholder references; verified skill-7 connectivity with all upstream components (5 sources → figure_prompts → skill-7 → figures) | Claude |
| 2026-03-19 | skill-8 `/paper-doc` created; python-docx script for md→docx conversion; embeds PNG figures, formats tables, academic styling; skill-7 updated to also output PNG via SVG→PNG conversion; ALL 8 skills + 3 subagents now complete | Claude |
| 2026-03-20 | Execution flow restructured: idea → plan (high-level) → ontology (Phase O in plan) → plan refines → execute. Ontology is now a task within the plan, not a prerequisite. skill-3 takes only idea01.md initially; skill-4 executes as Phase O; plan auto-refines after ontology completes | Claude |
| 2026-03-20 | skill-3 Phase 7 (CLAUDE.md generation) expanded: must include all 8 skills + 3 agents with project-specific descriptions, project context section, domain/research question/innovation points. Current CLAUDE.md is framework template; regenerated after plan is created | Claude |
| 2026-03-20 | Ontology feasibility mechanism added: Core/Extended entity tiers; Data Feasibility Probe (Phase 6 in skill-4) with HIGH/MEDIUM/LOW scoring; SubAgent1 ontology coverage feedback (Section 6 in report); Extended entities auto-dropped if no data found | Claude |
| 2026-03-20 | SubAgent1 upgraded to full-text extraction: papers PDF→text (PyMuPDF/pdfplumber), news article full text (not snippets); fulltext/ directories added; SubAgent2 reads fulltext for KG extraction | Claude |
| 2026-03-20 | Source verification mechanism added: DOI resolution via CrossRef, arXiv ID check, URL HTTP verification. Fake/unverifiable sources auto-discarded. verify_sources.py script added. Rule #1 in SubAgent1 + Core Rule #15 in CLAUDE.md. Zero tolerance policy. | Claude |
| 2026-03-20 | Parallel extraction strategy added: 8 background workers for LLM entity extraction (Step 5 in SubAgent2). extract_parallel.py orchestrator + extract_worker.py per batch. ~8× speedup, crash recovery, progress monitoring. Introduction Section 9 added. | Claude |
| 2026-03-21 | SubAgent2 redesigned as 4-stage execution: Stage 1 (KG) → STOP → Stage 2 (Neo4j visualization + user inspection) → STOP → Stage 3 (RAG) → STOP → Stage 4 (chatbot + docs). Neo4j Cypher inspection queries added. plan04.md updated at stage boundaries (batch), not per-task. kg_inspector.py script added. | Claude |
| 2026-03-21 | Stage 3 expanded: Case Study Q&A generation (8-10 questions × 3 modes), Cypher query logging, subgraph analysis per case, showcase case selection (3-5 best), case_analysis.md in AEI style. resultreport.md template updated with Section 4 (Case Study Analysis). | Claude |
| 2026-03-21 | Verbatim extraction rule added: solution/measure entities must be extracted as original paper quotes (≥50 chars), not summarized keywords. Extraction prompt includes explicit instructions; post-extraction validation rejects short entries. Ensures academic credibility and useful RAG answers. | Claude |
| 2026-03-21 | Academic integrity enforcement: Core Rules #16 (all results must be real and traceable) + #17 (manual_evaluation.md reproducibility guide). methodology.md must mirror actual code logic. evaluation.md must mirror actual script output. Traceability map: every paper claim → source file → verification command. | Claude |
| 2026-04-09 | skill-7 simplified: PNG-only output (was SVG+XML+PNG). Rewritten on Nano Banana Pro (Gemini 3 Pro Image, `gemini-3-pro-image-preview`) using REST API via urllib (SDK has proxy issues). Direct PNG generation at 2K default. Polished prompt template: serif font, academic palette, "No legend" rule. Reference: `<EXTERNAL_REF>` | Claude |
| 2026-03-21 | Comprehensive update: CLAUDE.md (17 core rules finalized), Introduction.md (date + data flow + key principles), plan task F.4 (manual_evaluation.md) added, dashboard Phase F count 3→4, Mermaid graph updated with F.4 dependencies. All three documents now fully synchronized. | Claude |
