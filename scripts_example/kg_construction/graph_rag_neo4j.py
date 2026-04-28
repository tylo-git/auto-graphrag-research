"""
graph_rag_neo4j.py
------------------
Neo4j-based Graph RAG system for community earthquake governance.
Uses Cypher queries for multi-hop P-M-A traversal with full query chain-of-thought.

Architecture:
  Query → LLM Query Understanding → Cypher Generation → Neo4j Execution
       → Evidence Assembly (with Cypher chain) → LLM Generation → Answer

Key design: Every retrieval step produces a visible Cypher query,
forming an auditable "thinking chain" from question to answer.
"""

import os
import sys
import json
import time
import logging
from pathlib import Path
from typing import Optional

import yaml

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

try:
    from neo4j import GraphDatabase
except ImportError:
    os.system(f"{sys.executable} -m pip install neo4j -q")
    from neo4j import GraphDatabase

logger = logging.getLogger(__name__)

SCRIPTS_DIR = Path(__file__).parent
CONFIG_PATH = SCRIPTS_DIR / "config.yaml"

NEO4J_URI = os.environ.get("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.environ.get("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.environ.get("NEO4J_PASSWORD", "")
if not NEO4J_PASSWORD:
    raise SystemExit("ERROR: set NEO4J_PASSWORD in your environment (.env)")


def load_config() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_openai_client(config: dict):
    """Configure openai v0.28 client."""
    import openai
    llm_cfg = config["llm"]
    openai.api_key = llm_cfg["api_key"]
    openai.api_base = llm_cfg.get("openai_base_url", "https://api.openai.com/v1")
    return openai


def call_llm(client, model: str, system_prompt: str, user_prompt: str,
             max_retries: int = 3) -> Optional[str]:
    """Call LLM with retry."""
    for attempt in range(max_retries):
        try:
            response = client.ChatCompletion.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            return response["choices"][0]["message"]["content"]
        except Exception as e:
            wait = 2 ** attempt
            logger.warning(f"LLM call attempt {attempt+1} failed: {e}. Retry in {wait}s")
            time.sleep(wait)
    return None


# ═══════════════════════════════════════════════════
# Stage 1: LLM-based Query Understanding
# ═══════════════════════════════════════════════════

QUERY_UNDERSTANDING_PROMPT = """You are analyzing a user question about community earthquake governance.
Parse the question and output a JSON object with these fields:

{
  "intent": "action_seeking | policy_tracing | scenario_based | organization_query | general",
  "governance_phases": ["prevention", "preparedness", "response", "recovery"],  // which phases are relevant
  "target_layers": ["Policy", "Measure", "Action"],  // which P-M-A layers to search
  "traversal_direction": "top_down | bottom_up | bidirectional",
  // top_down: from Policy→Measure→Action (policy-driven)
  // bottom_up: from Action→Measure→Policy (seeking policy basis)
  // bidirectional: need both directions
  "key_entities": ["entity1", "entity2"],  // key concepts mentioned
  "building_types": [],  // if specific building types mentioned
  "population_groups": [],  // if specific population groups mentioned
  "cypher_hints": "brief description of what graph pattern to look for"
}

Only output valid JSON, no other text."""


def understand_query(client, model: str, question: str) -> dict:
    """Use LLM to understand query intent and generate retrieval plan."""
    raw = call_llm(client, model,
                   QUERY_UNDERSTANDING_PROMPT,
                   f"Question: {question}")
    if not raw:
        return {"intent": "general", "governance_phases": [], "target_layers": ["Measure", "Action"],
                "traversal_direction": "bidirectional", "key_entities": [], "building_types": [],
                "population_groups": [], "cypher_hints": ""}

    raw = raw.strip()
    if raw.startswith("```json"):
        raw = raw[7:]
    if raw.startswith("```"):
        raw = raw[3:]
    if raw.endswith("```"):
        raw = raw[:-3]

    try:
        return json.loads(raw.strip())
    except json.JSONDecodeError:
        return {"intent": "general", "governance_phases": [], "target_layers": ["Measure", "Action"],
                "traversal_direction": "bidirectional", "key_entities": [],
                "building_types": [], "population_groups": [], "cypher_hints": raw[:200]}


# ═══════════════════════════════════════════════════
# Stage 2: Cypher Query Generation & Execution
# ═══════════════════════════════════════════════════

class CypherChain:
    """Records the chain of Cypher queries executed during retrieval."""

    def __init__(self):
        self.steps = []  # [{step_name, cypher, result_count, sample_results, execution_time_ms}]

    def add_step(self, step_name: str, cypher: str, results: list, exec_time_ms: float):
        self.steps.append({
            "step_name": step_name,
            "cypher": cypher,
            "result_count": len(results),
            "sample_results": results[:3],  # Keep top 3 for display
            "execution_time_ms": round(exec_time_ms, 1),
        })

    def to_dict(self):
        return self.steps

    def format_for_display(self) -> str:
        """Format the Cypher chain for human-readable display."""
        lines = []
        for i, step in enumerate(self.steps, 1):
            lines.append(f"\n{'─'*50}")
            lines.append(f"Step {i}: {step['step_name']}")
            lines.append(f"Cypher: {step['cypher']}")
            lines.append(f"Results: {step['result_count']} records ({step['execution_time_ms']}ms)")
            if step['sample_results']:
                for j, r in enumerate(step['sample_results'][:2], 1):
                    lines.append(f"  Sample {j}: {json.dumps(r, ensure_ascii=False)[:200]}")
        return "\n".join(lines)


def execute_cypher(driver, cypher: str, params: dict = None) -> tuple:
    """Execute a Cypher query and return (results_list, execution_time_ms)."""
    t0 = time.time()
    results = []
    with driver.session() as session:
        try:
            result = session.run(cypher, **(params or {}))
            for record in result:
                results.append(dict(record))
        except Exception as e:
            logger.warning(f"Cypher error: {e}\nQuery: {cypher}")
    elapsed_ms = (time.time() - t0) * 1000
    return results, elapsed_ms


def graph_retrieve_neo4j(driver, query_understanding: dict, question: str,
                          max_results: int = 10) -> tuple:
    """
    Execute multi-hop Cypher queries based on query understanding.
    Returns (evidence_list, cypher_chain).
    """
    chain = CypherChain()
    all_evidence = []
    phases = query_understanding.get("governance_phases", [])
    intent = query_understanding.get("intent", "general")
    key_entities = query_understanding.get("key_entities", [])
    building_types = query_understanding.get("building_types", [])
    population_groups = query_understanding.get("population_groups", [])
    direction = query_understanding.get("traversal_direction", "bidirectional")

    # ── Step 1: Find relevant GovernanceMeasures ──
    # Build a keyword filter from key_entities
    keyword_filter = " OR ".join([f"m.name CONTAINS '{kw}' OR m.description CONTAINS '{kw}'"
                                   for kw in key_entities[:5]]) if key_entities else "true"

    phase_filter = ""
    if phases:
        phase_names_cn = {
            "prevention": "预防", "preparedness": "准备",
            "response": "响应", "recovery": "恢复"
        }
        phase_list = [phase_names_cn.get(p, p) for p in phases]
        phase_filter = f"AND ph.name IN {phase_list}"

    # Core query: Find measures matching keywords + phase
    cypher_measures = f"""
MATCH (m:GovernanceMeasure)-[:BELONGS_TO_PHASE]->(ph:GovernancePhase)
WHERE ({keyword_filter}) {phase_filter}
OPTIONAL MATCH (m)-[:HAS_CATEGORY]->(cat:MeasureCategory)
RETURN m.entity_id AS measure_id, m.name AS measure_name,
       m.description AS measure_desc, m.priority AS priority,
       ph.name AS phase, cat.name AS category
ORDER BY m.priority DESC
LIMIT {max_results}
"""
    results, t = execute_cypher(driver, cypher_measures)
    chain.add_step("Find relevant GovernanceMeasures by keywords + phase", cypher_measures.strip(), results, t)

    measure_ids = [r["measure_id"] for r in results if r.get("measure_id")]

    if not measure_ids and key_entities:
        # Fallback: broader text search
        broad_kw = key_entities[0] if key_entities else question[:10]
        cypher_fallback = f"""
MATCH (m:GovernanceMeasure)-[:BELONGS_TO_PHASE]->(ph:GovernancePhase)
WHERE m.name CONTAINS '{broad_kw}' OR m.description CONTAINS '{broad_kw}'
OPTIONAL MATCH (m)-[:HAS_CATEGORY]->(cat:MeasureCategory)
RETURN m.entity_id AS measure_id, m.name AS measure_name,
       m.description AS measure_desc, m.priority AS priority,
       ph.name AS phase, cat.name AS category
LIMIT {max_results}
"""
        results, t = execute_cypher(driver, cypher_fallback)
        chain.add_step("Fallback: broader keyword search", cypher_fallback.strip(), results, t)
        measure_ids = [r["measure_id"] for r in results if r.get("measure_id")]

    # ── Step 2: P-M-A Downward Traversal (Measure→Action→Steps) ──
    if measure_ids and direction in ("top_down", "bidirectional"):
        ids_str = str(measure_ids).replace("'", '"')
        cypher_actions = f"""
MATCH (m:GovernanceMeasure)-[:OPERATIONALIZED_BY]->(a:CommunityAction)
WHERE m.entity_id IN {ids_str}
OPTIONAL MATCH (a)-[:HAS_STEP]->(s:ExecutionStep)
OPTIONAL MATCH (a)-[:PERFORMED_BY]->(org:CommunityOrganization)
OPTIONAL MATCH (a)-[:REQUIRES_RESOURCE]->(r:ResourceRequirement)
RETURN m.entity_id AS measure_id, m.name AS measure_name,
       a.entity_id AS action_id, a.name AS action_name,
       a.description AS action_desc, a.difficulty_level AS difficulty,
       collect(DISTINCT s.description) AS steps,
       collect(DISTINCT org.name) AS performers,
       collect(DISTINCT r.resource_name) AS resources
LIMIT 20
"""
        results, t = execute_cypher(driver, cypher_actions)
        chain.add_step("Downward: Measure → Action → Steps/Performers/Resources", cypher_actions.strip(), results, t)

        for r in results:
            all_evidence.append({
                "type": "measure_action_chain",
                "measure": {"id": r.get("measure_id"), "name": r.get("measure_name")},
                "action": {"id": r.get("action_id"), "name": r.get("action_name"),
                           "description": r.get("action_desc"), "difficulty": r.get("difficulty")},
                "steps": r.get("steps", []),
                "performers": r.get("performers", []),
                "resources": r.get("resources", []),
            })

    # ── Step 3: P-M-A Upward Traversal (Measure→PolicyClause→PolicyDocument) ──
    if measure_ids and direction in ("bottom_up", "bidirectional"):
        ids_str = str(measure_ids).replace("'", '"')
        cypher_policy = f"""
MATCH (pc:PolicyClause)-[:MANDATES]->(m:GovernanceMeasure)
WHERE m.entity_id IN {ids_str}
OPTIONAL MATCH (pd:PolicyDocument)-[:CONTAINS]->(pc)
RETURN m.entity_id AS measure_id, m.name AS measure_name,
       pc.entity_id AS clause_id, pc.clause_text AS clause_text,
       pc.clause_id AS clause_number,
       pd.entity_id AS doc_id, pd.title AS doc_title,
       pd.document_type AS doc_type
LIMIT 15
"""
        results, t = execute_cypher(driver, cypher_policy)
        chain.add_step("Upward: Measure ← PolicyClause ← PolicyDocument", cypher_policy.strip(), results, t)

        for r in results:
            all_evidence.append({
                "type": "policy_chain",
                "measure": {"id": r.get("measure_id"), "name": r.get("measure_name")},
                "clause": {"id": r.get("clause_id"), "text": r.get("clause_text", "")[:200],
                           "number": r.get("clause_number")},
                "document": {"id": r.get("doc_id"), "title": r.get("doc_title"),
                             "type": r.get("doc_type")},
            })

    # ── Step 4: Building-specific measures ──
    if building_types:
        for bld in building_types[:2]:
            cypher_bld = f"""
MATCH (m:GovernanceMeasure)-[:APPLIES_TO_BUILDING]->(b:BuildingType)
WHERE b.name CONTAINS '{bld}'
OPTIONAL MATCH (m)-[:OPERATIONALIZED_BY]->(a:CommunityAction)
RETURN b.name AS building, m.name AS measure_name, m.description AS measure_desc,
       collect(DISTINCT a.name) AS actions
LIMIT 5
"""
            results, t = execute_cypher(driver, cypher_bld)
            chain.add_step(f"Building-specific: measures for '{bld}'", cypher_bld.strip(), results, t)
            for r in results:
                all_evidence.append({
                    "type": "building_specific",
                    "building": r.get("building"),
                    "measure": r.get("measure_name"),
                    "description": r.get("measure_desc"),
                    "actions": r.get("actions", []),
                })

    # ── Step 5: Population-specific actions ──
    if population_groups:
        for pop in population_groups[:2]:
            cypher_pop = f"""
MATCH (a:CommunityAction)-[:TARGETS_POPULATION]->(p:PopulationGroup)
WHERE p.name CONTAINS '{pop}'
OPTIONAL MATCH (a)-[:PERFORMED_BY]->(org:CommunityOrganization)
RETURN p.name AS population, a.name AS action_name, a.description AS action_desc,
       collect(DISTINCT org.name) AS performers
LIMIT 5
"""
            results, t = execute_cypher(driver, cypher_pop)
            chain.add_step(f"Population-specific: actions for '{pop}'", cypher_pop.strip(), results, t)
            for r in results:
                all_evidence.append({
                    "type": "population_specific",
                    "population": r.get("population"),
                    "action": r.get("action_name"),
                    "description": r.get("action_desc"),
                    "performers": r.get("performers", []),
                })

    # ── Step 6: Case study evidence ──
    if measure_ids:
        ids_str = str(measure_ids[:5]).replace("'", '"')
        cypher_cases = f"""
MATCH (a:CommunityAction)-[:DEMONSTRATED_IN]->(c:CaseStudy)
WHERE a.entity_id IN {ids_str}
   OR EXISTS {{
       MATCH (m:GovernanceMeasure)-[:OPERATIONALIZED_BY]->(a)
       WHERE m.entity_id IN {ids_str}
   }}
RETURN c.earthquake_name AS case_name, c.magnitude AS magnitude,
       c.location AS location, c.date AS date,
       collect(DISTINCT a.name) AS demonstrated_actions
LIMIT 5
"""
        results, t = execute_cypher(driver, cypher_cases)
        chain.add_step("Historical evidence: related case studies", cypher_cases.strip(), results, t)
        for r in results:
            all_evidence.append({
                "type": "case_evidence",
                "case": r.get("case_name"),
                "magnitude": r.get("magnitude"),
                "location": r.get("location"),
                "actions": r.get("demonstrated_actions", []),
            })

    return all_evidence, chain


# ═══════════════════════════════════════════════════
# Stage 3: Evidence Assembly & LLM Generation
# ═══════════════════════════════════════════════════

def compute_confidence(evidence: list, query_understanding: dict) -> float:
    """
    Compute confidence based on P-M-A layer coverage.
    - All 3 layers covered → high (0.8-0.95)
    - 2 layers → medium (0.5-0.75)
    - 1 layer → low (0.3-0.5)
    """
    layers_found = set()
    for e in evidence:
        etype = e.get("type", "")
        if etype == "policy_chain":
            layers_found.add("Policy")
            layers_found.add("Measure")
        elif etype == "measure_action_chain":
            layers_found.add("Measure")
            layers_found.add("Action")
        elif etype in ("building_specific", "population_specific"):
            layers_found.add("Action")
        elif etype == "case_evidence":
            layers_found.add("Evidence")

    n_layers = len(layers_found)
    n_evidence = len(evidence)

    if n_layers >= 3:
        base = 0.80
    elif n_layers == 2:
        base = 0.55
    elif n_layers == 1:
        base = 0.35
    else:
        return 0.1

    # Bonus for more evidence items (capped)
    bonus = min(0.15, n_evidence * 0.02)
    return round(min(0.95, base + bonus), 2)


def build_evidence_context(evidence: list, cypher_chain: CypherChain) -> str:
    """Build structured context for LLM generation, including Cypher chain."""
    parts = []

    parts.append("=== CYPHER QUERY CHAIN (Reasoning Trace) ===")
    parts.append(cypher_chain.format_for_display())

    parts.append("\n\n=== RETRIEVED EVIDENCE ===\n")

    # Group by type
    policy_evidence = [e for e in evidence if e["type"] == "policy_chain"]
    measure_action_evidence = [e for e in evidence if e["type"] == "measure_action_chain"]
    building_evidence = [e for e in evidence if e["type"] == "building_specific"]
    population_evidence = [e for e in evidence if e["type"] == "population_specific"]
    case_evidence = [e for e in evidence if e["type"] == "case_evidence"]

    if policy_evidence:
        parts.append("\n[Policy Layer — 政策依据]")
        for e in policy_evidence[:5]:
            doc = e.get("document", {})
            clause = e.get("clause", {})
            parts.append(f"  • {doc.get('title', 'Unknown')} {clause.get('number', '')}: {clause.get('text', '')[:150]}")
            parts.append(f"    → mandates: {e.get('measure', {}).get('name', '')}")

    if measure_action_evidence:
        parts.append("\n[Measure→Action Layer — 治理措施与执行行动]")
        for e in measure_action_evidence[:8]:
            m = e.get("measure", {})
            a = e.get("action", {})
            parts.append(f"  • Measure: {m.get('name', '')} → Action: {a.get('name', '')}")
            if a.get("description"):
                parts.append(f"    Description: {a['description'][:120]}")
            if e.get("steps"):
                parts.append(f"    Steps: {'; '.join(str(s) for s in e['steps'][:3])}")
            if e.get("performers"):
                parts.append(f"    Performers: {', '.join(e['performers'])}")
            if e.get("resources"):
                parts.append(f"    Resources: {', '.join(str(r) for r in e['resources'][:3])}")

    if building_evidence:
        parts.append("\n[Building-Specific Measures — 建筑类型专项]")
        for e in building_evidence:
            parts.append(f"  • {e.get('building', '')}: {e.get('measure', '')} — {e.get('description', '')[:100]}")

    if population_evidence:
        parts.append("\n[Population-Specific Actions — 特殊人群专项]")
        for e in population_evidence:
            parts.append(f"  • {e.get('population', '')}: {e.get('action', '')} — {e.get('description', '')[:100]}")

    if case_evidence:
        parts.append("\n[Historical Case Evidence — 历史案例]")
        for e in case_evidence:
            parts.append(f"  • {e.get('case', '')} (M{e.get('magnitude', '?')}, {e.get('location', '')})")
            if e.get("actions"):
                parts.append(f"    Demonstrated: {', '.join(e['actions'][:3])}")

    return "\n".join(parts)


GENERATION_SYSTEM_PROMPT = """你是社区地震治理智能顾问。基于Neo4j知识图谱的Cypher查询结果回答问题。

回答要求：
1. 严格基于检索证据回答，不编造内容
2. 按【政策依据】【治理措施】【社区行动】【执行步骤】组织回答（对应P-M-A三层）
3. 每个关键论述后标注来源（政策文件名、措施名称或案例名称）
4. 如果证据不足，明确说明
5. 用中文回答，专业但易懂"""


def generate_answer(client, model: str, question: str, context: str,
                     confidence: float) -> str:
    """Generate answer with evidence citation."""
    user_prompt = f"""## 用户问题
{question}

## 知识图谱检索证据（通过Cypher查询获得）
{context}

## 置信度: {confidence}

请基于以上Cypher查询获得的证据回答问题。严格引用证据来源。"""

    answer = call_llm(client, model, GENERATION_SYSTEM_PROMPT, user_prompt)
    return answer or "未能生成回答，请检查知识图谱连接和API配置。"


# ═══════════════════════════════════════════════════
# Main GraphRAG Class (Neo4j-based)
# ═══════════════════════════════════════════════════

class Neo4jGraphRAG:
    """
    Neo4j-based Graph RAG with Cypher query chain-of-thought.

    Supports 3 modes:
    - hybrid: Neo4j graph traversal + FAISS vector search
    - graph_only: Neo4j graph traversal only
    - vector_only: FAISS vector search only
    """

    def __init__(self, config: dict, vector_store=None):
        self.config = config
        self.driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
        self.driver.verify_connectivity()
        self.client = get_openai_client(config)
        self.model = config["llm"]["model"]
        self.vs = vector_store
        logger.info("Neo4jGraphRAG initialized. Connected to Neo4j.")

    def _embed_query(self, query: str) -> list:
        """Embed query for vector search."""
        import openai
        emb_cfg = self.config["embedding"]
        openai.api_key = emb_cfg["api_key"]
        openai.api_base = emb_cfg.get("openai_base_url", "https://api.openai.com/v1")
        try:
            response = openai.Embedding.create(model=emb_cfg["model"], input=[query])
            return response["data"][0]["embedding"]
        except Exception as e:
            logger.warning(f"Embedding failed: {e}")
            return [0.0] * 1536

    def query(self, question: str, mode: str = "hybrid") -> dict:
        """
        Execute a Graph RAG query with full Cypher chain-of-thought.

        Returns dict with:
        - answer: generated response
        - cypher_chain: list of Cypher queries executed
        - evidence: retrieved evidence items
        - confidence: P-M-A coverage-based confidence
        - mode: retrieval mode used
        - latency_seconds: total execution time
        """
        start_time = time.time()

        # Stage 1: LLM Query Understanding
        query_understanding = understand_query(self.client, self.model, question)

        evidence = []
        cypher_chain = CypherChain()
        text_contexts = []

        # Stage 2-3: Graph Retrieval (Neo4j Cypher)
        if mode in ("hybrid", "graph_only"):
            evidence, cypher_chain = graph_retrieve_neo4j(
                self.driver, query_understanding, question,
                max_results=self.config.get("rag", {}).get("top_k_graph", 10)
            )

        # Stage 4: Vector Retrieval (FAISS)
        if mode in ("hybrid", "vector_only") and self.vs and hasattr(self.vs, 'search'):
            query_emb = self._embed_query(question)
            text_contexts = self.vs.search(query_emb,
                                           top_k=self.config.get("rag", {}).get("top_k_vector", 5))

        # Stage 5: Confidence Computation
        confidence = compute_confidence(evidence, query_understanding)

        # Stage 6: Evidence Assembly & Generation
        context = build_evidence_context(evidence, cypher_chain)

        if text_contexts:
            context += "\n\n=== VECTOR RETRIEVAL (Semantic Text Search) ===\n"
            for i, chunk in enumerate(text_contexts[:5], 1):
                context += f"\n[Text {i}] {chunk.get('title', '')} (score: {chunk.get('score', 0):.3f})\n"
                context += f"  {chunk.get('text', '')[:250]}\n"

        answer = generate_answer(self.client, self.model, question, context, confidence)

        elapsed = round(time.time() - start_time, 2)

        return {
            "question": question,
            "answer": answer,
            "cypher_chain": cypher_chain.to_dict(),
            "cypher_chain_display": cypher_chain.format_for_display(),
            "evidence": evidence,
            "text_contexts": [{"text": c.get("text", "")[:200], "title": c.get("title", ""),
                                "score": c.get("score", 0)} for c in text_contexts],
            "query_understanding": query_understanding,
            "confidence": confidence,
            "mode": mode,
            "latency_seconds": elapsed,
        }

    def close(self):
        self.driver.close()


# ═══════════════════════════════════════════════════
# Test Runner
# ═══════════════════════════════════════════════════

def run_test_queries(output_dir: str = None):
    """Run 20 test queries across 3 modes with real Neo4j execution."""
    config = load_config()
    base_dir = config["paths"]["base_dir"]

    if output_dir is None:
        output_dir = os.path.join(base_dir, "output", "subagent2_kg_graphrag", "rag_neo4j")
    os.makedirs(os.path.join(output_dir, "query_results"), exist_ok=True)

    # Load vector store if available
    vs = None
    vs_path = os.path.join(base_dir, config["paths"]["kg_output"], "vector_store", "vector_store.pkl")
    if os.path.exists(vs_path):
        from vector_store_builder import FAISSVectorStore
        vs = FAISSVectorStore.load(vs_path)
        logger.info(f"Vector store loaded: {vs_path}")

    rag = Neo4jGraphRAG(config, vector_store=vs)

    test_queries = [
        {"id": "Q01", "question": "社区如何开展地震风险评估？", "phase": "prevention"},
        {"id": "Q02", "question": "老旧小区建筑抗震鉴定的流程是什么？", "phase": "prevention"},
        {"id": "Q03", "question": "社区应急预案应包含哪些核心内容？", "phase": "preparedness"},
        {"id": "Q04", "question": "社区地震应急演练如何组织和实施？", "phase": "preparedness"},
        {"id": "Q05", "question": "社区应急物资储备的种类和数量标准？", "phase": "preparedness"},
        {"id": "Q06", "question": "社区老年人和残障人员的应急准备措施？", "phase": "preparedness"},
        {"id": "Q07", "question": "地震发生后社区应如何组织紧急疏散？", "phase": "response"},
        {"id": "Q08", "question": "社区如何开展震后初步搜救？", "phase": "response"},
        {"id": "Q09", "question": "社区如何应对地震引发的次生灾害？", "phase": "response"},
        {"id": "Q10", "question": "震后社区如何进行建筑安全快速评估？", "phase": "response"},
        {"id": "Q11", "question": "社区震后损失评估如何开展？", "phase": "recovery"},
        {"id": "Q12", "question": "震后社区心理援助和危机干预如何开展？", "phase": "recovery"},
        {"id": "Q13", "question": "积石山地震中社区应急响应有哪些经验教训？", "phase": "recovery"},
        {"id": "Q14", "question": "社区如何针对老旧住宅进行防震加固？", "phase": "prevention"},
        {"id": "Q15", "question": "防震减灾法对社区有哪些具体要求？", "phase": "prevention"},
    ]

    modes = ["hybrid", "graph_only", "vector_only"]
    all_results = []

    for q in test_queries:
        q_result = {"query_id": q["id"], "question": q["question"], "phase": q["phase"]}
        for mode in modes:
            logger.info(f"\n{'='*40}\n{q['id']} [{mode}]: {q['question']}")
            result = rag.query(q["question"], mode=mode)

            # Save individual result
            result_path = os.path.join(output_dir, "query_results", f"{q['id']}_{mode}.json")
            with open(result_path, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=2)

            q_result[mode] = {
                "confidence": result["confidence"],
                "latency_seconds": result["latency_seconds"],
                "evidence_count": len(result["evidence"]),
                "cypher_steps": len(result["cypher_chain"]),
                "text_context_count": len(result["text_contexts"]),
                "answer_length": len(result["answer"]),
            }
            logger.info(f"  confidence={result['confidence']}, "
                        f"evidence={len(result['evidence'])}, "
                        f"cypher_steps={len(result['cypher_chain'])}, "
                        f"latency={result['latency_seconds']}s")

        all_results.append(q_result)

    # Save summary
    summary_path = os.path.join(output_dir, "query_results", "neo4j_query_summary.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)

    # Print summary table
    print("\n" + "=" * 80)
    print("NEO4J GRAPH RAG TEST RESULTS")
    print("=" * 80)
    print(f"{'QID':<6} {'Phase':<14} {'Mode':<12} {'Conf':<6} {'Evidence':<10} {'Cypher':<8} {'Latency':<8}")
    print("-" * 80)
    for q in all_results:
        for mode in modes:
            m = q[mode]
            print(f"{q['query_id']:<6} {q['phase']:<14} {mode:<12} "
                  f"{m['confidence']:<6} {m['evidence_count']:<10} "
                  f"{m['cypher_steps']:<8} {m['latency_seconds']:<8}")

    rag.close()
    print(f"\nResults saved to: {output_dir}")
    return all_results


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)]
    )
    run_test_queries()
