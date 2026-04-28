"""
graph_builder.py
----------------
NetworkX-based knowledge graph construction with MERGE (dedup) semantics.
Provides entity/relationship insertion, querying, and serialization.
"""

import os
import json
import pickle
import hashlib
import logging
from pathlib import Path
from typing import Optional, Any
from datetime import datetime

import networkx as nx

logger = logging.getLogger(__name__)


def deterministic_id(entity_type: str, name: str) -> str:
    """Generate a deterministic node ID from entity type + name (for MERGE dedup)."""
    raw = f"{entity_type}::{name.lower().strip()}"
    return hashlib.md5(raw.encode("utf-8")).hexdigest()[:16]


class GraphBuilder:
    """
    NetworkX-based knowledge graph with MERGE semantics (idempotent writes).

    Nodes have a 'label' attribute for entity type.
    Edges have a 'type' attribute for relationship type.
    All provenance tracked via node/edge properties.
    """

    def __init__(self, kg_output_dir: str):
        self.kg_output_dir = kg_output_dir
        self.graph = nx.MultiDiGraph()
        self._node_index: dict[str, str] = {}  # (entity_type, name) -> node_id
        self._merge_count = 0
        self._create_count = 0

    # ─────────────────────────────────────────────
    # Node (entity) operations
    # ─────────────────────────────────────────────

    def merge_node(self, entity_type: str, entity_id: str,
                   properties: dict, source_doc: str = "") -> str:
        """
        MERGE: if a node with this ID already exists, update properties.
        Otherwise create it. Returns the node ID.
        """
        node_id = entity_id if entity_id else deterministic_id(entity_type, properties.get("name", ""))

        if self.graph.has_node(node_id):
            # Update properties (merge)
            existing = dict(self.graph.nodes[node_id])
            existing.update(properties)
            existing["label"] = entity_type
            existing["last_updated"] = datetime.now().isoformat()
            if source_doc and source_doc not in existing.get("source_docs", ""):
                existing["source_docs"] = existing.get("source_docs", "") + "|" + source_doc
            self.graph.nodes[node_id].update(existing)
            self._merge_count += 1
        else:
            props = dict(properties)
            props["label"] = entity_type
            props["id"] = node_id
            props["created_at"] = datetime.now().isoformat()
            props["source_docs"] = source_doc
            self.graph.add_node(node_id, **props)
            self._create_count += 1

        return node_id

    def get_node(self, node_id: str) -> Optional[dict]:
        """Get node properties by ID."""
        if self.graph.has_node(node_id):
            return dict(self.graph.nodes[node_id])
        return None

    def find_nodes_by_type(self, entity_type: str) -> list[dict]:
        """Find all nodes of a given entity type."""
        result = []
        for node_id, data in self.graph.nodes(data=True):
            if data.get("label") == entity_type:
                result.append({"id": node_id, **data})
        return result

    def find_nodes_by_name(self, entity_type: str, name: str,
                            fuzzy: bool = False) -> list[dict]:
        """Find nodes by type and name."""
        results = []
        name_lower = name.lower()
        for node_id, data in self.graph.nodes(data=True):
            if data.get("label") != entity_type:
                continue
            node_name = str(data.get("name", "")).lower()
            if fuzzy:
                if name_lower in node_name or node_name in name_lower:
                    results.append({"id": node_id, **data})
            else:
                if node_name == name_lower:
                    results.append({"id": node_id, **data})
        return results

    # ─────────────────────────────────────────────
    # Edge (relationship) operations
    # ─────────────────────────────────────────────

    def merge_edge(self, source_id: str, target_id: str,
                   rel_type: str, properties: dict = None) -> bool:
        """
        MERGE edge: add if not already present (same source, target, type).
        Returns True if created, False if already existed.
        """
        if not self.graph.has_node(source_id) or not self.graph.has_node(target_id):
            return False

        # Check if edge already exists with same rel_type
        if self.graph.has_edge(source_id, target_id):
            for _, edge_data in self.graph[source_id][target_id].items():
                if edge_data.get("type") == rel_type:
                    return False  # already exists

        props = dict(properties or {})
        props["type"] = rel_type
        props["created_at"] = datetime.now().isoformat()
        self.graph.add_edge(source_id, target_id, **props)
        return True

    # ─────────────────────────────────────────────
    # Graph traversal (for RAG)
    # ─────────────────────────────────────────────

    def get_neighbors(self, node_id: str, rel_type: str = None,
                       direction: str = "out") -> list[dict]:
        """
        Get neighboring nodes.
        direction: "out" = outgoing edges, "in" = incoming, "both" = both
        """
        results = []
        if not self.graph.has_node(node_id):
            return results

        if direction in ("out", "both"):
            for successor in self.graph.successors(node_id):
                for _, edge_data in self.graph[node_id][successor].items():
                    if rel_type is None or edge_data.get("type") == rel_type:
                        results.append({
                            "node": {"id": successor, **dict(self.graph.nodes[successor])},
                            "edge": dict(edge_data),
                            "direction": "out",
                        })

        if direction in ("in", "both"):
            for predecessor in self.graph.predecessors(node_id):
                for _, edge_data in self.graph[predecessor][node_id].items():
                    if rel_type is None or edge_data.get("type") == rel_type:
                        results.append({
                            "node": {"id": predecessor, **dict(self.graph.nodes[predecessor])},
                            "edge": dict(edge_data),
                            "direction": "in",
                        })

        return results

    def multi_hop_traverse(self, start_node_id: str, max_hops: int = 3,
                            rel_types: list[str] = None) -> list[dict]:
        """
        BFS multi-hop traversal from a starting node.
        Returns list of paths (each path is a list of node IDs).
        """
        if not self.graph.has_node(start_node_id):
            return []

        paths = []
        queue = [(start_node_id, [start_node_id], 0)]
        visited_paths = set()

        while queue:
            current_id, path, hops = queue.pop(0)
            if hops >= max_hops:
                paths.append(path)
                continue

            successors = list(self.graph.successors(current_id))
            if not successors:
                paths.append(path)
                continue

            for successor in successors:
                for _, edge_data in self.graph[current_id][successor].items():
                    if rel_types and edge_data.get("type") not in rel_types:
                        continue
                    new_path = path + [successor]
                    path_key = "->".join(new_path)
                    if path_key not in visited_paths and len(new_path) <= max_hops + 1:
                        visited_paths.add(path_key)
                        queue.append((successor, new_path, hops + 1))

        return paths[:50]  # limit to 50 paths max

    def get_subgraph(self, node_ids: list[str]) -> dict:
        """Extract a subgraph containing the given nodes and their connecting edges."""
        nodes = []
        edges = []
        node_set = set(node_ids)

        for nid in node_ids:
            if self.graph.has_node(nid):
                nodes.append({"id": nid, **dict(self.graph.nodes[nid])})

        for u, v, data in self.graph.edges(data=True):
            if u in node_set and v in node_set:
                edges.append({"source": u, "target": v, **dict(data)})

        return {"nodes": nodes, "edges": edges}

    # ─────────────────────────────────────────────
    # Serialization
    # ─────────────────────────────────────────────

    def save_graph(self, output_dir: str) -> str:
        """Save graph as both GraphML and pickle for different use cases."""
        os.makedirs(output_dir, exist_ok=True)

        # Pickle (preserves all Python types)
        pickle_path = os.path.join(output_dir, "kg_graph.pkl")
        with open(pickle_path, "wb") as f:
            pickle.dump(self.graph, f)

        # GraphML (for visualization tools)
        try:
            graphml_path = os.path.join(output_dir, "kg_graph.graphml")
            # GraphML requires string attributes
            g_str = nx.MultiDiGraph()
            for nid, data in self.graph.nodes(data=True):
                str_data = {k: str(v) for k, v in data.items()}
                g_str.add_node(nid, **str_data)
            for u, v, data in self.graph.edges(data=True):
                str_data = {k: str(v) for k, v in data.items()}
                g_str.add_edge(u, v, **str_data)
            nx.write_graphml(g_str, graphml_path)
        except Exception as e:
            logger.warning(f"GraphML save failed (non-critical): {e}")
            graphml_path = None

        logger.info(f"Graph saved: {pickle_path}")
        return pickle_path

    def load_graph(self, graph_path: str) -> bool:
        """Load graph from pickle file."""
        if not os.path.exists(graph_path):
            return False
        with open(graph_path, "rb") as f:
            self.graph = pickle.load(f)
        logger.info(f"Graph loaded from {graph_path}: {self.graph.number_of_nodes()} nodes, "
                     f"{self.graph.number_of_edges()} edges")
        return True

    # ─────────────────────────────────────────────
    # Statistics
    # ─────────────────────────────────────────────

    def get_statistics(self) -> dict:
        """Compute comprehensive KG statistics."""
        g = self.graph
        node_type_counts = {}
        for _, data in g.nodes(data=True):
            label = data.get("label", "Unknown")
            node_type_counts[label] = node_type_counts.get(label, 0) + 1

        edge_type_counts = {}
        for _, _, data in g.edges(data=True):
            etype = data.get("type", "Unknown")
            edge_type_counts[etype] = edge_type_counts.get(etype, 0) + 1

        # Orphan nodes (no edges)
        orphan_count = sum(1 for n in g.nodes() if g.degree(n) == 0)

        # Cross-layer connectivity
        policy_nodes = {n for n, d in g.nodes(data=True) if d.get("label") in
                        ["PolicyDocument", "PolicyClause", "TechnicalStandard"]}
        measure_nodes = {n for n, d in g.nodes(data=True) if d.get("label") in
                         ["GovernanceMeasure"]}
        action_nodes = {n for n, d in g.nodes(data=True) if d.get("label") in
                        ["CommunityAction", "ExecutionStep", "ResourceRequirement"]}

        pm_links = sum(1 for u, v in g.edges() if u in policy_nodes and v in measure_nodes)
        ma_links = sum(1 for u, v in g.edges() if u in measure_nodes and v in action_nodes)

        stats = {
            "total_nodes": g.number_of_nodes(),
            "total_edges": g.number_of_edges(),
            "node_type_distribution": node_type_counts,
            "edge_type_distribution": edge_type_counts,
            "orphan_nodes": orphan_count,
            "orphan_rate_percent": round(100 * orphan_count / max(g.number_of_nodes(), 1), 2),
            "cross_layer_policy_measure_links": pm_links,
            "cross_layer_measure_action_links": ma_links,
            "total_entity_types": len(node_type_counts),
            "total_relationship_types": len(edge_type_counts),
            "merge_operations": self._merge_count,
            "create_operations": self._create_count,
            "computed_at": datetime.now().isoformat(),
        }
        return stats
