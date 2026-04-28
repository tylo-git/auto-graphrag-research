"""
chatbot_app.py
--------------
Streamlit chatbot for community earthquake governance Q&A.
Powered by the Graph RAG backend (P-M-A knowledge graph).

Run: streamlit run scripts/kg_construction/chatbot_app.py --server.port 8501
"""

import os
import sys
import json
import logging
from pathlib import Path

import yaml

# Add scripts directory to path
SCRIPTS_DIR = Path("<PROJECT_ROOT>/scripts/kg_construction")
sys.path.insert(0, str(SCRIPTS_DIR))

# ─────────────────────────────────────────────
# Config loading
# ─────────────────────────────────────────────
CONFIG_PATH = SCRIPTS_DIR / "config.yaml"


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


CONFIG = load_config()
BASE_DIR = CONFIG["paths"]["base_dir"]
KG_DIR = os.path.join(BASE_DIR, CONFIG["paths"]["kg_output"])
STATS_PATH = os.path.join(KG_DIR, "kg_statistics.json")
CHATBOT_OUTPUT_DIR = os.path.join(BASE_DIR, CONFIG["paths"]["chatbot_output"])
os.makedirs(CHATBOT_OUTPUT_DIR, exist_ok=True)


def load_kg_stats():
    if os.path.exists(STATS_PATH):
        with open(STATS_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


# ─────────────────────────────────────────────
# Main Streamlit App
# ─────────────────────────────────────────────

def main():
    import streamlit as st

    # Page config
    st.set_page_config(
        page_title="社区地震治理知识图谱问答系统",
        page_icon="seismograph",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # CSS styling
    st.markdown("""
    <style>
        .main-header {
            font-size: 1.8rem;
            font-weight: bold;
            color: #1f4e79;
            border-bottom: 2px solid #1f4e79;
            padding-bottom: 8px;
            margin-bottom: 16px;
        }
        .evidence-box {
            background-color: #f0f4f8;
            border-left: 4px solid #1f4e79;
            padding: 10px;
            border-radius: 4px;
            font-size: 0.85rem;
        }
        .confidence-high { color: #2d8a4e; font-weight: bold; }
        .confidence-mid { color: #d67e0a; font-weight: bold; }
        .confidence-low { color: #c0392b; font-weight: bold; }
        .stMetric { background-color: #f8f9fa; border-radius: 8px; padding: 4px; }
    </style>
    """, unsafe_allow_html=True)

    # Load stats
    kg_stats = load_kg_stats()

    # ─── Sidebar ───────────────────────────────
    with st.sidebar:
        st.markdown("### 知识图谱统计")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("节点数", kg_stats.get("total_nodes", "N/A"))
            st.metric("关系数", kg_stats.get("total_edges", "N/A"))
        with col2:
            node_dist = kg_stats.get("node_type_distribution", {})
            st.metric("治理措施", node_dist.get("GovernanceMeasure", "N/A"))
            st.metric("社区行动", node_dist.get("CommunityAction", "N/A"))

        st.markdown("---")
        st.markdown("### 检索模式")
        retrieval_mode = st.selectbox(
            "选择检索模式",
            options=["hybrid", "graph_only", "vector_only"],
            index=0,
            help="hybrid: 图谱+向量融合 | graph_only: 仅图谱 | vector_only: 仅向量"
        )

        st.markdown("---")
        st.markdown("### 治理阶段筛选")
        phase_filter = st.multiselect(
            "(可选) 限定阶段",
            options=["预防", "准备", "响应", "恢复"],
            default=[],
        )

        st.markdown("---")
        st.markdown("### 示例问题")
        example_questions = [
            "老旧小区如何进行抗震加固？",
            "社区应急演练的具体步骤是什么？",
            "地震后如何组织紧急疏散？",
            "针对老年人的特殊应急措施有哪些？",
            "积石山地震有哪些社区治理经验？",
        ]
        for q in example_questions:
            if st.button(q, key=f"ex_{q[:8]}", use_container_width=True):
                st.session_state["pending_question"] = q

        st.markdown("---")
        st.markdown("### P-M-A 知识图谱")
        st.markdown("**政策层 (Policy)**")
        st.progress(0.15, text=f"政策文件: {node_dist.get('PolicyDocument', 0)}")
        st.progress(0.15, text=f"政策条款: {node_dist.get('PolicyClause', 0)}")
        st.markdown("**措施层 (Measure)**")
        st.progress(0.42, text=f"治理措施: {node_dist.get('GovernanceMeasure', 0)}")
        st.markdown("**行动层 (Action)**")
        st.progress(0.43, text=f"社区行动: {node_dist.get('CommunityAction', 0)}")

    # ─── Main content ──────────────────────────
    st.markdown('<div class="main-header">社区地震治理 Graph RAG 智能问答系统</div>',
                unsafe_allow_html=True)
    st.markdown("基于P-M-A（政策-措施-行动）知识图谱，提供结构化的社区地震治理决策支持。")
    st.markdown(f"知识图谱规模: **{kg_stats.get('total_nodes', 0):,}** 个节点 | "
                f"**{kg_stats.get('total_edges', 0):,}** 条关系 | "
                f"**15** 种实体类型 | **15** 种关系类型")

    # Initialize session state
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "graph_rag" not in st.session_state:
        with st.spinner("正在加载知识图谱和向量库..."):
            from graph_rag import load_graph_rag
            st.session_state.graph_rag = load_graph_rag(CONFIG)
        st.success("知识图谱加载完成！")

    # Display chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if "metadata" in msg and msg["role"] == "assistant":
                meta = msg["metadata"]
                with st.expander(
                    f"证据路径 ({len(meta.get('graph_paths', []))} 条图谱路径 | "
                    f"置信度: {meta.get('confidence', 0):.0%} | "
                    f"耗时: {meta.get('latency_seconds', 0):.1f}秒)"
                ):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown("**图谱检索路径:**")
                        for i, path in enumerate(meta.get("graph_paths", [])[:5], 1):
                            path_type = path.get("path_type", "")
                            if path_type == "phase_to_action":
                                phase_name = path.get("phase", {}).get("name", "")
                                measure_name = path.get("measure", {}).get("name", "")
                                action_name = path.get("action", {}).get("name", "")
                                st.markdown(f"{i}. `{phase_name}` → `{measure_name}` → `{action_name}`")
                            elif path_type == "policy_tracing":
                                doc_title = path.get("policy_document", {}).get("title", "")
                                clause = path.get("policy_clause", {}).get("clause_id", "")
                                st.markdown(f"{i}. {doc_title} | 条款: {clause}")
                            else:
                                node_name = path.get("matched_node", {}).get("name", "")
                                st.markdown(f"{i}. {node_name}")
                    with col2:
                        st.markdown("**信息来源:**")
                        for src in meta.get("sources", [])[:6]:
                            st.markdown(f"- {src}")
                        st.markdown(f"**检索模式:** `{meta.get('mode', 'hybrid')}`")

    # Handle pending question from sidebar buttons
    if "pending_question" in st.session_state:
        pending = st.session_state.pop("pending_question")
        # Store as the next input to process
        st.session_state["_auto_query"] = pending

    # Process auto-query from sidebar button click
    auto_query = st.session_state.pop("_auto_query", None)

    # Chat input
    user_input = st.chat_input("请输入您关于社区地震治理的问题...", key="chat_input_main")

    # Merge user_input and auto_query
    final_input = user_input or auto_query

    if final_input:
        # Add phase filter to query if specified
        full_query = final_input
        if phase_filter:
            full_query = f"[{'/'.join(phase_filter)}阶段] {final_input}"

        # Display user message
        with st.chat_message("user"):
            st.markdown(final_input)
        st.session_state.messages.append({"role": "user", "content": final_input})

        # Generate response
        with st.chat_message("assistant"):
            with st.spinner("正在检索知识图谱并生成回答..."):
                result = st.session_state.graph_rag.query(full_query, mode=retrieval_mode)

            answer = result["answer"]
            st.markdown(answer)

            # Show evidence summary
            n_paths = len(result.get("graph_paths", []))
            n_texts = len(result.get("text_contexts", []))
            confidence = result.get("confidence", 0)
            conf_class = "confidence-high" if confidence > 0.7 else (
                "confidence-mid" if confidence > 0.4 else "confidence-low")

            st.markdown(
                f'<span class="{conf_class}">置信度: {confidence:.0%}</span> | '
                f'图谱路径: {n_paths} | 文本片段: {n_texts} | '
                f'耗时: {result.get("latency_seconds", 0):.1f}秒',
                unsafe_allow_html=True
            )

            if n_paths > 0 or n_texts > 0:
                with st.expander("查看检索证据详情"):
                    tabs = st.tabs(["图谱路径", "文本来源", "查询分类"])
                    with tabs[0]:
                        if result.get("graph_paths"):
                            for i, path in enumerate(result.get("graph_paths", [])[:5], 1):
                                st.markdown(f"**路径 {i}** (`{path.get('path_type', 'unknown')}`)")
                                st.json(path)
                        else:
                            st.info("当前检索模式未返回图谱路径")
                    with tabs[1]:
                        if result.get("text_contexts"):
                            for chunk in result.get("text_contexts", []):
                                st.markdown(f"**{chunk.get('title', '')}** "
                                            f"(相似度: {chunk.get('score', 0):.3f})")
                                st.markdown(chunk.get("text", "")[:400] + "...")
                                st.markdown("---")
                        else:
                            st.info("当前检索模式未返回文本片段")
                    with tabs[2]:
                        classification = result.get("classification", {})
                        st.markdown(f"**查询类型:** {classification.get('query_type', 'general')}")
                        st.markdown(f"**识别阶段:** {', '.join(classification.get('phases', [])) or '未识别'}")
                        st.markdown(f"**识别类别:** {', '.join(classification.get('categories', [])) or '未识别'}")
                        st.markdown(f"**目标人群:** {', '.join(classification.get('populations', [])) or '未识别'}")
                        st.markdown(f"**建筑类型:** {', '.join(classification.get('buildings', [])) or '未识别'}")

        # Store message with metadata
        st.session_state.messages.append({
            "role": "assistant",
            "content": answer,
            "metadata": {
                "graph_paths": result.get("graph_paths", [])[:5],
                "sources": result.get("sources", []),
                "confidence": result.get("confidence", 0),
                "latency_seconds": result.get("latency_seconds", 0),
                "mode": result.get("mode", "hybrid"),
            }
        })

        # Save demo query if it's one of the example questions
        _save_demo_query(final_input, result)

    # Footer
    st.markdown("---")
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        if st.session_state.messages:
            if st.button("清除对话历史", use_container_width=True):
                st.session_state.messages = []
                st.rerun()
    with col_b:
        st.markdown(f"**对话轮次:** {len([m for m in st.session_state.messages if m['role'] == 'user'])}")
    with col_c:
        st.markdown("**数据来源:** P-M-A知识图谱 + FAISS向量库")


def _save_demo_query(question: str, result: dict):
    """Append a demo Q&A pair to demo_queries.json."""
    demo_path = os.path.join(CHATBOT_OUTPUT_DIR, "demo_queries.json")
    existing = []
    if os.path.exists(demo_path):
        try:
            with open(demo_path, "r", encoding="utf-8") as f:
                existing = json.load(f)
        except Exception:
            existing = []

    # Avoid duplicates
    for entry in existing:
        if entry.get("question") == question:
            return

    entry = {
        "question": question,
        "answer_preview": result.get("answer", "")[:300],
        "full_answer": result.get("answer", ""),
        "graph_path_count": len(result.get("graph_paths", [])),
        "vector_result_count": len(result.get("text_contexts", [])),
        "sources": result.get("sources", [])[:5],
        "confidence": result.get("confidence", 0),
        "latency_seconds": result.get("latency_seconds", 0),
        "mode": result.get("mode", "hybrid"),
        "classification": result.get("classification", {}),
    }
    existing.append(entry)

    with open(demo_path, "w", encoding="utf-8") as f:
        json.dump(existing, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
