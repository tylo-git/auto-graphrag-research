# Figure Prompt: System Architecture Diagram

**Figure Reference:** Figure 1 in methodology.md
**Output Path:** `output/figures/fig1_system_architecture.png`
**Style:** Publication-quality, AEI journal format, horizontal flow diagram

## Description

A full-pipeline system architecture diagram showing the five major phases of the Graph RAG-Enhanced Community Earthquake Governance System, with data flow arrows between components.

## Layout

Horizontal left-to-right flow with five major blocks:

```
[Block 1: Data Sources]
  → [Block 2: Data Collection & Preprocessing]
  → [Block 3: P-M-A Knowledge Graph]
  → [Block 4: Hybrid Graph RAG]
  → [Block 5: Chatbot Interface]
```

## Block Details

### Block 1: Data Sources (leftmost, vertical list)
Title: "Multi-Source Input"
Content (stacked boxes):
- Policy Documents (18) — grey box
- Technical Standards (14) — grey box
- Academic Papers (50) — grey box
- Case Reports (8) — grey box
- News Articles (23) — grey box
Label: "113 documents, 4 source types"

### Block 2: Data Collection & Preprocessing
Title: "Phase A: Data Processing"
Content:
- Text Extraction & Cleaning
- Ontology-Tagged Chunking (chunk_size=2000, overlap=200)
- 112 Text Chunks → chunks.jsonl
Sub-annotation: "UTF-8, JSON-LD format"

### Block 3: P-M-A Knowledge Graph (center, largest block)
Title: "P-M-A Knowledge Graph (NetworkX)"
Three-tier vertical sub-structure:
  - Top tier (Policy Layer, blue): PolicyDocument (22), PolicyClause (189), TechnicalStandard (8)
  - Middle tier (Measure Layer, orange): GovernanceMeasure (448) + taxonomy nodes
  - Bottom tier (Action Layer, green): CommunityAction (452), ExecutionStep (409), ResourceRequirement (241)
Cross-layer arrows: MANDATES (↓, 242), OPERATIONALIZED_BY (↓, 509)
Key stats overlay: "2,156 nodes | 4,848 edges | 15 entity types"

### Block 4: Hybrid Graph RAG
Title: "Phase C: Graph RAG"
Two parallel sub-components:
  Left: "Graph Retrieval" — Multi-hop Traversal (max 3 hops), 5 Query Templates, Cypher-analogous
  Right: "Vector Retrieval" — FAISS IndexFlatIP, text-embedding-3-small, top-K=5
  Bottom: "Evidence Fusion" — Context Assembly → LLM Generation (GPT-5-mini)
Annotation: "hybrid | graph_only | vector_only"

### Block 5: Chatbot Interface (rightmost)
Title: "Phase D: Streamlit Chatbot"
Content:
- Chinese Language Interface
- P-M-A Structured Response Display
- Evidence Path Visualization
- KG Statistics Sidebar
Annotation: "Community Governance Practitioners"

## Visual Style
- Color scheme: Blue (Policy), Orange (Measure), Green (Action), Grey (support components)
- Font: Clean sans-serif (Helvetica or Arial)
- Background: White with light grey section separators
- Arrows: Dark grey with labeled relationship types
- Statistics badges: Bold numbers in colored oval badges
- Overall dimensions: 240mm × 100mm (AEI single-column figure)
