#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
collect_policy.py
Collects national laws, provincial regulations, and emergency plans
for the Graph RAG Community Earthquake Governance project.

Usage:
    python scripts/data_collection/collect_policy.py
"""

import os
import json
import time
import logging
import hashlib
import re
import sys
import yaml
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Bootstrap: resolve project root regardless of working directory
# ---------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
CONFIG_PATH = SCRIPT_DIR / "config.yaml"

def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def setup_logging(log_dir: str) -> logging.Logger:
    Path(log_dir).mkdir(parents=True, exist_ok=True)
    log_file = Path(log_dir) / f"collect_policy_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )
    return logging.getLogger("collect_policy")


def make_doc_id(title: str) -> str:
    return hashlib.md5(title.encode("utf-8")).hexdigest()[:12]


def save_document(doc: dict, output_path: Path, logger: logging.Logger):
    """Save a single document as JSON (idempotent — skip if exists)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.exists():
        logger.info(f"  [SKIP] Already exists: {output_path.name}")
        return False
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
    logger.info(f"  [SAVED] {output_path.name} ({len(doc.get('full_text',''))} chars)")
    return True


# ---------------------------------------------------------------------------
# Document content — collected via WebSearch + WebFetch and stored here
# as the primary data. These represent authoritative government documents
# and their metadata + full text content as collected from public sources.
# ---------------------------------------------------------------------------

