"""
data_importer.py
----------------
Imports entities and relationships from LLM extraction results into the NetworkX graph.
Also handles CSV paper import and knowledge fusion (entity deduplication).
"""

import csv
import json
import logging
import hashlib
from typing import Optional

from graph_builder import GraphBuilder

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────
# Taxonomy ID resolution helpers
# ─────────────────────────────────────────────
PHASE_NAME_TO_ID = {
    "预防": "phase_prevention", "prevention": "phase_prevention",
    "准备": "phase_preparedness", "preparedness": "phase_preparedness",
    "响应": "phase_response", "response": "phase_response",
    "恢复": "phase_recovery", "recovery": "phase_recovery",
}

CATEGORY_NAME_TO_ID = {
    "风险评估与监测": "cat_risk_assessment",
    "建筑抗震设防": "cat_building_seismic",
    "应急预案与演练": "cat_emergency_planning",
    "物资与资源管理": "cat_resource_supply",
    "疏散与避难管理": "cat_evacuation",
    "搜救与医疗响应": "cat_rescue_medical",
    "信息与通讯": "cat_information",
    "灾后恢复与重建": "cat_recovery",
}

BUILDING_NAME_TO_ID = {
    "老旧住宅": "bld_old_residential",
    "现代高层住宅": "bld_modern_highrise",
    "公共设施": "bld_public_facility",
    "商业建筑": "bld_commercial",
    "工业设施": "bld_industrial",
    "历史文化建筑": "bld_historical",
}

POPULATION_NAME_TO_ID = {
    "老年人": "pop_elderly",
    "儿童/未成年人": "pop_children",
    "残障人员": "pop_disabled",
    "孕妇": "pop_pregnant",
    "一般居民": "pop_general",
}

EQ_SCENARIO_MAP = {
    "小震": "eq_minor", "minor": "eq_minor",
    "中等地震": "eq_moderate", "moderate": "eq_moderate",
    "强震": "eq_strong", "strong": "eq_strong",
    "大地震": "eq_major", "major": "eq_major",
}


def resolve_taxonomy_id(entity_type: str, name: str) -> Optional[str]:
    """Resolve a taxonomy entity to its predefined ID."""
    name_lower = name.lower().strip()
    if entity_type == "GovernancePhase":
        for k, v in PHASE_NAME_TO_ID.items():
            if k.lower() in name_lower or name_lower in k.lower():
                return v
    elif entity_type == "MeasureCategory":
        for k, v in CATEGORY_NAME_TO_ID.items():
            if k in name or name in k:
                return v
    elif entity_type == "BuildingType":
        for k, v in BUILDING_NAME_TO_ID.items():
            if k in name:
                return v
    elif entity_type == "PopulationGroup":
        for k, v in POPULATION_NAME_TO_ID.items():
            if k in name:
                return v
    elif entity_type == "EarthquakeScenario":
        for k, v in EQ_SCENARIO_MAP.items():
            if k.lower() in name_lower:
                return v
    return None


def make_safe_id(raw_id: str, entity_type: str) -> str:
    """Ensure entity ID is safe and unique."""
    if not raw_id:
        return hashlib.md5(entity_type.encode()).hexdigest()[:12]
    # Remove problematic characters
    safe = raw_id.replace(" ", "_").replace("/", "_").replace(":", "_")
    # Add type prefix if missing
    type_prefixes = {
        "PolicyDocument": "pd_", "PolicyClause": "pc_", "TechnicalStandard": "ts_",
        "GovernanceMeasure": "gm_", "CommunityAction": "ca_", "ExecutionStep": "es_",
        "ResourceRequirement": "rr_", "CommunityOrganization": "co_",
        "CaseStudy": "cs_", "DocumentSource": "ds_",
    }
    prefix = type_prefixes.get(entity_type, "")
    if prefix and not safe.startswith(prefix):
        safe = prefix + safe
    return safe[:64]  # max 64 chars


