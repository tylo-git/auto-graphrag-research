# Figure Prompt: Hybrid Retrieval Architecture

**Figure Reference:** Figure 3 in methodology.md
**Output Path:** `output/figures/fig3_retrieval_architecture.png`
**Style:** Publication-quality, AEI journal format, parallel processing diagram

## Description

A detailed architecture diagram of the hybrid Graph RAG retrieval system, showing the parallel graph and vector retrieval pathways, evidence fusion, and LLM generation stages, with actual performance metrics annotated.

## Layout

Top-to-bottom flow with a parallel split in the middle:

```
[User Query (Chinese)]
       ↓
[Query Classification Module]
  ↓              ↓
[Graph Retrieval]  [Vector Retrieval]
  ↓              ↓
    [Evidence Fusion & Context Assembly]
              ↓
    [LLM Generation (GPT-5-mini)]
              ↓
    [Structured Response with Evidence Path]
```

## Component Details

### Top: User Query
Box: "User Query (Chinese/English)"
Example text: "社区如何进行地震风险评估？"

### Query Classification Module
Box: "Query Classification (Rule-based)"
Four output labels:
  - phases: [phase_prevention, phase_preparedness, ...]
  - categories: [cat_risk_assessment, cat_building_seismic, ...]
  - populations: [pop_elderly, pop_disabled, ...]
  - query_type: policy_tracing | action_centric | evidence | general

### Left Branch: Graph Retrieval
Title: "Graph Retrieval (NetworkX P-M-A Graph)"
Five template sub-boxes:
  1. phase_to_action: Phase → Measure → Action → Steps
  2. policy_tracing: Measure ← Clause ← Document
  3. building_to_action: BuildingType ← Measure → Action
  4. population_specific: PopulationGroup ← Action
  5. keyword_match: Full-text node attribute search (fallback)
Performance annotation: "avg 5.25 paths/query | avg 20.01s (graph_only)"
Max hops: 3 | Max paths: 10

### Right Branch: Vector Retrieval
Title: "Vector Retrieval (FAISS)"
Steps:
  - Query Embedding: text-embedding-3-small (1536-dim)
  - Cosine Similarity Search: IndexFlatIP
  - Top-K=5 chunks retrieved
  - Score range: 0.58–0.65 (topically relevant queries)
Performance annotation: "5 chunks/query | avg 24.90s (vector_only)"
Corpus: 112 chunks from 113 source documents

### Evidence Fusion
Title: "Evidence Fusion & Context Assembly"
Content:
  - Graph paths formatted: Phase → Measure → Action → Steps → Performers → Resources
  - Vector chunks formatted: [Source Title] (type, score) text...
  - Source deduplication
  - Context string for LLM

Confidence Score formula:
  conf = min(0.95, 0.30 + 0.10 × n_graph_paths + 0.05 × n_vector_chunks)

### LLM Generation
Title: "LLM Generation (GPT-5-mini)"
System prompt: "Community earthquake governance advisor (Chinese)"
Output structure:
  - [政策依据] Policy basis
  - [治理措施] Governance measures
  - [执行步骤] Execution steps
  - [注意事项] Important notes
  - Source citations

### Output: Structured Response
Box with four color-coded sections:
  - Policy Basis (Blue)
  - Governance Measures (Orange)
  - Execution Steps (Green)
  - Evidence Path & Sources (Grey)
  - Confidence Score badge

## Mode Comparison Table (embedded in figure)
| Mode | Graph | Vector | Avg Confidence | Avg Latency |
|------|-------|--------|---------------|-------------|
| hybrid | ✓ | ✓ | 0.850 | 28.79s |
| graph_only | ✓ | — | 0.672 | 20.01s |
| vector_only | — | ✓ | 0.550 | 24.90s |

## Visual Style
- Left branch: Orange color scheme (graph = structured)
- Right branch: Blue color scheme (vector = semantic)
- Fusion block: Purple (combined)
- Generation block: Green
- Performance annotations in grey italic text
- Parallel branches shown with equal width
- Dimensions: 160mm × 180mm (AEI double-column figure)
