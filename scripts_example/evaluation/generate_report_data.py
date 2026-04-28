"""
generate_report_data.py
-----------------------
Aggregates all evaluation results into a single summary JSON
for use in the evaluation report.
"""

import os
import sys
import json
import logging
from pathlib import Path

BASE_DIR = Path("<PROJECT_ROOT>")
EVAL_DIR = BASE_DIR / "output/subagent3_evaluation"
LOG_DIR = EVAL_DIR / "logs"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(str(LOG_DIR / "generate_report_data.log"), encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)

RESULT_FILES = {
    "eval1": str(EVAL_DIR / "eval1_extraction/extraction_eval.json"),
    "eval2": str(EVAL_DIR / "eval2_kg_quality/kg_quality_eval.json"),
    "eval3": str(EVAL_DIR / "eval3_rag_retrieval/rag_retrieval_eval.json"),
    "eval4": str(EVAL_DIR / "eval4_qa_quality/qa_quality_eval.json"),
    "eval5": str(EVAL_DIR / "eval5_llm_comparison/llm_comparison_eval.json"),
}


def load_json(path: str) -> dict:
    if not os.path.exists(path):
        logger.warning(f"Result file not found: {path}")
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    logger.info("=== Generating Report Data Aggregation ===")

    results = {}
    for key, path in RESULT_FILES.items():
        results[key] = load_json(path)
        if results[key]:
            logger.info(f"Loaded {key} from {path}")
        else:
            logger.warning(f"Could not load {key}")

    # Build aggregated summary
    summary = {
        "project": "Graph RAG-Enhanced Community Earthquake Governance",
        "evaluation_date": "2026-03-21",
        "pipeline": {
            "kg_nodes": results.get("eval2", {}).get("kg_statistics", {}).get("total_nodes", 0),
            "kg_edges": results.get("eval2", {}).get("kg_statistics", {}).get("total_edges", 0),
            "llm_model": "gpt-5-mini",
            "graph_backend": "NetworkX",
            "vector_store": "FAISS",
        },
        "eval1_extraction": {
            "total_chunks": results.get("eval1", {}).get("data_summary", {}).get("total_chunks_analyzed", 0),
            "total_extracted_entities": results.get("eval1", {}).get("data_summary", {}).get("total_extracted_entities", 0),
            "entity_type_coverage_rate": results.get("eval1", {}).get("entity_type_coverage", {}).get("coverage_rate", 0),
            "relation_type_coverage_rate": results.get("eval1", {}).get("relation_type_coverage", {}).get("coverage_rate", 0),
            "chain_compliance_rate": results.get("eval1", {}).get("chain_compliance", {}).get("overall_compliance_rate", 0),
            "dedup_rate_pct": results.get("eval1", {}).get("quality_metrics", {}).get("dedup_rate_pct", 0),
            "orphan_rate_pct": results.get("eval1", {}).get("quality_metrics", {}).get("orphan_rate_pct", 0),
        },
        "eval2_kg_quality": {
            "entity_coverage_rate": results.get("eval2", {}).get("schema_coverage", {}).get("entity_coverage_rate", 0),
            "relation_coverage_rate": results.get("eval2", {}).get("schema_coverage", {}).get("relation_coverage_rate", 0),
            "orphan_rate_pct": results.get("eval2", {}).get("kg_statistics", {}).get("orphan_rate_percent", 0),
            "dedup_rate_pct": results.get("eval2", {}).get("deduplication", {}).get("dedup_rate_pct", 0),
            "provenance_rate_pct": results.get("eval2", {}).get("provenance_completeness", {}).get("provenance_rate_pct", 0),
            "pm_links": results.get("eval2", {}).get("cross_layer_links", {}).get("policy_to_measure", 0),
            "ma_links": results.get("eval2", {}).get("cross_layer_links", {}).get("measure_to_action", 0),
        },
        "eval3_rag_retrieval": {
            "total_questions": results.get("eval3", {}).get("total_questions", 0),
            "hybrid_avg_confidence": results.get("eval3", {}).get("mode_averages", {}).get("hybrid", {}).get("confidence", 0),
            "graph_avg_confidence": results.get("eval3", {}).get("mode_averages", {}).get("graph_only", {}).get("confidence", 0),
            "vector_avg_confidence": results.get("eval3", {}).get("mode_averages", {}).get("vector_only", {}).get("confidence", 0),
            "hybrid_avg_latency": results.get("eval3", {}).get("mode_averages", {}).get("hybrid", {}).get("latency_seconds", 0),
        },
        "eval4_qa_quality": {
            "total_questions": results.get("eval4", {}).get("total_questions", 0),
            "C1_rouge1": results.get("eval4", {}).get("config_averages", {}).get("C1_pure_llm", {}).get("rouge1_f1", 0),
            "C2_rouge1": results.get("eval4", {}).get("config_averages", {}).get("C2_vector_rag", {}).get("rouge1_f1", 0),
            "C3_rouge1": results.get("eval4", {}).get("config_averages", {}).get("C3_graph_rag_hybrid", {}).get("rouge1_f1", 0),
            "C1_faithfulness": results.get("eval4", {}).get("config_averages", {}).get("C1_pure_llm", {}).get("faithfulness", 0),
            "C2_faithfulness": results.get("eval4", {}).get("config_averages", {}).get("C2_vector_rag", {}).get("faithfulness", 0),
            "C3_faithfulness": results.get("eval4", {}).get("config_averages", {}).get("C3_graph_rag_hybrid", {}).get("faithfulness", 0),
        },
        "eval5_comparison": {
            "hybrid_pma_score": results.get("eval5", {}).get("config_averages", {}).get("C4_hybrid", {}).get("pma_coverage_score", 0),
            "vector_pma_score": results.get("eval5", {}).get("config_averages", {}).get("C2_vector_rag", {}).get("pma_coverage_score", 0),
            "graph_pma_score": results.get("eval5", {}).get("config_averages", {}).get("C3_graph_rag", {}).get("pma_coverage_score", 0),
            "hybrid_vs_vector_improvement": results.get("eval5", {}).get("improvements", {}).get("hybrid_vs_vector_pma", 0),
        },
    }

    # Save aggregated summary
    summary_path = EVAL_DIR / "evaluation_summary.json"
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    logger.info(f"Saved evaluation_summary.json")

    # Print key numbers for verification
    logger.info("\n=== KEY NUMBERS FOR REPORT ===")
    logger.info(f"KG: {summary['pipeline']['kg_nodes']} nodes, {summary['pipeline']['kg_edges']} edges")
    logger.info(f"Extraction: {summary['eval1_extraction']['total_chunks']} chunks, "
                f"{summary['eval1_extraction']['total_extracted_entities']} entities")
    logger.info(f"Entity coverage: {summary['eval1_extraction']['entity_type_coverage_rate']*100:.1f}%")
    logger.info(f"Chain compliance: {summary['eval1_extraction']['chain_compliance_rate']*100:.1f}%")
    logger.info(f"Orphan rate: {summary['eval2_kg_quality']['orphan_rate_pct']:.2f}%")
    logger.info(f"Hybrid confidence: {summary['eval3_rag_retrieval']['hybrid_avg_confidence']:.3f}")
    logger.info(f"C3 ROUGE-1: {summary['eval4_qa_quality']['C3_rouge1']:.3f}")
    logger.info(f"C3 Faithfulness: {summary['eval4_qa_quality']['C3_faithfulness']:.2f}/5")
    logger.info("=== generate_report_data.py complete ===")

    return summary


if __name__ == "__main__":
    main()
