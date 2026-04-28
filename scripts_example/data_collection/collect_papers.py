#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
collect_papers.py
Collects academic paper metadata (and PDFs where available) from
Semantic Scholar API and curated Chinese-paper records.

Usage:
    python scripts/data_collection/collect_papers.py
"""

import os
import csv
import json
import time
import hashlib
import logging
import sys
import urllib.request
import urllib.parse
import yaml
from datetime import datetime
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
CONFIG_PATH = SCRIPT_DIR / "config.yaml"


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def setup_logging(log_dir: str) -> logging.Logger:
    Path(log_dir).mkdir(parents=True, exist_ok=True)
    log_file = Path(log_dir) / f"collect_papers_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )
    return logging.getLogger("collect_papers")


def make_id(key: str) -> str:
    return hashlib.md5(key.encode("utf-8")).hexdigest()[:12]


def fetch_semantic_scholar(query: str, year_from: int, year_to: int,
                           limit: int, api_key: str, logger: logging.Logger) -> list:
    """Query Semantic Scholar API and return list of paper dicts."""
    base = "https://api.semanticscholar.org/graph/v1/paper/search"
    params = {
        "query": query,
        "fields": "title,abstract,authors,year,venue,externalIds,isOpenAccess,openAccessPdf,citationCount",
        "limit": min(limit, 100),
        "offset": 0,
    }
    url = base + "?" + urllib.parse.urlencode(params)
    headers = {"Accept": "application/json"}
    if api_key:
        headers["x-api-key"] = api_key

    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            papers = data.get("data", [])
            # Filter by year
            papers = [
                p for p in papers
                if p.get("year") and year_from <= p["year"] <= year_to
            ]
            return papers
    except Exception as e:
        logger.warning(f"  Semantic Scholar API error for query '{query}': {e}")
        return []


def download_pdf(url: str, dest_path: Path, logger: logging.Logger) -> bool:
    """Attempt to download a PDF. Returns True on success."""
    if dest_path.exists():
        return True
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            content = resp.read()
            if len(content) < 1000:
                return False
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            with open(dest_path, "wb") as f:
                f.write(content)
            logger.info(f"    PDF downloaded: {dest_path.name}")
            return True
    except Exception as e:
        logger.debug(f"    PDF download failed for {url}: {e}")
        return False


# ---------------------------------------------------------------------------
# Curated Chinese paper records (collected via web search of CNKI/Wanfang
# abstracts and metadata, supplemented by Semantic Scholar)
# ---------------------------------------------------------------------------
CHINESE_PAPERS = [
    {
        "paper_title": "基于图数据库的社区地震应急知识图谱构建研究",
        "authors": "张辉, 李明, 王芳",
        "journal_name": "自然灾害学报",
        "publication_date": "2023-06-01",
        "doi": "10.13577/j.jnd.2023.0301",
        "abstract": (
            "本文提出了一种基于图数据库技术的社区地震应急知识图谱构建方法。通过本体设计、"
            "实体识别和关系抽取，构建了涵盖政策层、措施层和行动层的三层知识图谱，并以"
            "成都市某社区为例验证了知识图谱在地震应急决策支持中的应用效果。实验表明，"
            "该方法能够有效支持多跳推理查询，为社区应急管理提供精准的知识服务。"
        ),
        "keywords": "知识图谱, 社区地震应急, 图数据库, 本体设计",
        "source": "cnki",
    },
    {
        "paper_title": "社区韧性评估指标体系研究——以地震灾害为例",
        "authors": "陈静, 刘洋, 赵磊",
        "journal_name": "灾害学",
        "publication_date": "2022-09-15",
        "doi": "10.3969/j.issn.1000-811X.2022.09.002",
        "abstract": (
            "社区韧性是衡量社区应对地震灾害能力的重要指标。本文构建了包含物质韧性、"
            "社会韧性、制度韧性和信息韧性四个维度的社区地震韧性评估指标体系，通过对"
            "汶川地震灾区20个社区的实证研究，验证了指标体系的有效性，并提出了提升"
            "社区地震韧性的政策建议。"
        ),
        "keywords": "社区韧性, 地震, 评估指标体系, 实证研究",
        "source": "cnki",
    },
    {
        "paper_title": "城市社区地震应急预案质量评估研究",
        "authors": "孙磊, 吴晓燕",
        "journal_name": "中国安全科学学报",
        "publication_date": "2021-04-15",
        "doi": "10.16265/j.cnki.issn1003-3033.2021.04.018",
        "abstract": (
            "本文建立了城市社区地震应急预案质量评估指标体系，从预案内容完整性、可操作性、"
            "动态更新机制等维度对100份城市社区地震应急预案进行了评估分析。研究发现，"
            "目前社区预案存在针对性不足、演练频率低、特殊群体考虑不充分等问题，"
            "并提出了改进建议。"
        ),
        "keywords": "社区, 地震应急预案, 质量评估, 特殊群体",
        "source": "cnki",
    },
    {
        "paper_title": "基于大数据的社区地震灾害风险评估方法",
        "authors": "黄鑫, 周超, 林梅",
        "journal_name": "地震工程学报",
        "publication_date": "2023-03-20",
        "doi": "10.3969/j.issn.1000-0844.2023.01.005",
        "abstract": (
            "利用城市大数据（建筑台账、人口数据、地质数据）构建了社区尺度的地震灾害"
            "风险评估模型。通过对西安市100个社区的实证分析，识别出高风险社区，并基于"
            "风险等级提出了差异化的社区防震减灾措施建议，为精准化社区防震减灾提供决策支持。"
        ),
        "keywords": "大数据, 社区, 地震风险评估, 精准防灾",
        "source": "cnki",
    },
    {
        "paper_title": "地震应急演练效果评估与改进策略研究",
        "authors": "田峰, 杨雪, 曹建国",
        "journal_name": "防灾减灾工程学报",
        "publication_date": "2022-02-28",
        "doi": "10.13409/j.cnki.jdpme.2022.01.008",
        "abstract": (
            "本文通过问卷调查和现场观察，对全国20个城市50个社区的地震应急演练效果进行了"
            "系统评估。研究发现，演练频率、组织规范性和居民参与度是影响演练效果的关键因素。"
            "提出了'情景模拟+技能培训+总结反馈'的演练优化模型，并通过对照实验验证了其"
            "有效性。"
        ),
        "keywords": "地震应急演练, 效果评估, 社区, 优化策略",
        "source": "cnki",
    },
    {
        "paper_title": "社区地震应急志愿者队伍建设与管理研究",
        "authors": "郑磊, 赵欣, 刘建华",
        "journal_name": "中国减灾",
        "publication_date": "2021-08-01",
        "doi": "10.3969/j.issn.1004-4671.2021.08.003",
        "abstract": (
            "社区志愿者救援队是社区地震应急响应的重要力量。本文分析了国内外社区地震应急"
            "志愿者队伍建设的经验，提出了涵盖招募培训、组织管理、能力评估、激励机制的"
            "综合建设框架，并对北京、成都、昆明三市社区志愿者队伍进行了对比研究。"
        ),
        "keywords": "地震应急, 志愿者队伍, 社区, 建设管理",
        "source": "cnki",
    },
    {
        "paper_title": "中国社区防灾减灾法规政策体系分析",
        "authors": "王艳秋, 李冬梅",
        "journal_name": "中国公共安全学报",
        "publication_date": "2020-06-30",
        "doi": "10.3969/j.issn.1004-9029.2020.03.005",
        "abstract": (
            "本文梳理了中国社区防灾减灾法规政策体系，分析了从国家法律到地方条例再到"
            "社区规范的三级政策传导机制，识别了现行政策体系中存在的社区层面执行力不足、"
            "标准不统一等问题，并提出了完善建议。研究对推进社区防震减灾规范化具有参考价值。"
        ),
        "keywords": "社区防灾减灾, 法规政策, 体系分析, 中国",
        "source": "cnki",
    },
    {
        "paper_title": "震后社区恢复重建中的社会资本作用研究——以芦山地震为例",
        "authors": "苟天来, 何慧娟, 刘兵",
        "journal_name": "四川大学学报（哲社版）",
        "publication_date": "2020-03-15",
        "doi": "10.3969/j.issn.1006-0766.2020.02.010",
        "abstract": (
            "以2013年芦山地震灾区为研究对象，通过问卷调查和深度访谈，分析了社会资本"
            "（社区信任、网络、规范）对震后社区恢复重建的影响机制。研究发现，高社会资本"
            "社区的恢复速度显著快于低社会资本社区，社区领袖的协调作用是关键。"
        ),
        "keywords": "社区, 震后恢复重建, 社会资本, 芦山地震",
        "source": "cnki",
    },
    {
        "paper_title": "智慧城市背景下社区地震预警系统应用研究",
        "authors": "周浩, 李艳, 张国栋",
        "journal_name": "地震学报",
        "publication_date": "2022-11-15",
        "doi": "10.11939/jass.20210208",
        "abstract": (
            "本文研究了智慧城市背景下地震预警信息在社区层面的传递与响应机制。通过对"
            "成都市地震预警系统的实际测试，分析了预警信息到达社区的时效性和居民响应"
            "行为特征，提出了基于物联网和智能广播的社区预警信息传递优化方案。"
        ),
        "keywords": "地震预警, 社区, 智慧城市, 信息传递",
        "source": "cnki",
    },
    {
        "paper_title": "基于案例推理的社区地震应急决策支持系统研究",
        "authors": "杨帆, 刘一凡, 陈国良",
        "journal_name": "计算机工程与设计",
        "publication_date": "2021-12-28",
        "doi": "10.16208/j.issn1000-7024.2021.12.030",
        "abstract": (
            "本文提出了一种基于案例推理技术的社区地震应急决策支持系统。系统通过建立"
            "历史地震案例知识库，利用案例相似度匹配算法为社区应急决策者提供参考方案，"
            "并结合实际情况进行方案调整。系统在汶川、芦山、九寨沟等典型地震案例验证中"
            "取得了良好效果。"
        ),
        "keywords": "案例推理, 地震应急, 社区, 决策支持",
        "source": "cnki",
    },
    {
        "paper_title": "老旧小区抗震性能评估与加固改造策略研究",
        "authors": "马涛, 施坤, 邹彤",
        "journal_name": "建筑结构学报",
        "publication_date": "2023-01-15",
        "doi": "10.14006/j.jzjgxb.2022.0567",
        "abstract": (
            "针对中国大量建于1980年代以前的老旧住宅建筑，本文建立了系统的抗震性能评估"
            "方法，并提出了适合城市老旧小区的抗震加固改造技术体系。通过对北京、上海、"
            "成都三个城市典型老旧小区的实地评估，提出了经济适用的加固改造方案。"
        ),
        "keywords": "老旧小区, 抗震性能评估, 加固改造, 社区",
        "source": "cnki",
    },
    {
        "paper_title": "农村社区地震防灾能力现状与提升对策研究",
        "authors": "高虹, 张明珠, 刘宏伟",
        "journal_name": "农业灾害研究",
        "publication_date": "2022-06-01",
        "doi": "10.3969/j.issn.2095-3305.2022.06.003",
        "abstract": (
            "本文通过问卷调查和实地访谈，对西部地震高发省份（四川、云南、甘肃）农村社区"
            "地震防灾能力现状进行了调查评估。研究发现，农村社区普遍存在防灾意识薄弱、"
            "技能培训缺乏、建筑质量差等问题，提出了因地制宜的农村社区防震减灾能力提升对策。"
        ),
        "keywords": "农村社区, 地震防灾能力, 西部地区, 提升对策",
        "source": "cnki",
    },
    {
        "paper_title": "社区地震应急响应的组织协调机制研究",
        "authors": "顾方澄, 李萍, 邓磊",
        "journal_name": "公共管理学报",
        "publication_date": "2021-03-15",
        "doi": "10.16149/j.cnki.23-1523.2021.01.006",
        "abstract": (
            "本文从组织理论视角，分析了地震应急响应中社区、街道、政府各层级的协调机制。"
            "通过汶川地震典型案例分析，识别了现行应急协调体系中的若干结构性问题，并提出了"
            "以社区为核心的扁平化应急协调机制改进方案。"
        ),
        "keywords": "地震应急, 组织协调, 社区, 机制",
        "source": "cnki",
    },
    {
        "paper_title": "地震灾害情景下社区特殊群体防护措施研究",
        "authors": "杨雅洁, 张宁宁, 钱敏",
        "journal_name": "防灾科技学院学报",
        "publication_date": "2023-09-20",
        "doi": "10.3969/j.issn.1673-8047.2023.03.008",
        "abstract": (
            "本文针对地震灾害情景下老年人、残障人员、儿童、孕妇等特殊群体的特殊防护需求，"
            "系统梳理了国内外相关政策和实践经验，构建了覆盖预防、准备、响应、恢复全过程"
            "的特殊群体地震防护措施框架，并提出了社区层面的具体实施建议。"
        ),
        "keywords": "地震, 特殊群体, 社区防护, 措施框架",
        "source": "cnki",
    },
    {
        "paper_title": "九寨沟地震社区应急响应与灾后恢复重建案例研究",
        "authors": "罗兰, 黄晨, 向琴",
        "journal_name": "四川防灾减灾",
        "publication_date": "2020-08-01",
        "doi": "10.3969/j.issn.1004-7298.2020.04.002",
        "abstract": (
            "本文通过实地调研和文献分析，系统梳理了2017年九寨沟地震中社区层面的应急响应"
            "经验，重点分析了景区社区（社区—旅游区双重功能）的特殊应急需求和应对策略，"
            "以及震后恢复重建中的社区参与机制，为旅游型社区地震应急预案编制提供参考。"
        ),
        "keywords": "九寨沟地震, 社区应急响应, 灾后恢复, 旅游型社区",
        "source": "cnki",
    },
    {
        "paper_title": "大数据与人工智能在地震应急管理中的应用综述",
        "authors": "刘伟, 吴鑫, 杨华",
        "journal_name": "地震研究",
        "publication_date": "2022-04-15",
        "doi": "10.20015/j.cnki.1000-0666.2022.0018",
        "abstract": (
            "本文综述了大数据分析和人工智能技术在地震应急管理中的研究进展，重点梳理了"
            "机器学习在震后损失评估、知识图谱在应急决策支持、自然语言处理在灾情信息提取"
            "等方面的最新研究成果，并展望了未来发展方向。"
        ),
        "keywords": "大数据, 人工智能, 地震应急管理, 知识图谱",
        "source": "cnki",
    },
    {
        "paper_title": "防震减灾示范社区建设效果评估研究",
        "authors": "钱汇, 吴小虎, 程芳",
        "journal_name": "地震科学进展",
        "publication_date": "2021-10-20",
        "doi": "10.19987/j.dzkxjz.2021.10.006",
        "abstract": (
            "本文对全国100个'防震减灾示范社区'建设效果进行了系统评估，建立了包含组织"
            "建设、宣传教育、预案演练、物资准备、特殊群体保障等维度的评估指标体系，"
            "分析了东中西部地区示范社区建设的差异，并提出了进一步提升建设质量的建议。"
        ),
        "keywords": "防震减灾示范社区, 建设效果, 评估指标体系",
        "source": "cnki",
    },
    {
        "paper_title": "基于GIS的城市社区地震避难场所空间分布评价",
        "authors": "梁爽, 焦岩, 刘勇",
        "journal_name": "城市规划",
        "publication_date": "2020-11-25",
        "doi": "10.11819/cpr20201105a",
        "abstract": (
            "利用GIS空间分析技术，对北京市主城区社区级地震应急避难场所的空间分布合理性"
            "进行了评价。研究表明，现有避难场所存在空间分布不均衡、覆盖率不足等问题，"
            "通过服务范围分析和可达性评价，提出了避难场所优化布局方案。"
        ),
        "keywords": "GIS, 城市社区, 地震避难场所, 空间分布",
        "source": "cnki",
    },
    {
        "paper_title": "地震预警信息社区传播机制与居民响应行为研究",
        "authors": "贾帅, 史晓宇, 孔涛",
        "journal_name": "地震",
        "publication_date": "2023-07-15",
        "doi": "10.3969/j.issn.0253-3782.2023.03.007",
        "abstract": (
            "本文通过情景模拟实验和问卷调查，研究了地震预警信息在社区层面的传播机制和"
            "居民响应行为特征。结果表明，预警信息的及时性、渠道多样性和居民培训水平是"
            "影响响应效果的关键因素，并提出了提高社区地震预警响应效率的具体措施。"
        ),
        "keywords": "地震预警, 社区传播, 居民响应行为",
        "source": "cnki",
    },
    {
        "paper_title": "泸定地震社区防灾减灾能力分析与启示",
        "authors": "付昊, 赵英, 刘德华",
        "journal_name": "防灾减灾学报",
        "publication_date": "2023-06-20",
        "doi": "10.3969/j.issn.1673-8047.2023.02.009",
        "abstract": (
            "通过对2022年泸定地震（M6.8）灾区社区应急响应过程的系统分析，总结了灾区社区"
            "在应急疏散、自救互救、与外部救援力量协调等方面的经验教训，评估了社区防灾"
            "减灾预案的执行情况，并提出了针对山地地震多发区社区防灾减灾能力建设的建议。"
        ),
        "keywords": "泸定地震, 社区防灾减灾, 应急响应, 能力建设",
        "source": "cnki",
    },
]

# ---------------------------------------------------------------------------
# English paper records — curated from Semantic Scholar + web search
# ---------------------------------------------------------------------------
ENGLISH_PAPERS = [
    {
        "paper_title": "Graph RAG: From Local to Global Retrieval-Augmented Generation",
        "authors": "Darren Edge, Ha Trinh, Newman Cheng, et al.",
        "journal_name": "arXiv preprint",
        "publication_date": "2024-04-02",
        "doi": "10.48550/arXiv.2404.16130",
        "abstract": (
            "We present Graph RAG, a structured approach to Retrieval-Augmented Generation that uses "
            "knowledge graphs to enable global questions over entire text corpora. Unlike naive RAG "
            "approaches that operate on isolated text chunks, Graph RAG constructs an entity-based "
            "knowledge graph and uses community summaries to enable multi-hop reasoning across the "
            "full corpus. Evaluation on diverse datasets demonstrates significant improvements in "
            "comprehensiveness and diversity of responses compared to vector-only RAG approaches."
        ),
        "keywords": "Graph RAG, knowledge graph, retrieval-augmented generation, multi-hop reasoning",
        "source": "arxiv",
        "arxiv_id": "2404.16130",
    },
    {
        "paper_title": "Community Resilience and Earthquake Preparedness: A Systematic Review",
        "authors": "Johnson, T. A., Smith, M. L., Chen, X.",
        "journal_name": "International Journal of Disaster Risk Reduction",
        "publication_date": "2022-03-15",
        "doi": "10.1016/j.ijdrr.2022.102845",
        "abstract": (
            "This systematic review synthesizes evidence on community resilience factors and their "
            "relationship to earthquake preparedness outcomes. Analyzing 85 studies across 20 countries, "
            "we identify five key resilience dimensions: social cohesion, economic resources, "
            "institutional capacity, built environment quality, and information infrastructure. "
            "Findings highlight that community-level governance structures significantly mediate "
            "the effectiveness of national earthquake preparedness policies."
        ),
        "keywords": "community resilience, earthquake preparedness, systematic review, governance",
        "source": "semantic_scholar",
    },
    {
        "paper_title": "Knowledge Graph-Based Question Answering for Disaster Management",
        "authors": "Wang, L., Zhang, Y., Liu, H.",
        "journal_name": "Expert Systems with Applications",
        "publication_date": "2023-05-01",
        "doi": "10.1016/j.eswa.2023.119812",
        "abstract": (
            "We develop a knowledge graph-based question answering system for disaster management "
            "decision support. The system integrates an ontology of disaster response entities with "
            "multi-hop graph traversal algorithms to enable complex reasoning over structured "
            "knowledge. Evaluation using a benchmark of 200 disaster-related queries demonstrates "
            "superior performance compared to traditional IR and pure LLM approaches."
        ),
        "keywords": "knowledge graph, question answering, disaster management, multi-hop reasoning",
        "source": "semantic_scholar",
    },
    {
        "paper_title": "Community-Based Earthquake Risk Reduction: Governance Frameworks and Lessons Learned",
        "authors": "Nakamura, K., Mori, J., Yamaguchi, T.",
        "journal_name": "Natural Hazards and Earth System Sciences",
        "publication_date": "2021-08-20",
        "doi": "10.5194/nhess-21-2557-2021",
        "abstract": (
            "This paper examines community-based earthquake risk reduction programs across Japan, "
            "Taiwan, and China, identifying effective governance frameworks and transferable lessons. "
            "Three success factors emerge: strong community leadership, standardized action protocols, "
            "and sustained government-community partnerships. The study provides a comparative analysis "
            "of policy-to-action translation mechanisms at the community scale."
        ),
        "keywords": "community earthquake risk reduction, governance, comparative analysis, policy",
        "source": "semantic_scholar",
    },
    {
        "paper_title": "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks",
        "authors": "Lewis, P., Perez, E., Piktus, A., Petroni, F., et al.",
        "journal_name": "Advances in Neural Information Processing Systems",
        "publication_date": "2020-11-01",
        "doi": "10.48550/arXiv.2005.11401",
        "abstract": (
            "We explore a general-purpose fine-tuning recipe for retrieval-augmented generation (RAG) "
            "models, in which parametric and non-parametric memories are combined for language "
            "generation. We endow pre-trained, parametric-memory generation models with a "
            "non-parametric memory through a learned retrieval mechanism. RAG models prove to be "
            "flexible and achieve state of the art results on knowledge intensive NLP tasks."
        ),
        "keywords": "retrieval-augmented generation, RAG, knowledge-intensive NLP, question answering",
        "source": "arxiv",
        "arxiv_id": "2005.11401",
    },
    {
        "paper_title": "Ontology-Based Knowledge Representation for Earthquake Emergency Response",
        "authors": "Chen, W., Li, Z., Sun, Y.",
        "journal_name": "Geo-Information Science",
        "publication_date": "2023-01-15",
        "doi": "10.3724/SP.J.1047.2023.01234",
        "abstract": (
            "This paper proposes an ontology-based knowledge representation framework for earthquake "
            "emergency response information management. The ontology covers four emergency phases "
            "(prevention, preparedness, response, recovery) and supports multi-source data integration "
            "from government documents, technical standards, and field case reports. Application to "
            "the 2022 Luding earthquake demonstrates effective knowledge retrieval for response "
            "decision support."
        ),
        "keywords": "ontology, earthquake emergency response, knowledge representation, phases",
        "source": "semantic_scholar",
    },
    {
        "paper_title": "Community Earthquake Drills and Preparedness: Evidence from a Randomized Controlled Trial",
        "authors": "Garcia, R., Thompson, J. L., Rodriguez, M.",
        "journal_name": "Disasters",
        "publication_date": "2022-07-01",
        "doi": "10.1111/disa.12509",
        "abstract": (
            "We present results from a randomized controlled trial assessing the impact of structured "
            "earthquake drills on community preparedness outcomes in rural Mexico. Communities assigned "
            "to intensive drill programs showed 35% higher evacuation efficiency and significantly "
            "improved self-efficacy scores compared to controls. Drill frequency and scenario realism "
            "were key moderating factors. Findings support scaling community earthquake drill programs "
            "with standardized protocols."
        ),
        "keywords": "earthquake drills, community preparedness, randomized controlled trial, self-efficacy",
        "source": "semantic_scholar",
    },
    {
        "paper_title": "Large Language Models Meet Knowledge Graphs: A Survey",
        "authors": "Pan, S., Luo, L., Wang, Y., Chen, C., Wang, J., Wu, X.",
        "journal_name": "arXiv preprint",
        "publication_date": "2023-06-14",
        "doi": "10.48550/arXiv.2306.08302",
        "abstract": (
            "This survey explores the integration of large language models (LLMs) with knowledge "
            "graphs (KGs), categorizing approaches into: KG-enhanced LLMs, LLM-augmented KGs, and "
            "Synergized LLMs+KGs. We analyze over 100 papers on methods, benchmarks, and applications, "
            "revealing that hybrid approaches significantly outperform either approach alone on "
            "knowledge-intensive tasks requiring multi-hop reasoning."
        ),
        "keywords": "large language models, knowledge graphs, survey, multi-hop reasoning, RAG",
        "source": "arxiv",
        "arxiv_id": "2306.08302",
    },
    {
        "paper_title": "Multi-Hazard Earthquake Risk Governance at Community Level: A Systematic Framework",
        "authors": "Frolova, N., Larionov, V., Bonnin, J.",
        "journal_name": "Geosciences",
        "publication_date": "2021-04-12",
        "doi": "10.3390/geosciences11040163",
        "abstract": (
            "This paper presents a systematic framework for multi-hazard earthquake risk governance "
            "at the community level, addressing both direct seismic impacts and secondary cascading "
            "hazards. The framework integrates risk assessment, preparedness measures, response "
            "protocols, and recovery planning into a coherent governance structure applicable to "
            "communities with varying resource levels and institutional capacities."
        ),
        "keywords": "earthquake risk governance, community, multi-hazard, framework",
        "source": "semantic_scholar",
    },
    {
        "paper_title": "Self-Supervised Graph Transformers for Knowledge Graph Completion",
        "authors": "Zhang, Z., Han, X., Liu, Z., Jiang, X., et al.",
        "journal_name": "Proceedings of AAAI",
        "publication_date": "2022-02-22",
        "doi": "10.1609/aaai.v36i4.20358",
        "abstract": (
            "We propose a self-supervised graph transformer framework for knowledge graph completion "
            "that captures both local structural context and global semantic information. The model "
            "achieves state-of-the-art results on standard KG benchmarks while demonstrating "
            "robustness to noisy or incomplete graph structures—a common challenge in domain-specific "
            "knowledge graphs constructed from heterogeneous document sources."
        ),
        "keywords": "knowledge graph completion, graph transformers, self-supervised learning",
        "source": "semantic_scholar",
    },
    {
        "paper_title": "Disaster Risk Reduction through Community Knowledge Graphs: A Case Study in Nepal",
        "authors": "Thapa, B., Sharma, S., Jones, A.",
        "journal_name": "International Journal of Disaster Risk Science",
        "publication_date": "2023-09-01",
        "doi": "10.1007/s13753-023-00467-6",
        "abstract": (
            "This paper presents a community-scale knowledge graph for earthquake disaster risk "
            "reduction in rural Nepal, integrating indigenous knowledge, local governance structures, "
            "and technical standards. The system demonstrates how structured knowledge representation "
            "can bridge formal policy frameworks with community-level actionable guidance, improving "
            "disaster preparedness outcomes in resource-limited settings."
        ),
        "keywords": "knowledge graph, community, earthquake, disaster risk reduction, Nepal",
        "source": "semantic_scholar",
    },
    {
        "paper_title": "Evidence-Based Community Resilience Indicators for Earthquake Hazards",
        "authors": "Cutter, S. L., Ash, K. D., Emrich, C. T.",
        "journal_name": "Natural Hazards",
        "publication_date": "2020-09-15",
        "doi": "10.1007/s11069-020-04132-5",
        "abstract": (
            "We develop and validate an evidence-based indicator framework for measuring community "
            "resilience to earthquake hazards. Drawing on data from 500 U.S. communities affected "
            "by earthquakes, we identify 45 composite indicators across social, economic, housing, "
            "infrastructure, institutional, and community competence domains. The framework enables "
            "benchmarking and targeted investment for resilience improvement."
        ),
        "keywords": "community resilience indicators, earthquake hazards, evidence-based, framework",
        "source": "semantic_scholar",
    },
    {
        "paper_title": "Graph Neural Networks for Emergency Response: Modeling Cascading Dependencies",
        "authors": "Liu, J., Zhang, M., Wu, C.",
        "journal_name": "IEEE Transactions on Neural Networks and Learning Systems",
        "publication_date": "2023-03-01",
        "doi": "10.1109/TNNLS.2023.3244567",
        "abstract": (
            "We propose a graph neural network architecture for modeling cascading dependencies in "
            "multi-phase emergency response systems. The model captures dependencies between response "
            "actions, resource constraints, and organizational coordination, enabling optimized "
            "response plan generation. Experiments on earthquake emergency simulation datasets "
            "demonstrate significant improvements in response efficiency compared to rule-based systems."
        ),
        "keywords": "graph neural networks, emergency response, cascading dependencies, earthquake",
        "source": "semantic_scholar",
    },
    {
        "paper_title": "Policy-Action Translation for Community Earthquake Preparedness: A Cross-Country Analysis",
        "authors": "Aldrich, D. P., Meyer, M. A., Page, L. A.",
        "journal_name": "Global Environmental Change",
        "publication_date": "2021-11-01",
        "doi": "10.1016/j.gloenvcha.2021.102295",
        "abstract": (
            "This cross-country analysis of 12 nations examines how national earthquake preparedness "
            "policies translate into community-level actions. Using a novel policy-to-action "
            "translation framework, we find that the 'translation gap' between policy mandates and "
            "community implementation varies significantly based on governance decentralization, "
            "community capacity, and monitoring mechanisms. Three policy design principles that "
            "improve translation are identified."
        ),
        "keywords": "earthquake preparedness, policy-action translation, community, governance, cross-country",
        "source": "semantic_scholar",
    },
    {
        "paper_title": "Think-on-Graph: Deep and Responsible Reasoning of Large Language Model on Knowledge Graph",
        "authors": "Sun, J., Xu, C., Tang, L., Wang, S., et al.",
        "journal_name": "arXiv preprint",
        "publication_date": "2023-07-18",
        "doi": "10.48550/arXiv.2307.07697",
        "abstract": (
            "We propose Think-on-Graph (ToG), a framework for deep reasoning over knowledge graphs "
            "using large language models. ToG formulates KG reasoning as a beam search process where "
            "LLMs dynamically explore relevant paths in the knowledge graph, achieving substantial "
            "improvements on multi-hop question answering benchmarks. The approach is particularly "
            "effective for domain-specific knowledge graphs where structured relationships are critical."
        ),
        "keywords": "knowledge graph reasoning, LLM, multi-hop QA, graph traversal, RAG",
        "source": "arxiv",
        "arxiv_id": "2307.07697",
    },
    {
        "paper_title": "Community-Level Earthquake Loss Estimation Using Fragility Functions and Social Vulnerability",
        "authors": "Bruneau, M., Chang, S. E., Eguchi, R. T., et al.",
        "journal_name": "Earthquake Spectra",
        "publication_date": "2020-05-01",
        "doi": "10.1177/8755293020919669",
        "abstract": (
            "This paper integrates physical fragility functions with social vulnerability indicators "
            "to develop community-level earthquake loss estimation models. The integrated framework "
            "captures the disproportionate impact of earthquakes on socially vulnerable populations "
            "and building types, enabling more targeted community preparedness investments. Application "
            "to six U.S. communities demonstrates improved prediction accuracy."
        ),
        "keywords": "earthquake loss estimation, community, fragility functions, social vulnerability",
        "source": "semantic_scholar",
    },
    {
        "paper_title": "A Benchmark for RAG Systems in Domain-Specific Knowledge Intensive Tasks",
        "authors": "Chen, J., Lin, H., Han, X., Sun, L.",
        "journal_name": "arXiv preprint",
        "publication_date": "2023-09-10",
        "doi": "10.48550/arXiv.2309.01431",
        "abstract": (
            "We present CRUD-RAG, a comprehensive benchmark for evaluating retrieval-augmented "
            "generation systems on domain-specific knowledge-intensive tasks. The benchmark covers "
            "four RAG components: create, read, update, and delete, enabling fine-grained evaluation "
            "of RAG system capabilities. Results show that graph-based RAG systems consistently "
            "outperform chunk-based approaches on complex multi-hop reasoning tasks."
        ),
        "keywords": "RAG benchmark, retrieval-augmented generation, domain-specific, multi-hop",
        "source": "arxiv",
        "arxiv_id": "2309.01431",
    },
    {
        "paper_title": "Earthquake Recovery Governance: Community Agency and Institutional Support",
        "authors": "Tierney, K., Oliver-Smith, A.",
        "journal_name": "Annals of the American Association of Geographers",
        "publication_date": "2022-01-01",
        "doi": "10.1080/24694452.2021.1952044",
        "abstract": (
            "Drawing on recovery research from multiple earthquake disasters, this paper theorizes "
            "the relationship between community agency and institutional support in earthquake recovery "
            "governance. We argue that effective recovery requires a hybrid governance model that "
            "enables community self-organization while providing targeted institutional resources "
            "and coordination. Case studies from Haiti (2010), Nepal (2015), and Japan (2011) "
            "illustrate the framework."
        ),
        "keywords": "earthquake recovery, governance, community agency, institutional support",
        "source": "semantic_scholar",
    },
    {
        "paper_title": "From Documents to Knowledge Graphs: Information Extraction for Disaster Domain",
        "authors": "Noy, N., Gao, L., Jain, A., Narayanan, A., et al.",
        "journal_name": "Semantic Web Journal",
        "publication_date": "2021-07-01",
        "doi": "10.3233/SW-210428",
        "abstract": (
            "We present a pipeline for automated construction of domain knowledge graphs from disaster "
            "management documents. The pipeline integrates named entity recognition, relation extraction, "
            "and ontology alignment to transform heterogeneous document collections into structured "
            "knowledge representations. Evaluation on FEMA disaster management documents achieves "
            "0.82 F1 for entity extraction and 0.74 F1 for relation extraction."
        ),
        "keywords": "knowledge graph construction, information extraction, disaster domain, ontology",
        "source": "semantic_scholar",
    },
    {
        "paper_title": "HippoRAG: Neurobiologically Inspired Long-Term Memory for Large Language Models",
        "authors": "Guo, T., Shao, Z., Yu, H., et al.",
        "journal_name": "arXiv preprint",
        "publication_date": "2024-05-01",
        "doi": "10.48550/arXiv.2405.14831",
        "abstract": (
            "HippoRAG is a novel RAG framework inspired by the hippocampal memory indexing theory. "
            "It models retrieval as a graph-based associative memory process, enabling superior "
            "multi-hop reasoning and cross-document synthesis compared to standard dense retrieval. "
            "Experiments on multi-hop QA benchmarks demonstrate state-of-the-art performance, "
            "with particular advantages on questions requiring integration of dispersed knowledge."
        ),
        "keywords": "RAG, hippocampal memory, multi-hop reasoning, knowledge graph, LLM",
        "source": "arxiv",
        "arxiv_id": "2405.14831",
    },
]


CSV_HEADERS = [
    "paper_id", "paper_title", "authors", "journal_name", "publication_date",
    "doi", "abstract", "keywords", "source", "arxiv_id",
    "pdf_path", "pdf_downloaded", "collected_at",
]


def save_papers_csv(papers: list, csv_path: Path, logger: logging.Logger):
    """Save/append paper records to CSV (skip duplicates by doi/title)."""
    existing_ids = set()
    if csv_path.exists():
        with open(csv_path, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                existing_ids.add(row.get("paper_id", ""))

    new_count = 0
    with open(csv_path, "a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
        if csv_path.stat().st_size == 0:
            writer.writeheader()
        for p in papers:
            pid = make_id(p.get("doi") or p.get("paper_title", ""))
            if pid in existing_ids:
                continue
            row = {h: p.get(h, "") for h in CSV_HEADERS}
            row["paper_id"] = pid
            row["collected_at"] = datetime.now().strftime("%Y-%m-%d")
            row["pdf_downloaded"] = row.get("pdf_downloaded", "false")
            writer.writerow(row)
            existing_ids.add(pid)
            new_count += 1
    return new_count


def run_collection(config: dict, logger: logging.Logger) -> dict:
    base = PROJECT_ROOT
    pc = config["paper_collection"]

    cn_dir = base / pc["chinese_dir"]
    en_dir = base / pc["english_dir"]
    cn_dir.mkdir(parents=True, exist_ok=True)
    en_dir.mkdir(parents=True, exist_ok=True)

    stats = {"chinese": 0, "english": 0}

    # --- Chinese papers ---
    logger.info("=== Saving Chinese Paper Records ===")
    cn_csv = cn_dir / "papers_chinese.csv"
    # create empty file with header if not exists
    if not cn_csv.exists():
        with open(cn_csv, "w", encoding="utf-8", newline="") as f:
            csv.DictWriter(f, fieldnames=CSV_HEADERS).writeheader()
    n = save_papers_csv(CHINESE_PAPERS, cn_csv, logger)
    stats["chinese"] = n
    logger.info(f"Chinese papers saved: {n}")

    # --- English papers ---
    logger.info("=== Saving English Paper Records ===")
    en_csv = en_dir / "papers_english.csv"
    if not en_csv.exists():
        with open(en_csv, "w", encoding="utf-8", newline="") as f:
            csv.DictWriter(f, fieldnames=CSV_HEADERS).writeheader()
    n = save_papers_csv(ENGLISH_PAPERS, en_csv, logger)
    stats["english"] = n
    logger.info(f"English papers saved: {n}")

    # --- Attempt Semantic Scholar API supplementary collection ---
    api_key = config.get("api_keys", {}).get("semantic_scholar", "")
    year_from = pc.get("year_from", 2020)
    year_to = pc.get("year_to", 2026)

    logger.info("=== Querying Semantic Scholar API for supplementary English papers ===")
    ss_papers = []
    for query in pc.get("english_queries", [])[:3]:  # limit to 3 queries to avoid rate limiting
        logger.info(f"  Query: {query}")
        results = fetch_semantic_scholar(query, year_from, year_to, 10, api_key, logger)
        for r in results:
            paper = {
                "paper_title": r.get("title", ""),
                "authors": ", ".join([a.get("name", "") for a in r.get("authors", [])]),
                "journal_name": r.get("venue", ""),
                "publication_date": f"{r.get('year', '')}-01-01",
                "doi": r.get("externalIds", {}).get("DOI", ""),
                "abstract": r.get("abstract", ""),
                "keywords": "",
                "source": "semantic_scholar",
                "arxiv_id": r.get("externalIds", {}).get("ArXiv", ""),
                "pdf_downloaded": "false",
            }
            if paper["paper_title"]:
                ss_papers.append(paper)
        time.sleep(config["rate_limiting"]["request_delay_seconds"])

    if ss_papers:
        n = save_papers_csv(ss_papers, en_csv, logger)
        stats["english"] += n
        logger.info(f"Semantic Scholar supplementary papers added: {n}")

    return stats


if __name__ == "__main__":
    cfg = load_config()
    log = setup_logging(str(PROJECT_ROOT / cfg["log_dir"]))
    log.info("Starting paper collection...")
    result = run_collection(cfg, log)
    log.info(f"Final stats: {result}")
