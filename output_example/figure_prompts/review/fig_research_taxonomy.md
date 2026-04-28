# Figure Prompt: Research Taxonomy and Gap Analysis

**Figure ID**: fig_research_taxonomy
**Target**: Literature review Section 7
**Format**: Matrix/taxonomy diagram with gap highlighting
**Tool**: Publication-quality vector graphic

## Description

Create a research taxonomy diagram that classifies all 22 reviewed papers by methodology (rows) and application domain (columns), with research gaps highlighted as empty or sparsely populated cells. The diagram should visually communicate where the present study is positioned relative to existing literature.

## Taxonomy Structure

### Columns (Application Domain)
1. General NLP / Benchmarks
2. Geoscience (geology, mineral resources)
3. Disaster Management (general)
4. Earthquake Emergency (macro-level)
5. **Community Earthquake Governance** (GAP - our contribution)

### Rows (Methodology)
1. Traditional RAG (vector-only retrieval)
2. Graph RAG (graph-enhanced retrieval)
3. Knowledge Graph Construction (flat ontology)
4. Knowledge Graph Construction (hierarchical ontology)
5. LLM-based Information Extraction
6. KGQA (multi-hop reasoning)
7. **Integrated Pipeline: Hierarchical KG + Graph RAG + Evidence Grounding** (GAP)

## Paper Placement

| Paper | Method Row | Domain Column |
|-------|-----------|---------------|
| [9] Lewis et al. 2020 | Traditional RAG | General NLP |
| [22] Gao et al. 2024 | Traditional RAG | General NLP (survey) |
| [10] Edge et al. 2024 | Graph RAG | General NLP |
| [11] Peng et al. 2024 | Graph RAG | General NLP (survey) |
| [21] Han et al. 2025 | Graph RAG | General NLP (survey) |
| [5] Ma et al. 2026 | Graph RAG | Geoscience |
| [6] Yang et al. 2025 | Graph RAG | Engineering (adjacent) |
| [7] da Cruz et al. 2025 | Traditional RAG + ontology | General NLP |
| [8] Zhao et al. 2025 | KG Construction (flat) + LLM | Geoscience |
| [4] Chen & Cao 2025 | KG Construction (flat) | Disaster Management |
| [14] Mu et al. 2024 | KG Construction (flat) | Disaster Management |
| [2] Zhou et al. 2025 | KG Construction (flat) + LLM | Earthquake Emergency |
| [3] Liu et al. 2025 | KG Construction (flat) + multimodal | Earthquake Emergency |
| [1] Yao et al. 2025 | KG Construction + RAG | Earthquake Emergency |
| [13] Li et al. 2025 | KG Construction (flat) + LLM | Earthquake Emergency |
| [15] Chen et al. 2024 | KG + LLM reasoning | Disaster Management |
| [12] Lei et al. 2025 | LLM extraction (survey) | Disaster Management |
| [19] Ma et al. 2025 | KGQA + LLM | General NLP |
| [20] Jiang et al. 2023 | KGQA multi-hop | General NLP |
| [16] Lin & Lee 2023 | Framework (no KG/LLM) | Community Governance |
| [17] Guo & Li 2020 | Policy analysis (no KG/LLM) | Community Governance |
| [18] Ye et al. 2020 | Policy analysis (no KG/LLM) | Community Governance |

## Gap Visualization

**Gap 1** (empty cell): KG Construction (hierarchical ontology) x Community Earthquake Governance
**Gap 2** (empty cell): Graph RAG x Community Earthquake Governance
**Gap 3** (empty cell): Integrated Pipeline x ANY domain (row 7 is entirely empty)
**Gap 4** (empty cell): KGQA x Earthquake Emergency / Community Governance

**Our paper** fills: Integrated Pipeline (hierarchical KG + Graph RAG + evidence grounding) x Community Earthquake Governance = the intersection of gaps 1-4.

## Visual Design

- Use a color-coded matrix/heatmap style
- Populated cells: light blue with paper reference numbers
- Empty cells (gaps): red/orange hatching or highlighting
- Our paper's position: bold green star or highlighted cell
- Legend explaining colors and symbols
- Arrow from gap cells converging to "This Study" marker
- Font: Arial or Helvetica, 8-9pt for cell labels
- Export as both SVG and PNG (300 DPI)
- Dimensions: approximately 180mm x 120mm (journal column width)
