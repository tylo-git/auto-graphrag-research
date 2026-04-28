"""
build_graph.py
--------------
Main 9-step KG construction pipeline for the Community Earthquake Governance project.
Uses NetworkX as the graph backend with OpenAI API (via proxy) for extraction.

Steps:
  1. Schema Initialization (taxonomy nodes)
  2. Taxonomy Init - GovernancePhase + MeasureCategory
  3. Taxonomy Init - BuildingType + PopulationGroup
  4. Data Ingestion & Chunking
  5. LLM Entity/Relation Extraction
  6. Graph Construction (MERGE + Dedup)
  7. Cross-layer Relation Extraction
  8. Knowledge Fusion & Alignment
  9. Vector Store Construction (delegated to vector_store_builder.py)
"""

import os
import sys
import json
import time
import hashlib
import logging
import traceback
from pathlib import Path
from typing import Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

import yaml

# Add parent scripts dir to path
SCRIPTS_DIR = Path("<PROJECT_ROOT>/scripts/kg_construction")
sys.path.insert(0, str(SCRIPTS_DIR))

from extraction_prompt import build_extraction_prompt, get_system_prompt
from graph_builder import GraphBuilder
from taxonomy_initializer import TaxonomyInitializer
from data_importer import DataImporter

# ─────────────────────────────────────────────
# Logging setup
# ─────────────────────────────────────────────
LOG_DIR = Path("<PROJECT_ROOT>/output/subagent2_kg_graphrag/logs")
LOG_DIR.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_DIR / "build_graph.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────
# Config loading
# ─────────────────────────────────────────────
CONFIG_PATH = SCRIPTS_DIR / "config.yaml"

def load_config() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

# ─────────────────────────────────────────────
# OpenAI client (v0.28 API)
# ─────────────────────────────────────────────
def get_llm_client(config: dict):
    """Configure openai v0.28 global settings."""
    import openai
    llm_cfg = config["llm"]
    openai.api_key = llm_cfg["api_key"]
    openai.api_base = llm_cfg.get("openai_base_url", "https://api.openai.com/v1")
    return openai


def call_llm(client, model: str, system_prompt: str, user_prompt: str,
             max_tokens: int = 4000, max_retries: int = 3) -> Optional[str]:
    """
    Call LLM with retry logic (openai v0.28 API).
    gpt-5-mini is a reasoning model: no temperature parameter, no max_tokens.
    """
    for attempt in range(max_retries):
        try:
            # Use minimal parameters — gpt-5-mini only supports basic params
            response = client.ChatCompletion.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            content = response["choices"][0]["message"]["content"]
            return content
        except Exception as e:
            wait = 2 ** attempt
            logger.warning(f"LLM call attempt {attempt+1} failed: {e}. Retrying in {wait}s...")
            time.sleep(wait)
    logger.error(f"LLM call failed after {max_retries} attempts.")
    return None


# ─────────────────────────────────────────────
# Step 4: Chunking
# ─────────────────────────────────────────────
def chunk_text(text: str, chunk_size: int = 2000, overlap: int = 200) -> list[str]:
    """Chunk text into overlapping segments, trying to split at sentence boundaries."""
    if not text or len(text.strip()) < 50:
        return []

    # Try sentence boundary splits
    sentences = []
    for delim in ["。", "\n\n", "\n", ". "]:
        parts = text.split(delim)
        if len(parts) > 1:
            sentences = [p + delim for p in parts[:-1]] + [parts[-1]]
            break
    if not sentences:
        sentences = [text]

    chunks = []
    current = ""
    for sent in sentences:
        if len(current) + len(sent) <= chunk_size:
            current += sent
        else:
            if current.strip():
                chunks.append(current.strip())
            # overlap: carry last 'overlap' chars
            current = current[-overlap:] + sent if len(current) > overlap else sent

    if current.strip():
        chunks.append(current.strip())

    return chunks if chunks else [text[:chunk_size]]


def load_all_formatted_files(base_dir: str) -> list[dict]:
    """Load all formatted JSON files from output/formatted/."""
    docs = []
    base_path = Path(base_dir)
    for json_file in base_path.rglob("*.json"):
        try:
            with open(json_file, "r", encoding="utf-8") as f:
                doc = json.load(f)
            docs.append(doc)
        except Exception as e:
            logger.warning(f"Failed to load {json_file}: {e}")
    logger.info(f"Loaded {len(docs)} formatted documents")
    return docs


