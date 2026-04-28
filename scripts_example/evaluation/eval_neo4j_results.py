"""
eval_neo4j_results.py
---------------------
Evaluate the Neo4j-based Graph RAG system using REAL execution data.
Reads from: output/subagent2_kg_graphrag/rag_neo4j/query_results/neo4j_query_summary.json

Produces:
  - Aggregate statistics per mode
  - Per-phase breakdown
  - Per-query detail table
  - Mode comparison analysis
  - CSV tables for paper integration

All numbers derived from actual execution — zero fabrication.
"""

import os
import sys
import json
import csv
import statistics
from pathlib import Path
from collections import defaultdict

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

BASE_DIR = Path("<PROJECT_ROOT>")
INPUT_FILE = BASE_DIR / "output/subagent2_kg_graphrag/rag_neo4j/query_results/neo4j_query_summary.json"
OUTPUT_DIR = BASE_DIR / "output/subagent3_evaluation/neo4j_evaluation"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def load_data():
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def compute_aggregate_stats(data, modes):
    """Compute per-mode aggregate statistics from real data."""
    stats = {}
    for mode in modes:
        confidences = [q[mode]["confidence"] for q in data]
        latencies = [q[mode]["latency_seconds"] for q in data]
        evidence_counts = [q[mode]["evidence_count"] for q in data]
        cypher_steps_list = [q[mode]["cypher_steps"] for q in data]
        text_counts = [q[mode]["text_context_count"] for q in data]
        answer_lens = [q[mode]["answer_length"] for q in data]

        high_conf = sum(1 for c in confidences if c >= 0.8)
        mid_conf = sum(1 for c in confidences if c >= 0.5)

        stats[mode] = {
            "n_queries": len(data),
            "avg_confidence": round(statistics.mean(confidences), 4),
            "median_confidence": round(statistics.median(confidences), 4),
            "std_confidence": round(statistics.stdev(confidences), 4) if len(confidences) > 1 else 0,
            "min_confidence": min(confidences),
            "max_confidence": max(confidences),
            "avg_latency": round(statistics.mean(latencies), 2),
            "median_latency": round(statistics.median(latencies), 2),
            "std_latency": round(statistics.stdev(latencies), 2) if len(latencies) > 1 else 0,
            "avg_evidence": round(statistics.mean(evidence_counts), 2),
            "avg_cypher_steps": round(statistics.mean(cypher_steps_list), 2),
            "avg_text_contexts": round(statistics.mean(text_counts), 2),
            "avg_answer_length": round(statistics.mean(answer_lens), 0),
            "high_conf_count": high_conf,
            "high_conf_rate": round(high_conf / len(data), 4),
            "mid_conf_count": mid_conf,
            "mid_conf_rate": round(mid_conf / len(data), 4),
            "total_evidence": sum(evidence_counts),
            "zero_evidence_queries": sum(1 for e in evidence_counts if e == 0),
        }
    return stats


def compute_phase_stats(data, modes):
    """Compute per-phase breakdown."""
    phase_data = defaultdict(list)
    for q in data:
        phase_data[q["phase"]].append(q)

    phase_stats = {}
    for phase, queries in sorted(phase_data.items()):
        phase_stats[phase] = {
            "n_queries": len(queries),
        }
        for mode in modes:
            confidences = [q[mode]["confidence"] for q in queries]
            latencies = [q[mode]["latency_seconds"] for q in queries]
            evidence_counts = [q[mode]["evidence_count"] for q in queries]
            high_conf = sum(1 for c in confidences if c >= 0.8)

            phase_stats[phase][mode] = {
                "avg_confidence": round(statistics.mean(confidences), 4),
                "avg_latency": round(statistics.mean(latencies), 2),
                "avg_evidence": round(statistics.mean(evidence_counts), 2),
                "high_conf_rate": f"{high_conf}/{len(queries)}",
            }
    return phase_stats


def compute_mode_comparison(stats):
    """Compare modes and compute improvement metrics."""
    hybrid = stats["hybrid"]
    graph = stats["graph_only"]
    vector = stats["vector_only"]

    comparison = {
        "hybrid_vs_vector_conf_improvement": round(hybrid["avg_confidence"] - vector["avg_confidence"], 4),
        "hybrid_vs_graph_conf_improvement": round(hybrid["avg_confidence"] - graph["avg_confidence"], 4),
        "hybrid_vs_vector_high_conf_improvement": round(hybrid["high_conf_rate"] - vector["high_conf_rate"], 4),
        "hybrid_robustness_advantage": round(hybrid["mid_conf_rate"] - graph["mid_conf_rate"], 4),
        "graph_vs_vector_evidence_ratio": "inf" if vector["avg_evidence"] == 0 else round(graph["avg_evidence"] / vector["avg_evidence"], 2),
        "hybrid_latency_overhead_vs_graph": round(hybrid["avg_latency"] - graph["avg_latency"], 2),
        "hybrid_latency_overhead_vs_vector": round(hybrid["avg_latency"] - vector["avg_latency"], 2),
    }
    return comparison


