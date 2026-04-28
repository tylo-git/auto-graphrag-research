"""
eval_rag_retrieval.py
---------------------
E.3: Evaluate RAG retrieval comparison across graph_only, vector_only, hybrid.
Uses existing query_summary.json (20 questions × 3 modes) from SubAgent2.
Computes retrieval quality metrics and builds comparison table.
"""

import os
import sys
import json
import logging
import csv
from pathlib import Path
from collections import defaultdict

BASE_DIR = Path("<PROJECT_ROOT>")
OUTPUT_DIR = BASE_DIR / "output/subagent3_evaluation/eval3_rag_retrieval"
LOG_DIR = BASE_DIR / "output/subagent3_evaluation/logs"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(str(LOG_DIR / "eval3_rag_retrieval.log"), encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)

REQUIRED_FILES = {
    "query_summary": str(BASE_DIR / "output/subagent2_kg_graphrag/rag/query_results/query_summary.json"),
}

# Question type classification for the 20 integration test questions
QUESTION_TYPES = {
    "Q01": "solution",           # risk assessment steps
    "Q02": "solution",           # seismic reinforcement measures
    "Q03": "solution",           # drill organization
    "Q04": "solution",           # shelter location
    "Q05": "solution",           # volunteer team formation
    "Q06": "solution",           # elderly/disabled preparedness
    "Q07": "causal_chain",       # emergency evacuation after earthquake
    "Q08": "solution",           # search and rescue
    "Q09": "factual",            # information reporting process
    "Q10": "solution",           # temporary shelter management
    "Q11": "multi_hop",          # building repair process
    "Q12": "solution",           # psychological support
    "Q13": "solution",           # lessons learned
    "Q14": "multi_hop",          # reconstruction planning
    "Q15": "factual",            # epidemic prevention
    "Q16": "causal_chain",       # infrastructure repair priority
    "Q17": "factual",            # donation management
    "Q18": "multi_hop",          # plan revision process
    "Q19": "solution",           # building inspection
    "Q20": "solution",           # publicity/education
}


def load_query_summary(path: str) -> list:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def score_response_quality(mode_data: dict, question_id: str) -> dict:
    """
    Score retrieval quality based on available signals:
    - confidence score (from graph_rag.py)
    - graph_path_count (graph coverage)
    - vector_result_count (semantic coverage)
    - source count (evidence breadth)
    - answer length (completeness proxy)
    """
    answer = mode_data.get("answer", "")
    confidence = mode_data.get("confidence", 0.0)
    graph_paths = mode_data.get("graph_path_count", 0)
    vector_results = mode_data.get("vector_result_count", 0)
    sources = mode_data.get("sources", [])
    latency = mode_data.get("latency_seconds", 0)

    # Context richness score (0-1)
    # - graph paths contribute to structural context
    # - vector results contribute to semantic context
    # - for hybrid: both contribute
    graph_score = min(graph_paths / 5.0, 1.0)  # normalize to [0,1] with max at 5 paths
    vector_score = min(vector_results / 5.0, 1.0)  # normalize to [0,1] with max at 5 results

    # Source diversity score
    source_diversity = min(len(sources) / 5.0, 1.0)

    # Answer completeness proxy (length-based)
    answer_length_score = min(len(answer) / 1000.0, 1.0)  # normalize at 1000 chars

    # Composite retrieval score
    composite = (confidence * 0.4 + source_diversity * 0.3 + answer_length_score * 0.3)

    # Determine if answer has P-M-A structure (policy+measure+action sections)
    has_policy_section = any(kw in answer for kw in ["政策依据", "政策", "法律", "规定"])
    has_measure_section = any(kw in answer for kw in ["治理措施", "措施", "方法"])
    has_action_section = any(kw in answer for kw in ["执行步骤", "操作", "步骤", "行动"])
    pma_coverage = sum([has_policy_section, has_measure_section, has_action_section]) / 3.0

    return {
        "confidence": confidence,
        "graph_path_count": graph_paths,
        "vector_result_count": vector_results,
        "source_count": len(sources),
        "answer_length": len(answer),
        "graph_score": round(graph_score, 4),
        "vector_score": round(vector_score, 4),
        "source_diversity_score": round(source_diversity, 4),
        "pma_coverage_score": round(pma_coverage, 4),
        "composite_score": round(composite, 4),
        "latency_seconds": latency,
    }


