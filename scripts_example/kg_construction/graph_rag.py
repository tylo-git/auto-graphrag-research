"""
graph_rag.py
------------
Graph RAG retrieval system for community earthquake governance.
Supports three retrieval modes: hybrid, graph_only, vector_only.

Architecture:
  query → [graph retrieval + vector retrieval] → evidence fusion → LLM generation → answer
"""

import os
import sys
import json
import time
import logging
from pathlib import Path
from typing import Optional

import yaml

SCRIPTS_DIR = Path("<PROJECT_ROOT>/scripts/kg_construction")
sys.path.insert(0, str(SCRIPTS_DIR))

from graph_builder import GraphBuilder
from vector_store_builder import FAISSVectorStore

logger = logging.getLogger(__name__)

CONFIG_PATH = SCRIPTS_DIR / "config.yaml"


def load_config() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


# ─────────────────────────────────────────────
# Query Classification
# ─────────────────────────────────────────────

PHASE_KEYWORDS = {
    "phase_prevention": ["预防", "防震", "隐患", "排查", "加固", "风险", "评估", "鉴定", "宣传", "education"],
    "phase_preparedness": ["准备", "预案", "演练", "物资", "储备", "志愿者", "避难", "培训", "drill", "plan"],
    "phase_response": ["响应", "地震后", "疏散", "搜救", "救援", "紧急", "伤亡", "报告",
                        "evacuation", "rescue", "response"],
    "phase_recovery": ["恢复", "重建", "安置", "修缮", "心理", "经验", "总结", "recovery", "reconstruction"],
}

CATEGORY_KEYWORDS = {
    "cat_risk_assessment": ["风险", "评估", "监测", "隐患", "排查", "档案"],
    "cat_building_seismic": ["建筑", "加固", "抗震", "设防", "鉴定", "改造"],
    "cat_emergency_planning": ["预案", "演练", "应急", "计划", "drill"],
    "cat_resource_supply": ["物资", "资源", "储备", "资金", "设备", "supplies"],
    "cat_evacuation": ["疏散", "避难", "场所", "路线", "evacuation", "shelter"],
    "cat_rescue_medical": ["搜救", "医疗", "急救", "伤员", "rescue", "medical"],
    "cat_information": ["信息", "通讯", "通知", "舆情", "心理", "communication"],
    "cat_recovery": ["恢复", "重建", "修缮", "安置", "recovery"],
}

POPULATION_KEYWORDS = {
    "pop_elderly": ["老年", "老人", "elderly"],
    "pop_children": ["儿童", "未成年", "学生", "children", "school"],
    "pop_disabled": ["残障", "残疾", "disabled"],
    "pop_pregnant": ["孕妇", "pregnant"],
}

BUILDING_KEYWORDS = {
    "bld_old_residential": ["老旧", "土坯", "危房", "old residential"],
    "bld_modern_highrise": ["高层", "高楼", "high-rise"],
    "bld_public_facility": ["学校", "医院", "公共", "school", "hospital"],
    "bld_commercial": ["商业", "商场", "commercial"],
    "bld_industrial": ["工业", "工厂", "industrial"],
    "bld_historical": ["历史", "文化", "古建", "historical"],
}


def classify_query(query: str) -> dict:
    """Classify query to identify target phases, categories, populations, buildings."""
    classification = {
        "phases": [],
        "categories": [],
        "populations": [],
        "buildings": [],
        "query_type": "general",
    }

    query_lower = query.lower()

    for phase_id, keywords in PHASE_KEYWORDS.items():
        if any(kw in query_lower for kw in keywords):
            classification["phases"].append(phase_id)

    for cat_id, keywords in CATEGORY_KEYWORDS.items():
        if any(kw in query_lower for kw in keywords):
            classification["categories"].append(cat_id)

    for pop_id, keywords in POPULATION_KEYWORDS.items():
        if any(kw in query_lower for kw in keywords):
            classification["populations"].append(pop_id)

    for bld_id, keywords in BUILDING_KEYWORDS.items():
        if any(kw in query_lower for kw in keywords):
            classification["buildings"].append(bld_id)

    # Determine query type
    if "政策" in query or "法律" in query or "依据" in query or "规定" in query:
        classification["query_type"] = "policy_tracing"
    elif "步骤" in query or "如何" in query or "怎么" in query or "how" in query_lower:
        classification["query_type"] = "action_centric"
    elif "案例" in query or "历史" in query or "case" in query_lower:
        classification["query_type"] = "evidence"
    elif "组织" in query or "谁负责" in query or "organization" in query_lower:
        classification["query_type"] = "organizational"
    else:
        classification["query_type"] = "general"

    return classification


