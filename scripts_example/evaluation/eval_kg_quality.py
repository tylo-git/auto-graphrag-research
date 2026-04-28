"""
eval_kg_quality.py
------------------
E.2 (KG part): Evaluate knowledge graph quality using NetworkX graph.
Computes schema coverage, taxonomy distribution, graph connectivity,
deduplication quality, and provenance completeness.
"""

import os
import sys
import json
import logging
import csv
import pickle
from pathlib import Path
from collections import Counter, defaultdict

BASE_DIR = Path("<PROJECT_ROOT>")
OUTPUT_DIR = BASE_DIR / "output/subagent3_evaluation/eval2_kg_quality"
LOG_DIR = BASE_DIR / "output/subagent3_evaluation/logs"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(str(LOG_DIR / "eval2_kg_quality.log"), encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)

REQUIRED_FILES = {
    "kg_statistics": str(BASE_DIR / "output/subagent2_kg_graphrag/kg/kg_statistics.json"),
    "kg_graph": str(BASE_DIR / "output/subagent2_kg_graphrag/kg/kg_graph.pkl"),
}

# Ontology definitions
ONTOLOGY_ENTITY_TYPES = {
    "PolicyDocument": {"layer": "Policy", "category": "Core"},
    "PolicyClause": {"layer": "Policy", "category": "Core"},
    "TechnicalStandard": {"layer": "Policy", "category": "Core"},
    "GovernanceMeasure": {"layer": "Measure", "category": "Core"},
    "MeasureCategory": {"layer": "Measure", "category": "Taxonomy"},
    "GovernancePhase": {"layer": "Measure", "category": "Taxonomy"},
    "CommunityAction": {"layer": "Action", "category": "Core"},
    "ExecutionStep": {"layer": "Action", "category": "Detail"},
    "ResourceRequirement": {"layer": "Action", "category": "Detail"},
    "CommunityOrganization": {"layer": "Supporting", "category": "Supporting"},
    "EarthquakeScenario": {"layer": "Supporting", "category": "Supporting"},
    "CaseStudy": {"layer": "Supporting", "category": "Supporting"},
    "BuildingType": {"layer": "Supporting", "category": "Taxonomy"},
    "PopulationGroup": {"layer": "Supporting", "category": "Taxonomy"},
    "DocumentSource": {"layer": "Provenance", "category": "Provenance"},
}

ONTOLOGY_RELATION_TYPES = [
    "CONTAINS", "MANDATES", "OPERATIONALIZED_BY", "BELONGS_TO_PHASE",
    "HAS_CATEGORY", "APPLIES_TO_BUILDING", "TARGETS_POPULATION",
    "HAS_STEP", "REQUIRES_RESOURCE", "DEPENDS_ON",
    "PERFORMED_BY", "COORDINATES_WITH", "APPLICABLE_UNDER",
    "DEMONSTRATED_IN", "DOCUMENTED_IN", "REFERENCES",
]

GOVERNANCE_PHASE_NAMES = ["预防", "准备", "响应", "恢复"]
MEASURE_CATEGORY_NAMES = [
    "风险评估与监测", "建筑抗震设防", "应急预案与演练",
    "物资与资源管理", "疏散与避难管理", "搜救与医疗响应",
    "信息与通讯", "灾后恢复与重建",
]


