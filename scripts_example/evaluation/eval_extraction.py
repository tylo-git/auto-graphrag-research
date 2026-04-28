"""
eval_extraction.py
------------------
E.1: Evaluate knowledge extraction quality from SubAgent2.
Analyzes extraction_results.json for entity/relationship coverage,
type distribution, and constraint compliance vs ontology schema.
"""

import os
import sys
import json
import logging
import csv
from pathlib import Path
from collections import defaultdict, Counter

BASE_DIR = Path("<PROJECT_ROOT>")
OUTPUT_DIR = BASE_DIR / "output/subagent3_evaluation/eval1_extraction"
LOG_DIR = BASE_DIR / "output/subagent3_evaluation/logs"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(str(LOG_DIR / "eval1_extraction.log"), encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)

REQUIRED_FILES = {
    "extraction_results": str(BASE_DIR / "output/subagent2_kg_graphrag/kg/extraction_results.json"),
    "kg_statistics": str(BASE_DIR / "output/subagent2_kg_graphrag/kg/kg_statistics.json"),
}

# Ontology schema ground truth
ONTOLOGY_ENTITY_TYPES = [
    "PolicyDocument", "PolicyClause", "TechnicalStandard",
    "GovernanceMeasure", "MeasureCategory", "GovernancePhase",
    "CommunityAction", "ExecutionStep", "ResourceRequirement",
    "CommunityOrganization", "EarthquakeScenario", "CaseStudy",
    "BuildingType", "PopulationGroup", "DocumentSource",
]

ONTOLOGY_RELATION_TYPES = [
    "CONTAINS", "MANDATES", "OPERATIONALIZED_BY", "BELONGS_TO_PHASE",
    "HAS_CATEGORY", "APPLIES_TO_BUILDING", "TARGETS_POPULATION",
    "HAS_STEP", "REQUIRES_RESOURCE", "DEPENDS_ON",
    "PERFORMED_BY", "COORDINATES_WITH", "APPLICABLE_UNDER",
    "DEMONSTRATED_IN", "DOCUMENTED_IN", "REFERENCES",
]

# Core P-M-A chain entity types (extraction-relevant)
CORE_ENTITY_TYPES = [
    "PolicyDocument", "PolicyClause", "TechnicalStandard",
    "GovernanceMeasure", "CommunityAction", "ExecutionStep",
    "ResourceRequirement", "CommunityOrganization", "CaseStudy",
    "EarthquakeScenario", "DocumentSource",
]

# Taxonomy types (predefined, not LLM-extracted)
TAXONOMY_TYPES = ["MeasureCategory", "GovernancePhase", "BuildingType", "PopulationGroup"]

# Required relations (chain compliance rules)
CHAIN_RULES = {
    "GovernanceMeasure_has_phase": {
        "source": "GovernanceMeasure",
        "relation": "BELONGS_TO_PHASE",
        "description": "Every GovernanceMeasure should have BELONGS_TO_PHASE",
    },
    "GovernanceMeasure_has_category": {
        "source": "GovernanceMeasure",
        "relation": "HAS_CATEGORY",
        "description": "Every GovernanceMeasure should have HAS_CATEGORY",
    },
    "CommunityAction_has_performer": {
        "source": "CommunityAction",
        "relation": "PERFORMED_BY",
        "description": "Every CommunityAction should have PERFORMED_BY",
    },
    "PolicyClause_mandates": {
        "source": "PolicyClause",
        "relation": "MANDATES",
        "description": "PolicyClauses should link to GovernanceMeasures via MANDATES",
    },
    "GovernanceMeasure_operationalized": {
        "source": "GovernanceMeasure",
        "relation": "OPERATIONALIZED_BY",
        "description": "GovernanceMeasures should have OPERATIONALIZED_BY to CommunityActions",
    },
}


