# Reproduction Manual: Graph RAG-Enhanced Community Earthquake Governance

This document provides step-by-step instructions to reproduce all experimental results from data collection through evaluation. Every command is a real execution command. Every output file path is verified.

---

## 0. Prerequisites

### 0.1 System Requirements

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.10+ | All scripts |
| Neo4j Desktop or Community | 5.x | Graph database for Graph RAG |
| pip packages | see below | Python dependencies |

### 0.2 Python Dependencies

```bash
pip install openai networkx pyyaml faiss-cpu numpy pandas tqdm neo4j streamlit scipy scikit-learn
```

### 0.3 API Keys Configuration

Edit `scripts/kg_construction/config.yaml`:

```yaml
llm:
  provider: "openai"
  api_key: "<YOUR_OPENAI_API_KEY>"          # Required
  model: "gpt-5-mini"                       # Or gpt-4o-mini, etc.
  openai_base_url: "https://api.openai.com/v1"  # Or your proxy URL

embedding:
  provider: "openai"
  api_key: "<YOUR_OPENAI_API_KEY>"          # Same key
  openai_base_url: "https://api.openai.com/v1"
  model: "text-embedding-3-small"
```

### 0.4 Neo4j Setup

1. Install and start Neo4j Desktop (or Community Edition)
2. Create a new database
3. Note your credentials (default: `bolt://localhost:7687`, user: `neo4j`)
4. Update password in `scripts/kg_construction/export_to_neo4j.py` line 43:
   ```python
   NEO4J_PASSWORD = "<YOUR_NEO4J_PASSWORD>"
   ```
5. Also update in `scripts/kg_construction/graph_rag_neo4j.py` line 37:
   ```python
   NEO4J_PASSWORD = "<YOUR_NEO4J_PASSWORD>"
   ```

### 0.5 Working Directory

All commands assume the working directory is the project root:
```bash
cd <PROJECT_ROOT>
```

---

## Pipeline Overview

```
Step 1: Data Collection       → output/subagent1_data_collection/
Step 2: Data Formatting        → output/formatted/
Step 3: KG Construction        → output/subagent2_kg_graphrag/kg/
Step 4: Neo4j Export           → Neo4j database (2,191 nodes, 5,141 edges)
Step 5: Vector Store           → output/subagent2_kg_graphrag/kg/vector_store/
Step 6: Graph RAG Testing      → output/subagent2_kg_graphrag/rag_neo4j/
Step 7: Evaluation             → output/subagent3_evaluation/neo4j_evaluation/
Step 8: Chatbot (optional)     → localhost:8501
```

---

## Step 1: Data Collection

### 1.1 Collect Policy Documents, Standards, Guidelines, Cases, News

These scripts crawl public sources and save structured JSON files.

```bash
python scripts/data_collection/collect_policy.py
python scripts/data_collection/collect_standards.py
python scripts/data_collection/collect_cases.py
python scripts/data_collection/collect_news.py
```

**Output**: `output/subagent1_data_collection/policy/`, `standards/`, `guidelines/`, `cases/`, `news/`

### 1.2 Collect Academic Papers (Semantic Scholar API)

Requires a Semantic Scholar API key. Edit the `HEADERS` dict in `search_real_papers_v2.py` if you have one:

```bash
python scripts/data_collection/search_real_papers_v2.py
```

**Output**:
- `output/subagent1_data_collection/papers/english/papers_english.csv` (metadata)
- `output/subagent1_data_collection/papers/english/pdfs/` (downloaded PDFs)

### 1.3 Download Paper PDFs

Downloads open-access PDFs (arXiv, Frontiers, MDPI, Unpaywall):

```bash
python scripts/data_collection/download_papers.py
```

**Output**: PDF files in `output/subagent1_data_collection/papers/english/pdfs/`

**Note**: Paywalled papers require manual download. See `output/subagent1_data_collection/papers/download_report.md` for the list.

---

## Step 2: Data Preprocessing & Formatting

### 2.1 Clean and Deduplicate

```bash
python scripts/data_collection/preprocess.py
```

### 2.2 Format for Ontology Schema

Tags each document with `ontology_layer` (Policy/Measure/Action) and `governance_phases` (prevention/preparedness/response/recovery):

```bash
python scripts/data_collection/format_data.py
```

**Output**: `output/formatted/` — 113 JSON files ready for LLM extraction

### 2.3 Validate Data Quality

```bash
python scripts/data_collection/validate.py
```

**Output**: `output/subagent1_data_collection/data_collection_report.md`

**Verification**: Check that all 4 governance phases and all 3 P-M-A layers have data coverage.

---