def load_kg_statistics(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_kg_graph(path: str):
    with open(path, "rb") as f:
        return pickle.load(f)


def compute_schema_coverage(kg_stats: dict) -> dict:
    """Compare actual KG types vs ontology-defined types."""
    node_dist = kg_stats.get("node_type_distribution", {})
    edge_dist = kg_stats.get("edge_type_distribution", {})

    entity_coverage = {}
    for etype, meta in ONTOLOGY_ENTITY_TYPES.items():
        actual_count = node_dist.get(etype, 0)
        entity_coverage[etype] = {
            "layer": meta["layer"],
            "category": meta["category"],
            "defined_in_ontology": True,
            "actual_count": actual_count,
            "covered": actual_count > 0,
        }

    relation_coverage = {}
    for rtype in ONTOLOGY_RELATION_TYPES:
        actual_count = edge_dist.get(rtype, 0)
        relation_coverage[rtype] = {
            "defined_in_ontology": True,
            "actual_count": actual_count,
            "covered": actual_count > 0,
        }

    # Coverage rates
    entity_covered = sum(1 for v in entity_coverage.values() if v["covered"])
    relation_covered = sum(1 for v in relation_coverage.values() if v["covered"])

    return {
        "entity_types": entity_coverage,
        "relation_types": relation_coverage,
        "entity_coverage_rate": round(entity_covered / len(entity_coverage), 4),
        "relation_coverage_rate": round(relation_covered / len(relation_coverage), 4),
        "entity_covered_count": entity_covered,
        "entity_total": len(entity_coverage),
        "relation_covered_count": relation_covered,
        "relation_total": len(relation_coverage),
    }


def compute_graph_connectivity(G, kg_stats: dict) -> dict:
    """Analyze graph connectivity: orphan nodes, degrees, components."""
    try:
        import networkx as nx

        node_dist = kg_stats.get("node_type_distribution", {})
        total_nodes = kg_stats.get("total_nodes", 0)
        orphan_count = kg_stats.get("orphan_nodes", 0)
        orphan_rate = kg_stats.get("orphan_rate_percent", 0.0) / 100.0

        # Per-type connectivity from graph
        type_degrees = defaultdict(list)
        type_orphans = defaultdict(int)

        for node_id, data in G.nodes(data=True):
            label = data.get("label", "Unknown")
            degree = G.degree(node_id)
            type_degrees[label].append(degree)
            if degree == 0:
                type_orphans[label] += 1

        connectivity_per_type = {}
        for etype in ONTOLOGY_ENTITY_TYPES:
            degrees = type_degrees.get(etype, [])
            total = len(degrees)
            orphans = type_orphans.get(etype, 0)
            avg_deg = sum(degrees) / total if total > 0 else 0
            max_deg = max(degrees) if degrees else 0

            connectivity_per_type[etype] = {
                "total_nodes": total,
                "orphan_count": orphans,
                "orphan_rate": round(orphans / total, 4) if total > 0 else 0,
                "avg_degree": round(avg_deg, 2),
                "max_degree": max_deg,
            }

        # Connected components (undirected)
        G_undirected = G.to_undirected() if hasattr(G, "to_undirected") else G
        components = list(nx.connected_components(G_undirected))
        largest_component_size = max(len(c) for c in components) if components else 0

        return {
            "total_nodes": total_nodes,
            "total_orphan_nodes": orphan_count,
            "overall_orphan_rate": round(orphan_rate, 4),
            "overall_orphan_rate_pct": round(orphan_rate * 100, 2),
            "num_connected_components": len(components),
            "largest_component_size": largest_component_size,
            "largest_component_pct": round(largest_component_size / total_nodes * 100, 2) if total_nodes > 0 else 0,
            "per_type": connectivity_per_type,
        }
    except Exception as e:
        logger.warning(f"Graph connectivity analysis error: {e}")
        return {"error": str(e), "total_nodes": kg_stats.get("total_nodes", 0)}


def compute_taxonomy_distribution(G) -> dict:
    """Analyze distribution of nodes across taxonomy categories."""
    phase_dist = Counter()
    category_dist = Counter()

    for node_id, data in G.nodes(data=True):
        label = data.get("label", "")
        if label == "GovernancePhase":
            name = data.get("name", "Unknown")
            phase_dist[name] += 1
        elif label == "MeasureCategory":
            name = data.get("name", "Unknown")
            category_dist[name] += 1

    # Count how many GovernanceMeasures belong to each phase
    phase_measure_counts = Counter()
    for u, v, edge_data in G.edges(data=True):
        rel_type = edge_data.get("relation", "")
        if rel_type == "BELONGS_TO_PHASE":
            # v is the phase node
            v_data = G.nodes.get(v, {})
            if v_data.get("label") == "GovernancePhase":
                phase_name = v_data.get("name", "Unknown")
                phase_measure_counts[phase_name] += 1

    # Count GovernanceMeasures per category
    cat_measure_counts = Counter()
    for u, v, edge_data in G.edges(data=True):
        rel_type = edge_data.get("relation", "")
        if rel_type == "HAS_CATEGORY":
            v_data = G.nodes.get(v, {})
            if v_data.get("label") == "MeasureCategory":
                cat_name = v_data.get("name", "Unknown")
                cat_measure_counts[cat_name] += 1

    total_phase_links = sum(phase_measure_counts.values())
    total_cat_links = sum(cat_measure_counts.values())

    phase_distribution = {}
    for phase in GOVERNANCE_PHASE_NAMES:
        count = phase_measure_counts.get(phase, 0)
        phase_distribution[phase] = {
            "measure_count": count,
            "percentage": round(count / total_phase_links * 100, 1) if total_phase_links > 0 else 0,
        }

    cat_distribution = {}
    for cat in MEASURE_CATEGORY_NAMES:
        count = cat_measure_counts.get(cat, 0)
        cat_distribution[cat] = {
            "measure_count": count,
            "percentage": round(count / total_cat_links * 100, 1) if total_cat_links > 0 else 0,
        }

    return {
        "phase_distribution": phase_distribution,
        "category_distribution": cat_distribution,
        "total_phase_links": total_phase_links,
        "total_category_links": total_cat_links,
    }


def compute_provenance_completeness(G) -> dict:
    """Check how many nodes have source_docs property."""
    total_core = 0
    with_provenance = 0
    documented_in_links = 0

    for node_id, data in G.nodes(data=True):
        label = data.get("label", "")
        if label in ["GovernanceMeasure", "CommunityAction", "PolicyClause", "ExecutionStep"]:
            total_core += 1
            source_docs = data.get("source_docs", "")
            if source_docs and str(source_docs).strip() and str(source_docs) != "[]":
                with_provenance += 1

    for u, v, edge_data in G.edges(data=True):
        if edge_data.get("relation") == "DOCUMENTED_IN":
            documented_in_links += 1

    provenance_rate = with_provenance / total_core if total_core > 0 else 0

    return {
        "core_entities_checked": total_core,
        "entities_with_source_docs": with_provenance,
        "provenance_rate": round(provenance_rate, 4),
        "provenance_rate_pct": round(provenance_rate * 100, 2),
        "documented_in_edges": documented_in_links,
    }


def write_schema_coverage_table(schema_coverage: dict, output_path: Path):
    rows = []
    for etype, data in schema_coverage["entity_types"].items():
        rows.append({
            "Type": etype,
            "Category": "Entity",
            "Layer": data["layer"],
            "Ontology_Category": data["category"],
            "Defined_in_Ontology": "Yes",
            "Actual_Count": data["actual_count"],
            "Coverage": "100%" if data["covered"] else "0%",
        })
    for rtype, data in schema_coverage["relation_types"].items():
        rows.append({
            "Type": rtype,
            "Category": "Relationship",
            "Layer": "Cross-layer",
            "Ontology_Category": "Relationship",
            "Defined_in_Ontology": "Yes",
            "Actual_Count": data["actual_count"],
            "Coverage": "100%" if data["covered"] else "0%",
        })

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["Type", "Category", "Layer", "Ontology_Category",
                                                "Defined_in_Ontology", "Actual_Count", "Coverage"])
        writer.writeheader()
        writer.writerows(rows)