# ─────────────────────────────────────────────
# Step 5: LLM Extraction
# ─────────────────────────────────────────────
def extract_from_chunk(client, model: str, doc: dict, chunk: str,
                        chunk_idx: int) -> Optional[dict]:
    """Run LLM extraction on a single chunk."""
    metadata = doc.get("metadata", {})
    prompt = build_extraction_prompt(
        source_type=doc.get("source_type", "unknown"),
        title=metadata.get("title", "Unknown"),
        ontology_layer=doc.get("ontology_layer", "unknown"),
        governance_phases=doc.get("governance_phases", []),
        text=chunk,
    )
    system_prompt = get_system_prompt()
    raw = call_llm(client, model, system_prompt, prompt)
    if not raw:
        return None

    # Parse JSON from response
    raw = raw.strip()
    if raw.startswith("```json"):
        raw = raw[7:]
    if raw.startswith("```"):
        raw = raw[3:]
    if raw.endswith("```"):
        raw = raw[:-3]
    raw = raw.strip()

    try:
        result = json.loads(raw)
        result["_source_doc_id"] = doc.get("formatted_id", "unknown")
        result["_source_title"] = metadata.get("title", "Unknown")
        result["_chunk_idx"] = chunk_idx
        return result
    except json.JSONDecodeError as e:
        logger.warning(f"JSON parse error for chunk {chunk_idx} of {doc.get('formatted_id')}: {e}")
        return None


# ─────────────────────────────────────────────
# Step 6: Validate chain rules
# ─────────────────────────────────────────────
def validate_chain_rules(extraction_results: list[dict]) -> tuple[list[dict], dict]:
    """
    Apply ontology constraint rules to remove orphan entities.
    Returns: (valid_results, validation_stats)
    """
    stats = {
        "total_entities_before": 0,
        "total_relations_before": 0,
        "orphans_removed": 0,
        "measures_without_phase_removed": 0,
        "measures_without_category_removed": 0,
        "actions_without_performer_added": 0,
    }

    valid_results = []
    for result in extraction_results:
        if not isinstance(result, dict):
            continue
        entities = result.get("entities", [])
        relationships = result.get("relationships", [])
        stats["total_entities_before"] += len(entities)
        stats["total_relations_before"] += len(relationships)

        # Build set of entity IDs
        entity_ids = {e["properties"].get("id") for e in entities if isinstance(e, dict) and e.get("properties")}

        # Check GovernanceMeasure constraints
        measure_ids = {e["properties"]["id"] for e in entities
                       if isinstance(e, dict) and e.get("type") == "GovernanceMeasure" and e.get("properties")}
        rel_types_per_measure = {mid: set() for mid in measure_ids}
        for rel in relationships:
            if isinstance(rel, dict) and rel.get("source_id") in measure_ids:
                rel_types_per_measure[rel["source_id"]].add(rel.get("type"))

        measures_to_remove = set()
        for mid, rel_types in rel_types_per_measure.items():
            if "BELONGS_TO_PHASE" not in rel_types:
                stats["measures_without_phase_removed"] += 1
                measures_to_remove.add(mid)
            if "HAS_CATEGORY" not in rel_types:
                stats["measures_without_category_removed"] += 1
                measures_to_remove.add(mid)

        # Add default PERFORMED_BY for CommunityActions missing it
        action_ids = {e["properties"]["id"] for e in entities
                      if isinstance(e, dict) and e.get("type") == "CommunityAction" and e.get("properties")}
        actions_with_performer = {rel["source_id"] for rel in relationships
                                   if isinstance(rel, dict) and rel.get("type") == "PERFORMED_BY"}
        for aid in action_ids:
            if aid not in actions_with_performer:
                # Add default CommunityOrganization
                default_org_id = "org_community_committee_default"
                if default_org_id not in entity_ids:
                    entities.append({
                        "type": "CommunityOrganization",
                        "properties": {
                            "id": default_org_id,
                            "name": "社区居民委员会",
                            "org_type": "community_committee",
                            "role": "社区地震治理主责单位"
                        }
                    })
                    entity_ids.add(default_org_id)
                relationships.append({
                    "type": "PERFORMED_BY",
                    "source_id": aid,
                    "target_id": default_org_id,
                    "properties": {}
                })
                stats["actions_without_performer_added"] += 1

        # Remove invalid measures and their relationships
        if measures_to_remove:
            entities = [e for e in entities
                        if not (isinstance(e, dict) and e.get("type") == "GovernanceMeasure"
                                and e.get("properties", {}).get("id") in measures_to_remove)]
            relationships = [r for r in relationships
                             if isinstance(r, dict) and
                             r.get("source_id") not in measures_to_remove and
                             r.get("target_id") not in measures_to_remove]
            stats["orphans_removed"] += len(measures_to_remove)

        result["entities"] = entities
        result["relationships"] = relationships
        valid_results.append(result)

    return valid_results, stats