def load_extraction_results(path: str) -> list:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_kg_statistics(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def analyze_extraction_results(extraction_results: list) -> dict:
    """Analyze entity/relationship extraction across all chunks."""
    entity_type_counts = Counter()
    relation_type_counts = Counter()
    total_entities = 0
    total_relations = 0

    chunk_entity_counts = []
    chunk_relation_counts = []

    for chunk in extraction_results:
        entities = chunk.get("entities", [])
        relations = chunk.get("relationships", [])

        for ent in entities:
            etype = ent.get("type", "Unknown")
            entity_type_counts[etype] += 1
        for rel in relations:
            rtype = rel.get("type", "Unknown")
            relation_type_counts[rtype] += 1

        chunk_entity_counts.append(len(entities))
        chunk_relation_counts.append(len(relations))
        total_entities += len(entities)
        total_relations += len(relations)

    n_chunks = len(extraction_results)
    avg_entities_per_chunk = total_entities / n_chunks if n_chunks > 0 else 0
    avg_relations_per_chunk = total_relations / n_chunks if n_chunks > 0 else 0

    return {
        "total_chunks": n_chunks,
        "total_extracted_entities": total_entities,
        "total_extracted_relations": total_relations,
        "avg_entities_per_chunk": round(avg_entities_per_chunk, 2),
        "avg_relations_per_chunk": round(avg_relations_per_chunk, 2),
        "entity_type_counts": dict(entity_type_counts),
        "relation_type_counts": dict(relation_type_counts),
        "chunk_entity_counts": chunk_entity_counts,
        "chunk_relation_counts": chunk_relation_counts,
    }


def compute_type_coverage(extracted_counts: dict, ontology_types: list) -> dict:
    """Compute how many ontology types are represented in extractions."""
    covered = [t for t in ontology_types if extracted_counts.get(t, 0) > 0]
    uncovered = [t for t in ontology_types if extracted_counts.get(t, 0) == 0]
    coverage_rate = len(covered) / len(ontology_types) if ontology_types else 0

    per_type = {}
    for t in ontology_types:
        per_type[t] = {
            "extracted_count": extracted_counts.get(t, 0),
            "covered": extracted_counts.get(t, 0) > 0,
        }

    return {
        "total_ontology_types": len(ontology_types),
        "covered_types": len(covered),
        "uncovered_types": uncovered,
        "coverage_rate": round(coverage_rate, 4),
        "per_type": per_type,
    }


def compute_chain_compliance(kg_stats: dict) -> dict:
    """
    Check chain rule compliance using KG statistics.
    Uses actual edge/node counts from kg_statistics.json.
    """
    node_dist = kg_stats.get("node_type_distribution", {})
    edge_dist = kg_stats.get("edge_type_distribution", {})

    compliance_results = {}

    # Rule 1: GovernanceMeasure → BELONGS_TO_PHASE
    gm_count = node_dist.get("GovernanceMeasure", 0)
    belongs_count = edge_dist.get("BELONGS_TO_PHASE", 0)
    # Measures can belong to multiple phases, so ratio > 1 is OK
    rule1_rate = min(belongs_count / gm_count, 1.0) if gm_count > 0 else 0.0
    compliance_results["GovernanceMeasure_has_phase"] = {
        "description": "GovernanceMeasure nodes linked to GovernancePhase",
        "total_source": gm_count,
        "total_links": belongs_count,
        "avg_links_per_node": round(belongs_count / gm_count, 2) if gm_count > 0 else 0,
        "compliance_rate": round(rule1_rate, 4),
        "compliant": rule1_rate > 0.5,
    }

    # Rule 2: GovernanceMeasure → HAS_CATEGORY
    has_cat_count = edge_dist.get("HAS_CATEGORY", 0)
    rule2_rate = min(has_cat_count / gm_count, 1.0) if gm_count > 0 else 0.0
    compliance_results["GovernanceMeasure_has_category"] = {
        "description": "GovernanceMeasure nodes linked to MeasureCategory",
        "total_source": gm_count,
        "total_links": has_cat_count,
        "avg_links_per_node": round(has_cat_count / gm_count, 2) if gm_count > 0 else 0,
        "compliance_rate": round(rule2_rate, 4),
        "compliant": rule2_rate > 0.5,
    }

    # Rule 3: CommunityAction → PERFORMED_BY
    ca_count = node_dist.get("CommunityAction", 0)
    performed_count = edge_dist.get("PERFORMED_BY", 0)
    rule3_rate = min(performed_count / ca_count, 1.0) if ca_count > 0 else 0.0
    compliance_results["CommunityAction_has_performer"] = {
        "description": "CommunityAction nodes linked to CommunityOrganization",
        "total_source": ca_count,
        "total_links": performed_count,
        "avg_links_per_node": round(performed_count / ca_count, 2) if ca_count > 0 else 0,
        "compliance_rate": round(rule3_rate, 4),
        "compliant": rule3_rate > 0.5,
    }

    # Rule 4: PolicyClause → MANDATES → GovernanceMeasure
    pc_count = node_dist.get("PolicyClause", 0)
    mandates_count = edge_dist.get("MANDATES", 0)
    rule4_rate = min(mandates_count / pc_count, 1.0) if pc_count > 0 else 0.0
    compliance_results["PolicyClause_mandates"] = {
        "description": "PolicyClause nodes with MANDATES links",
        "total_source": pc_count,
        "total_links": mandates_count,
        "avg_links_per_node": round(mandates_count / pc_count, 2) if pc_count > 0 else 0,
        "compliance_rate": round(rule4_rate, 4),
        "compliant": rule4_rate > 0.5,
    }

    # Rule 5: GovernanceMeasure → OPERATIONALIZED_BY → CommunityAction
    op_count = edge_dist.get("OPERATIONALIZED_BY", 0)
    rule5_rate = min(op_count / gm_count, 1.0) if gm_count > 0 else 0.0
    compliance_results["GovernanceMeasure_operationalized"] = {
        "description": "GovernanceMeasure nodes with OPERATIONALIZED_BY links",
        "total_source": gm_count,
        "total_links": op_count,
        "avg_links_per_node": round(op_count / gm_count, 2) if gm_count > 0 else 0,
        "compliance_rate": round(rule5_rate, 4),
        "compliant": rule5_rate > 0.5,
    }

    # Overall chain compliance
    compliant_rules = sum(1 for r in compliance_results.values() if r["compliant"])
    overall_rate = compliant_rules / len(compliance_results)

    return {
        "rules": compliance_results,
        "compliant_rule_count": compliant_rules,
        "total_rules": len(compliance_results),
        "overall_compliance_rate": round(overall_rate, 4),
    }


def compute_extraction_quality_metrics(extraction_analysis: dict, kg_stats: dict) -> dict:
    """
    Compute extraction quality proxy metrics by comparing raw extraction
    totals vs KG statistics (post-deduplication).
    """
    extracted_total = extraction_analysis["total_extracted_entities"]
    kg_total = kg_stats.get("total_nodes", 0)
    merge_ops = kg_stats.get("merge_operations", 0)
    create_ops = kg_stats.get("create_operations", 0)

    # Deduplication rate
    dedup_rate = merge_ops / (merge_ops + create_ops) if (merge_ops + create_ops) > 0 else 0.0

    # Orphan rate
    orphan_rate = kg_stats.get("orphan_rate_percent", 0.0) / 100.0

    # Cross-layer connectivity
    pm_links = kg_stats.get("cross_layer_policy_measure_links", 0)
    ma_links = kg_stats.get("cross_layer_measure_action_links", 0)
    gm_count = kg_stats.get("node_type_distribution", {}).get("GovernanceMeasure", 1)
    pm_coverage = pm_links / gm_count if gm_count > 0 else 0
    ma_coverage = ma_links / gm_count if gm_count > 0 else 0

    return {
        "total_extracted_entities": extracted_total,
        "total_kg_nodes": kg_total,
        "dedup_rate": round(dedup_rate, 4),
        "dedup_rate_pct": round(dedup_rate * 100, 2),
        "orphan_rate": round(orphan_rate, 4),
        "orphan_rate_pct": round(orphan_rate * 100, 2),
        "pm_link_count": pm_links,
        "ma_link_count": ma_links,
        "pm_coverage_per_measure": round(pm_coverage, 4),
        "ma_coverage_per_measure": round(ma_coverage, 4),
    }


def write_entity_scores_table(type_coverage: dict, output_path: Path):
    rows = []
    for etype, data in type_coverage["per_type"].items():
        rows.append({
            "Entity_Type": etype,
            "In_Ontology": "Yes",
            "Extracted_Count": data["extracted_count"],
            "Covered": "Yes" if data["covered"] else "No",
        })
    # Sort by extracted count descending
    rows.sort(key=lambda x: x["Extracted_Count"], reverse=True)

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["Entity_Type", "In_Ontology", "Extracted_Count", "Covered"])
        writer.writeheader()
        writer.writerows(rows)