def write_taxonomy_distribution_table(taxonomy: dict, output_path: Path):
    rows = []
    for phase, data in taxonomy["phase_distribution"].items():
        rows.append({
            "Taxonomy_Type": "GovernancePhase",
            "Category": phase,
            "Linked_Measures": data["measure_count"],
            "Percentage": f"{data['percentage']}%",
        })
    for cat, data in taxonomy["category_distribution"].items():
        rows.append({
            "Taxonomy_Type": "MeasureCategory",
            "Category": cat,
            "Linked_Measures": data["measure_count"],
            "Percentage": f"{data['percentage']}%",
        })

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["Taxonomy_Type", "Category", "Linked_Measures", "Percentage"])
        writer.writeheader()
        writer.writerows(rows)


def write_connectivity_table(connectivity: dict, output_path: Path):
    rows = []
    per_type = connectivity.get("per_type", {})
    for etype, data in per_type.items():
        rows.append({
            "Node_Type": etype,
            "Total_Nodes": data["total_nodes"],
            "Orphan_Count": data["orphan_count"],
            "Orphan_Rate": f"{data['orphan_rate']*100:.1f}%",
            "Avg_Degree": data["avg_degree"],
            "Max_Degree": data["max_degree"],
        })

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["Node_Type", "Total_Nodes", "Orphan_Count",
                                                "Orphan_Rate", "Avg_Degree", "Max_Degree"])
        writer.writeheader()
        writer.writerows(rows)