## Step 3: Knowledge Graph Construction

This is the most time-intensive step (~40–60 minutes with 4 parallel threads).

### 3.1 Build the Knowledge Graph

The script executes a 9-step pipeline:
1. Schema initialization (taxonomy nodes)
2. Taxonomy node creation (GovernancePhase, MeasureCategory, BuildingType, PopulationGroup)
3. Data ingestion & text chunking (2000 chars/chunk, 200 overlap)
4. LLM entity & relationship extraction (parallel, 4 threads)
5. Chain rule validation
6. Graph construction with MERGE deduplication
7. Structured data import (papers CSV)
8. Knowledge fusion
9. Graph serialization

```bash
python scripts/kg_construction/build_graph.py
```

**Runtime**: ~40–60 minutes (depends on LLM API speed)

**Output**:
| File | Description |
|------|-------------|
| `output/subagent2_kg_graphrag/kg/kg_graph.pkl` | NetworkX graph (pickle) |
| `output/subagent2_kg_graphrag/kg/kg_statistics.json` | Node/edge counts, type distribution |
| `output/subagent2_kg_graphrag/kg/extraction_results.json` | Raw LLM extraction output (121 chunks) |
| `output/subagent2_kg_graphrag/kg/chunks.jsonl` | Text chunks with metadata |
| `output/subagent2_kg_graphrag/kg/extraction_prompt_used.txt` | Extraction prompt for reproducibility |
| `output/subagent2_kg_graphrag/kg/cache/extraction_cache.jsonl` | Incremental extraction cache |

**Verification**:
```bash
python -c "
import json
with open('output/subagent2_kg_graphrag/kg/kg_statistics.json') as f:
    stats = json.load(f)
print(f'Nodes: {stats[\"total_nodes\"]}, Edges: {stats[\"total_edges\"]}')
print(f'Orphan rate: {stats[\"orphan_rate_percent\"]}%')
print(f'P→M links: {stats[\"cross_layer_policy_measure_links\"]}')
print(f'M→A links: {stats[\"cross_layer_measure_action_links\"]}')
"
```

**Expected**: ~2,100–2,200 nodes, ~4,800–5,200 edges, orphan rate < 5%

**Note on caching**: The script uses `extraction_cache.jsonl` to cache LLM extraction results. If the script is interrupted and restarted, it will skip already-cached chunks. To force a full re-extraction, delete the cache file before running.

---

## Step 4: Export to Neo4j

Exports the extracted entities and relationships directly from `extraction_results.json` into Neo4j with proper node labels and relationship types.

### 4.1 Ensure Neo4j is Running

Open Neo4j Desktop → Start your database.

### 4.2 Run Export

```bash
python scripts/kg_construction/export_to_neo4j.py
```

**Runtime**: ~30–45 seconds

**Output**: Neo4j database populated with all nodes and relationships