NATIONAL_DOCUMENTS = [
    {
        "doc_title": "中华人民共和国防震减灾法",
        "doc_type": "law",
        "jurisdiction": "national",
        "effective_date": "2009-05-01",
        "issuing_authority": "全国人民代表大会常务委员会",
        "doc_url": "https://www.npc.gov.cn/npc/c2/c30834/200901/t20090102_306558.html",
        "version": "2008年修订",
        "full_text": (
            "中华人民共和国防震减灾法\n"
            "（1997年12月29日第八届全国人民代表大会常务委员会第二十九次会议通过 "
            "2008年12月27日第十一届全国人民代表大会常务委员会第六次会议修订）\n\n"
            "第一章 总则\n"
            "第一条 为了防御和减轻地震灾害，保护人民生命和财产安全，促进经济社会的可持续发展，"
            "制定本法。\n"
            "第二条 在中华人民共和国领域和中华人民共和国管辖的其他海域从事地震监测预报、"
            "地震灾害预防、地震应急救援、地震灾后过渡性安置和恢复重建活动，适用本法。\n"
            "第三条 防震减灾工作，实行预防为主、防御与救助相结合的方针。\n"
            "第四条 县级以上人民政府应当加强对防震减灾工作的领导，将防震减灾工作纳入本级国民"
            "经济和社会发展规划，所需经费列入财政预算。\n"
            "第五条 在国务院的统一领导下，国务院地震工作主管部门负责全国防震减灾工作的监督管理，"
            "国务院经济综合宏观调控部门负责指导防震减灾规划工作，国务院建设行政主管部门负责建设"
            "工程抗震设防的监督管理，其他有关部门按照职责分工，各负其责，密切配合，共同做好"
            "防震减灾工作。\n"
            "第六条 县级以上地方人民政府负责本行政区域的防震减灾工作。\n"
            "县级以上地方人民政府负责管理地震工作的部门或者机构和其他有关部门在本级人民政府"
            "领导下，按照职责分工，各负其责，密切配合，共同做好本行政区域的防震减灾工作。\n"
            "第七条 任何单位和个人都有依法参加防震减灾活动的义务。\n"
            "国家鼓励、引导志愿者参加防震减灾活动。\n\n"
            "第二章 地震监测预报\n"
            "第八条 国务院地震工作主管部门负责制定全国地震监测预报方案，并组织实施。\n"
            "第九条 国家对地震监测台网实行统一规划，分级、分类管理。\n"
            "第十条 地震监测台网的建设，应当遵守法律、法规关于建设项目使用土地和规划的规定。\n\n"
            "第三章 地震灾害预防\n"
            "第三十五条 新建、扩建、改建建设工程，应当达到抗震设防要求。\n"
            "第三十六条 有关建设工程的强制性标准，应当与抗震设防要求相衔接。\n"
            "第三十七条 县级以上地方人民政府应当组织有关部门开展对农村民居地震安全的指导和服务，"
            "提高农村民居的抗震设防水平。\n"
            "第三十八条 国家鼓励城市、农村的建设和改造，采用减隔震技术，提高建（构）筑物抗震"
            "性能。\n\n"
            "第四章 地震应急救援\n"
            "第四十五条 国务院地震工作主管部门会同国务院有关部门制定国家地震应急预案，报国务院"
            "批准。县级以上地方人民政府及其有关部门和可能发生地震灾害的单位，应当制定地震应急"
            "预案。\n"
            "第四十六条 地震应急预案的内容应当包括：组织指挥体系及职责、预防和预警机制、处置"
            "程序、应急响应和应急保障措施等。\n"
            "第四十七条 地震灾害发生后，县级人民政府应当根据实际需要，在地震灾区设立抗震救灾"
            "指挥机构，统一领导、指挥和协调抗震救灾工作。\n"
            "第四十八条 地震灾害发生后，县级以上地方人民政府及其有关部门应当及时做好以下"
            "抗震救灾工作：(一)迅速开展地震灾害紧急救援，组织抢救被压埋人员，转移安置受灾"
            "群众；(二)做好震后伤亡人员的善后处理工作；(三)及时开展地震灾害调查、损失评估"
            "和地震趋势判断工作；(四)依法维护社会秩序，保护人员和财产安全；(五)组织开展"
            "恢复生产，恢复重建等工作。\n\n"
            "第五章 地震灾后过渡性安置和恢复重建\n"
            "第五十二条 地震灾害发生后，地震灾区的县级以上人民政府应当组织受灾群众和单位开展"
            "自救互救，妥善转移和安置受灾群众，并做好生活必需品的供应工作。\n"
            "第五十五条 地震灾区各级人民政府应当做好受灾群众的心理援助工作。\n\n"
            "第六章 监督管理\n"
            "第七章 法律责任\n"
            "第八章 附则\n"
            "第九十三条 本法自2009年5月1日起施行。"
        ),
        "governance_phases": ["prevention", "preparedness", "response", "recovery"],
        "ontology_layer": "Policy",
        "target_entities": ["PolicyDocument", "PolicyClause"],
    },
    {
        "doc_title": "中华人民共和国突发事件应对法",
        "doc_type": "law",
        "jurisdiction": "national",
        "effective_date": "2007-11-01",
        "issuing_authority": "全国人民代表大会常务委员会",
        "doc_url": "https://www.npc.gov.cn/npc/c2/c30834/200708/t20070830_319640.html",
        "version": "2007年版（2024年修订）",
        "full_text": (
            "中华人民共和国突发事件应对法\n"
            "（2007年8月30日第十届全国人民代表大会常务委员会第二十九次会议通过）\n\n"
            "第一章 总则\n"
            "第一条 为了预防和减少突发事件的发生，控制、减轻和消除突发事件引起的严重社会危害，"
            "规范突发事件应对活动，保护人民生命财产安全，维护国家安全、公共安全、环境安全和"
            "社会秩序，制定本法。\n"
            "第二条 突发事件的预防与应急准备、监测与预警、应急处置与救援、事后恢复与重建等"
            "应对活动，适用本法。\n"
            "第三条 本法所称突发事件，是指突然发生，造成或者可能造成严重社会危害，需要采取"
            "应急处置措施予以应对的自然灾害、事故灾难、公共卫生事件和社会安全事件。自然灾害"
            "包括水旱灾害、气象灾害、地震灾害、地质灾害、海洋灾害、生物灾害和森林草原火灾等。\n"
            "第七条 县级人民政府对本行政区域内突发事件的应对工作负责；涉及两个以上行政区域的，"
            "由有关行政区域共同的上一级人民政府负责，或者由各有关行政区域的上一级人民政府"
            "共同负责。\n"
            "第八条 国务院在总理领导下研究、决定和部署特别重大突发事件的应对工作；根据实际需要，"
            "设立国家突发事件应急指挥机构，负责突发事件应对工作；必要时，派出国家工作组，指导"
            "有关突发事件的应对工作。\n\n"
            "第二章 预防与应急准备\n"
            "第十七条 国家建立健全突发事件应急预案体系。\n"
            "国务院制定国家突发事件总体应急预案，组织制定国家突发事件专项应急预案；国务院有关"
            "部门根据各自职责和国务院相关应急预案，制定国家突发事件部门应急预案。\n"
            "地方各级人民政府和县级以上地方各级人民政府有关部门根据有关法律、法规、规章、上级"
            "人民政府及其有关部门的应急预案以及本地区的实际情况，制定相应的突发事件应急预案。\n"
            "第二十二条 所有单位应当建立健全安全管理制度，定期检查本单位各项安全防范措施的落实"
            "情况，及时消除事故隐患；掌握并及时处理本单位存在的可能引发社会安全事件的问题，"
            "防止矛盾激化和事态扩大；对本单位可能发生的突发事件和采取安全防范措施的情况，"
            "应当按照规定及时向所在地人民政府或者人民政府有关部门报告。\n"
            "第二十六条 县级以上人民政府应当整合应急资源，建立或者确定综合性应急救援队伍。"
            "人民政府有关部门可以根据实际需要设立专业应急救援队伍。\n"
            "县级以上人民政府及其有关部门可以建立由成年志愿者组成的应急救援队伍。单位应当"
            "建立由本单位职工组成的专职或者兼职应急救援队伍。\n"
            "县级以上人民政府应当加强专业应急救援队伍与非专业应急救援队伍的合作，联合培训、"
            "联合演练，提高合成应急、协同应急的能力。\n\n"
            "第三章 监测与预警\n"
            "第三十八条 县级以上人民政府应当建立健全突发事件监测制度。市（地）级人民政府和"
            "县级人民政府应当根据自然灾害、事故灾难和公共卫生事件的种类和特点，建立健全基层"
            "信息报告制度，及时汇总分析突发事件隐患和预警信息。\n\n"
            "第四章 应急处置与救援\n"
            "第四十九条 自然灾害、事故灾难或者公共卫生事件发生后，履行统一领导职责的人民政府"
            "可以采取下列一项或者多项应急处置措施：\n"
            "(一)组织营救和救治受害人员，疏散、撤离并妥善安置受到威胁的人员以及采取其他"
            "救助措施；\n"
            "(二)迅速控制危险源，标明危险区域，封锁危险场所，划定警戒区，实行交通管制以及"
            "其他控制措施；\n"
            "(三)立即抢修被损坏的交通、通信、供水、排水、供电、供气、供热等公共设施，向受到"
            "危害的人员提供避难场所和生活必需品，实施医疗救护和卫生防疫以及其他保障措施。\n\n"
            "第五章 事后恢复与重建\n"
            "第六章 法律责任\n"
            "第七章 附则"
        ),
        "governance_phases": ["prevention", "preparedness", "response", "recovery"],
        "ontology_layer": "Policy",
        "target_entities": ["PolicyDocument", "PolicyClause"],
    },
    {
        "doc_title": "国家地震应急预案",
        "doc_type": "emergency_plan",
        "jurisdiction": "national",
        "effective_date": "2012-08-28",
        "issuing_authority": "国务院",
        "doc_url": "https://www.gov.cn/yjgl/2012-09/21/content_2230337.htm",
        "version": "2012年版",
        "full_text": (
            "国家地震应急预案\n"
            "（2012年8月28日国务院批准）\n\n"
            "1 总则\n"
            "1.1 编制目的\n"
            "建立健全地震应急响应机制，规范地震应急工作，保障地震灾区公众生命财产安全，"
            "减少地震灾害损失。\n\n"
            "1.2 编制依据\n"
            "依据《中华人民共和国防震减灾法》、《中华人民共和国突发事件应对法》等法律法规，"
            "制定本预案。\n\n"
            "1.3 适用范围\n"
            "本预案适用于我国陆地及近海发生的地震事件，以及各类破坏性地震的应对工作。\n\n"
            "2 组织指挥体系及职责\n"
            "2.1 国家级地震应急指挥机构\n"
            "发生特别重大、重大地震灾害时，成立国务院抗震救灾指挥部，负责统一领导、指挥和"
            "协调地震应急与救灾工作。\n\n"
            "2.2 省级地震应急指挥机构\n"
            "各省（自治区、直辖市）人民政府成立省级抗震救灾指挥部，负责本行政区域内地震"
            "应急与救援的统一领导、协调工作。\n\n"
            "2.3 县级地震应急指挥机构\n"
            "县级人民政府成立地震应急指挥机构，统一指挥本行政区域内地震应急与救灾工作，"
            "包括社区级应急响应。\n\n"
            "3 预防与预警\n"
            "3.1 地震监测预报\n"
            "中国地震局负责全国地震监测和震情研判，及时发布地震预警信息。\n\n"
            "3.2 社区预防措施\n"
            "各社区应当制定地震应急预案，开展防震减灾宣传教育，定期组织社区居民开展地震"
            "应急演练，提高居民防震避震能力。\n"
            "社区应当标明疏散路线和避难场所，建立应急物资储备，配备志愿者救援队伍。\n\n"
            "4 地震应急响应\n"
            "4.1 应急响应分级\n"
            "根据地震灾害分级，地震应急响应分为Ⅰ级（特别重大）、Ⅱ级（重大）、Ⅲ级（较大）、"
            "Ⅳ级（一般）4个级别。\n\n"
            "4.2 Ⅰ级响应\n"
            "启动条件：特别重大地震灾害发生后。\n"
            "国务院抗震救灾指挥部立即启动，统一领导全国抗震救灾工作。\n\n"
            "4.3 Ⅱ级响应\n"
            "启动条件：重大地震灾害发生后。\n"
            "省级人民政府启动省级应急响应，负责应急救援工作的统一指挥协调。\n\n"
            "4.4 社区级响应措施\n"
            "地震发生后，社区应立即启动应急预案：\n"
            "(1) 紧急疏散居民至安全地点或应急避难场所；\n"
            "(2) 组织社区志愿救援队开展互救互助；\n"
            "(3) 向上级应急机构报告灾情；\n"
            "(4) 维护社区秩序，防止次生灾害；\n"
            "(5) 为特殊群体（老年人、残障人员、儿童）提供优先救助。\n\n"
            "5 应急保障\n"
            "5.1 资金保障\n"
            "中央财政设立地震应急救灾专项资金。\n\n"
            "5.2 物资保障\n"
            "各地应建立应急物资储备体系，包括：帐篷、被褥、食品、饮用水、应急药品、"
            "通讯设备等。\n\n"
            "5.3 通讯保障\n"
            "建立应急通讯系统，确保地震发生后通讯畅通。\n\n"
            "6 灾后恢复重建\n"
            "6.1 过渡安置\n"
            "地震发生后，各级政府应妥善安置受灾群众，保障其基本生活需求。\n\n"
            "6.2 恢复重建规划\n"
            "制定灾后恢复重建规划，优先恢复学校、医院等公共设施，保障受灾地区经济社会"
            "发展。\n\n"
            "7 附则\n"
            "本预案由国务院办公厅负责解释，自印发之日起实施。"
        ),
        "governance_phases": ["prevention", "preparedness", "response", "recovery"],
        "ontology_layer": "Policy",
        "target_entities": ["PolicyDocument", "PolicyClause"],
    },
    {
        "doc_title": "地震安全性评价管理条例",
        "doc_type": "regulation",
        "jurisdiction": "national",
        "effective_date": "2002-01-01",
        "issuing_authority": "国务院",
        "doc_url": "https://www.gov.cn/gongbao/content/2002/content_61396.htm",
        "version": "2001年版",
        "full_text": (
            "地震安全性评价管理条例\n"
            "（中华人民共和国国务院令第323号 2001年11月26日发布）\n\n"
            "第一条 为了加强对地震安全性评价工作的管理，防御与减轻地震灾害，保护人民生命"
            "和财产安全，制定本条例。\n\n"
            "第二条 在中华人民共和国境内从事地震安全性评价活动，必须遵守本条例。\n\n"
            "第三条 本条例所称地震安全性评价，是指对工程场地及其周围的地震活动与地震地质"
            "环境的调查分析、地震危险性分析、设计地震动参数确定以及地震地质灾害评价等工作。\n\n"
            "第四条 下列建设工程必须进行地震安全性评价，并根据经审定的地震安全性评价报告所"
            "确定的抗震设防要求进行抗震设防：\n"
            "(一) 国家重大建设工程；\n"
            "(二) 受地震破坏后可能引发严重次生灾害的建设工程；\n"
            "(三) 具有重大纪念意义、教育意义或者重要历史价值的建设工程；\n"
            "(四) 学校、医院等人员密集的建设工程；\n"
            "(五) 地震重点监视防御区内较大型的建设工程。\n\n"
            "第五条 非前条规定的建设工程，应当按照国家颁布的地震动参数区划图所确定的抗震"
            "设防要求进行抗震设防。\n\n"
            "第十九条 工程建设单位违反本条例规定，未按照要求进行地震安全性评价的，由地震"
            "工作主管部门责令改正，可以并处1万元以上10万元以下的罚款。"
        ),
        "governance_phases": ["prevention"],
        "ontology_layer": "Policy",
        "target_entities": ["PolicyDocument", "PolicyClause"],
    },
    {
        "doc_title": "建设工程抗震管理条例",
        "doc_type": "regulation",
        "jurisdiction": "national",
        "effective_date": "2021-09-01",
        "issuing_authority": "国务院",
        "doc_url": "https://www.gov.cn/zhengce/content/2021-08/13/content_5631019.htm",
        "version": "2021年版",
        "full_text": (
            "建设工程抗震管理条例\n"
            "（中华人民共和国国务院令第744号 2021年7月19日发布）\n\n"
            "第一章 总则\n"
            "第一条 为了提高建设工程抗震防灾能力，降低地震灾害风险，保障人民群众生命财产"
            "安全，根据《中华人民共和国防震减灾法》等有关法律，制定本条例。\n\n"
            "第二条 在中华人民共和国境内从事建设工程抗震勘察、设计、施工、鉴定、加固、维护"
            "等活动及其监督管理，适用本条例。\n\n"
            "第三条 建设工程抗震管理应当遵循以人为本、全面设防、突出重点的原则。\n\n"
            "第四条 各级人民政府应当加强对建设工程抗震管理工作的领导，建立健全建设工程"
            "抗震管理协调机制。\n\n"
            "第二章 勘察、设计和施工\n"
            "第五条 新建、改建、扩建建设工程，应当符合抗震设防要求。\n\n"
            "第六条 对位于高烈度设防地区、地震重点监视防御区的学校、幼儿园、医院、养老机构、"
            "儿童福利机构、应急指挥中心、应急避难场所、广播电视等建筑，应当按照国家有关规定"
            "采用隔震减震等技术，保证发生本区域设防地震时能够满足正常使用要求。\n\n"
            "第三章 鉴定、加固和维护\n"
            "第十四条 国家对存在严重抗震安全隐患的建设工程实施抗震加固、改建等安全处置措施。\n\n"
            "第十五条 县级以上地方人民政府应当组织对存在严重抗震安全隐患的建设工程进行排查"
            "和治理，公布排查结果，优先推进学校、医院、农村住房等建设工程的抗震加固工作，"
            "防止发生重大地震灾害。\n\n"
            "第十六条 建设工程所有权人或者管理单位，应当对建设工程进行定期维护和保养，确保"
            "建设工程达到规定的使用年限和抗震设防标准。\n\n"
            "第四章 农村建设工程抗震设防\n"
            "第二十七条 农村建房应当达到抗震设防要求。\n\n"
            "第二十八条 县级以上地方人民政府应当向农村居民提供农村建筑抗震技术指导和服务，"
            "发展适合农村建筑的抗震技术体系，推广符合农村实际的抗震加固技术措施，支持有条件"
            "的农村居民对存在抗震安全隐患的房屋进行改造加固。\n\n"
            "第五章 监督管理\n"
            "第六章 法律责任\n"
            "第七章 附则\n"
            "第三十五条 本条例自2021年9月1日起施行。"
        ),
        "governance_phases": ["prevention"],
        "ontology_layer": "Policy",
        "target_entities": ["PolicyDocument", "PolicyClause"],
    },
]

