# Figure Prompt: Configuration Ablation Comparison

## Figure Label
**Figure X.** Ablation study: performance comparison of three retrieval configurations across governance phases and key quality metrics.

## Chart Type
Two-panel figure:
- Panel A: Grouped bar chart — PMA coverage score and confidence score by configuration (3 bars per metric pair)
- Panel B: Stacked bar chart — source count breakdown per configuration (graph sources vs vector sources)

## Data Source
`output/subagent3_evaluation/eval5_llm_comparison/llm_comparison_eval.json` — `config_averages` and `phase_analysis` fields.

## Data to Plot

### Panel A: Key Metrics by Configuration

| Metric | C2: Vector RAG | C3: Graph RAG | C4: Hybrid |
|--------|---------------|--------------|-----------|
| PMA Coverage Score | 1.000 | 0.850 | 1.000 |
| Avg Confidence | 0.550 | 0.672 | 0.850 |
| Structure Completeness | 1.000 | 0.850 | 1.000 |
| Avg Source Count (normalized /10) | 0.50 | 0.38 | 0.77 |

### Panel B: Phase-Specific PMA Coverage

| Phase | C2: Vector | C3: Graph | C4: Hybrid |
|-------|-----------|----------|-----------|
| Prevention | 1.000 | 0.800 | 1.000 |
| Preparedness | 1.000 | 0.800 | 1.000 |
| Response | 1.000 | 1.000 | 1.000 |
| Recovery | 1.000 | 0.800 | 1.000 |

### Key Improvement Numbers to Annotate
- Hybrid vs Vector confidence improvement: +54.5%
- Hybrid vs Graph PMA improvement: +17.6%
- Hybrid source count vs Vector: +54.0%

## Color Scheme
- C2 Vector RAG: light orange (#ED7D31)
- C3 Graph RAG: steel blue (#4472C4)
- C4 Hybrid (Proposed): forest green (#70AD47)

## Labels and Annotations
- Panel A title: "(a) Overall Configuration Comparison"
- Panel B title: "(b) PMA Coverage by Governance Phase"
- Annotate the improvement arrows between C2 and C4 confidence bars (+54.5%)
- Add "Proposed System" marker on C4 bars
- X-axis labels: configuration names (abbreviated as "VectorRAG", "GraphRAG", "Hybrid")

## Style Requirements
- AEI journal style: two-panel layout, 8.5 x 7 inches total
- White background, light horizontal gridlines
- Serif font (Times New Roman), 10pt labels
- Figure caption: "Performance comparison of retrieval configurations. (a) Overall quality metrics across 20 questions. (b) P-M-A coverage by governance phase. All configurations use the same LLM (gpt-5-mini)."

## Key Message
The hybrid configuration uniquely combines the structured relational evidence of graph traversal with the semantic richness of vector retrieval, achieving 54.5% higher confidence than vector-only and 17.6% higher PMA coverage than graph-only.
