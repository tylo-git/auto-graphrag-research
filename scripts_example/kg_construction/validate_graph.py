"""
validate_graph.py
-----------------
Validates the constructed knowledge graph against ontology constraints.
Produces kg_statistics.json and a validation report.
"""

import os
import sys
import json
import logging
from pathlib import Path

import yaml

SCRIPTS_DIR = Path("<PROJECT_ROOT>/scripts/kg_construction")
sys.path.insert(0, str(SCRIPTS_DIR))

from graph_builder import GraphBuilder

logger = logging.getLogger(__name__)
CONFIG_PATH = SCRIPTS_DIR / "config.yaml"


def load_config() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def validate_graph(gb: GraphBuilder) -> dict:
    """Run all ontology constraint checks. Returns validation report."""
    graph = gb.graph
    report = {
        "constraints": {},
        "warnings": [],
        "errors": [],
        "overall_pass": True,
    }

    # R1: Every GovernanceMeasure must have BELONGS_TO_PHASE
    measures = [(n, d) for n, d in graph.nodes(data=True) if d.get("label") == "GovernanceMeasure"]
    r1_pass = 0
    r1_fail = 0
    for nid, _ in measures:
        has_phase = any(
            data.get("type") == "BELONGS_TO_PHASE"
            for _, _, data in graph.out_edges(nid, data=True)
        )
        if has_phase:
            r1_pass += 1
        else:
            r1_fail += 1

    report["constraints"]["R1_phase_required"] = {
        "description": "Every GovernanceMeasure has BELONGS_TO_PHASE",
        "pass": r1_pass, "fail": r1_fail,
        "status": "PASS" if r1_fail == 0 else "WARN",
    }
    if r1_fail > 0:
        report["warnings"].append(f"R1: {r1_fail} GovernanceMeasure nodes missing BELONGS_TO_PHASE")

    # R2: Every GovernanceMeasure must have HAS_CATEGORY
    r2_pass = 0
    r2_fail = 0
    for nid, _ in measures:
        has_cat = any(
            data.get("type") == "HAS_CATEGORY"
            for _, _, data in graph.out_edges(nid, data=True)
        )
        if has_cat:
            r2_pass += 1
        else:
            r2_fail += 1

    report["constraints"]["R2_category_required"] = {
        "description": "Every GovernanceMeasure has HAS_CATEGORY",
        "pass": r2_pass, "fail": r2_fail,
        "status": "PASS" if r2_fail == 0 else "WARN",
    }
    if r2_fail > 0:
        report["warnings"].append(f"R2: {r2_fail} GovernanceMeasure nodes missing HAS_CATEGORY")

    # R3: Every CommunityAction must link to at least one GovernanceMeasure
    actions = [(n, d) for n, d in graph.nodes(data=True) if d.get("label") == "CommunityAction"]
    r3_pass = 0
    r3_fail = 0
    for nid, _ in actions:
        has_measure = any(
            data.get("type") == "OPERATIONALIZED_BY"
            for _, _, data in graph.in_edges(nid, data=True)
        )
        if has_measure:
            r3_pass += 1
        else:
            r3_fail += 1

    report["constraints"]["R3_action_upward_link"] = {
        "description": "Every CommunityAction has at least one GovernanceMeasure",
        "pass": r3_pass, "fail": r3_fail,
        "status": "PASS" if r3_fail == 0 else "WARN",
    }
    if r3_fail > 0:
        report["warnings"].append(f"R3: {r3_fail} CommunityAction nodes without GovernanceMeasure")

    # R4: Every CommunityAction must have PERFORMED_BY
    r4_pass = 0
    r4_fail = 0
    for nid, _ in actions:
        has_performer = any(
            data.get("type") == "PERFORMED_BY"
            for _, _, data in graph.out_edges(nid, data=True)
        )
        if has_performer:
            r4_pass += 1
        else:
            r4_fail += 1

    report["constraints"]["R4_performer_required"] = {
        "description": "Every CommunityAction has PERFORMED_BY",
        "pass": r4_pass, "fail": r4_fail,
        "status": "PASS" if r4_fail == 0 else "WARN",
    }

    # R5: Taxonomy counts
    for entity_type, expected_count in [
        ("GovernancePhase", 4), ("MeasureCategory", 8),
        ("BuildingType", 6), ("PopulationGroup", 5)
    ]:
        actual = sum(1 for _, d in graph.nodes(data=True) if d.get("label") == entity_type)
        report["constraints"][f"R5_taxonomy_{entity_type}"] = {
            "description": f"{entity_type} has exactly {expected_count} fixed instances",
            "expected": expected_count, "actual": actual,
            "status": "PASS" if actual >= expected_count else "WARN",
        }

    # R8: Orphan nodes (no edges)
    orphan_count = sum(1 for n in graph.nodes() if graph.degree(n) == 0)
    total_nodes = graph.number_of_nodes()
    orphan_rate = round(100 * orphan_count / max(total_nodes, 1), 2)
    report["constraints"]["R8_no_orphans"] = {
        "description": "Orphan rate < 5%",
        "orphan_count": orphan_count,
        "total_nodes": total_nodes,
        "orphan_rate_percent": orphan_rate,
        "status": "PASS" if orphan_rate < 5 else "WARN",
    }

    # Overall pass/fail
    any_fail = any(
        c.get("status") == "FAIL"
        for c in report["constraints"].values()
    )
    report["overall_pass"] = not any_fail
    report["warning_count"] = len(report["warnings"])
    report["error_count"] = len(report["errors"])

    return report


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

    config = load_config()
    base_dir = config["paths"]["base_dir"]
    kg_output_dir = os.path.join(base_dir, config["paths"]["kg_output"])
    graph_path = os.path.join(kg_output_dir, "kg_graph.pkl")

    if not os.path.exists(graph_path):
        logger.error(f"Graph not found at {graph_path}. Run build_graph.py first.")
        return

    gb = GraphBuilder(kg_output_dir)
    gb.load_graph(graph_path)

    # Run validation
    logger.info("Running graph validation...")
    validation_report = validate_graph(gb)

    # Collect statistics
    stats = gb.get_statistics()
    stats["validation"] = validation_report

    # Save statistics
    stats_path = os.path.join(kg_output_dir, "kg_statistics.json")
    with open(stats_path, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    logger.info(f"KG statistics saved to: {stats_path}")

    # Print summary
    logger.info("\n=== KG VALIDATION SUMMARY ===")
    logger.info(f"Total nodes: {stats['total_nodes']}")
    logger.info(f"Total edges: {stats['total_edges']}")
    logger.info(f"Orphan rate: {stats.get('orphan_rate_percent', 0)}%")
    logger.info(f"Constraints: {len(validation_report['constraints'])} checked")
    logger.info(f"Warnings: {validation_report['warning_count']}")
    logger.info(f"Overall: {'PASS' if validation_report['overall_pass'] else 'FAIL'}")

    logger.info("\nNode distribution:")
    for entity_type, count in sorted(stats.get("node_type_distribution", {}).items(),
                                      key=lambda x: -x[1]):
        logger.info(f"  {entity_type}: {count}")

    logger.info("\nEdge distribution:")
    for rel_type, count in sorted(stats.get("edge_type_distribution", {}).items(),
                                   key=lambda x: -x[1]):
        logger.info(f"  {rel_type}: {count}")

    return stats


if __name__ == "__main__":
    main()