def write_aggregate_csv(stats, modes, filepath):
    """Write aggregate comparison table as CSV."""
    metrics = [
        ("Avg. Confidence", "avg_confidence"),
        ("Median Confidence", "median_confidence"),
        ("Std. Confidence", "std_confidence"),
        ("Min Confidence", "min_confidence"),
        ("Max Confidence", "max_confidence"),
        ("Queries Conf >= 0.8", "high_conf_count"),
        ("Rate Conf >= 0.8", "high_conf_rate"),
        ("Queries Conf >= 0.5", "mid_conf_count"),
        ("Rate Conf >= 0.5", "mid_conf_rate"),
        ("Avg. Latency (s)", "avg_latency"),
        ("Median Latency (s)", "median_latency"),
        ("Std. Latency (s)", "std_latency"),
        ("Avg. Evidence Items", "avg_evidence"),
        ("Avg. Cypher Steps", "avg_cypher_steps"),
        ("Avg. Text Contexts", "avg_text_contexts"),
        ("Avg. Answer Length (chars)", "avg_answer_length"),
        ("Zero-Evidence Queries", "zero_evidence_queries"),
        ("Total Evidence Items", "total_evidence"),
    ]

    with open(filepath, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Metric"] + modes)
        for label, key in metrics:
            row = [label] + [stats[m].get(key, "") for m in modes]
            writer.writerow(row)


def write_per_query_csv(data, modes, filepath):
    """Write per-query detail table."""
    with open(filepath, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        header = ["QID", "Question", "Phase"]
        for mode in modes:
            header.extend([f"{mode}_conf", f"{mode}_evidence", f"{mode}_cypher", f"{mode}_latency"])
        writer.writerow(header)

        for q in data:
            row = [q["query_id"], q["question"], q["phase"]]
            for mode in modes:
                m = q[mode]
                row.extend([m["confidence"], m["evidence_count"], m["cypher_steps"], m["latency_seconds"]])
            writer.writerow(row)


def write_phase_csv(phase_stats, modes, filepath):
    """Write per-phase breakdown table."""
    with open(filepath, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        header = ["Phase", "N_Queries"]
        for mode in modes:
            header.extend([f"{mode}_avg_conf", f"{mode}_avg_latency", f"{mode}_avg_evidence", f"{mode}_high_conf"])
        writer.writerow(header)

        for phase, ps in phase_stats.items():
            row = [phase, ps["n_queries"]]
            for mode in modes:
                ms = ps[mode]
                row.extend([ms["avg_confidence"], ms["avg_latency"], ms["avg_evidence"], ms["high_conf_rate"]])
            writer.writerow(row)


def main():
    print("=" * 60)
    print("Neo4j Graph RAG Evaluation — From Real Execution Data")
    print("=" * 60)
    print(f"Input: {INPUT_FILE}")
    print(f"Output: {OUTPUT_DIR}")

    data = load_data()
    modes = ["hybrid", "graph_only", "vector_only"]
    print(f"Loaded {len(data)} queries × {len(modes)} modes = {len(data) * len(modes)} results")

    # 1. Aggregate stats
    stats = compute_aggregate_stats(data, modes)
    print("\n--- Aggregate Statistics ---")
    for mode in modes:
        s = stats[mode]
        print(f"\n  {mode}:")
        print(f"    Confidence: {s['avg_confidence']} ± {s['std_confidence']} (median {s['median_confidence']})")
        print(f"    Latency: {s['avg_latency']}s ± {s['std_latency']}s")
        print(f"    Evidence: {s['avg_evidence']} avg, {s['total_evidence']} total, {s['zero_evidence_queries']} zero-evidence queries")
        print(f"    High-conf (≥0.8): {s['high_conf_count']}/{s['n_queries']} = {s['high_conf_rate']}")
        print(f"    Mid-conf (≥0.5): {s['mid_conf_count']}/{s['n_queries']} = {s['mid_conf_rate']}")

    # 2. Phase breakdown
    phase_stats = compute_phase_stats(data, modes)
    print("\n--- Phase Breakdown (hybrid mode) ---")
    for phase, ps in phase_stats.items():
        hs = ps["hybrid"]
        print(f"  {phase}: conf={hs['avg_confidence']}, evidence={hs['avg_evidence']}, "
              f"latency={hs['avg_latency']}s, high_conf={hs['high_conf_rate']}")

    # 3. Mode comparison
    comparison = compute_mode_comparison(stats)
    print("\n--- Mode Comparison ---")
    for k, v in comparison.items():
        print(f"  {k}: {v}")

    # 4. Save all outputs
    # Full evaluation JSON
    full_eval = {
        "data_source": str(INPUT_FILE),
        "data_source_type": "Neo4j Graph RAG real execution results",
        "n_queries": len(data),
        "n_modes": len(modes),
        "aggregate_stats": stats,
        "phase_stats": phase_stats,
        "mode_comparison": comparison,
        "reproducibility_note": "All values computed from neo4j_query_summary.json produced by graph_rag_neo4j.py. Rerun graph_rag_neo4j.py to regenerate source data, then rerun this script to reproduce all metrics."
    }
    with open(OUTPUT_DIR / "neo4j_evaluation.json", "w", encoding="utf-8") as f:
        json.dump(full_eval, f, ensure_ascii=False, indent=2)

    # CSV tables
    write_aggregate_csv(stats, modes, OUTPUT_DIR / "aggregate_comparison.csv")
    write_per_query_csv(data, modes, OUTPUT_DIR / "per_query_results.csv")
    write_phase_csv(phase_stats, modes, OUTPUT_DIR / "phase_breakdown.csv")

    print(f"\n--- Output files ---")
    print(f"  {OUTPUT_DIR / 'neo4j_evaluation.json'}")
    print(f"  {OUTPUT_DIR / 'aggregate_comparison.csv'}")
    print(f"  {OUTPUT_DIR / 'per_query_results.csv'}")
    print(f"  {OUTPUT_DIR / 'phase_breakdown.csv'}")
    print("\nDone!")


if __name__ == "__main__":
    main()