**Verification** (Neo4j Browser at http://localhost:7474):

```cypher
-- Check total counts
MATCH (n) RETURN count(n) AS nodes
MATCH ()-[r]->() RETURN count(r) AS relationships

-- Check node type distribution
MATCH (n) RETURN DISTINCT labels(n)[0] AS label, count(n) AS cnt
ORDER BY cnt DESC

-- Verify P-M-A chain exists
MATCH (pd:PolicyDocument)-[:CONTAINS]->(pc:PolicyClause)
      -[:MANDATES]->(m:GovernanceMeasure)
      -[:OPERATIONALIZED_BY]->(a:CommunityAction)
RETURN pd.title, pc.clause_id, m.name, a.name
LIMIT 10

-- Check phase distribution
MATCH (m:GovernanceMeasure)-[:BELONGS_TO_PHASE]->(ph:GovernancePhase)
RETURN ph.name AS phase, count(m) AS measure_count
ORDER BY measure_count DESC
```

**Expected**: ~2,191 nodes (15 labels), ~5,141 relationships (16 types)

---

## Step 5: Build Vector Store

Embeds all 112 text chunks using OpenAI text-embedding-3-small and stores in FAISS.

```bash
python scripts/kg_construction/vector_store_builder.py
```

**Runtime**: ~5–10 seconds

**Output**: `output/subagent2_kg_graphrag/kg/vector_store/vector_store.pkl`

**Verification**:
```bash
python -c "
import pickle
with open('output/subagent2_kg_graphrag/kg/vector_store/vector_store.pkl', 'rb') as f:
    vs = pickle.load(f)
print(f'Chunks: {len(vs.metadata)}')
print(f'Index size: {vs.index.ntotal}')
"
```

**Expected**: 112 chunks, 112 vectors in FAISS index

---

## Step 6: Run Neo4j Graph RAG Tests

Executes 15 governance questions across 3 retrieval modes (hybrid, graph_only, vector_only) = 45 query-response pairs. Each query produces:
- LLM query understanding (intent, phases, key entities)
- Cypher query chain-of-thought (each Cypher query + results + execution time)
- Evidence items from Neo4j traversal
- Vector search results from FAISS
- LLM-generated structured answer
- Confidence score (P-M-A layer coverage)

### 6.1 Prerequisites Check

- Neo4j is running with the exported KG (Step 4)
- Vector store exists (Step 5)
- `config.yaml` has valid API key

### 6.2 Run Tests

```bash
python scripts/kg_construction/graph_rag_neo4j.py
```

**Runtime**: ~25–40 minutes (15 queries × 3 modes, each ~30s LLM call)

**Output**:
| File | Description |
|------|-------------|
| `output/subagent2_kg_graphrag/rag_neo4j/query_results/Q01_hybrid.json` | Individual query result (×45) |
| `output/subagent2_kg_graphrag/rag_neo4j/query_results/neo4j_query_summary.json` | Summary of all 45 results |

### 6.3 Inspect a Single Result

Each JSON result file contains:

```json
{
  "question": "社区如何开展地震风险评估？",
  "answer": "【政策依据】...\n【治理措施】...\n【社区行动】...\n【执行步骤】...",
  "cypher_chain": [
    {
      "step_name": "Find relevant GovernanceMeasures by keywords + phase",
      "cypher": "MATCH (m:GovernanceMeasure)-[:BELONGS_TO_PHASE]->...",
      "result_count": 10,
      "sample_results": [...],
      "execution_time_ms": 486.7
    },
    ...
  ],
  "evidence": [...],
  "text_contexts": [...],
  "query_understanding": {...},
  "confidence": 0.95,
  "mode": "hybrid",
  "latency_seconds": 35.4
}
```

**Verification**:
```bash
python -c "
import json
with open('output/subagent2_kg_graphrag/rag_neo4j/query_results/neo4j_query_summary.json') as f:
    data = json.load(f)
print(f'Total queries: {len(data)}')
for q in data:
    h = q['hybrid']
    print(f'{q[\"query_id\"]}: conf={h[\"confidence\"]}, evidence={h[\"evidence_count\"]}, latency={h[\"latency_seconds\"]}s')
"
```

---

## Step 7: Run Evaluation

Computes aggregate statistics, per-phase breakdown, and mode comparison from the real Neo4j test results.

```bash
python scripts/evaluation/eval_neo4j_results.py
```

**Runtime**: < 1 second (pure computation on existing JSON)

**Input**: `output/subagent2_kg_graphrag/rag_neo4j/query_results/neo4j_query_summary.json`

**Output**:
| File | Description |
|------|-------------|
| `output/subagent3_evaluation/neo4j_evaluation/neo4j_evaluation.json` | Full evaluation with all metrics |
| `output/subagent3_evaluation/neo4j_evaluation/aggregate_comparison.csv` | Mode comparison table |
| `output/subagent3_evaluation/neo4j_evaluation/per_query_results.csv` | Per-query detail table |
| `output/subagent3_evaluation/neo4j_evaluation/phase_breakdown.csv` | Per-phase breakdown table |

**Verification**:
```bash
python -c "
import json
with open('output/subagent3_evaluation/neo4j_evaluation/neo4j_evaluation.json') as f:
    ev = json.load(f)
for mode in ['hybrid', 'graph_only', 'vector_only']:
    s = ev['aggregate_stats'][mode]
    print(f'{mode}: conf={s[\"avg_confidence\"]}, latency={s[\"avg_latency\"]}s, evidence={s[\"avg_evidence\"]}')
"
```

**Expected output** (from our actual execution):
```
hybrid: conf=0.7287, latency=43.24s, evidence=6.8
graph_only: conf=0.6733, latency=35.58s, evidence=8.4
vector_only: conf=0.1, latency=36.76s, evidence=0.0
```

---

## Step 8: Chatbot (Optional)

Launch the Streamlit chatbot for interactive Graph RAG demo.

### 8.1 Using NetworkX Backend

```bash
streamlit run scripts/kg_construction/chatbot_app.py
```

### 8.2 Access

Open http://localhost:8501 in your browser.

---

## Complete Execution Sequence (Quick Reference)

```bash
# --- Prerequisites ---
pip install openai networkx pyyaml faiss-cpu numpy pandas tqdm neo4j streamlit scipy scikit-learn
# Edit scripts/kg_construction/config.yaml with your API key
# Start Neo4j database

# --- Step 1: Data Collection ---
python scripts/data_collection/collect_policy.py
python scripts/data_collection/collect_standards.py
python scripts/data_collection/collect_cases.py
python scripts/data_collection/collect_news.py
python scripts/data_collection/search_real_papers_v2.py
python scripts/data_collection/download_papers.py

# --- Step 2: Preprocessing ---
python scripts/data_collection/preprocess.py
python scripts/data_collection/format_data.py
python scripts/data_collection/validate.py

# --- Step 3: KG Construction (~40-60 min) ---
python scripts/kg_construction/build_graph.py

# --- Step 4: Neo4j Export (~30s) ---
python scripts/kg_construction/export_to_neo4j.py

# --- Step 5: Vector Store (~5s) ---
python scripts/kg_construction/vector_store_builder.py

# --- Step 6: Graph RAG Testing (~25-40 min) ---
python scripts/kg_construction/graph_rag_neo4j.py

# --- Step 7: Evaluation (<1s) ---
python scripts/evaluation/eval_neo4j_results.py

# --- Step 8: Chatbot (optional) ---
streamlit run scripts/kg_construction/chatbot_app.py
```

---

## Data Traceability

Every result in the paper can be traced back to a specific output file:

| Paper Section | Data Source File | Produced By |
|---------------|-----------------|-------------|
| KG Statistics (Table 1, 2) | `output/subagent2_kg_graphrag/kg/kg_statistics.json` | `build_graph.py` |
| Extraction results | `output/subagent2_kg_graphrag/kg/extraction_results.json` | `build_graph.py` |
| Neo4j node/edge counts | Neo4j database (verify via Cypher) | `export_to_neo4j.py` |
| RAG performance (Table 3, 4, 5) | `output/subagent2_kg_graphrag/rag_neo4j/query_results/neo4j_query_summary.json` | `graph_rag_neo4j.py` |
| Cypher chain-of-thought examples | `output/subagent2_kg_graphrag/rag_neo4j/query_results/Q01_hybrid.json` | `graph_rag_neo4j.py` |
| Evaluation metrics | `output/subagent3_evaluation/neo4j_evaluation/neo4j_evaluation.json` | `eval_neo4j_results.py` |
| Aggregate comparison CSV | `output/subagent3_evaluation/neo4j_evaluation/aggregate_comparison.csv` | `eval_neo4j_results.py` |
| Per-query results CSV | `output/subagent3_evaluation/neo4j_evaluation/per_query_results.csv` | `eval_neo4j_results.py` |
| Phase breakdown CSV | `output/subagent3_evaluation/neo4j_evaluation/phase_breakdown.csv` | `eval_neo4j_results.py` |

---

## Troubleshooting

### LLM API Errors

| Error | Cause | Fix |
|-------|-------|-----|
| `Unsupported parameter: max_tokens` | GPT-5-mini is a reasoning model | The code already handles this — no `max_tokens` passed |
| `Rate limit exceeded (429)` | Too many API calls | Reduce `NUM_WORKERS` in `build_graph.py` (line with `NUM_WORKERS = 4`) |
| `Connection refused` | Proxy URL unreachable | Check `openai_base_url` in config.yaml |

### Neo4j Errors

| Error | Cause | Fix |
|-------|-------|-----|
| `Authentication failed` | Wrong password | Update `NEO4J_PASSWORD` in `export_to_neo4j.py` and `graph_rag_neo4j.py` |
| `Connection refused` | Neo4j not running | Start Neo4j Desktop → Start database |
| `Node label Unknown` | Using old export script | Use the updated `export_to_neo4j.py` that reads from `extraction_results.json` |

### Build Graph Issues

| Issue | Fix |
|-------|-----|
| Extraction too slow | Increase `NUM_WORKERS` (default 4). Each worker makes independent API calls |
| Interrupted mid-extraction | Just rerun — cached chunks are skipped via `extraction_cache.jsonl` |
| Empty extraction_results.json | Check API key and connectivity; check `output/subagent2_kg_graphrag/logs/build_graph.log` |

---

## Estimated Costs and Times

| Step | API Calls | Estimated Cost (GPT-5-mini) | Wall Time |
|------|-----------|---------------------------|-----------|
| Step 3: KG Construction | ~112 LLM calls | ~$2–5 | 40–60 min |
| Step 5: Vector Store | 112 embedding calls | ~$0.01 | 5–10 s |
| Step 6: Graph RAG Test | 45 LLM calls (query understanding) + 45 LLM calls (generation) | ~$3–8 | 25–40 min |
| **Total** | **~300 API calls** | **~$5–15** | **~70–110 min** |
