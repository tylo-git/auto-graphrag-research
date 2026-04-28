# Figure Prompt: Retrieval Strategy Comparison

## Figure Label
**Figure X.** Retrieval performance comparison across three modes (graph-only, vector-only, hybrid) by question type.

## Chart Type
Grouped bar chart with 4 question-type groups on the x-axis, three bars per group (one per mode), and dual y-axes: left for confidence score (0-1), right for latency (seconds).

## Data Source
`output/subagent3_evaluation/eval3_rag_retrieval/rag_retrieval_eval.json` — `type_averages` field.

## Data to Plot

### Confidence Score (primary y-axis, range 0–1.0)

| Question Type | Graph-Only | Vector-Only | Hybrid |
|--------------|-----------|------------|--------|
| Solution (N=12) | 0.679 | 0.550 | 0.858 |
| Causal Chain (N=3) | 0.925 | 0.550 | 0.950 |
| Factual (N=3) | 0.717 | 0.550 | 0.850 |
| Multi-Hop (N=2) | 0.433 | 0.550 | 0.750 |
| **Overall (N=20)** | **0.672** | **0.550** | **0.850** |

### Source Count (secondary bar overlay or separate panel)

| Question Type | Graph-Only | Vector-Only | Hybrid |
|--------------|-----------|------------|--------|
| Overall | 3.75 | 5.00 | 7.70 |

## Color Scheme
- Graph-only: steel blue (#4472C4)
- Vector-only: light orange (#ED7D31)
- Hybrid (Proposed): forest green (#70AD47)

## Labels and Annotations
- X-axis label: "Question Type"
- Y-axis label: "Retrieval Confidence Score"
- Add horizontal dashed line at y=0.8 labeled "Target Threshold"
- Annotate hybrid bars with exact confidence values
- Legend in upper right
- Title: "Retrieval Performance by Mode and Question Type"
- Subtitle: "20-question integration test, gpt-5-mini, NetworkX KG"

## Style Requirements
- AEI journal style: clean white background, no gridlines except horizontal
- Bar width: 0.25, grouped
- Font: Times New Roman or similar serif, 10pt axis labels, 12pt title
- Figure size: 8.5 x 5 inches (single column in AEI two-column layout)
- Add error bars if multiple runs available (single run: omit error bars)

## Key Message
The hybrid mode consistently outperforms both unimodal baselines across all question types. The advantage is largest for multi-hop questions (hybrid 0.750 vs graph-only 0.433), where structured P-M-A traversal plus semantic augmentation is essential.