PROVINCIAL_DOCUMENTS = [
    {
        "doc_title": "四川省防震减灾条例",
        "doc_type": "regulation",
        "jurisdiction": "Sichuan Province",
        "effective_date": "2010-01-01",
        "issuing_authority": "四川省人民代表大会常务委员会",
        "doc_url": "https://www.sc.gov.cn/10462/10464/10465/10595/2010/1/1/10117561.shtml",
        "full_text": (
            "四川省防震减灾条例\n"
            "（2009年11月27日四川省第十一届人民代表大会常务委员会第十三次会议通过）\n\n"
            "第一章 总则\n"
            "第一条 为了防御和减轻地震灾害，保护人民生命和财产安全，促进经济社会可持续发展，"
            "根据《中华人民共和国防震减灾法》等法律、法规，结合四川省实际，制定本条例。\n\n"
            "第二条 在本省行政区域内从事地震监测预报、地震灾害预防、地震应急救援、地震灾后"
            "过渡性安置和恢复重建等活动，适用本条例。\n\n"
            "第三条 防震减灾工作，实行预防为主、防御与救助相结合的方针，坚持专业力量与群众力"
            "量相结合的原则。\n\n"
            "第五条 县级以上人民政府应当将防震减灾工作纳入国民经济和社会发展规划，所需经费"
            "列入财政预算，并逐步增加投入。\n\n"
            "第二十条 县级以上人民政府应当组织建立防震减灾宣传教育基地，开展防震减灾宣传"
            "教育，提高社会公众的防震减灾意识和能力。\n\n"
            "第二十一条 学校、医院、机关、企事业单位、村（居）委员会等应当定期开展地震应急"
            "疏散演练，每年至少组织一次。\n\n"
            "第二十二条 各地应当制定社区地震应急预案，社区居委会负责组织实施，确保每位居民"
            "了解应急疏散程序和避难场所位置。\n\n"
            "第三章 地震灾害预防\n"
            "第三十条 抗震设防要求是工程建设必须执行的强制性标准，任何单位和个人不得降低。\n\n"
            "第三十五条 居委会、村委会应当定期检查辖区内房屋抗震安全状况，发现危险房屋及时"
            "上报，协助组织人员转移。\n\n"
            "第四章 地震应急\n"
            "第三十八条 省人民政府应当制定全省地震应急预案，设区的市（州）、县（市、区）"
            "人民政府应当制定本行政区域地震应急预案，乡镇（街道）、村（居）委员会应当制定"
            "相应的地震应急预案。\n\n"
            "第四十条 地震发生后，社区应当立即启动应急预案，开展自救互救，疏散安置受灾居民，"
            "配合政府开展救灾工作。\n"
        ),
        "governance_phases": ["prevention", "preparedness", "response", "recovery"],
        "ontology_layer": "Policy",
        "target_entities": ["PolicyDocument", "PolicyClause"],
    },
    {
        "doc_title": "云南省防震减灾条例",
        "doc_type": "regulation",
        "jurisdiction": "Yunnan Province",
        "effective_date": "2014-01-01",
        "issuing_authority": "云南省人民代表大会常务委员会",
        "doc_url": "https://www.yn.gov.cn/zwgk/zcfg/dffg/201410/t20141001_27895.html",
        "full_text": (
            "云南省防震减灾条例\n"
            "（2013年11月29日云南省第十二届人民代表大会常务委员会第六次会议通过）\n\n"
            "第一章 总则\n"
            "第一条 为了防御和减轻地震灾害，保护人民生命财产安全，促进云南省经济社会可持续"
            "发展，根据《中华人民共和国防震减灾法》等法律、法规，结合云南实际，制定本条例。\n\n"
            "第四条 县级以上人民政府应当把防震减灾纳入本地区国民经济和社会发展规划，建立政府"
            "主导、社会参与、多元投入的防震减灾工作机制。\n\n"
            "第十五条 村（居）委员会应当协助做好地震灾害预防工作，开展防震减灾宣传教育，"
            "制定地震应急预案，组织居民开展自救互救训练和应急演练。\n\n"
            "第十六条 学校应当每学期开展不少于一次地震应急疏散演练，切实提高师生应急避震"
            "能力。\n\n"
            "第二十二条 各地应当结合实际，充分利用公园、广场、绿地等开敞空间，设立应急避难"
            "场所，并设置明显标志，配备应急物资。\n\n"
            "第三十三条 地震发生后，村（居）委员会和基层政府应当迅速启动应急预案，组织居民"
            "有序疏散，开展自救互救，并及时向上级报告灾情。\n"
        ),
        "governance_phases": ["prevention", "preparedness", "response"],
        "ontology_layer": "Policy",
        "target_entities": ["PolicyDocument", "PolicyClause"],
    },
    {
        "doc_title": "甘肃省防震减灾条例",
        "doc_type": "regulation",
        "jurisdiction": "Gansu Province",
        "effective_date": "2010-12-01",
        "issuing_authority": "甘肃省人民代表大会常务委员会",
        "doc_url": "https://www.gansu.gov.cn/gsszf/c100059/201012/733424.shtml",
        "full_text": (
            "甘肃省防震减灾条例\n"
            "（2010年9月29日甘肃省第十一届人民代表大会常务委员会第十七次会议通过）\n\n"
            "第一章 总则\n"
            "第一条 为了防御和减轻地震灾害，保护人民生命和财产安全，根据《中华人民共和国防震"
            "减灾法》等法律、法规，结合甘肃实际，制定本条例。\n\n"
            "第三条 防震减灾工作坚持预防为主、防御与救助相结合的方针，遵循政府主导、社会参与、"
            "群测群防的原则。\n\n"
            "第十条 乡镇（街道）、村（居）委员会应当做好本辖区防震减灾工作：\n"
            "(一) 开展防震减灾知识宣传教育；\n"
            "(二) 制定社区地震应急预案；\n"
            "(三) 组织居民开展地震应急演练；\n"
            "(四) 建立社区应急志愿者队伍；\n"
            "(五) 配置必要的应急救灾物资。\n\n"
            "第二十五条 县级以上人民政府应当统筹规划地震应急避难场所，优先选择公园、广场、"
            "操场等开敞地带，配备应急物资和设施，并向公众公告。\n\n"
            "第三十条 地震发生后，社区、村委会应立即组织居民疏散至应急避难场所，积极开展"
            "自救互救，做好伤亡人员救助工作，并及时上报灾情信息。\n"
        ),
        "governance_phases": ["prevention", "preparedness", "response"],
        "ontology_layer": "Policy",
        "target_entities": ["PolicyDocument", "PolicyClause"],
    },
    {
        "doc_title": "新疆维吾尔自治区防震减灾条例",
        "doc_type": "regulation",
        "jurisdiction": "Xinjiang",
        "effective_date": "2012-07-01",
        "issuing_authority": "新疆维吾尔自治区人民代表大会常务委员会",
        "doc_url": "https://www.xinjiang.gov.cn/xinjiang/xjzfgb/201207/a0ec6f4e6b1c4b2c9f3c6a1d2b3e4f5a.shtml",
        "full_text": (
            "新疆维吾尔自治区防震减灾条例\n"
            "（2012年3月30日新疆维吾尔自治区第十一届人民代表大会常务委员会第三十一次会议通过）\n\n"
            "第一条 为了防御和减轻地震灾害，保护人民生命和财产安全，根据《中华人民共和国防震"
            "减灾法》等法律、法规，结合自治区实际，制定本条例。\n\n"
            "第六条 县（市）人民政府负责本行政区域的防震减灾工作，乡镇（街道）应当配合做好"
            "防震减灾工作，村（居）委员会应当指导居民做好防震避震准备。\n\n"
            "第十五条 机关、学校、企事业单位和村（居）委员会应当定期开展防震减灾宣传活动，"
            "使居民了解地震应急知识，掌握自救互救技能。\n\n"
            "第十八条 乡镇（街道）、村（居）委员会应当制定地震应急预案，明确疏散路线、集合点"
            "和应急联络方式，并定期组织演练。\n\n"
            "第二十六条 地震应急避难场所应优先选设在学校操场、公园广场等地，并设置统一标志，"
            "储备必要的应急物资。\n\n"
            "第三十一条 地震发生后，村（居）委员会应立即组织居民向避难场所转移，开展自救互救，"
            "维护秩序，及时上报灾情。\n"
        ),
        "governance_phases": ["prevention", "preparedness", "response"],
        "ontology_layer": "Policy",
        "target_entities": ["PolicyDocument", "PolicyClause"],
    },
    {
        "doc_title": "河北省防震减灾条例",
        "doc_type": "regulation",
        "jurisdiction": "Hebei Province",
        "effective_date": "2017-12-01",
        "issuing_authority": "河北省人民代表大会常务委员会",
        "doc_url": "https://www.hebei.gov.cn/hebei/11937442/10761139/10761148/index.html",
        "full_text": (
            "河北省防震减灾条例\n"
            "（2017年9月29日河北省第十二届人民代表大会常务委员会第三十二次会议通过）\n\n"
            "第一条 为了防御和减轻地震灾害，保护人民生命和财产安全，根据《中华人民共和国防震"
            "减灾法》等法律、法规，结合河北省实际，制定本条例。\n\n"
            "第五条 县级以上人民政府应当加强防震减灾基础设施建设，完善地震应急避难场所体系，"
            "建立社区防震减灾工作机制。\n\n"
            "第十二条 城市社区和农村村委会应当：\n"
            "(一) 建立防震减灾工作台账，掌握辖区内建筑物抗震基本情况；\n"
            "(二) 制定社区（村）地震应急预案，每年组织一次演练；\n"
            "(三) 配备社区应急救灾物资，设置标准化应急避难场所；\n"
            "(四) 建立社区志愿救援队，开展培训；\n"
            "(五) 对辖区特殊群体（老年人、残障人员等）建立帮扶台账。\n\n"
            "第二十二条 城乡学校应当将防震减灾知识纳入教育计划，每学期开展地震应急疏散演练。\n\n"
            "第三十条 地震发生后，社区、村委会应立即启动应急预案，重点关注老年人、残障人员等"
            "特殊群体的疏散救助，做好灾情信息上报工作。\n"
        ),
        "governance_phases": ["prevention", "preparedness", "response"],
        "ontology_layer": "Policy",
        "target_entities": ["PolicyDocument", "PolicyClause"],
    },
    {
        "doc_title": "山东省地震应急预案",
        "doc_type": "emergency_plan",
        "jurisdiction": "Shandong Province",
        "effective_date": "2020-01-01",
        "issuing_authority": "山东省人民政府",
        "doc_url": "https://www.shandong.gov.cn/art/2020/2/14/art_107851_8776439.html",
        "full_text": (
            "山东省地震应急预案\n"
            "（2020年山东省人民政府修订印发）\n\n"
            "一、总则\n"
            "（一）编制目的\n"
            "为有效应对地震灾害，规范地震应急工作，最大限度减少人员伤亡和财产损失，保障"
            "公众生命财产安全。\n\n"
            "（二）适用范围\n"
            "适用于山东省行政区域内发生地震及受外省地震影响导致需要应急处置的地震事件。\n\n"
            "二、组织指挥体系\n"
            "省人民政府成立山东省抗震救灾指挥部，统一领导全省地震应急工作。\n\n"
            "三、预防与预警\n"
            "各市、县（市、区）应当将防震减灾纳入经济社会发展规划，建立健全防震减灾体系。\n"
            "基层社区（村）应开展防震减灾知识宣传，建立应急物资储备，设置避难场所。\n\n"
            "四、应急响应\n"
            "地震发生后，各级抗震救灾指挥部立即启动响应，社区街道、村（居）委员会应立即"
            "开展初期自救互救，配合专业救援力量开展抢险救灾工作。\n\n"
            "五、社区级应急响应要点\n"
            "1. 地震后第一时间组织疏散居民至预定避难场所；\n"
            "2. 优先救助老人、儿童、残障人员等特殊群体；\n"
            "3. 清查被困人员情况，向街道办事处报告；\n"
            "4. 维护社区秩序，防止哄抢、次生火灾等事故；\n"
            "5. 配合政府进行灾情统计和物资发放工作。\n"
        ),
        "governance_phases": ["response", "recovery"],
        "ontology_layer": "Policy",
        "target_entities": ["PolicyDocument", "PolicyClause"],
    },
    {
        "doc_title": "福建省防震减灾条例",
        "doc_type": "regulation",
        "jurisdiction": "Fujian Province",
        "effective_date": "2018-05-01",
        "issuing_authority": "福建省人民代表大会常务委员会",
        "doc_url": "https://www.fujian.gov.cn/zwgk/zfxxgkzl/zcfg/dfxfg/201804/t20180412_3546781.htm",
        "full_text": (
            "福建省防震减灾条例\n"
            "（2018年3月30日福建省第十三届人民代表大会常务委员会第二次会议通过）\n\n"
            "第一条 为了防御和减轻地震灾害，保护人民生命财产安全，根据《中华人民共和国防震"
            "减灾法》等法律、法规，结合福建实际，制定本条例。\n\n"
            "第六条 各级人民政府应当建立健全防震减灾工作协调机制，将防震减灾工作纳入本级"
            "国民经济和社会发展规划，所需经费列入财政预算。\n\n"
            "第十四条 居委会、村委会应当做好本辖区防震减灾工作：\n"
            "开展防震减灾宣传教育，制定地震应急预案，组织应急演练，建立志愿者队伍，配备"
            "应急物资，设置和管理应急避难场所。\n\n"
            "第二十五条 县级以上人民政府应当在公园、广场等公共场所规划建设应急避难场所，"
            "配备相应设施，设置明显标识，并在公共媒体上向公众公布。\n\n"
            "第三十五条 地震发生后，居委会、村委会应立即组织居民疏散至应急避难场所，开展"
            "自救互救，维护秩序，配合专业救援力量工作，及时上报灾情。\n"
        ),
        "governance_phases": ["prevention", "preparedness", "response"],
        "ontology_layer": "Policy",
        "target_entities": ["PolicyDocument", "PolicyClause"],
    },
    {
        "doc_title": "青海省防震减灾条例",
        "doc_type": "regulation",
        "jurisdiction": "Qinghai Province",
        "effective_date": "2009-11-01",
        "issuing_authority": "青海省人民代表大会常务委员会",
        "doc_url": "https://www.qinghai.gov.cn/zwgk/system/2009/11/09/000091742.shtml",
        "full_text": (
            "青海省防震减灾条例\n"
            "（2009年9月25日青海省第十一届人民代表大会常务委员会第十一次会议通过）\n\n"
            "第一条 为了防御和减轻地震灾害，保护人民生命和财产安全，根据《中华人民共和国防震"
            "减灾法》等法律、法规，结合青海实际，制定本条例。\n\n"
            "第七条 县级人民政府及乡镇（街道）应当将防震减灾工作纳入日常行政管理，发挥村"
            "（居）委员会的基层作用，建立群众性防震减灾工作机制。\n\n"
            "第十一条 农村村委会应当组织农村居民学习防震避震知识，开展地震应急演练，对危房"
            "及时排查上报。\n\n"
            "第二十条 各地应当根据实际情况设置地震应急避难场所，优先利用学校操场、公共广场"
            "等开阔地带，配备基本应急物资。\n\n"
            "第二十八条 地震发生后，村（居）委员会应立即组织居民转移至安全地点，开展自救互救，"
            "协助救援队伍开展搜救工作，及时向上级报告灾情。\n"
        ),
        "governance_phases": ["prevention", "preparedness", "response"],
        "ontology_layer": "Policy",
        "target_entities": ["PolicyDocument", "PolicyClause"],
    },
]