def main():
    logger.info("=== E.2: KG Quality Evaluation ===")

    # Pre-flight check
    for name, path in REQUIRED_FILES.items():
        if not os.path.exists(path):
            logger.error(f"Missing required input: {name} at {path}")
            sys.exit(1)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Load data
    logger.info("Loading kg_statistics.json...")
    kg_stats = load_kg_statistics(REQUIRED_FILES["kg_statistics"])
    logger.info(f"KG: {kg_stats['total_nodes']} nodes, {kg_stats['total_edges']} edges")

    logger.info("Loading kg_graph.pkl...")
    G = load_kg_graph(REQUIRED_FILES["kg_graph"])
    logger.info(f"Graph loaded: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")

    # 2.1 Schema Coverage
    logger.info("Computing schema coverage...")
    schema_coverage = compute_schema_coverage(kg_stats)
    logger.info(f"Entity type coverage: {schema_coverage['entity_covered_count']}/{schema_coverage['entity_total']} "
                f"({schema_coverage['entity_coverage_rate']*100:.1f}%)")
    logger.info(f"Relation type coverage: {schema_coverage['relation_covered_count']}/{schema_coverage['relation_total']} "
                f"({schema_coverage['relation_coverage_rate']*100:.1f}%)")

    # 2.2 Taxonomy Distribution
    logger.info("Computing taxonomy distribution...")
    taxonomy = compute_taxonomy_distribution(G)
    logger.info("Phase distribution:")
    for phase, data in taxonomy["phase_distribution"].items():
        logger.info(f"  {phase}: {data['measure_count']} measures ({data['percentage']}%)")

    # 2.3 Graph Connectivity
    logger.info("Computing graph connectivity...")
    connectivity = compute_graph_connectivity(G, kg_stats)
    logger.info(f"Overall orphan rate: {connectivity['overall_orphan_rate_pct']:.2f}%")
    logger.info(f"Connected components: {connectivity.get('num_connected_components', 'N/A')}")
    logger.info(f"Largest component: {connectivity.get('largest_component_pct', 'N/A')}% of nodes")

    # 2.4 Deduplication Quality
    merge_ops = kg_stats.get("merge_operations", 0)
    create_ops = kg_stats.get("create_operations", 0)
    dedup_rate = merge_ops / (merge_ops + create_ops) * 100 if (merge_ops + create_ops) > 0 else 0
    logger.info(f"Deduplication: {merge_ops} merges / {create_ops + merge_ops} total operations = {dedup_rate:.1f}% dedup rate")

    # 2.5 Provenance Completeness
    logger.info("Computing provenance completeness...")
    provenance = compute_provenance_completeness(G)
    logger.info(f"Provenance: {provenance['provenance_rate_pct']:.1f}% of core entities have source_docs")
    logger.info(f"DOCUMENTED_IN edges: {provenance['documented_in_edges']}")

    # Build full results
    full_results = {
        "evaluation": "E.2 Knowledge Graph Quality",
        "timestamp": "2026-03-21",
        "kg_statistics": {
            "total_nodes": kg_stats["total_nodes"],
            "total_edges": kg_stats["total_edges"],
            "node_type_distribution": kg_stats["node_type_distribution"],
            "edge_type_distribution": kg_stats["edge_type_distribution"],
            "orphan_nodes": kg_stats["orphan_nodes"],
            "orphan_rate_percent": kg_stats["orphan_rate_percent"],
            "merge_operations": kg_stats["merge_operations"],
            "create_operations": kg_stats["create_operations"],
        },
        "schema_coverage": {
            "entity_coverage_rate": schema_coverage["entity_coverage_rate"],
            "relation_coverage_rate": schema_coverage["relation_coverage_rate"],
            "entity_covered": schema_coverage["entity_covered_count"],
            "entity_total": schema_coverage["entity_total"],
            "relation_covered": schema_coverage["relation_covered_count"],
            "relation_total": schema_coverage["relation_total"],
        },
        "taxonomy_distribution": taxonomy,
        "graph_connectivity": connectivity,
        "deduplication": {
            "merge_operations": merge_ops,
            "create_operations": create_ops,
            "dedup_rate_pct": round(dedup_rate, 2),
        },
        "provenance_completeness": provenance,
        "cross_layer_links": {
            "policy_to_measure": kg_stats.get("cross_layer_policy_measure_links", 0),
            "measure_to_action": kg_stats.get("cross_layer_measure_action_links", 0),
        },
    }

    # Save JSON
    results_path = OUTPUT_DIR / "kg_quality_eval.json"
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(full_results, f, ensure_ascii=False, indent=2)
    logger.info(f"Saved kg_quality_eval.json")

    # Save CSV tables
    write_schema_coverage_table(schema_coverage, OUTPUT_DIR / "schema_coverage_table.csv")
    write_taxonomy_distribution_table(taxonomy, OUTPUT_DIR / "taxonomy_distribution_table.csv")
    write_connectivity_table(connectivity, OUTPUT_DIR / "connectivity_table.csv")
    logger.info("Saved CSV tables")

    # Summary
    logger.info("=== SUMMARY ===")
    logger.info(f"Total nodes: {kg_stats['total_nodes']}")
    logger.info(f"Total edges: {kg_stats['total_edges']}")
    logger.info(f"Entity type coverage: {schema_coverage['entity_coverage_rate']*100:.1f}%")
    logger.info(f"Relation type coverage: {schema_coverage['relation_coverage_rate']*100:.1f}%")
    logger.info(f"Orphan rate: {kg_stats['orphan_rate_percent']:.2f}%")
    logger.info(f"Dedup rate: {dedup_rate:.1f}%")
    logger.info(f"Provenance rate: {provenance['provenance_rate_pct']:.1f}%")
    logger.info("=== eval_kg_quality.py complete ===")

    return full_results


if __name__ == "__main__":
    main()
