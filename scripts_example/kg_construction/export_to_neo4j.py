"""
Export extracted KG entities & relationships directly to Neo4j.
Reads from extraction_results.json (LLM extraction output).

Usage:
    python scripts/kg_construction/export_to_neo4j.py
"""

import os
import sys
import json
import time
from pathlib import Path

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

import yaml

try:
    from neo4j import GraphDatabase
except ImportError:
    os.system(f"{sys.executable} -m pip install neo4j -q")
    from neo4j import GraphDatabase

# ============================================================
# Config
# ============================================================
SCRIPTS_DIR = Path(__file__).parent
with open(SCRIPTS_DIR / "config.yaml", "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)

BASE_DIR = config["paths"]["base_dir"]
EXTRACTION_RESULTS = os.path.join(BASE_DIR, config["paths"]["kg_output"], "extraction_results.json")

NEO4J_URI = os.environ.get("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.environ.get("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.environ.get("NEO4J_PASSWORD", "")
if not NEO4J_PASSWORD:
    raise SystemExit("ERROR: set NEO4J_PASSWORD in your environment (.env)")


def clean_props(props_dict):
    """Clean properties for Neo4j (no None, no nested objects)."""
    clean = {}
    for k, v in props_dict.items():
        if v is None:
            continue
        if isinstance(v, (str, int, float, bool)):
            clean[k] = v
        elif isinstance(v, list):
            clean[k] = "; ".join(str(item) for item in v)
        else:
            clean[k] = str(v)
    return clean


def main():
    print("=" * 60)
    print("Direct Export: extraction_results.json → Neo4j")
    print("=" * 60)

    # Load extraction results
    print(f"\nLoading: {EXTRACTION_RESULTS}")
    with open(EXTRACTION_RESULTS, "r", encoding="utf-8") as f:
        results = json.load(f)
    print(f"  {len(results)} extraction chunks loaded")

    # Connect Neo4j
    print(f"\nConnecting to Neo4j ({NEO4J_URI})...")
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    driver.verify_connectivity()
    print("  Connected!")

    # Clear existing
    with driver.session() as session:
        session.run("MATCH (n) DETACH DELETE n")
    print("  Database cleared.")

    # ─── Step 1: Collect all entities and relationships ───
    all_entities = {}  # id -> {type, properties}
    all_relationships = []  # [{type, source_id, target_id, properties}]

    for chunk_result in results:
        if not isinstance(chunk_result, dict):
            continue

        source_title = chunk_result.get("_source_title", "")
        source_doc_id = chunk_result.get("_source_doc_id", "")

        for entity in chunk_result.get("entities", []):
            if not isinstance(entity, dict):
                continue
            etype = entity.get("type", "Unknown")
            props = entity.get("properties", {})
            eid = props.get("id", "")
            if not eid:
                continue

            # Deduplicate: keep first occurrence, merge properties
            if eid not in all_entities:
                all_entities[eid] = {"type": etype, "properties": props}
            else:
                # Merge: update with non-empty values
                for k, v in props.items():
                    if v and not all_entities[eid]["properties"].get(k):
                        all_entities[eid]["properties"][k] = v

        for rel in chunk_result.get("relationships", []):
            if not isinstance(rel, dict):
                continue
            all_relationships.append(rel)

    print(f"\n  Unique entities: {len(all_entities)}")
    print(f"  Total relationships: {len(all_relationships)}")

    # Entity type distribution
    type_counts = {}
    for eid, edata in all_entities.items():
        t = edata["type"]
        type_counts[t] = type_counts.get(t, 0) + 1

    print("\n  Entity distribution:")
    for t, c in sorted(type_counts.items(), key=lambda x: -x[1]):
        print(f"    {t}: {c}")

    # ─── Step 2: Create nodes with proper labels ───
    print("\nCreating nodes in Neo4j...")
    t0 = time.time()

    with driver.session() as session:
        for i, (eid, edata) in enumerate(all_entities.items()):
            label = edata["type"].replace(" ", "_").replace("-", "_")
            props = clean_props(edata["properties"])
            props["entity_id"] = eid  # ensure entity_id is always set

            # Build property map for CREATE: {key: $key, ...}
            prop_parts = ", ".join([f"`{k}`: ${k}" for k in props.keys()])
            query = f"CREATE (n:`{label}` {{{prop_parts}}})"

            try:
                session.run(query, **props)
            except Exception as e:
                if i < 3:  # Only print first few errors
                    print(f"    Error creating {label} {eid}: {e}")

            if (i + 1) % 500 == 0:
                print(f"    Created {i + 1}/{len(all_entities)} nodes...")

    node_time = time.time() - t0
    print(f"  {len(all_entities)} nodes created in {node_time:.1f}s")

    # ─── Step 3: Create indexes for fast matching ───
    print("\nCreating indexes...")
    with driver.session() as session:
        for label in type_counts.keys():
            safe_label = label.replace(" ", "_").replace("-", "_")
            try:
                session.run(f"CREATE INDEX IF NOT EXISTS FOR (n:`{safe_label}`) ON (n.entity_id)")
            except:
                pass
    print(f"  Indexes created for {len(type_counts)} labels")

    # Wait for indexes
    time.sleep(1)

    # ─── Step 4: Create relationships ───
    print("\nCreating relationships...")
    t0 = time.time()
    rel_created = 0
    rel_failed = 0

    with driver.session() as session:
        for i, rel in enumerate(all_relationships):
            rel_type = rel.get("type", "RELATED_TO").replace(" ", "_").replace("-", "_")
            source_id = rel.get("source_id", "")
            target_id = rel.get("target_id", "")
            props = clean_props(rel.get("properties", {}))

            if not source_id or not target_id:
                rel_failed += 1
                continue

            query = (
                f"MATCH (a {{entity_id: $source_id}}) "
                f"MATCH (b {{entity_id: $target_id}}) "
                f"CREATE (a)-[r:`{rel_type}`]->(b) "
            )
            if props:
                set_parts = ", ".join([f"r.`{k}` = ${k}" for k in props.keys()])
                query += f"SET {set_parts}"

            try:
                result = session.run(query, source_id=source_id, target_id=target_id, **props)
                summary = result.consume()
                if summary.counters.relationships_created > 0:
                    rel_created += 1
                else:
                    rel_failed += 1
            except Exception as e:
                rel_failed += 1

            if (i + 1) % 500 == 0:
                print(f"    Processed {i + 1}/{len(all_relationships)} relationships...")

    rel_time = time.time() - t0
    print(f"  Created: {rel_created}, Failed: {rel_failed} (in {rel_time:.1f}s)")

    # ─── Step 5: Summary ───
    print("\n" + "=" * 60)
    print("Neo4j Database Summary")
    print("=" * 60)

    with driver.session() as session:
        result = session.run("MATCH (n) RETURN DISTINCT labels(n)[0] as label, count(n) as cnt ORDER BY cnt DESC")
        print("\n  Nodes by label:")
        for record in result:
            print(f"    {record['label']}: {record['cnt']}")

        result = session.run("MATCH ()-[r]->() RETURN type(r) as rel_type, count(r) as cnt ORDER BY cnt DESC")
        print("\n  Relationships by type:")
        for record in result:
            print(f"    {record['rel_type']}: {record['cnt']}")

        result = session.run("MATCH (n) RETURN count(n) as nodes")
        total_nodes = result.single()["nodes"]
        result = session.run("MATCH ()-[r]->() RETURN count(r) as rels")
        total_rels = result.single()["rels"]
        print(f"\n  TOTAL: {total_nodes} nodes, {total_rels} relationships")

    driver.close()

    print("\n" + "=" * 60)
    print("DONE! Open Neo4j Browser (http://localhost:7474) to inspect.")
    print("=" * 60)
    print("""
Suggested Cypher queries:

-- 1. P-M-A complete chain
MATCH (p:PolicyClause)-[:MANDATES]->(m:GovernanceMeasure)-[:OPERATIONALIZED_BY]->(a:CommunityAction)
RETURN p.clause_text, m.name, a.name LIMIT 20

-- 2. Measures by governance phase
MATCH (m:GovernanceMeasure)-[:BELONGS_TO_PHASE]->(ph:GovernancePhase)
RETURN ph.name, count(m) AS cnt ORDER BY cnt DESC

-- 3. Actions by organization
MATCH (a:CommunityAction)-[:PERFORMED_BY]->(o:CommunityOrganization)
RETURN o.name, collect(a.name)[..5] AS actions, count(a) AS cnt ORDER BY cnt DESC

-- 4. Full graph around a specific measure
MATCH path = (m:GovernanceMeasure)-[*1..2]-(n) WHERE m.name CONTAINS '应急演练'
RETURN path LIMIT 50

-- 5. Case studies and their actions
MATCH (a:CommunityAction)-[:DEMONSTRATED_IN]->(c:CaseStudy)
RETURN c.earthquake_name, collect(a.name)[..5] AS actions, count(a) AS cnt ORDER BY cnt DESC

-- 6. Building-specific measures
MATCH (m:GovernanceMeasure)-[:APPLIES_TO_BUILDING]->(b:BuildingType)
RETURN b.name, collect(m.name) AS measures
""")


if __name__ == "__main__":
    main()