# ─────────────────────────────────────────────
# Graph Retrieval Templates
# ─────────────────────────────────────────────

def graph_retrieve(gb: GraphBuilder, query: str, classification: dict,
                    max_hop_depth: int = 3, top_k: int = 10) -> dict:
    """
    Multi-hop graph traversal based on query classification.
    Returns structured graph paths and entity data.
    """
    graph_paths = []
    retrieved_nodes = {}

    # ── Template 1: Phase-based measure retrieval (CQ4, CQ10) ──
    for phase_id in classification.get("phases", []):
        # Find GovernanceMeasures linked to this phase
        phase_neighbors = gb.get_neighbors(phase_id, "BELONGS_TO_PHASE", direction="in")
        for item in phase_neighbors[:top_k]:
            measure = item["node"]
            m_id = measure["id"]
            retrieved_nodes[m_id] = measure

            # Category filter
            cat_ids = classification.get("categories", [])
            measure_cats = gb.get_neighbors(m_id, "HAS_CATEGORY")
            measure_cat_ids = [n["node"]["id"] for n in measure_cats]

            if cat_ids and not any(c in measure_cat_ids for c in cat_ids):
                continue

            # Traverse down to CommunityActions
            actions = gb.get_neighbors(m_id, "OPERATIONALIZED_BY")
            for act_item in actions[:5]:
                action = act_item["node"]
                a_id = action["id"]
                retrieved_nodes[a_id] = action

                # Get steps
                steps = gb.get_neighbors(a_id, "HAS_STEP")
                step_texts = [s["node"].get("description", "") for s in steps[:5]]

                # Get performer
                performers = gb.get_neighbors(a_id, "PERFORMED_BY")
                performer_names = [p["node"].get("name", "") for p in performers[:3]]

                # Get resources
                resources = gb.get_neighbors(a_id, "REQUIRES_RESOURCE")
                resource_texts = [f"{r['node'].get('resource_name', '')}({r['node'].get('quantity', '')})"
                                   for r in resources[:3]]

                path = {
                    "path_type": "phase_to_action",
                    "phase": gb.get_node(phase_id),
                    "measure": {k: v for k, v in measure.items() if k != "label"},
                    "action": {k: v for k, v in action.items() if k != "label"},
                    "steps": step_texts,
                    "performers": performer_names,
                    "resources": resource_texts,
                    "hops": 2,
                }
                graph_paths.append(path)

    # ── Template 2: Building type filter (CQ1) ──
    for bld_id in classification.get("buildings", []):
        bld_measures = gb.get_neighbors(bld_id, "APPLIES_TO_BUILDING", direction="in")
        for item in bld_measures[:top_k]:
            measure = item["node"]
            m_id = measure["id"]
            if m_id not in retrieved_nodes:
                retrieved_nodes[m_id] = measure
                actions = gb.get_neighbors(m_id, "OPERATIONALIZED_BY")
                for act_item in actions[:3]:
                    action = act_item["node"]
                    graph_paths.append({
                        "path_type": "building_to_action",
                        "building_type": gb.get_node(bld_id),
                        "measure": {k: v for k, v in measure.items() if k != "label"},
                        "action": {k: v for k, v in action.items() if k != "label"},
                        "hops": 2,
                    })

    # ── Template 3: Policy tracing (CQ2, CQ3) ──
    if classification.get("query_type") == "policy_tracing":
        # Find relevant GovernanceMeasures by keyword
        query_terms = query[:50].split()
        for node_id, data in gb.graph.nodes(data=True):
            if data.get("label") not in ["GovernanceMeasure", "PolicyClause"]:
                continue
            name = str(data.get("name", "")) + str(data.get("description", ""))
            if any(term in name for term in query_terms if len(term) > 1):
                # Trace upward to policy
                clauses = gb.get_neighbors(node_id, "MANDATES", direction="in")
                for clause_item in clauses[:3]:
                    clause = clause_item["node"]
                    c_id = clause["id"]
                    docs = gb.get_neighbors(c_id, "CONTAINS", direction="in")
                    for doc_item in docs[:2]:
                        doc = doc_item["node"]
                        graph_paths.append({
                            "path_type": "policy_tracing",
                            "policy_document": {k: v for k, v in doc.items() if k != "label"},
                            "policy_clause": {k: v for k, v in clause.items() if k != "label"},
                            "measure": {k: v for k, v in
                                        gb.get_node(node_id).items() if k != "label"}
                            if gb.get_node(node_id) else {},
                            "hops": 2,
                        })
                        if len(graph_paths) >= top_k:
                            break

    # ── Template 4: Population-specific actions (CQ9) ──
    for pop_id in classification.get("populations", []):
        pop_actions = gb.get_neighbors(pop_id, "TARGETS_POPULATION", direction="in")
        for item in pop_actions[:top_k]:
            action = item["node"]
            a_id = action["id"]
            if a_id not in retrieved_nodes:
                retrieved_nodes[a_id] = action
                graph_paths.append({
                    "path_type": "population_specific",
                    "population_group": gb.get_node(pop_id),
                    "action": {k: v for k, v in action.items() if k != "label"},
                    "hops": 1,
                })

    # ── General full-text search across KG nodes ──
    if not graph_paths:
        query_terms = [t for t in query.split() if len(t) > 1]
        for node_id, data in list(gb.graph.nodes(data=True))[:500]:
            label = data.get("label", "")
            if label in ["GovernancePhase", "MeasureCategory", "BuildingType",
                          "PopulationGroup", "EarthquakeScenario"]:
                continue  # Skip pure taxonomy nodes
            text = " ".join([str(v) for v in data.values()])
            if any(term in text for term in query_terms):
                neighbors = gb.get_neighbors(node_id)
                neighbor_nodes = [n["node"] for n in neighbors[:3]]
                graph_paths.append({
                    "path_type": "keyword_match",
                    "matched_node": {k: v for k, v in data.items() if k != "label"},
                    "neighbors": [{k: v for k, v in n.items() if k != "label"}
                                  for n in neighbor_nodes],
                    "hops": 1,
                })
                if len(graph_paths) >= top_k:
                    break

    return {
        "graph_paths": graph_paths[:top_k],
        "retrieved_node_count": len(retrieved_nodes),
        "classification": classification,
    }