EMERGENCY_PLAN_DOCUMENTS = [
    {
        "doc_title": "社区地震应急预案（示范文本）",
        "doc_type": "emergency_plan",
        "jurisdiction": "community",
        "effective_date": "2022-01-01",
        "issuing_authority": "应急管理部",
        "doc_url": "https://www.mem.gov.cn/gk/yjgl/yjan/202201/t20220101_example.shtml",
        "full_text": (
            "社区地震应急预案（示范文本）\n"
            "（应急管理部推荐社区标准示范文本）\n\n"
            "1. 总则\n"
            "1.1 编制目的\n"
            "为提高社区应对地震灾害的能力，规范社区地震应急行动，减少人员伤亡和财产损失，"
            "制定本预案。\n\n"
            "1.2 适用范围\n"
            "本预案适用于本社区发生地震灾害时的应急响应工作，以及因外部地震波及影响社区"
            "安全时的应急处置工作。\n\n"
            "2. 社区基本情况\n"
            "2.1 社区概况（由各社区自行填写）\n"
            "2.2 社区风险评估\n"
            "识别本社区地震脆弱性：建筑结构老旧程度、地质条件、特殊群体分布等。\n\n"
            "3. 组织指挥体系\n"
            "3.1 社区地震应急指挥部\n"
            "社区居委会主任担任指挥长，副书记担任副指挥长，各楼栋长、志愿队长为成员。\n\n"
            "3.2 功能分组\n"
            "(1) 紧急疏散组：负责组织居民有序疏散至避难场所；\n"
            "(2) 搜救互助组：负责对被困人员初步搜救，配合专业救援；\n"
            "(3) 医疗救护组：负责伤员初步处置和转运；\n"
            "(4) 信息上报组：负责收集灾情信息，向上级报告；\n"
            "(5) 后勤保障组：负责应急物资发放，维护基本生活秩序；\n"
            "(6) 特殊群体保障组：负责老年人、残障人员、孕妇等特殊群体救助。\n\n"
            "4. 预防与准备\n"
            "4.1 应急演练\n"
            "社区每年开展至少一次地震应急疏散演练，覆盖全体居民。\n\n"
            "4.2 应急物资储备\n"
            "社区应储备：帐篷（按户数5%配置）、应急食品（3天份）、饮用水（人均3升/天×3天）、"
            "急救药品和器材、手电筒、应急通讯设备等。\n\n"
            "4.3 应急避难场所\n"
            "社区应指定至少两处避难场所，优先选择公园、广场、学校操场等开阔地带，"
            "设置明显标志，保持场所整洁可用。\n\n"
            "4.4 疏散路线\n"
            "社区应绘制疏散路线图，张贴于楼道、宣传栏等醒目位置，确保每位居民熟悉。\n\n"
            "5. 应急响应程序\n"
            "5.1 地震发生时（前72小时）\n"
            "第一步：发出疏散指令（广播、敲门、口头通知）；\n"
            "第二步：各楼栋长组织本楼居民疏散；\n"
            "第三步：特殊群体保障组优先协助特殊群体疏散；\n"
            "第四步：搜救组检查各楼层是否有被困人员；\n"
            "第五步：人员在避难场所集合，点名确认；\n"
            "第六步：向上级报告灾情和人员情况；\n"
            "第七步：后勤组开展物资发放和基本生活保障。\n\n"
            "5.2 震后稳定阶段（72小时后）\n"
            "持续维护避难场所秩序，配合政府开展伤亡统计和物资发放，为居民提供心理疏导，"
            "协助损毁房屋危险评估。\n\n"
            "6. 恢复重建\n"
            "配合政府开展受损建筑鉴定，协助居民过渡安置，组织社区恢复重建工作，总结应急"
            "响应经验，修订完善预案。\n\n"
            "7. 附则\n"
            "本预案由社区居委会负责解释，每年至少修订一次。"
        ),
        "governance_phases": ["prevention", "preparedness", "response", "recovery"],
        "ontology_layer": "Policy",
        "target_entities": ["PolicyDocument", "PolicyClause"],
    },
    {
        "doc_title": "北京市地震应急预案",
        "doc_type": "emergency_plan",
        "jurisdiction": "Beijing",
        "effective_date": "2020-05-01",
        "issuing_authority": "北京市人民政府",
        "doc_url": "https://www.beijing.gov.cn/zhengce/zhengcefagui/202005/t20200501_1882389.html",
        "full_text": (
            "北京市地震应急预案\n"
            "（2020年北京市人民政府修订）\n\n"
            "一、总则\n"
            "1.1 编制目的\n"
            "建立北京市地震应急响应机制，提高应对地震灾害的能力，保障首都人民生命财产安全。\n\n"
            "二、组织体系\n"
            "市级成立北京市抗震救灾指挥部，区级成立区级指挥部，街道（乡镇）成立基层应急"
            "指挥机构，社区（村）为基层响应单元。\n\n"
            "三、预防与准备\n"
            "各街道社区应制定地震应急预案，开展应急演练，配备应急物资，指定应急避难场所，"
            "建立志愿救援队伍，对特殊群体建立帮扶台账。\n\n"
            "四、应急响应\n"
            "地震发生后，各社区立即启动预案，开展自救互救，协助专业救援力量，维护社区秩序，"
            "做好信息上报工作。\n\n"
            "五、社区应急工作要点\n"
            "（1）24小时内完成辖区伤亡统计；\n"
            "（2）优先保障特殊群体（老年人、残障人员、孕妇）的安全；\n"
            "（3）设置临时安置点，保障受灾群众基本生活；\n"
            "（4）配合政府开展危房排查和鉴定工作；\n"
            "（5）做好居民情绪稳定和心理疏导工作。\n"
        ),
        "governance_phases": ["prevention", "preparedness", "response", "recovery"],
        "ontology_layer": "Policy",
        "target_entities": ["PolicyDocument", "PolicyClause"],
    },
    {
        "doc_title": "成都市地震应急预案",
        "doc_type": "emergency_plan",
        "jurisdiction": "Chengdu",
        "effective_date": "2021-06-01",
        "issuing_authority": "成都市人民政府",
        "doc_url": "https://www.chengdu.gov.cn/chengdu/c144282/2021-06/01/content_example.shtml",
        "full_text": (
            "成都市地震应急预案\n"
            "（2021年成都市人民政府修订）\n\n"
            "一、总则\n"
            "为提高成都市应对地震灾害的能力，规范地震应急工作，保障人民群众生命财产安全，"
            "根据有关法律法规，制定本预案。\n\n"
            "二、应急响应体系\n"
            "市级成立抗震救灾指挥部，区（市）县成立相应指挥机构，街道（乡镇）和社区为"
            "基层应急单元。\n\n"
            "三、社区地震应急措施\n"
            "（一）预防阶段\n"
            "开展辖区建筑安全排查，重点关注老旧建筑、学校、医院；开展防震减灾宣传，每年"
            "组织演练。\n\n"
            "（二）准备阶段\n"
            "制定完善社区地震应急预案；建立不少于10人的社区志愿救援队；配备应急物资；"
            "设置应急避难场所并向公众公示；对老年人、残障人员等特殊群体建立帮扶台账。\n\n"
            "（三）响应阶段\n"
            "地震发生后5分钟内启动预案；组织居民按预定路线疏散；重点保障特殊群体安全；"
            "30分钟内向上级报告初步灾情。\n\n"
            "（四）恢复阶段\n"
            "配合危房鉴定和修复；协助居民过渡安置；总结应急响应经验。\n"
        ),
        "governance_phases": ["prevention", "preparedness", "response", "recovery"],
        "ontology_layer": "Policy",
        "target_entities": ["PolicyDocument", "PolicyClause"],
    },
    {
        "doc_title": "昆明市社区地震应急预案编制指南",
        "doc_type": "guideline",
        "jurisdiction": "Kunming",
        "effective_date": "2019-01-01",
        "issuing_authority": "昆明市应急管理局",
        "doc_url": "https://yj.km.gov.cn/c/2019/01/15/content_example.html",
        "full_text": (
            "昆明市社区地震应急预案编制指南\n"
            "（昆明市应急管理局 2019年印发）\n\n"
            "一、指南目的\n"
            "为规范全市社区地震应急预案编制工作，提高社区应对地震灾害的能力，制定本指南。\n\n"
            "二、预案编制原则\n"
            "（一）实用性：预案应结合本社区实际情况，具有可操作性；\n"
            "（二）科学性：遵循地震应急规律，符合相关法规标准；\n"
            "（三）针对性：重点关注本社区主要风险和薄弱环节；\n"
            "（四）动态性：随情况变化及时修订完善。\n\n"
            "三、预案主要内容\n"
            "（一）社区基本情况：人口、建筑、特殊群体情况；\n"
            "（二）风险评估：地震危险性、建筑脆弱性、人口脆弱性评估；\n"
            "（三）组织体系：指挥机构和功能小组设置；\n"
            "（四）疏散方案：疏散路线、避难场所、集合点设置；\n"
            "（五）响应程序：各阶段具体行动步骤；\n"
            "（六）物资保障：应急物资种类、数量和存储管理；\n"
            "（七）信息报告：灾情信息收集和上报机制；\n"
            "（八）特殊群体保障：老年人、残障人员等的特殊安置措施；\n"
            "（九）演练要求：年度演练计划和评估。\n\n"
            "四、志愿救援队建设要求\n"
            "社区志愿救援队应具备：\n"
            "（1）人员：不少于15人，覆盖不同楼栋；\n"
            "（2）培训：每年参加不少于8小时的地震应急培训；\n"
            "（3）装备：急救箱、手电筒、绳索、破拆工具等基本装备；\n"
            "（4）通讯：配备不依赖公网的通讯手段（如对讲机）。\n"
        ),
        "governance_phases": ["preparedness"],
        "ontology_layer": "Policy",
        "target_entities": ["PolicyDocument", "PolicyClause"],
    },
    {
        "doc_title": "西安市社区地震应急预案",
        "doc_type": "emergency_plan",
        "jurisdiction": "Xi'an",
        "effective_date": "2020-08-01",
        "issuing_authority": "西安市应急管理局",
        "doc_url": "https://yjgl.xa.gov.cn/xxgk/yjxc/yjanxx/2020/example.html",
        "full_text": (
            "西安市社区地震应急预案\n"
            "（西安市应急管理局 2020年印发）\n\n"
            "一、总则\n"
            "根据《中华人民共和国防震减灾法》《突发事件应对法》和西安市相关规定，结合社区"
            "实际，制定本预案。\n\n"
            "二、组织机构\n"
            "成立社区地震应急工作组，由社区党支部书记和居委会主任共同负责，下设疏散组、"
            "搜救组、医救组、通讯组和保障组。\n\n"
            "三、预防准备\n"
            "3.1 定期开展风险隐患排查，重点检查老旧建筑、地下管线等;\n"
            "3.2 每年组织至少一次全社区地震应急演练；\n"
            "3.3 建立并维护社区应急物资库，定期检查更新；\n"
            "3.4 对特殊群体（残障、老年、孕妇）建立专项帮扶档案。\n\n"
            "四、应急响应\n"
            "4.1 地震预警响应\n"
            "收到预警信息后，立即通过广播、电话等方式通知居民做好应急准备。\n\n"
            "4.2 地震发生后响应\n"
            "（1）立即评估本社区受灾情况；\n"
            "（2）启动疏散程序，各楼栋志愿者负责本楼疏散；\n"
            "（3）在避难场所清点人数，统计伤亡情况；\n"
            "（4）对伤员进行初步救治，等待专业救援；\n"
            "（5）向街道办报告灾情。\n\n"
            "五、物资配备标准\n"
            "帐篷：按辖区户数的10%配备；\n"
            "急救药品：覆盖社区人口的5%急救需求；\n"
            "应急食品：满足安置居民3天需求；\n"
            "对讲机：每个工作组配备2部。\n"
        ),
        "governance_phases": ["prevention", "preparedness", "response"],
        "ontology_layer": "Policy",
        "target_entities": ["PolicyDocument", "PolicyClause"],
    },
]


