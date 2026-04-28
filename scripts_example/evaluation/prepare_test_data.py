"""
prepare_test_data.py
--------------------
E.2: Prepare test dataset from the 50 mock questions in idea01.md.
Adds difficulty tags, expected levels, and mock reference answers
derived from the query_summary.json (existing hybrid RAG answers).
"""

import os
import sys
import json
import random
import logging
from pathlib import Path

BASE_DIR = Path("<PROJECT_ROOT>")
OUTPUT_DIR = BASE_DIR / "output/subagent3_evaluation/test_data"
LOG_DIR = BASE_DIR / "output/subagent3_evaluation/logs"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(str(LOG_DIR / "prepare_test_data.log"), encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)

REQUIRED_FILES = {
    "query_summary": str(BASE_DIR / "output/subagent2_kg_graphrag/rag/query_results/query_summary.json"),
}

# ─────────────────────────────────────────────────────────────────
# 50 questions from idea01.md, tagged with metadata
# ─────────────────────────────────────────────────────────────────
RAW_QUESTIONS = [
    # Prevention (12)
    {"id": "Q01", "question": "社区如何开展地震风险评估？", "phase": "prevention", "difficulty": "multi_hop", "expected_levels": ["Policy", "Measure", "Action"]},
    {"id": "Q02", "question": "老旧小区建筑抗震鉴定的流程是什么？", "phase": "prevention", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q03", "question": "社区地震隐患排查应包含哪些内容？", "phase": "prevention", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q04", "question": "社区建筑加固的申报流程和资金来源？", "phase": "prevention", "difficulty": "multi_hop", "expected_levels": ["Policy", "Measure", "Action"]},
    {"id": "Q05", "question": "哪些类型的建筑需要优先进行抗震加固？", "phase": "prevention", "difficulty": "single_hop", "expected_levels": ["Measure"]},
    {"id": "Q06", "question": "社区如何建立地震风险档案？", "phase": "prevention", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q07", "question": "社区防震减灾宣传教育如何开展？", "phase": "prevention", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q08", "question": "地震重点监视防御区的社区有什么特殊要求？", "phase": "prevention", "difficulty": "cross_level", "expected_levels": ["Policy", "Measure"]},
    {"id": "Q09", "question": "社区如何配合地震部门开展地震前兆监测？", "phase": "prevention", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q10", "question": "新建社区建筑的抗震设防标准是什么？", "phase": "prevention", "difficulty": "single_hop", "expected_levels": ["Policy", "Measure"]},
    {"id": "Q11", "question": "社区如何组织居民参与防震知识竞赛？", "phase": "prevention", "difficulty": "single_hop", "expected_levels": ["Action"]},
    {"id": "Q12", "question": "社区防震减灾示范创建的标准和流程？", "phase": "prevention", "difficulty": "cross_level", "expected_levels": ["Policy", "Measure", "Action"]},
    # Preparedness (13)
    {"id": "Q13", "question": "社区应急预案应包含哪些核心内容？", "phase": "preparedness", "difficulty": "multi_hop", "expected_levels": ["Policy", "Measure", "Action"]},
    {"id": "Q14", "question": "社区地震应急演练如何组织和实施？", "phase": "preparedness", "difficulty": "cross_level", "expected_levels": ["Policy", "Measure", "Action"]},
    {"id": "Q15", "question": "社区应急物资储备的种类和数量标准？", "phase": "preparedness", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q16", "question": "社区应急避难场所如何选址和标识？", "phase": "preparedness", "difficulty": "multi_hop", "expected_levels": ["Policy", "Measure", "Action"]},
    {"id": "Q17", "question": "社区志愿者救援队伍如何组建和培训？", "phase": "preparedness", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q18", "question": "社区应急通讯系统如何建立？", "phase": "preparedness", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q19", "question": "社区老年人和残障人员的应急准备措施？", "phase": "preparedness", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q20", "question": "社区如何制定地震疏散路线图？", "phase": "preparedness", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q21", "question": "社区应急预案多久进行一次修订？", "phase": "preparedness", "difficulty": "single_hop", "expected_levels": ["Policy", "Measure"]},
    {"id": "Q22", "question": "社区如何与周边医院、消防站建立联动机制？", "phase": "preparedness", "difficulty": "cross_level", "expected_levels": ["Measure", "Action"]},
    {"id": "Q23", "question": "社区地震应急包应该包含哪些物品？", "phase": "preparedness", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q24", "question": "学校和幼儿园所在社区的特殊应急准备？", "phase": "preparedness", "difficulty": "multi_hop", "expected_levels": ["Policy", "Measure", "Action"]},
    {"id": "Q25", "question": "社区如何组织夜间地震应急演练？", "phase": "preparedness", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    # Response (13)
    {"id": "Q26", "question": "地震发生后社区应如何组织紧急疏散？", "phase": "response", "difficulty": "cross_level", "expected_levels": ["Policy", "Measure", "Action"]},
    {"id": "Q27", "question": "社区如何开展震后初步搜救？", "phase": "response", "difficulty": "multi_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q28", "question": "社区震后信息收集和上报流程？", "phase": "response", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q29", "question": "社区临时避难场所如何管理和运营？", "phase": "response", "difficulty": "multi_hop", "expected_levels": ["Policy", "Measure", "Action"]},
    {"id": "Q30", "question": "震后社区如何进行建筑安全快速评估？", "phase": "response", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q31", "question": "社区如何组织震后医疗急救和转运伤员？", "phase": "response", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q32", "question": "震后社区治安维护和秩序管理？", "phase": "response", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q33", "question": "社区如何应对地震引发的次生灾害（火灾、燃气泄漏）？", "phase": "response", "difficulty": "multi_hop", "expected_levels": ["Policy", "Measure", "Action"]},
    {"id": "Q34", "question": "震后社区如何发布信息和安抚居民情绪？", "phase": "response", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q35", "question": "社区如何协调外部救援力量的进入和对接？", "phase": "response", "difficulty": "cross_level", "expected_levels": ["Policy", "Measure", "Action"]},
    {"id": "Q36", "question": "震后社区供水、供电、通讯中断时的应急措施？", "phase": "response", "difficulty": "multi_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q37", "question": "余震期间社区应采取哪些持续防护措施？", "phase": "response", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q38", "question": "社区如何做好受灾群众的临时生活保障？", "phase": "response", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    # Recovery (12)
    {"id": "Q39", "question": "社区震后损失评估如何开展？", "phase": "recovery", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q40", "question": "社区居民临时安置方案有哪些？", "phase": "recovery", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q41", "question": "震后社区房屋维修加固的组织流程？", "phase": "recovery", "difficulty": "multi_hop", "expected_levels": ["Policy", "Measure", "Action"]},
    {"id": "Q42", "question": "社区如何帮助居民申请灾后救助和保险理赔？", "phase": "recovery", "difficulty": "single_hop", "expected_levels": ["Policy", "Action"]},
    {"id": "Q43", "question": "震后社区心理援助和危机干预如何开展？", "phase": "recovery", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q44", "question": "社区恢复重建规划应考虑哪些因素？", "phase": "recovery", "difficulty": "cross_level", "expected_levels": ["Policy", "Measure", "Action"]},
    {"id": "Q45", "question": "社区如何总结地震应对经验教训？", "phase": "recovery", "difficulty": "single_hop", "expected_levels": ["Action"]},
    {"id": "Q46", "question": "震后社区如何恢复正常生活秩序？", "phase": "recovery", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q47", "question": "社区如何防止震后疫情发生？", "phase": "recovery", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q48", "question": "震后社区基础设施修复的优先级排序？", "phase": "recovery", "difficulty": "cross_level", "expected_levels": ["Policy", "Measure", "Action"]},
    {"id": "Q49", "question": "社区如何组织灾后互助和捐赠管理？", "phase": "recovery", "difficulty": "single_hop", "expected_levels": ["Measure", "Action"]},
    {"id": "Q50", "question": "社区如何根据震害经验修订应急预案？", "phase": "recovery", "difficulty": "multi_hop", "expected_levels": ["Policy", "Measure", "Action"]},
]

# Map question IDs to their query_summary entries (Q01-Q20 are in query_summary)
SUMMARY_QUESTION_MAP = {
    "Q01": "社区如何进行地震风险评估",
    "Q02": "老旧住宅建筑抗震加固",
    "Q03": "社区应急演练如何组织",
    "Q04": "社区避难场所选址",
    "Q05": "志愿者救援队伍如何组建",
    "Q06": "社区老年人残障人员应急准备",
    "Q07": "地震后紧急疏散如何组织",
    "Q08": "社区搜救和伤员救治",
    "Q09": "震后信息上报流程",
    "Q10": "社区临时安置如何管理",
    "Q11": "社区房屋维修加固流程",
    "Q12": "震后心理援助如何开展",
    "Q13": "社区如何总结经验教训",
    "Q14": "社区恢复重建规划",
    "Q15": "如何防止震后疫情",
    "Q16": "基础设施修复优先级",
    "Q17": "灾后互助捐赠管理",
    "Q18": "根据震害经验修订预案",
    "Q19": "社区建筑安全排查流程",
    "Q20": "社区防震减灾宣传教育",
}


def load_query_summary(path: str) -> list:
    if not os.path.exists(path):
        logger.warning(f"Query summary not found at {path}")
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def extract_reference_from_hybrid(summary_entry: dict) -> str:
    """Extract a concise reference answer from the hybrid mode answer."""
    answer = summary_entry.get("hybrid", {}).get("answer", "")
    # Truncate to first 800 chars for reference
    if len(answer) > 800:
        answer = answer[:800] + "..."
    return answer


def build_test_dataset(query_summary: list) -> list:
    """Build 50-question test dataset with reference answers from hybrid RAG."""
    # Build lookup by query ID
    summary_by_id = {}
    for entry in query_summary:
        qid = entry.get("query", {}).get("id", "")
        summary_by_id[qid] = entry

    dataset = []
    for q in RAW_QUESTIONS:
        qid = q["id"]
        ref_answer = ""
        sources_used = []
        confidence = 0.0
        latency_hybrid = None

        # Match to query_summary entries (Q01-Q20)
        if qid in summary_by_id:
            entry = summary_by_id[qid]
            hybrid_data = entry.get("hybrid", {})
            ref_answer = hybrid_data.get("answer", "")[:1200]
            sources_used = hybrid_data.get("sources", [])
            confidence = hybrid_data.get("confidence", 0.0)
            latency_hybrid = hybrid_data.get("latency_seconds")

        # Build record
        record = {
            "id": qid,
            "question": q["question"],
            "phase": q["phase"],
            "difficulty": q["difficulty"],
            "expected_levels": q["expected_levels"],
            "reference_answer": ref_answer if ref_answer else f"[Reference answer for: {q['question']}]",
            "evidence_sources": sources_used,
            "hybrid_confidence": confidence,
            "hybrid_latency_sec": latency_hybrid,
            "evaluation_criteria": {
                "accuracy": "factual claims are consistent with earthquake governance policies",
                "completeness": f"covers expected levels: {', '.join(q['expected_levels'])}",
                "actionability": "includes executable steps or measures for community workers",
            },
        }
        dataset.append(record)

    return dataset


def main():
    logger.info("=== E.2: Prepare Test Dataset ===")

    # Verify required files
    for name, path in REQUIRED_FILES.items():
        if not os.path.exists(path):
            logger.error(f"Missing required file: {name} at {path}")
            sys.exit(1)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Load query summary
    query_summary = load_query_summary(REQUIRED_FILES["query_summary"])
    logger.info(f"Loaded {len(query_summary)} entries from query_summary.json")

    # Build dataset
    dataset = build_test_dataset(query_summary)
    logger.info(f"Built test dataset with {len(dataset)} questions")

    # Save full dataset
    dataset_path = OUTPUT_DIR / "test_questions.json"
    with open(dataset_path, "w", encoding="utf-8") as f:
        json.dump(dataset, f, ensure_ascii=False, indent=2)
    logger.info(f"Saved test_questions.json: {len(dataset)} questions")

    # Statistics
    phases = {}
    difficulties = {}
    for q in dataset:
        phases[q["phase"]] = phases.get(q["phase"], 0) + 1
        difficulties[q["difficulty"]] = difficulties.get(q["difficulty"], 0) + 1

    logger.info("Phase distribution: " + str(phases))
    logger.info("Difficulty distribution: " + str(difficulties))

    # Save README
    readme_path = OUTPUT_DIR / "README.md"
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write("# Test Data\n\n")
        f.write("## Source\n")
        f.write("50 questions from idea01.md Section 4.6, tagged with difficulty and expected ontology levels.\n\n")
        f.write("Reference answers derived from SubAgent2 hybrid Graph RAG output (query_summary.json).\n\n")
        f.write("## Statistics\n")
        f.write(f"- Total questions: {len(dataset)}\n")
        f.write("- Phase distribution:\n")
        for ph, cnt in phases.items():
            f.write(f"  - {ph}: {cnt}\n")
        f.write("- Difficulty distribution:\n")
        for diff, cnt in difficulties.items():
            f.write(f"  - {diff}: {cnt}\n")
        f.write("\n## Files\n")
        f.write("- `test_questions.json` — full 50-question benchmark\n")

    logger.info("=== prepare_test_data.py complete ===")
    return dataset


if __name__ == "__main__":
    main()