# ─────────────────────────────────────────────
# Main GraphRAG class
# ─────────────────────────────────────────────

class GraphRAG:
    """
    Graph RAG system integrating multi-hop graph traversal with vector retrieval.
    Supports three modes: hybrid, graph_only, vector_only.
    """

    def __init__(self, graph_builder: GraphBuilder, vector_store: FAISSVectorStore,
                 config: dict):
        self.gb = graph_builder
        self.vs = vector_store
        self.config = config
        self._client = None
        self._emb_client = None

    def _get_llm_client(self):
        if self._client is None:
            import openai
            llm_cfg = self.config["llm"]
            openai.api_key = llm_cfg["api_key"]
            openai.api_base = llm_cfg.get("openai_base_url", "https://api.openai.com/v1")
            self._client = openai
        return self._client

    def _get_emb_client(self):
        if self._emb_client is None:
            import openai
            emb_cfg = self.config["embedding"]
            openai.api_key = emb_cfg["api_key"]
            openai.api_base = emb_cfg.get("openai_base_url", "https://api.openai.com/v1")
            self._emb_client = openai
        return self._emb_client

    def _embed_query(self, query: str) -> list[float]:
        """Embed a query string (openai v0.28 API)."""
        emb_cfg = self.config["embedding"]
        client = self._get_emb_client()
        for attempt in range(3):
            try:
                response = client.Embedding.create(
                    model=emb_cfg["model"],
                    input=[query]
                )
                return response["data"][0]["embedding"]
            except Exception as e:
                time.sleep(2 ** attempt)
                logger.warning(f"Query embedding attempt {attempt+1} failed: {e}")
        return [0.0] * 1536

    def _build_context(self, graph_result: dict, vector_results: list[dict]) -> str:
        """Build the context string for LLM generation."""
        context_parts = []

        # Graph context
        paths = graph_result.get("graph_paths", [])
        if paths:
            context_parts.append("=== GRAPH RETRIEVAL RESULTS ===\n")
            for i, path in enumerate(paths[:8], 1):
                path_type = path.get("path_type", "")
                context_parts.append(f"\n[Graph Path {i}] Type: {path_type}")

                if path_type == "phase_to_action":
                    phase = path.get("phase", {})
                    measure = path.get("measure", {})
                    action = path.get("action", {})
                    context_parts.append(
                        f"  Phase: {phase.get('name', '')} ({phase.get('name_en', '')})\n"
                        f"  Measure: {measure.get('name', '')} — {measure.get('description', '')[:100]}\n"
                        f"  Action: {action.get('name', '')} — {action.get('description', '')[:100]}"
                    )
                    if path.get("steps"):
                        context_parts.append(f"  Steps: {'; '.join(path['steps'][:3])}")
                    if path.get("performers"):
                        context_parts.append(f"  Performers: {', '.join(path['performers'])}")
                    if path.get("resources"):
                        context_parts.append(f"  Resources: {', '.join(path['resources'])}")

                elif path_type == "policy_tracing":
                    doc = path.get("policy_document", {})
                    clause = path.get("policy_clause", {})
                    measure = path.get("measure", {})
                    context_parts.append(
                        f"  Policy Doc: {doc.get('title', '')}\n"
                        f"  Clause: {clause.get('clause_id', '')} — {clause.get('clause_text', '')[:150]}\n"
                        f"  Mandates Measure: {measure.get('name', '')}"
                    )

                elif path_type in ("building_to_action", "population_specific", "keyword_match"):
                    matched = path.get("matched_node", path.get("building_type",
                                       path.get("population_group", {})))
                    action = path.get("action", {})
                    context_parts.append(
                        f"  Context: {matched.get('name', '')}\n"
                        f"  Action: {action.get('name', '')} — {action.get('description', '')[:100]}"
                    )

        # Vector context
        if vector_results:
            context_parts.append("\n=== VECTOR RETRIEVAL RESULTS ===\n")
            for i, chunk in enumerate(vector_results[:5], 1):
                context_parts.append(
                    f"\n[Text {i}] Source: {chunk.get('title', 'Unknown')} "
                    f"({chunk.get('source_type', '')}, score: {chunk.get('score', 0):.3f})\n"
                    f"  {chunk.get('text', '')[:300]}"
                )

        return "\n".join(context_parts)

    def _generate_answer(self, query: str, context: str,
                          classification: dict) -> tuple[str, float]:
        """Generate answer from LLM with evidence path."""
        system_prompt = """你是一位专业的社区地震治理顾问，熟悉中国地震防灾减灾政策、技术标准和社区应急管理实践。
你基于提供的知识图谱检索结果和文本证据来回答问题。

回答要求：
1. 结构清晰：按照【政策依据】【治理措施】【执行步骤】【注意事项】组织回答
2. 引用证据：在关键观点后注明来源（政策文件名称或措施名称）
3. 实用性：重点提供社区可直接执行的建议
4. 准确性：只引用检索结果中明确提及的内容，不要编造
5. 如果检索结果不足以完整回答，请说明信息的局限性"""

        user_prompt = f"""## 问题
{query}

## 检索到的知识图谱证据
{context}

## 请基于以上证据回答问题，并在末尾注明引用了哪些信息来源。"""

        client = self._get_llm_client()
        model = self.config["llm"]["model"]

        for attempt in range(3):
            try:
                response = client.ChatCompletion.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                )
                answer = response["choices"][0]["message"]["content"]

                # Confidence based on evidence coverage
                n_graph = len(context.split("[Graph Path")) - 1
                n_vector = len(context.split("[Text")) - 1
                confidence = min(0.95, 0.3 + 0.1 * n_graph + 0.05 * n_vector)
                return answer, round(confidence, 2)
            except Exception as e:
                time.sleep(2 ** attempt)
                logger.warning(f"Answer generation attempt {attempt+1} failed: {e}")

        return "抱歉，生成回答时出现错误，请稍后重试。", 0.0

    def query(self, question: str, mode: str = "hybrid") -> dict:
        """
        Execute a Graph RAG query.

        Parameters
        ----------
        question : str
            The user's question (Chinese or English)
        mode : str
            Retrieval mode: "hybrid" | "graph_only" | "vector_only"
            - hybrid: combine graph traversal and vector search (default)
            - graph_only: only use graph traversal
            - vector_only: only use FAISS vector search

        Returns
        -------
        dict with keys:
            answer, graph_paths, text_contexts, sources, confidence, mode, classification
        """
        start_time = time.time()
        rag_cfg = self.config.get("rag", {})
        max_hop_depth = rag_cfg.get("max_hop_depth", 3)
        top_k_vector = rag_cfg.get("top_k_vector", 5)
        top_k_graph = rag_cfg.get("top_k_graph", 10)

        classification = classify_query(question)
        graph_paths = []
        text_contexts = []
        sources = []

        # Graph retrieval
        if mode in ("hybrid", "graph_only"):
            graph_result = graph_retrieve(self.gb, question, classification,
                                           max_hop_depth, top_k_graph)
            graph_paths = graph_result.get("graph_paths", [])
            # Collect sources from graph
            for path in graph_paths:
                for key in ["policy_document", "measure", "action"]:
                    node = path.get(key, {})
                    src_docs = node.get("source_docs", "")
                    if src_docs:
                        for s in str(src_docs).split("|"):
                            if s.strip() and s.strip() not in sources:
                                sources.append(s.strip())
        else:
            graph_result = {"graph_paths": [], "retrieved_node_count": 0}

        # Vector retrieval
        if mode in ("hybrid", "vector_only") and self.vs and self.vs.index is not None:
            query_embedding = self._embed_query(question)
            text_contexts = self.vs.search(query_embedding, top_k=top_k_vector)
            for chunk in text_contexts:
                title = chunk.get("title", "")
                if title and title not in sources:
                    sources.append(title)

        # Build context and generate answer
        context = self._build_context(
            {"graph_paths": graph_paths},
            text_contexts
        )

        if context.strip():
            answer, confidence = self._generate_answer(question, context, classification)
        else:
            answer = "未找到相关信息。请尝试更具体的问题，或检查知识图谱是否已正确构建。"
            confidence = 0.0

        elapsed = round(time.time() - start_time, 2)

        return {
            "answer": answer,
            "graph_paths": graph_paths,
            "text_contexts": [{"text": c.get("text", ""), "title": c.get("title", ""),
                                "score": c.get("score", 0)} for c in text_contexts],
            "sources": sources[:10],
            "confidence": confidence,
            "mode": mode,
            "classification": classification,
            "latency_seconds": elapsed,
        }


