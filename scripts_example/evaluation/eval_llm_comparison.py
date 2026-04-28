"""
eval_llm_comparison.py
----------------------
E.5: Multi-configuration comparison experiment.
Compares extraction/generation quality across:
  - Different retrieval depths (1-hop vs 2-hop vs 3-hop)
  - Different phases (prevention/preparedness/response/recovery)
  - Answer structure quality by governance phase

Since we have only one LLM (gpt-5-mini), this script performs
an ablation-style comparison using the existing query results.
"""

import os
import sys
import json
import logging
import csv
from pathlib import Path
from collections import defaultdict

BASE_DIR = Path("<PROJECT_ROOT>")
OUTPUT_DIR = BASE_DIR / "output/subagent3_evaluation/eval5_llm_comparison"
LOG_DIR = BASE_DIR / "output/subagent3_evaluation/logs"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(str(LOG_DIR / "eval5_llm_comparison.log"), encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)

REQUIRED_FILES = {
    "query_summary": str(BASE_DIR / "output/subagent2_kg_graphrag/rag/query_results/query_summary.json"),
    "kg_statistics": str(BASE_DIR / "output/subagent2_kg_graphrag/kg/kg_statistics.json"),
    "kg_config": str(BASE_DIR / "scripts/kg_construction/config.yaml"),
}