def compute_mode_comparison(query_summary: list) -> dict:
    """Compare three retrieval modes across all questions."""
    mode_scores = {
        "hybrid": defaultdict(list),
        "graph_only": defaultdict(list),
        "vector_only": defaultdict(list),
    }

    question_details = []

    for entry in query_summary:
        qid = entry.get("query", {}).get("id", "")
        question = entry.get("query", {}).get("question", "")
        phase = entry.get("query", {}).get("phase", "general")
        q_type = QUESTION_TYPES.get(qid, "general")

        q_record = {
            "id": qid,
            "question": question,
            "phase": phase,
            "question_type": q_type,
            "modes": {},
        }

        for mode in ["hybrid", "graph_only", "vector_only"]:
            mode_data = entry.get(mode, {})
            if mode_data:
                scores = score_response_quality(mode_data, qid)
                q_record["modes"][mode] = scores

                for metric, value in scores.items():
                    if isinstance(value, (int, float)):
                        mode_scores[mode][metric].append(value)

        question_details.append(q_record)

    # Aggregate per-mode averages
    mode_averages = {}
    for mode, metrics in mode_scores.items():
        mode_averages[mode] = {
            k: round(sum(v) / len(v), 4) for k, v in metrics.items() if v
        }

    # Aggregate by question type
    type_comparison = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for q in question_details:
        q_type = q["question_type"]
        for mode in ["hybrid", "graph_only", "vector_only"]:
            if mode in q["modes"]:
                for metric, val in q["modes"][mode].items():
                    if isinstance(val, (int, float)):
                        type_comparison[q_type][mode][metric].append(val)

    type_averages = {}
    for q_type, mode_data in type_comparison.items():
        type_averages[q_type] = {}
        for mode, metrics in mode_data.items():
            type_averages[q_type][mode] = {
                k: round(sum(v) / len(v), 4) for k, v in metrics.items() if v
            }

    return {
        "mode_averages": mode_averages,
        "type_averages": type_averages,
        "question_details": question_details,
        "total_questions": len(query_summary),
    }


def determine_best_mode(type_data: dict) -> str:
    """Determine which mode performs best for a question type."""
    best_mode = "hybrid"
    best_score = -1
    for mode in ["hybrid", "graph_only", "vector_only"]:
        if mode in type_data:
            score = type_data[mode].get("composite_score", 0)
            if score > best_score:
                best_score = score
                best_mode = mode
    return best_mode