# ─────────────────────────────────────────────
# Loader utility
# ─────────────────────────────────────────────

def load_graph_rag(config: dict) -> GraphRAG:
    """Load pre-built graph and vector store, return GraphRAG instance."""
    base_dir = config["paths"]["base_dir"]
    kg_dir = os.path.join(base_dir, config["paths"]["kg_output"])
    vs_dir = os.path.join(kg_dir, "vector_store")
    graph_path = os.path.join(kg_dir, "kg_graph.pkl")
    vs_path = os.path.join(vs_dir, "vector_store.pkl")

    gb = GraphBuilder(kg_dir)
    if os.path.exists(graph_path):
        gb.load_graph(graph_path)
    else:
        logger.warning(f"Graph not found at {graph_path}. Starting with empty graph.")

    vs = None
    if os.path.exists(vs_path):
        vs = FAISSVectorStore.load(vs_path)
    else:
        logger.warning(f"Vector store not found at {vs_path}. Vector retrieval disabled.")
        vs = FAISSVectorStore()

    return GraphRAG(gb, vs, config)


if __name__ == "__main__":
    """Test the GraphRAG system with sample queries."""
    import sys

    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s",
                        handlers=[logging.StreamHandler(sys.stdout)])

    config = load_config()
    base_dir = config["paths"]["base_dir"]
    rag_output_dir = os.path.join(base_dir, config["paths"]["rag_output"])
    os.makedirs(rag_output_dir, exist_ok=True)
    os.makedirs(os.path.join(rag_output_dir, "query_results"), exist_ok=True)
    os.makedirs(os.path.join(rag_output_dir, "retrieval_logs"), exist_ok=True)

    graph_rag = load_graph_rag(config)

    # 20 test queries (5 per governance phase)
    test_queries = [
        # Prevention phase
        {"id": "Q01", "question": "社区如何进行地震风险评估？主要包括哪些步骤？", "phase": "prevention"},
        {"id": "Q02", "question": "老旧住宅建筑抗震加固有哪些具体措施和政策依据？", "phase": "prevention"},
        {"id": "Q03", "question": "社区地震隐患排查工作由哪些组织负责？如何开展？", "phase": "prevention"},
        {"id": "Q04", "question": "公共设施的抗震设防标准是什么？与普通住宅有何不同？", "phase": "prevention"},
        {"id": "Q05", "question": "什么是地震安全性评价？哪类建设工程必须进行？", "phase": "prevention"},
        # Preparedness phase
        {"id": "Q06", "question": "社区应急演练应该如何组织？具体步骤是什么？", "phase": "preparedness"},
        {"id": "Q07", "question": "社区应急物资储备有哪些要求？包括哪些类别？", "phase": "preparedness"},
        {"id": "Q08", "question": "社区避难场所的选址有哪些标准？如何进行日常管理？", "phase": "preparedness"},
        {"id": "Q09", "question": "针对老年人和残障人员，社区应制定哪些特殊应急准备措施？", "phase": "preparedness"},
        {"id": "Q10", "question": "社区志愿者救援队如何组建和培训？", "phase": "preparedness"},
        # Response phase
        {"id": "Q11", "question": "地震发生后，社区如何组织紧急疏散？优先级如何确定？", "phase": "response"},
        {"id": "Q12", "question": "社区在搜救行动中应如何与消防救援队协调配合？", "phase": "response"},
        {"id": "Q13", "question": "地震后社区如何进行信息上报和与上级的沟通联络？", "phase": "response"},
        {"id": "Q14", "question": "社区临时安置点的设置有哪些要求？如何管理？", "phase": "response"},
        {"id": "Q15", "question": "深夜发生地震时，社区应急响应与白天有何不同？", "phase": "response"},
        # Recovery phase
        {"id": "Q16", "question": "震后社区如何进行建筑损失评估？由哪些组织负责？", "phase": "recovery"},
        {"id": "Q17", "question": "历史震例中有哪些值得借鉴的社区恢复重建经验？", "phase": "recovery"},
        {"id": "Q18", "question": "震后社区心理援助工作如何开展？", "phase": "recovery"},
        {"id": "Q19", "question": "积石山地震中社区应急响应有哪些经验教训？", "phase": "recovery"},
        {"id": "Q20", "question": "农村老旧土坯房改造对减灾有什么意义？有哪些政策支持？", "phase": "recovery"},
    ]

    all_results = []
    modes_to_test = ["hybrid", "graph_only", "vector_only"]

    for q in test_queries:
        q_results = {"query": q}
        for mode in modes_to_test:
            logger.info(f"Query {q['id']} [{mode}]: {q['question'][:50]}...")
            result = graph_rag.query(q["question"], mode=mode)
            q_results[mode] = {
                "answer": result["answer"],
                "graph_path_count": len(result["graph_paths"]),
                "vector_result_count": len(result["text_contexts"]),
                "sources": result["sources"],
                "confidence": result["confidence"],
                "latency_seconds": result["latency_seconds"],
            }
            # Save detailed result
            result_path = os.path.join(rag_output_dir, "query_results",
                                        f"{q['id']}_{mode}.json")
            with open(result_path, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            logger.info(f"  Saved to {result_path}")

        all_results.append(q_results)

    # Save summary
    summary_path = os.path.join(rag_output_dir, "query_results", "query_summary.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    logger.info(f"\nQuery summary saved to: {summary_path}")
    logger.info(f"Total queries: {len(test_queries)}, modes: {modes_to_test}")