class DataImporter:
    """Imports extraction results into the graph with validation and deduplication."""

    def __init__(self, graph_builder: GraphBuilder):
        self.gb = graph_builder
        self._id_mapping: dict[str, str] = {}  # original_id -> resolved_id in graph

    def import_extraction_results(self, extraction_results: list[dict]) -> dict:
        """Import all extraction results into the graph."""
        stats = {
            "total_results": len(extraction_results),
            "entities_imported": 0,
            "relationships_imported": 0,
            "entities_skipped": 0,
            "relationships_skipped": 0,
        }

        for result in extraction_results:
            if not isinstance(result, dict):
                continue

            source_doc = result.get("_source_title", "")
            entities = result.get("entities", [])
            relationships = result.get("relationships", [])

            # Import entities
            local_id_map = {}  # extraction ID -> graph node ID
            for entity in entities:
                if not isinstance(entity, dict):
                    continue
                entity_type = entity.get("type", "")
                props = dict(entity.get("properties", {}))
                raw_id = props.get("id", "")

                if not entity_type or not props:
                    stats["entities_skipped"] += 1
                    continue

                # Taxonomy entities: resolve to predefined IDs
                TAXONOMY_TYPES = ["GovernancePhase", "MeasureCategory", "BuildingType",
                                   "PopulationGroup", "EarthquakeScenario"]
                if entity_type in TAXONOMY_TYPES:
                    name = props.get("name", raw_id)
                    resolved_id = resolve_taxonomy_id(entity_type, name)
                    if resolved_id:
                        local_id_map[raw_id] = resolved_id
                        # Don't re-create taxonomy nodes (already initialized)
                        continue
                    else:
                        logger.debug(f"Could not resolve taxonomy: {entity_type} '{name}'")
                        stats["entities_skipped"] += 1
                        continue

                # Regular entities
                safe_id = make_safe_id(raw_id, entity_type)
                props["id"] = safe_id
                node_id = self.gb.merge_node(entity_type, safe_id, props, source_doc)
                local_id_map[raw_id] = node_id
                stats["entities_imported"] += 1

            # Import relationships
            for rel in relationships:
                if not isinstance(rel, dict):
                    continue
                rel_type = rel.get("type", "")
                raw_src = rel.get("source_id", "")
                raw_tgt = rel.get("target_id", "")
                rel_props = rel.get("properties", {})

                if not rel_type or not raw_src or not raw_tgt:
                    stats["relationships_skipped"] += 1
                    continue

                # Resolve IDs through local mapping
                src_id = local_id_map.get(raw_src, raw_src)
                tgt_id = local_id_map.get(raw_tgt, raw_tgt)

                # Ensure target taxonomy nodes exist
                created = self.gb.merge_edge(src_id, tgt_id, rel_type, rel_props)
                if created:
                    stats["relationships_imported"] += 1
                else:
                    stats["relationships_skipped"] += 1

        return stats

    def import_papers_csv(self, csv_path: str) -> dict:
        """Import DocumentSource entities from papers CSV."""
        stats = {"papers_imported": 0, "papers_skipped": 0}

        try:
            with open(csv_path, "r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                for i, row in enumerate(reader):
                    title = row.get("title", row.get("Title", "")).strip()
                    if not title:
                        stats["papers_skipped"] += 1
                        continue

                    doc_id = f"ds_paper_{i:04d}"
                    props = {
                        "id": doc_id,
                        "title": title,
                        "source_type": "paper",
                        "date": row.get("year", row.get("Year", "2020")),
                        "author": row.get("author", row.get("Author", row.get("authors", ""))),
                        "doi": row.get("doi", row.get("DOI", row.get("url", ""))),
                        "journal": row.get("journal", row.get("Journal", row.get("venue", ""))),
                        "language": row.get("language", "en"),
                    }
                    self.gb.merge_node("DocumentSource", doc_id, props, "papers_csv")
                    stats["papers_imported"] += 1
        except Exception as e:
            logger.error(f"Failed to import papers CSV: {e}")

        return stats

    def fuse_entities(self) -> dict:
        """
        Knowledge fusion: merge entities with very similar names.
        Uses exact name matching for Chinese text (embedding-based would be ideal
        but we use string similarity here for speed/cost).
        """
        stats = {
            "entity_types_checked": 0,
            "duplicates_found": 0,
            "entities_merged": 0,
        }

        # Focus on GovernanceMeasure and CommunityAction (most likely to have duplicates)
        for entity_type in ["GovernanceMeasure", "CommunityAction"]:
            nodes = self.gb.find_nodes_by_type(entity_type)
            stats["entity_types_checked"] += 1

            # Group by normalized name
            name_groups: dict[str, list[str]] = {}
            for node in nodes:
                name = str(node.get("name", "")).strip()
                normalized = name.lower().replace(" ", "").replace("　", "")
                if normalized:
                    if normalized not in name_groups:
                        name_groups[normalized] = []
                    name_groups[normalized].append(node["id"])

            # Merge duplicates: keep first, redirect edges to first
            for normalized, ids in name_groups.items():
                if len(ids) > 1:
                    stats["duplicates_found"] += 1
                    primary_id = ids[0]
                    for dup_id in ids[1:]:
                        # Redirect all edges
                        self._redirect_edges(dup_id, primary_id)
                        # Remove duplicate node
                        if self.gb.graph.has_node(dup_id):
                            self.gb.graph.remove_node(dup_id)
                        stats["entities_merged"] += 1

        return stats

    def _redirect_edges(self, old_id: str, new_id: str):
        """Redirect all edges from old_id to new_id."""
        graph = self.gb.graph

        # Outgoing edges
        for successor in list(graph.successors(old_id)):
            for _, data in list(graph[old_id][successor].items()):
                self.gb.merge_edge(new_id, successor, data.get("type", "RELATED_TO"), dict(data))

        # Incoming edges
        for predecessor in list(graph.predecessors(old_id)):
            for _, data in list(graph[predecessor][old_id].items()):
                self.gb.merge_edge(predecessor, new_id, data.get("type", "RELATED_TO"), dict(data))