def write_relation_scores_table(rel_type_coverage: dict, output_path: Path):
    rows = []
    for rtype, data in rel_type_coverage["per_type"].items():
        rows.append({
            "Relationship_Type": rtype,
            "In_Ontology": "Yes",
            "Extracted_Count": data["extracted_count"],
            "Covered": "Yes" if data["covered"] else "No",
        })
    rows.sort(key=lambda x: x["Extracted_Count"], reverse=True)

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["Relationship_Type", "In_Ontology", "Extracted_Count", "Covered"])
        writer.writeheader()
        writer.writerows(rows)


def write_chain_compliance_table(chain_compliance: dict, output_path: Path):
    rows = []
    for rule_name, data in chain_compliance["rules"].items():
        rows.append({
            "Rule": rule_name,
            "Description": data["description"],
            "Source_Nodes": data["total_source"],
            "Total_Links": data["total_links"],
            "Avg_Links_Per_Node": data["avg_links_per_node"],
            "Compliance_Rate": f"{data['compliance_rate']*100:.1f}%",
            "Compliant": "Yes" if data["compliant"] else "No",
        })

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["Rule", "Description", "Source_Nodes",
                                                "Total_Links", "Avg_Links_Per_Node",
                                                "Compliance_Rate", "Compliant"])
        writer.writeheader()
        writer.writerows(rows)