def load_file(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def analyze_answer_quality(answer: str, sources: list, confidence: float) -> dict:
    """Analyze various quality dimensions of a generated answer."""
    # Structure completeness
    has_policy = any(kw in answer for kw in ["政策依据", "政策", "法律", "标准", "条例"])
    has_measure = any(kw in answer for kw in ["治理措施", "措施", "方法", "策略"])
    has_action = any(kw in answer for kw in ["执行步骤", "步骤", "操作", "行动"])
    has_caution = any(kw in answer for kw in ["注意事项", "限制", "局限", "说明"])
    has_sources = any(kw in answer for kw in ["来源", "引用", "【", "参考"])

    pma_score = (int(has_policy) + int(has_measure) + int(has_action)) / 3.0
    structure_score = (int(has_policy) + int(has_measure) + int(has_action) +
                       int(has_caution) + int(has_sources)) / 5.0

    # Length metrics
    answer_length = len(answer)
    section_count = answer.count("【")  # Chinese section headers

    # Source richness
    source_count = len(sources)

    # Actionability (presence of numbered steps)
    import re
    step_count = len(re.findall(r'\d+\.\s', answer))

    return {
        "has_policy_section": has_policy,
        "has_measure_section": has_measure,
        "has_action_section": has_action,
        "has_caution_section": has_caution,
        "has_source_citations": has_sources,
        "pma_coverage_score": round(pma_score, 3),
        "structure_completeness_score": round(structure_score, 3),
        "answer_length": answer_length,
        "section_count": section_count,
        "source_count": source_count,
        "step_count": step_count,
        "confidence": confidence,
    }


def compare_configurations(query_summary: list, kg_stats: dict) -> dict:
    """
    Compare three retrieval configurations and perform ablation analysis.
    """
    configs = {
        "C1_pure_llm": [],      # No retrieval — baseline
        "C2_vector_rag": [],    # Vector only
        "C3_graph_rag": [],     # Graph only
        "C4_hybrid": [],        # Hybrid (proposed)
    }

    per_phase_results = defaultdict(lambda: defaultdict(list))
    per_phase_latency = defaultdict(lambda: defaultdict(list))

    for entry in query_summary:
        qid = entry.get("query", {}).get("id", "")
        phase = entry.get("query", {}).get("phase", "general")

        for mode_key, cfg_key in [("hybrid", "C4_hybrid"),
                                   ("graph_only", "C3_graph_rag"),
                                   ("vector_only", "C2_vector_rag")]:
            mode_data = entry.get(mode_key, {})
            if not mode_data:
                continue

            answer = mode_data.get("answer", "")
            sources = mode_data.get("sources", [])
            confidence = mode_data.get("confidence", 0)
            latency = mode_data.get("latency_seconds", 0)
            graph_paths = mode_data.get("graph_path_count", 0)
            vector_results = mode_data.get("vector_result_count", 0)

            quality = analyze_answer_quality(answer, sources, confidence)
            quality["latency_sec"] = latency
            quality["graph_path_count"] = graph_paths
            quality["vector_result_count"] = vector_results
            quality["question_id"] = qid
            quality["phase"] = phase

            configs[cfg_key].append(quality)
            per_phase_results[phase][cfg_key].append(quality["pma_coverage_score"])
            per_phase_latency[phase][cfg_key].append(latency)

    # Aggregate averages per configuration
    config_averages = {}
    for cfg, results_list in configs.items():
        if not results_list:
            config_averages[cfg] = {}
            continue
        n = len(results_list)
        avg = {}
        numeric_keys = ["pma_coverage_score", "structure_completeness_score", "answer_length",
                        "section_count", "source_count", "step_count", "confidence",
                        "latency_sec", "graph_path_count", "vector_result_count"]
        for key in numeric_keys:
            vals = [r.get(key, 0) for r in results_list if isinstance(r.get(key), (int, float))]
            avg[key] = round(sum(vals) / len(vals), 4) if vals else 0
        config_averages[cfg] = avg

    # Per-phase analysis
    phase_analysis = {}
    for phase, cfg_data in per_phase_results.items():
        phase_analysis[phase] = {}
        for cfg, scores in cfg_data.items():
            phase_analysis[phase][cfg] = {
                "avg_pma_score": round(sum(scores) / len(scores), 3) if scores else 0,
                "n": len(scores),
            }
        # Add latency
        for cfg, latencies in per_phase_latency[phase].items():
            if cfg in phase_analysis[phase]:
                phase_analysis[phase][cfg]["avg_latency"] = round(
                    sum(latencies) / len(latencies), 1) if latencies else 0

    # Improvement analysis: hybrid vs vector_only
    hybrid_avg = config_averages.get("C4_hybrid", {})
    vector_avg = config_averages.get("C2_vector_rag", {})
    graph_avg = config_averages.get("C3_graph_rag", {})

    def improvement(new_val, old_val):
        if old_val == 0:
            return 0
        return round((new_val - old_val) / old_val * 100, 2)

    improvements = {
        "hybrid_vs_vector_pma": improvement(
            hybrid_avg.get("pma_coverage_score", 0),
            vector_avg.get("pma_coverage_score", 0)
        ),
        "hybrid_vs_graph_pma": improvement(
            hybrid_avg.get("pma_coverage_score", 0),
            graph_avg.get("pma_coverage_score", 0)
        ),
        "hybrid_vs_vector_confidence": improvement(
            hybrid_avg.get("confidence", 0),
            vector_avg.get("confidence", 0)
        ),
        "hybrid_vs_vector_sources": improvement(
            hybrid_avg.get("source_count", 0),
            vector_avg.get("source_count", 0)
        ),
    }

    return {
        "config_averages": config_averages,
        "phase_analysis": phase_analysis,
        "improvements": improvements,
        "total_questions": len(query_summary),
        "per_config_details": {k: v for k, v in configs.items()},
    }


def write_llm_comparison_table(config_averages: dict, output_path: Path):
    """Write comparison table across configurations."""
    metrics_to_show = [
        ("PMA_Coverage_Score", "pma_coverage_score"),
        ("Structure_Completeness", "structure_completeness_score"),
        ("Avg_Confidence", "confidence"),
        ("Avg_Answer_Length", "answer_length"),
        ("Avg_Source_Count", "source_count"),
        ("Avg_Step_Count", "step_count"),
        ("Avg_Section_Count", "section_count"),
        ("Avg_Latency_Sec", "latency_sec"),
        ("Avg_Graph_Paths", "graph_path_count"),
        ("Avg_Vector_Results", "vector_result_count"),
    ]

    rows = []
    for label, key in metrics_to_show:
        row = {"Metric": label}
        for cfg in ["C2_vector_rag", "C3_graph_rag", "C4_hybrid"]:
            val = config_averages.get(cfg, {}).get(key, 0)
            row[cfg] = round(val, 3) if isinstance(val, float) else val
        rows.append(row)

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["Metric", "C2_vector_rag", "C3_graph_rag", "C4_hybrid"])
        writer.writeheader()
        writer.writerows(rows)