def write_retrieval_comparison_table(comparison: dict, output_path: Path):
    """Write retrieval comparison table by question type."""
    type_averages = comparison["type_averages"]
    rows = []

    for q_type, modes in type_averages.items():
        n = len([q for q in comparison["question_details"] if q["question_type"] == q_type])
        best_mode = determine_best_mode(modes)
        row = {
            "Question_Type": q_type,
            "N": n,
            "Hybrid_Confidence": round(modes.get("hybrid", {}).get("confidence", 0), 3),
            "GraphOnly_Confidence": round(modes.get("graph_only", {}).get("confidence", 0), 3),
            "VectorOnly_Confidence": round(modes.get("vector_only", {}).get("confidence", 0), 3),
            "Hybrid_Composite": round(modes.get("hybrid", {}).get("composite_score", 0), 3),
            "GraphOnly_Composite": round(modes.get("graph_only", {}).get("composite_score", 0), 3),
            "VectorOnly_Composite": round(modes.get("vector_only", {}).get("composite_score", 0), 3),
            "Hybrid_Latency_Sec": round(modes.get("hybrid", {}).get("latency_seconds", 0), 1),
            "GraphOnly_Latency_Sec": round(modes.get("graph_only", {}).get("latency_seconds", 0), 1),
            "VectorOnly_Latency_Sec": round(modes.get("vector_only", {}).get("latency_seconds", 0), 1),
            "Best_Mode": best_mode,
        }
        rows.append(row)

    # Add overall row
    overall = {
        "Question_Type": "OVERALL",
        "N": comparison["total_questions"],
        "Hybrid_Confidence": round(comparison["mode_averages"].get("hybrid", {}).get("confidence", 0), 3),
        "GraphOnly_Confidence": round(comparison["mode_averages"].get("graph_only", {}).get("confidence", 0), 3),
        "VectorOnly_Confidence": round(comparison["mode_averages"].get("vector_only", {}).get("confidence", 0), 3),
        "Hybrid_Composite": round(comparison["mode_averages"].get("hybrid", {}).get("composite_score", 0), 3),
        "GraphOnly_Composite": round(comparison["mode_averages"].get("graph_only", {}).get("composite_score", 0), 3),
        "VectorOnly_Composite": round(comparison["mode_averages"].get("vector_only", {}).get("composite_score", 0), 3),
        "Hybrid_Latency_Sec": round(comparison["mode_averages"].get("hybrid", {}).get("latency_seconds", 0), 1),
        "GraphOnly_Latency_Sec": round(comparison["mode_averages"].get("graph_only", {}).get("latency_seconds", 0), 1),
        "VectorOnly_Latency_Sec": round(comparison["mode_averages"].get("vector_only", {}).get("latency_seconds", 0), 1),
        "Best_Mode": determine_best_mode(comparison["mode_averages"]),
    }
    rows.append(overall)

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main():
    logger.info("=== E.3: RAG Retrieval Comparison Evaluation ===")

    # Pre-flight check
    for name, path in REQUIRED_FILES.items():
        if not os.path.exists(path):
            logger.error(f"Missing required input: {name} at {path}")
            sys.exit(1)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Load query summary
    logger.info("Loading query_summary.json...")
    query_summary = load_query_summary(REQUIRED_FILES["query_summary"])
    logger.info(f"Loaded {len(query_summary)} query entries")

    # Compute comparison
    logger.info("Computing mode comparison...")
    comparison = compute_mode_comparison(query_summary)

    # Log mode averages
    for mode in ["hybrid", "graph_only", "vector_only"]:
        avg = comparison["mode_averages"].get(mode, {})
        logger.info(f"{mode}: confidence={avg.get('confidence', 0):.3f}, "
                    f"composite={avg.get('composite_score', 0):.3f}, "
                    f"latency={avg.get('latency_seconds', 0):.1f}s")

    # Log question type breakdown
    logger.info("Question type breakdown:")
    for q_type, modes in comparison["type_averages"].items():
        best = determine_best_mode(modes)
        h_conf = modes.get("hybrid", {}).get("confidence", 0)
        g_conf = modes.get("graph_only", {}).get("confidence", 0)
        v_conf = modes.get("vector_only", {}).get("confidence", 0)
        logger.info(f"  {q_type}: hybrid={h_conf:.3f}, graph={g_conf:.3f}, "
                    f"vector={v_conf:.3f} → best={best}")

    # Build full results
    full_results = {
        "evaluation": "E.3 RAG Retrieval Comparison",
        "timestamp": "2026-03-21",
        "total_questions": comparison["total_questions"],
        "mode_averages": comparison["mode_averages"],
        "type_averages": comparison["type_averages"],
        "methodology": {
            "data_source": "query_summary.json (SubAgent2 integration tests)",
            "modes_compared": ["hybrid", "graph_only", "vector_only"],
            "metrics": ["confidence", "graph_path_count", "vector_result_count",
                        "source_count", "composite_score", "pma_coverage_score",
                        "latency_seconds"],
        },
    }

    # Save JSON
    results_path = OUTPUT_DIR / "rag_retrieval_eval.json"
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(full_results, f, ensure_ascii=False, indent=2)
    logger.info(f"Saved rag_retrieval_eval.json")

    # Save per-question details
    details_path = OUTPUT_DIR / "per_question_details.json"
    with open(details_path, "w", encoding="utf-8") as f:
        json.dump(comparison["question_details"], f, ensure_ascii=False, indent=2)
    logger.info(f"Saved per_question_details.json")

    # Save comparison table
    write_retrieval_comparison_table(comparison, OUTPUT_DIR / "retrieval_comparison_table.csv")
    logger.info("Saved retrieval_comparison_table.csv")

    # Summary
    logger.info("=== SUMMARY ===")
    for mode in ["hybrid", "graph_only", "vector_only"]:
        avg = comparison["mode_averages"].get(mode, {})
        logger.info(f"{mode}: avg_confidence={avg.get('confidence', 0):.3f}, "
                    f"avg_composite={avg.get('composite_score', 0):.3f}, "
                    f"avg_latency={avg.get('latency_seconds', 0):.1f}s")
    logger.info("=== eval_rag_retrieval.py complete ===")

    return full_results


if __name__ == "__main__":
    main()