def main():
    logger.info("=== E.1: Knowledge Extraction Evaluation ===")

    # Pre-flight check
    for name, path in REQUIRED_FILES.items():
        if not os.path.exists(path):
            logger.error(f"Missing required input: {name} at {path}")
            sys.exit(1)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Load data
    logger.info("Loading extraction_results.json...")
    extraction_results = load_extraction_results(REQUIRED_FILES["extraction_results"])
    logger.info(f"Loaded {len(extraction_results)} chunks from extraction_results.json")

    logger.info("Loading kg_statistics.json...")
    kg_stats = load_kg_statistics(REQUIRED_FILES["kg_statistics"])

    # Analysis
    logger.info("Analyzing extraction results...")
    extraction_analysis = analyze_extraction_results(extraction_results)

    logger.info(f"Total chunks: {extraction_analysis['total_chunks']}")
    logger.info(f"Total extracted entities: {extraction_analysis['total_extracted_entities']}")
    logger.info(f"Total extracted relations: {extraction_analysis['total_extracted_relations']}")
    logger.info(f"Avg entities/chunk: {extraction_analysis['avg_entities_per_chunk']}")
    logger.info(f"Avg relations/chunk: {extraction_analysis['avg_relations_per_chunk']}")

    # Entity type coverage
    entity_coverage = compute_type_coverage(
        extraction_analysis["entity_type_counts"], ONTOLOGY_ENTITY_TYPES
    )
    logger.info(f"Entity type coverage: {entity_coverage['covered_types']}/{entity_coverage['total_ontology_types']} "
                f"({entity_coverage['coverage_rate']*100:.1f}%)")
    if entity_coverage["uncovered_types"]:
        logger.info(f"Uncovered entity types: {entity_coverage['uncovered_types']}")

    # Relation type coverage
    relation_coverage = compute_type_coverage(
        extraction_analysis["relation_type_counts"], ONTOLOGY_RELATION_TYPES
    )
    logger.info(f"Relation type coverage: {relation_coverage['covered_types']}/{relation_coverage['total_ontology_types']} "
                f"({relation_coverage['coverage_rate']*100:.1f}%)")

    # Chain rule compliance
    logger.info("Computing chain rule compliance...")
    chain_compliance = compute_chain_compliance(kg_stats)
    logger.info(f"Chain compliance: {chain_compliance['compliant_rule_count']}/{chain_compliance['total_rules']} rules "
                f"({chain_compliance['overall_compliance_rate']*100:.1f}%)")
    for rule, data in chain_compliance["rules"].items():
        status = "PASS" if data["compliant"] else "FAIL"
        logger.info(f"  [{status}] {rule}: {data['compliance_rate']*100:.1f}% ({data['total_links']} links)")

    # Quality metrics
    quality_metrics = compute_extraction_quality_metrics(extraction_analysis, kg_stats)
    logger.info(f"Deduplication rate: {quality_metrics['dedup_rate_pct']:.1f}%")
    logger.info(f"Orphan rate: {quality_metrics['orphan_rate_pct']:.2f}%")
    logger.info(f"P→M link coverage: {quality_metrics['pm_coverage_per_measure']*100:.1f}% per GovernanceMeasure")
    logger.info(f"M→A link coverage: {quality_metrics['ma_coverage_per_measure']*100:.1f}% per GovernanceMeasure")

    # Build full results
    full_results = {
        "evaluation": "E.1 Knowledge Extraction Quality",
        "timestamp": "2026-03-21",
        "data_summary": {
            "total_chunks_analyzed": extraction_analysis["total_chunks"],
            "total_extracted_entities": extraction_analysis["total_extracted_entities"],
            "total_extracted_relations": extraction_analysis["total_extracted_relations"],
            "avg_entities_per_chunk": extraction_analysis["avg_entities_per_chunk"],
            "avg_relations_per_chunk": extraction_analysis["avg_relations_per_chunk"],
        },
        "entity_type_coverage": {
            "total_ontology_types": entity_coverage["total_ontology_types"],
            "covered_types": entity_coverage["covered_types"],
            "uncovered_types": entity_coverage["uncovered_types"],
            "coverage_rate": entity_coverage["coverage_rate"],
            "per_type": entity_coverage["per_type"],
        },
        "relation_type_coverage": {
            "total_ontology_types": relation_coverage["total_ontology_types"],
            "covered_types": relation_coverage["covered_types"],
            "uncovered_types": relation_coverage["uncovered_types"],
            "coverage_rate": relation_coverage["coverage_rate"],
            "per_type": relation_coverage["per_type"],
        },
        "chain_compliance": chain_compliance,
        "quality_metrics": quality_metrics,
        "entity_type_distribution": extraction_analysis["entity_type_counts"],
        "relation_type_distribution": extraction_analysis["relation_type_counts"],
    }

    # Save JSON
    results_path = OUTPUT_DIR / "extraction_eval.json"
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(full_results, f, ensure_ascii=False, indent=2)
    logger.info(f"Saved extraction_eval.json to {results_path}")

    # Save CSV tables
    write_entity_scores_table(entity_coverage, OUTPUT_DIR / "entity_scores_table.csv")
    write_relation_scores_table(relation_coverage, OUTPUT_DIR / "relationship_scores_table.csv")
    write_chain_compliance_table(chain_compliance, OUTPUT_DIR / "chain_compliance_table.csv")
    logger.info("Saved CSV tables: entity_scores_table.csv, relationship_scores_table.csv, chain_compliance_table.csv")

    # Print summary
    logger.info("=== SUMMARY ===")
    logger.info(f"Chunks analyzed: {extraction_analysis['total_chunks']}")
    logger.info(f"Total extracted entities: {extraction_analysis['total_extracted_entities']}")
    logger.info(f"Entity type coverage: {entity_coverage['coverage_rate']*100:.1f}%")
    logger.info(f"Relation type coverage: {relation_coverage['coverage_rate']*100:.1f}%")
    logger.info(f"Chain rule compliance: {chain_compliance['overall_compliance_rate']*100:.1f}%")
    logger.info(f"Deduplication rate: {quality_metrics['dedup_rate_pct']:.1f}%")
    logger.info(f"Orphan rate: {quality_metrics['orphan_rate_pct']:.2f}%")
    logger.info("=== eval_extraction.py complete ===")

    return full_results


if __name__ == "__main__":
    main()