# ─────────────────────────────────────────────
# MAIN PIPELINE
# ─────────────────────────────────────────────
def main():
    logger.info("=" * 60)
    logger.info("KG CONSTRUCTION PIPELINE — START")
    logger.info("=" * 60)

    config = load_config()
    base_dir = config["paths"]["base_dir"]
    formatted_dir = os.path.join(base_dir, config["paths"]["formatted_data"])
    kg_output_dir = os.path.join(base_dir, config["paths"]["kg_output"])
    cache_dir = os.path.join(kg_output_dir, "cache")
    llm_model = config["llm"]["model"]
    chunk_size = config["extraction"]["chunk_size"]
    chunk_overlap = config["extraction"]["chunk_overlap"]
    batch_size = config["extraction"]["batch_size"]
    max_retries = config["extraction"]["max_retries"]

    os.makedirs(kg_output_dir, exist_ok=True)
    os.makedirs(cache_dir, exist_ok=True)

    # ─── Step 1: Schema Initialization ───────────────────
    logger.info("\n[Step 1] Schema Initialization")
    graph_builder = GraphBuilder(kg_output_dir)
    logger.info("  GraphBuilder initialized (NetworkX backend)")

    # ─── Step 2+3: Taxonomy Initialization ───────────────
    logger.info("\n[Step 2-3] Taxonomy Node Initialization")
    taxonomy_init = TaxonomyInitializer(graph_builder)
    taxonomy_init.initialize_all()
    logger.info(f"  Taxonomy nodes created: {taxonomy_init.get_count()} nodes")

    # ─── Step 4: Data Ingestion & Chunking ───────────────
    logger.info("\n[Step 4] Data Ingestion & Chunking")
    docs = load_all_formatted_files(formatted_dir)

    all_chunks = []
    chunks_jsonl_path = os.path.join(kg_output_dir, "chunks.jsonl")

    with open(chunks_jsonl_path, "w", encoding="utf-8") as chunks_file:
        for doc in docs:
            text = doc.get("content", {}).get("full_text", "")
            if not text or len(text.strip()) < 30:
                continue
            chunks = chunk_text(text, chunk_size, chunk_overlap)
            for idx, chunk in enumerate(chunks):
                chunk_id = hashlib.md5(f"{doc.get('formatted_id','')}_{idx}".encode()).hexdigest()[:12]
                chunk_obj = {
                    "chunk_id": chunk_id,
                    "doc_id": doc.get("formatted_id", ""),
                    "source_type": doc.get("source_type", ""),
                    "title": doc.get("metadata", {}).get("title", ""),
                    "ontology_layer": doc.get("ontology_layer", ""),
                    "governance_phases": doc.get("governance_phases", []),
                    "chunk_index": idx,
                    "text": chunk,
                }
                all_chunks.append(chunk_obj)
                chunks_file.write(json.dumps(chunk_obj, ensure_ascii=False) + "\n")

    logger.info(f"  Total documents: {len(docs)}, Total chunks: {len(all_chunks)}")
    logger.info(f"  Chunks saved to: {chunks_jsonl_path}")

    # ─── Step 5: LLM Entity Extraction ───────────────────
    logger.info("\n[Step 5] LLM Entity & Relation Extraction")
    client = get_llm_client(config)

    extraction_results = []
    extraction_cache_path = os.path.join(cache_dir, "extraction_cache.jsonl")

    # Load cache if exists
    cached_chunk_ids = set()
    if os.path.exists(extraction_cache_path):
        with open(extraction_cache_path, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    cached = json.loads(line)
                    cached_chunk_ids.add(cached.get("_chunk_id"))
                    extraction_results.append(cached)
                except:
                    pass
        logger.info(f"  Loaded {len(extraction_results)} cached extraction results")

    # Process ALL remaining chunks with parallel extraction
    NUM_WORKERS = 4  # parallel threads for LLM extraction
    chunks_to_process = [c for c in all_chunks if c["chunk_id"] not in cached_chunk_ids]

    logger.info(f"  Processing {len(chunks_to_process)} new chunks (of {len(all_chunks)} total)")
    logger.info(f"  Using {NUM_WORKERS} parallel workers")

    cache_lock = threading.Lock()
    progress_counter = [0]  # mutable for closure

    def extract_one(chunk_obj):
        """Extract entities from one chunk (thread-safe)."""
        doc_mock = {
            "formatted_id": chunk_obj["doc_id"],
            "source_type": chunk_obj["source_type"],
            "ontology_layer": chunk_obj["ontology_layer"],
            "governance_phases": chunk_obj["governance_phases"],
            "metadata": {"title": chunk_obj["title"]},
        }
        result = extract_from_chunk(client, llm_model, doc_mock,
                                     chunk_obj["text"], chunk_obj["chunk_index"])
        if result:
            result["_chunk_id"] = chunk_obj["chunk_id"]
        return chunk_obj["chunk_id"], result

    with open(extraction_cache_path, "a", encoding="utf-8") as cache_file:
        with ThreadPoolExecutor(max_workers=NUM_WORKERS) as executor:
            futures = {executor.submit(extract_one, c): c for c in chunks_to_process}
            for future in as_completed(futures):
                chunk_id, result = future.result()
                if result:
                    with cache_lock:
                        extraction_results.append(result)
                        cache_file.write(json.dumps(result, ensure_ascii=False) + "\n")
                        cache_file.flush()
                        progress_counter[0] += 1
                        if progress_counter[0] % 5 == 0:
                            logger.info(f"  Extracted {progress_counter[0]}/{len(chunks_to_process)} chunks")
                else:
                    with cache_lock:
                        progress_counter[0] += 1
                    logger.warning(f"  Extraction failed for chunk {chunk_id}")

    logger.info(f"  Total extraction results: {len(extraction_results)}")

    # Save raw extraction results
    raw_results_path = os.path.join(kg_output_dir, "extraction_results.json")
    with open(raw_results_path, "w", encoding="utf-8") as f:
        json.dump(extraction_results, f, ensure_ascii=False, indent=2)
    logger.info(f"  Raw extraction results saved to: {raw_results_path}")

    # ─── Step 6: Chain Rule Validation & Graph Construction ─
    logger.info("\n[Step 6] Chain Rule Validation & Graph Construction")
    valid_results, validation_stats = validate_chain_rules(extraction_results)
    logger.info(f"  Validation stats: {json.dumps(validation_stats, ensure_ascii=False)}")

    # Import entities and relationships into graph
    data_importer = DataImporter(graph_builder)
    import_stats = data_importer.import_extraction_results(valid_results)
    logger.info(f"  Import stats: {json.dumps(import_stats, ensure_ascii=False)}")

    # ─── Step 7: Structured Data Import ──────────────────
    logger.info("\n[Step 7] Structured Data Import (CSV papers)")
    papers_csv = os.path.join(base_dir, config["paths"]["papers_csv"])
    if os.path.exists(papers_csv):
        paper_stats = data_importer.import_papers_csv(papers_csv)
        logger.info(f"  Paper import stats: {json.dumps(paper_stats, ensure_ascii=False)}")
    else:
        logger.warning(f"  Papers CSV not found: {papers_csv}")

    # ─── Step 8: Knowledge Fusion ─────────────────────────
    logger.info("\n[Step 8] Knowledge Fusion & Entity Deduplication")
    fusion_stats = data_importer.fuse_entities()
    logger.info(f"  Fusion stats: {json.dumps(fusion_stats, ensure_ascii=False)}")

    # ─── Save Graph ──────────────────────────────────────
    logger.info("\n[Saving Graph]")
    graph_path = graph_builder.save_graph(kg_output_dir)
    logger.info(f"  Graph saved to: {graph_path}")

    # ─── Step 9: Vector Store (deferred) ─────────────────
    logger.info("\n[Step 9] Vector Store Construction (see vector_store_builder.py)")

    # ─── KG Statistics ───────────────────────────────────
    logger.info("\n[Statistics]")
    stats = graph_builder.get_statistics()
    stats_path = os.path.join(kg_output_dir, "kg_statistics.json")
    with open(stats_path, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    logger.info(f"  KG statistics saved to: {stats_path}")
    logger.info(f"  Total nodes: {stats.get('total_nodes', 0)}")
    logger.info(f"  Total edges: {stats.get('total_edges', 0)}")

    # ─── Save extraction prompt ───────────────────────────
    prompt_path = os.path.join(kg_output_dir, "extraction_prompt_used.txt")
    from extraction_prompt import EXTRACTION_PROMPT_TEMPLATE, get_system_prompt
    with open(prompt_path, "w", encoding="utf-8") as f:
        f.write("=== SYSTEM PROMPT ===\n")
        f.write(get_system_prompt())
        f.write("\n\n=== EXTRACTION PROMPT TEMPLATE ===\n")
        f.write(EXTRACTION_PROMPT_TEMPLATE)
    logger.info(f"  Extraction prompt saved to: {prompt_path}")

    logger.info("\n" + "=" * 60)
    logger.info("KG CONSTRUCTION PIPELINE — COMPLETE")
    logger.info("=" * 60)

    return stats


if __name__ == "__main__":
    main()