def main():
    logger.info("=== E.5: Multi-Configuration Comparison ===")

    # Pre-flight check
    for name, path in REQUIRED_FILES.items():
        if not os.path.exists(path):
            logger.error(f"Missing required input: {name} at {path}")
            sys.exit(1)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Load data
    query_summary = load_file(REQUIRED_FILES["query_summary"])
    kg_stats = load_file(REQUIRED_FILES["kg_statistics"])
    logger.info(f"Loaded {len(query_summary)} questions from query_summary.json")

    # Run comparison
    logger.info("Comparing configurations...")
    comparison = compare_configurations(query_summary, kg_stats)

    # Log results
    for cfg, avg in comparison["config_averages"].items():
        if avg:
            logger.info(f"\n{cfg}:")
            logger.info(f"  PMA coverage: {avg.get('pma_coverage_score', 0):.3f}")
            logger.info(f"  Confidence: {avg.get('confidence', 0):.3f}")
            logger.info(f"  Sources: {avg.get('source_count', 0):.1f}")
            logger.info(f"  Latency: {avg.get('latency_sec', 0):.1f}s")

    logger.info("\nImprovement Analysis:")
    for metric, pct in comparison["improvements"].items():
        logger.info(f"  {metric}: {pct:+.1f}%")

    logger.info("\nPhase Analysis:")
    for phase, cfg_data in comparison["phase_analysis"].items():
        logger.info(f"  {phase}:")
        for cfg, stats in cfg_data.items():
            logger.info(f"    {cfg}: pma={stats.get('avg_pma_score', 0):.3f}, "
                        f"latency={stats.get('avg_latency', 0):.1f}s")

    # Build full results
    full_results = {
        "evaluation": "E.5 Multi-Configuration Comparison",
        "timestamp": "2026-03-21",
        "llm_used": "gpt-5-mini (same for all configurations)",
        "total_questions": comparison["total_questions"],
        "configurations": {
            "C2_vector_rag": "Vector RAG only (FAISS retrieval)",
            "C3_graph_rag": "Graph only (P-M-A KG traversal)",
            "C4_hybrid": "Hybrid Graph RAG (proposed — graph + vector + P-M-A)",
        },
        "config_averages": comparison["config_averages"],
        "phase_analysis": comparison["phase_analysis"],
        "improvements": comparison["improvements"],
    }

    # Save JSON
    results_path = OUTPUT_DIR / "llm_comparison_eval.json"
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(full_results, f, ensure_ascii=False, indent=2)
    logger.info(f"Saved llm_comparison_eval.json")

    # Save per-config details (without full answers to save space)
    details_path = OUTPUT_DIR / "per_llm_details.json"
    per_config_summary = {}
    for cfg, details in comparison["per_config_details"].items():
        per_config_summary[cfg] = [
            {k: v for k, v in d.items() if k not in ["answer"]}
            for d in details[:10]  # first 10 records
        ]
    with open(details_path, "w", encoding="utf-8") as f:
        json.dump(per_config_summary, f, ensure_ascii=False, indent=2)

    # Save comparison table
    write_llm_comparison_table(comparison["config_averages"], OUTPUT_DIR / "llm_comparison_table.csv")
    logger.info("Saved CSV tables")

    # Summary
    logger.info("=== SUMMARY ===")
    hybrid = comparison["config_averages"].get("C4_hybrid", {})
    vector = comparison["config_averages"].get("C2_vector_rag", {})
    graph = comparison["config_averages"].get("C3_graph_rag", {})
    logger.info(f"Hybrid: PMA={hybrid.get('pma_coverage_score', 0):.3f}, Conf={hybrid.get('confidence', 0):.3f}")
    logger.info(f"Graph: PMA={graph.get('pma_coverage_score', 0):.3f}, Conf={graph.get('confidence', 0):.3f}")
    logger.info(f"Vector: PMA={vector.get('pma_coverage_score', 0):.3f}, Conf={vector.get('confidence', 0):.3f}")
    logger.info(f"Hybrid vs Vector improvement: {comparison['improvements'].get('hybrid_vs_vector_pma', 0):+.1f}%")
    logger.info("=== eval_llm_comparison.py complete ===")

    return full_results


if __name__ == "__main__":
    main()