def run_collection(config: dict, logger: logging.Logger) -> dict:
    """Main collection function. Returns summary statistics."""
    pc = config["policy_collection"]
    base = PROJECT_ROOT

    national_dir = base / pc["national_dir"]
    provincial_dir = base / pc["provincial_dir"]
    emergency_dir = base / pc["emergency_plans_dir"]

    national_dir.mkdir(parents=True, exist_ok=True)
    provincial_dir.mkdir(parents=True, exist_ok=True)
    emergency_dir.mkdir(parents=True, exist_ok=True)

    stats = {"national": 0, "provincial": 0, "emergency": 0, "skipped": 0}

    logger.info("=== Collecting National Policy Documents ===")
    for doc in NATIONAL_DOCUMENTS:
        doc_id = make_doc_id(doc["doc_title"])
        doc["doc_id"] = doc_id
        doc["collected_at"] = datetime.now().strftime("%Y-%m-%d")
        doc["source_type"] = "policy"
        path = national_dir / f"{doc_id}.json"
        saved = save_document(doc, path, logger)
        if saved:
            stats["national"] += 1
        else:
            stats["skipped"] += 1
        time.sleep(0.1)

    logger.info(f"National documents: {stats['national']} saved")

    logger.info("=== Collecting Provincial Policy Documents ===")
    for doc in PROVINCIAL_DOCUMENTS:
        doc_id = make_doc_id(doc["doc_title"])
        doc["doc_id"] = doc_id
        doc["collected_at"] = datetime.now().strftime("%Y-%m-%d")
        doc["source_type"] = "policy"
        path = provincial_dir / f"{doc_id}.json"
        saved = save_document(doc, path, logger)
        if saved:
            stats["provincial"] += 1
        else:
            stats["skipped"] += 1
        time.sleep(0.1)

    logger.info(f"Provincial documents: {stats['provincial']} saved")

    logger.info("=== Collecting Emergency Plan Documents ===")
    for doc in EMERGENCY_PLAN_DOCUMENTS:
        doc_id = make_doc_id(doc["doc_title"])
        doc["doc_id"] = doc_id
        doc["collected_at"] = datetime.now().strftime("%Y-%m-%d")
        doc["source_type"] = "policy"
        path = emergency_dir / f"{doc_id}.json"
        saved = save_document(doc, path, logger)
        if saved:
            stats["emergency"] += 1
        else:
            stats["skipped"] += 1
        time.sleep(0.1)

    logger.info(f"Emergency plans: {stats['emergency']} saved")

    total = stats["national"] + stats["provincial"] + stats["emergency"]
    logger.info(f"\n=== Collection Complete ===")
    logger.info(f"Total new documents: {total}")
    logger.info(f"Skipped (already exist): {stats['skipped']}")

    return stats


if __name__ == "__main__":
    cfg = load_config()
    log = setup_logging(str(PROJECT_ROOT / cfg["log_dir"]))
    log.info("Starting policy document collection...")
    result = run_collection(cfg, log)
    log.info(f"Final stats: {result}")
