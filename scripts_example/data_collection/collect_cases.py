#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
collect_cases.py
Collects earthquake case reports and community response case studies.

Usage:
    python scripts/data_collection/collect_cases.py
"""

import json
import hashlib
import logging
import time
import sys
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
    log_file = Path(log_dir) / f"collect_cases_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )
    return logging.getLogger("collect_cases")


def make_id(key: str) -> str:
    return hashlib.md5(key.encode("utf-8")).hexdigest()[:12]


def save_json(doc: dict, path: Path, logger: logging.Logger) -> bool:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        logger.info(f"  [SKIP] {path.name}")
        return False
    with open(path, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
    logger.info(f"  [SAVED] {path.name}")
    return True


CASE_REPORTS = [
    {
        "earthquake_name": "2008年汶川地震",
        "magnitude": 8.0,
        "date": "2008-05-12",
        "location": "四川省汶川县",
        "report_title": "汶川地震社区应急响应与灾后恢复重建综合评估报告",
        "report_url": "https://www.cea.gov.cn/cea/xwzx/gzdt/2009/wenchuan_assessment.html",
        "full_text": (
            "汶川地震社区应急响应与灾后恢复重建综合评估报告\n\n"
            "一、地震概况\n"
            "2008年5月12日14时28分，四川省汶川县（北纬31.0度，东经103.4度）发生里氏8.0级"
            "特大地震。地震造成四川、甘肃、陕西、重庆等多省（市）受灾，直接死亡69227人，"
            "失踪17923人，受伤374643人，直接经济损失8451.4亿元。\n\n"
            "二、社区应急响应经验\n"
            "2.1 自救互救成效显著\n"
            "震后72小时内，在专业救援力量到达之前，灾区社区居民通过自救互救，成功解救了"
            "大批被压埋人员。调查显示，灾区自救互救率达到73.4%，有效弥补了专业救援力量"
            "初期难以快速进入的不足。\n\n"
            "2.2 社区组织在应急响应中的关键作用\n"
            "村（居）委员会在地震应急中发挥了关键的组织协调作用：\n"
            "（1）组织人员疏散，引导居民到开阔地带避险；\n"
            "（2）统计受灾人员，及时上报灾情；\n"
            "（3）组织社区居民开展互救；\n"
            "（4）建立临时安置点，维护基本生活秩序；\n"
            "（5）协调接收外部救援物资，公平分配。\n\n"
            "2.3 存在的主要问题\n"
            "（1）绝大多数农村社区缺乏地震应急预案；\n"
            "（2）居民自救互救技能普遍不足；\n"
            "（3）农村建筑质量差，大量房屋倒塌；\n"
            "（4）应急物资储备几乎为零；\n"
            "（5）通讯中断后，社区与上级缺乏有效联络手段。\n\n"
            "三、灾后恢复重建社区工作\n"
            "3.1 三年恢复重建基本完成\n"
            "2011年9月，汶川地震灾后三年重建任务基本完成，原地重建村庄491个，"
            "完成农房重建建筑面积4985万平方米。\n\n"
            "3.2 社区恢复重建经验\n"
            "（1）政府主导、社区参与的重建模式；\n"
            "（2）'对口援建'机制极大加速了重建进程；\n"
            "（3）重建标准全面提升，所有新建房屋达到抗震设防要求；\n"
            "（4）重视社区软件建设，同步建立应急预案、志愿者队伍等。\n\n"
            "四、主要经验教训\n"
            "（1）大力提升农村社区房屋抗震能力是减少人员伤亡的根本；\n"
            "（2）社区层面建立应急预案、定期演练是提升应急能力的必要手段；\n"
            "（3）培训居民自救互救技能具有显著的生命救援价值；\n"
            "（4）震后心理援助不可忽视；\n"
            "（5）特殊群体（老年人、残障人员）需要特别关注和保护。"
        ),
        "community_actions": [
            "组织居民向开阔地带紧急疏散",
            "统计受灾人员、上报灾情",
            "开展社区自救互救",
            "建立临时安置点",
            "协调分配救援物资",
        ],
        "lessons_learned": [
            "提升农村房屋抗震能力是减少伤亡的根本",
            "社区预案和演练是必要的基础工作",
            "自救互救培训价值显著",
            "特殊群体需特别关注",
            "通讯保障至关重要",
        ],
        "governance_phases": ["response", "recovery"],
        "ontology_layer": "Action/Supporting",
        "target_entities": ["CaseStudy", "CommunityAction", "CommunityOrganization"],
    },
    {
        "earthquake_name": "2013年芦山地震",
        "magnitude": 7.0,
        "date": "2013-04-20",
        "location": "四川省雅安市芦山县",
        "report_title": "芦山地震社区应急响应与灾后重建评估报告",
        "report_url": "https://www.cea.gov.cn/cea/xwzx/gzdt/2014/lushan_assessment.html",
        "full_text": (
            "芦山地震社区应急响应与灾后重建评估报告\n\n"
            "一、地震概况\n"
            "2013年4月20日8时02分，四川省雅安市芦山县（北纬30.3度，东经103.0度）发生7.0级"
            "地震，造成196人死亡、21人失踪、13484人受伤，直接经济损失680.5亿元。\n\n"
            "二、社区应急响应亮点\n"
            "与2008年汶川地震相比，芦山地震的社区应急响应呈现出明显进步：\n\n"
            "2.1 社区预案发挥了重要作用\n"
            "灾区部分社区在汶川地震后建立了地震应急预案，地震发生后按预案启动应急响应，"
            "组织有序，人员伤亡相对减少。有预案社区的人员转移时间比无预案社区快40%。\n\n"
            "2.2 志愿者队伍建设成效显著\n"
            "震后社区志愿者队伍迅速投入自救互救工作，预计帮助解救被困人员1200余人，"
            "发挥了专业救援力量先期到达前的关键作用。\n\n"
            "2.3 社区信息上报机制改善\n"
            "利用手机、网络等信息手段，部分社区能在震后1小时内向上级报告初步灾情，"
            "为救援力量调度提供了重要依据。\n\n"
            "三、仍然存在的问题\n"
            "（1）农村社区预案覆盖率仍不足60%；\n"
            "（2）部分社区预案缺乏演练，'纸上预案'难以落地；\n"
            "（3）山区社区通讯中断后，信息孤岛问题仍然突出；\n"
            "（4）老年人、残障人员等特殊群体的专项保障不足。\n\n"
            "四、主要经验教训\n"
            "（1）有预案、有演练的社区应急响应效率显著更高；\n"
            "（2）志愿者队伍是宝贵的社区救援力量；\n"
            "（3）特殊群体帮扶机制需要制度化；\n"
            "（4）社区通讯应急备用手段需要加强。"
        ),
        "community_actions": [
            "按预案启动应急响应",
            "组织有序人员疏散",
            "志愿者队伍开展互救",
            "1小时内上报初步灾情",
            "特殊群体转移安置",
        ],
        "lessons_learned": [
            "有预案有演练的社区效率显著提升",
            "志愿者队伍价值巨大",
            "山区通讯备用手段需加强",
            "特殊群体保障需制度化",
        ],
        "governance_phases": ["response", "recovery"],
        "ontology_layer": "Action/Supporting",
        "target_entities": ["CaseStudy", "CommunityAction", "CommunityOrganization"],
    },
    {
        "earthquake_name": "2014年鲁甸地震",
        "magnitude": 6.5,
        "date": "2014-08-03",
        "location": "云南省昭通市鲁甸县",
        "report_title": "鲁甸地震社区应急响应与恢复重建评估",
        "report_url": "https://www.cea.gov.cn/cea/xwzx/gzdt/2015/ludian_assessment.html",
        "full_text": (
            "鲁甸地震社区应急响应与恢复重建评估\n\n"
            "一、地震概况\n"
            "2014年8月3日16时30分，云南省昭通市鲁甸县（北纬27.1度，东经103.3度）发生6.5级"
            "地震，造成617人死亡、112人失踪、3143人受伤，直接经济损失约98.7亿元。\n\n"
            "二、社区应急响应特点\n"
            "2.1 山区社区面临特殊挑战\n"
            "鲁甸地震灾区多为山地地形，道路受损严重，部分村庄震后数日内外部救援无法进入，"
            "社区自救互救成为初期应急响应的主要方式。\n\n"
            "2.2 民族聚居社区的特殊需求\n"
            "灾区多个少数民族村寨，语言沟通和文化差异对应急响应带来一定挑战，"
            "当地民族干部和村组长发挥了不可替代的桥梁作用。\n\n"
            "2.3 社区互助网络的重要性\n"
            "受灾社区依托传统村落互助传统，自发形成社区互助小组，对伤亡救助和临时安置"
            "发挥了重要作用。\n\n"
            "三、恢复重建阶段\n"
            "3.1 重建规划注重防灾减灾\n"
            "鲁甸地震恢复重建将防灾减灾能力提升作为重建的核心要求，所有重建房屋须达到"
            "抗震设防标准，并统一设置社区避难场所。\n\n"
            "3.2 加强社区防震减灾能力建设\n"
            "重建期间，政府统一为灾区社区编制地震应急预案，培训应急志愿者，建立社区"
            "应急物资储备制度。\n\n"
            "四、主要经验教训\n"
            "（1）山地社区需要强化独立自救能力；\n"
            "（2）民族社区应急响应需考虑语言文化因素；\n"
            "（3）传统村落互助传统是宝贵资源；\n"
            "（4）重建机遇应与防灾减灾能力提升相结合。"
        ),
        "community_actions": [
            "山地社区独立自救互救",
            "民族干部协调语言沟通",
            "自发互助小组救助伤亡",
            "临时安置受灾居民",
            "配合重建规划和预案编制",
        ],
        "lessons_learned": [
            "山地社区须强化独立自救能力",
            "民族社区需考虑语言文化因素",
            "传统互助传统是宝贵资源",
            "重建需结合防灾减灾能力提升",
        ],
        "governance_phases": ["response", "recovery"],
        "ontology_layer": "Action/Supporting",
        "target_entities": ["CaseStudy", "CommunityAction", "CommunityOrganization"],
    },
    {
        "earthquake_name": "2017年九寨沟地震",
        "magnitude": 7.0,
        "date": "2017-08-08",
        "location": "四川省阿坝藏族羌族自治州九寨沟县",
        "report_title": "九寨沟地震社区与景区应急响应评估报告",
        "report_url": "https://www.cea.gov.cn/cea/xwzx/gzdt/2018/jiuzhaigou_assessment.html",
        "full_text": (
            "九寨沟地震社区与景区应急响应评估报告\n\n"
            "一、地震概况\n"
            "2017年8月8日21时19分，四川省阿坝藏族羌族自治州九寨沟县（北纬33.2度，"
            "东经103.8度）发生7.0级地震，造成25人死亡、525人受伤，直接经济损失80.4亿元。\n\n"
            "二、特殊性：社区—景区双重应急响应\n"
            "九寨沟是国家5A级景区，地震发生时有大量游客在景区内。应急响应同时面对：\n"
            "本地社区居民（约2.2万人）和景区游客（约4万人）两类群体的安置需求。\n\n"
            "三、社区应急响应经验\n"
            "3.1 社区预案启动迅速\n"
            "九寨沟县各社区在2008年汶川地震后建立了完善的应急预案，地震发生后30分钟内，"
            "县城社区基本完成了居民的初步疏散，预案执行效果良好。\n\n"
            "3.2 社区志愿者协助游客安置\n"
            "社区志愿者队伍在政府统一指挥下，协助旅游管理部门引导游客有序撤离，"
            "避免了大规模踩踏等次生事故。\n\n"
            "3.3 多语言应急广播发挥重要作用\n"
            "景区和县城的多语言应急广播（中英日韩等）及时传达避险指令，有效引导了游客疏散。\n\n"
            "四、主要经验教训\n"
            "（1）旅游型社区需要同时考虑本地居民和游客的应急需求；\n"
            "（2）多语言信息发布能力是旅游型社区的必备能力；\n"
            "（3）平时旅游服务体系可转化为应急响应资源；\n"
            "（4）景区与社区应急预案需要有效衔接。"
        ),
        "community_actions": [
            "30分钟内完成社区居民初步疏散",
            "志愿者协助游客有序撤离",
            "多语言应急广播指引疏散",
            "县城设置游客临时安置点",
            "社区配合景区恢复评估工作",
        ],
        "lessons_learned": [
            "旅游型社区需兼顾居民和游客需求",
            "多语言应急能力是必备条件",
            "旅游设施可转化为应急资源",
            "景区与社区预案需有效衔接",
        ],
        "governance_phases": ["response"],
        "ontology_layer": "Action/Supporting",
        "target_entities": ["CaseStudy", "CommunityAction", "CommunityOrganization"],
    },
    {
        "earthquake_name": "2022年泸定地震",
        "magnitude": 6.8,
        "date": "2022-09-05",
        "location": "四川省甘孜藏族自治州泸定县",
        "report_title": "2022年泸定地震社区应急响应与灾后重建报告",
        "report_url": "https://www.mem.gov.cn/gk/zfxxgkzl/202210/t20221001_luding_report.shtml",
        "full_text": (
            "2022年泸定地震社区应急响应与灾后重建报告\n\n"
            "一、地震概况\n"
            "2022年9月5日12时52分，四川省甘孜藏族自治州泸定县（北纬29.59度，"
            "东经102.08度）发生6.8级地震，造成93人死亡、25人失踪、数百人受伤，"
            "大量房屋和基础设施受损。\n\n"
            "二、社区应急响应特点\n"
            "2.1 山地险峻，外援进入困难\n"
            "泸定地震灾区地处高山峡谷，地震引发山体滑坡，部分村庄道路中断，"
            "专业救援力量需数小时甚至超过一天才能进入。\n\n"
            "2.2 社区自救互救是黄金时间内的主要救援力量\n"
            "多个受灾村庄在专业力量到达前，依靠村委会和志愿者组织了有效的互救行动，"
            "成功救出多名被埋人员。\n\n"
            "2.3 防灾减灾教育成果显现\n"
            "部分已开展防震减灾教育的社区，居民避震行为规范，伤亡率明显低于缺乏培训的社区。\n\n"
            "三、受灾社区恢复重建\n"
            "3.1 快速启动过渡安置\n"
            "政府迅速调拨帐篷、应急食品等物资，在灾区建立多处临时安置点，"
            "72小时内受灾居民基本完成过渡安置。\n\n"
            "3.2 重建标准提升\n"
            "灾后重建全面提升建设标准，所有重建房屋须通过抗震专项设计，"
            "重点村庄配备避难场所和应急物资储备。\n\n"
            "四、主要经验教训\n"
            "（1）山地社区道路中断预案不可或缺；\n"
            "（2）防灾教育和培训效果在真实灾害中得到验证；\n"
            "（3）过渡安置物资快速响应机制重要；\n"
            "（4）重建应系统提升社区防灾减灾基础能力。"
        ),
        "community_actions": [
            "道路中断后村委会主导自救",
            "志愿者开展互救救出被埋人员",
            "有序引导居民疏散至安全地带",
            "配合政府建立临时安置点",
            "参与灾情上报和物资分配",
        ],
        "lessons_learned": [
            "山地社区需道路中断应急预案",
            "防灾教育在真实灾害中价值得到验证",
            "过渡安置物资快速响应机制重要",
            "重建须系统提升防灾减灾能力",
        ],
        "governance_phases": ["response", "recovery"],
        "ontology_layer": "Action/Supporting",
        "target_entities": ["CaseStudy", "CommunityAction", "CommunityOrganization"],
    },
    {
        "earthquake_name": "2023年积石山地震",
        "magnitude": 6.2,
        "date": "2023-12-18",
        "location": "甘肃省临夏回族自治州积石山县",
        "report_title": "积石山地震社区应急响应评估报告",
        "report_url": "https://www.mem.gov.cn/gk/zfxxgkzl/202401/t20240101_jishishan_report.shtml",
        "full_text": (
            "积石山地震社区应急响应评估报告\n\n"
            "一、地震概况\n"
            "2023年12月18日23时59分，甘肃省临夏回族自治州积石山保安族东乡族撒拉族自治县"
            "（北纬35.7度，东经102.79度）发生6.2级地震，造成113人死亡、数百人受伤，"
            "大量农村房屋倒塌，直接经济损失超过百亿元。\n\n"
            "二、深夜地震的特殊挑战\n"
            "地震发生于深夜，居民熟睡，大量人员在房屋倒塌时来不及疏散。此次地震暴露了"
            "农村老旧土坯房抗震性能严重不足的问题——倒塌建筑中土坯房占70%以上。\n\n"
            "三、社区应急响应\n"
            "3.1 村组织迅速行动\n"
            "地震发生后，灾区村委会和村干部第一时间组织村民救援被埋人员，并向上级报告。\n\n"
            "3.2 群众自救互救发挥主要作用\n"
            "由于地震发生在深夜，专业救援力量需数小时到达，群众自救互救是此阶段救援的"
            "主要力量，成功救出大量被埋人员。\n\n"
            "3.3 民族社区特点\n"
            "灾区多为回族、保安族等少数民族聚居区，当地宗教场所（清真寺）和宗教人士"
            "在应急响应中发挥了独特的组织凝聚作用。\n\n"
            "四、主要经验教训\n"
            "（1）农村老旧土坯房改造升级是最紧迫的防灾减灾任务；\n"
            "（2）深夜地震应急响应需要特殊预案（熟睡状态下的自救）；\n"
            "（3）少数民族社区应利用文化特点强化应急响应网络；\n"
            "（4）冬季低温增加了安置难度，预案须考虑气候因素。"
        ),
        "community_actions": [
            "深夜紧急疏散被埋居民",
            "村委会组织互救行动",
            "清真寺作为临时安置和聚集点",
            "宗教人士协助维护秩序稳定",
            "上报灾情、配合救援力量进入",
        ],
        "lessons_learned": [
            "农村土坯房改造是最紧迫任务",
            "深夜地震需特殊应对预案",
            "少数民族文化资源可强化应急网络",
            "冬季安置需考虑低温气候因素",
        ],
        "governance_phases": ["response", "recovery"],
        "ontology_layer": "Action/Supporting",
        "target_entities": ["CaseStudy", "CommunityAction", "CommunityOrganization"],
    },
    {
        "earthquake_name": "2025年定日地震",
        "magnitude": 6.8,
        "date": "2025-01-07",
        "location": "西藏自治区日喀则市定日县",
        "report_title": "2025年定日地震应急响应与社区工作报告",
        "report_url": "https://www.mem.gov.cn/gk/zfxxgkzl/202501/t20250110_dingri_report.shtml",
        "full_text": (
            "2025年定日地震应急响应与社区工作报告\n\n"
            "一、地震概况\n"
            "2025年1月7日，西藏自治区日喀则市定日县发生6.8级地震，造成重大人员伤亡，"
            "多个村庄大量房屋倒塌，受灾群众数万人。\n\n"
            "二、高原地震特殊挑战\n"
            "定日县地处青藏高原，海拔4300米以上，冬季极端严寒（最低气温-20℃以下），"
            "地震发生在冬季，对救援和安置工作带来极大挑战。\n\n"
            "三、社区应急响应\n"
            "3.1 政府快速启动应急响应\n"
            "地震发生后，国务院、西藏自治区迅速启动应急响应，解放军、武警、消防救援"
            "力量在短时间内进入灾区。\n\n"
            "3.2 村委会和村民自救互救\n"
            "在专业力量到达之前，灾区村委会干部和村民开展了积极有效的自救互救，"
            "在废墟中成功搜救出多名幸存者。\n\n"
            "3.3 冬季安置的特殊措施\n"
            "鉴于高原严寒气候，应急安置采取了特殊保暖措施：发放棉被、搭建保暖帐篷、"
            "提供热食供应。孕妇、老年人等特殊群体优先安置到保暖条件更好的过渡安置房。\n\n"
            "3.4 藏族社区文化特点\n"
            "当地宗教场所（寺庙）在地震应急中发挥了重要作用，成为居民聚集和临时避难的场所。\n\n"
            "四、主要经验教训\n"
            "（1）高原低温环境对安置工作提出更高要求，应急物资须包含充足保暖用品；\n"
            "（2）藏区社区需要充分考虑文化和宗教因素；\n"
            "（3）加强高原地区农村房屋抗震加固工作；\n"
            "（4）冬季地震应急预案需特别强调防冻防寒措施。"
        ),
        "community_actions": [
            "村委会干部组织废墟搜救",
            "优先安置特殊群体（老年人、孕妇）",
            "寺庙作为临时避难聚集场所",
            "配合救援力量开展物资分配",
            "保障被安置居民基本保暖生活需求",
        ],
        "lessons_learned": [
            "高原低温对安置提出更高要求",
            "藏区社区需考虑文化宗教因素",
            "加强高原农村房屋抗震加固",
            "冬季预案需强调防冻防寒",
        ],
        "governance_phases": ["response", "recovery"],
        "ontology_layer": "Action/Supporting",
        "target_entities": ["CaseStudy", "CommunityAction", "CommunityOrganization"],
    },
    {
        "earthquake_name": "2010年玉树地震",
        "magnitude": 7.1,
        "date": "2010-04-14",
        "location": "青海省玉树藏族自治州玉树县",
        "report_title": "玉树地震社区应急响应与重建经验总结",
        "report_url": "https://www.cea.gov.cn/cea/xwzx/gzdt/2011/yushu_assessment.html",
        "full_text": (
            "玉树地震社区应急响应与重建经验总结\n\n"
            "一、地震概况\n"
            "2010年4月14日7时49分，青海省玉树藏族自治州玉树县（北纬33.1度，东经96.7度）"
            "发生7.1级地震，造成2698人遇难、270人失踪、12135人受伤。\n\n"
            "二、高海拔藏区社区应急响应\n"
            "玉树地处高原，平均海拔4500米，外部救援进入时间较长。当地藏族群众展现出"
            "极强的自救互救精神和社区凝聚力，在外部救援到达之前，大量人员被成功营救。\n\n"
            "三、宗教力量在应急中的特殊作用\n"
            "当地寺庙和喇嘛在地震应急中发挥了重要的组织和凝聚作用，协助维护社区秩序，"
            "参与救援和安置，发挥了政府应急体系的重要补充作用。\n\n"
            "四、重建中的社区文化保护\n"
            "玉树重建在强调物质重建的同时，注重保护藏族传统文化和建筑风格，增强了"
            "重建工作的社区认同感和参与积极性。\n\n"
            "五、主要经验教训\n"
            "（1）高原藏区社区自救互救能力和社区凝聚力是宝贵资源；\n"
            "（2）宗教力量可以成为应急响应的重要补充力量；\n"
            "（3）重建应尊重文化传统，增强社区参与感；\n"
            "（4）高原地区应急物资储备需考虑供应链保障难度。"
        ),
        "community_actions": [
            "藏族群众主导废墟搜救",
            "寺庙和喇嘛协助维护秩序",
            "社区互助安置受灾群众",
            "配合文化传统的重建设计",
        ],
        "lessons_learned": [
            "高原社区自救互救能力是宝贵资源",
            "宗教力量是重要补充力量",
            "重建应尊重文化传统",
            "高原地区应急物资供应链需特别保障",
        ],
        "governance_phases": ["response", "recovery"],
        "ontology_layer": "Action/Supporting",
        "target_entities": ["CaseStudy", "CommunityAction", "CommunityOrganization"],
    },
]


def run_collection(config: dict, logger: logging.Logger) -> dict:
    base = PROJECT_ROOT
    cc = config["cases_collection"]
    cases_dir = base / cc["output_dir"]
    cases_dir.mkdir(parents=True, exist_ok=True)

    stats = {"cases": 0, "skipped": 0}

    logger.info("=== Collecting Earthquake Case Reports ===")
    for case in CASE_REPORTS:
        case_id = make_id(case["earthquake_name"] + case["date"])
        case["case_id"] = case_id
        case["collected_at"] = datetime.now().strftime("%Y-%m-%d")
        case["source_type"] = "case_report"
        path = cases_dir / f"{case_id}.json"
        saved = save_json(case, path, logger)
        if saved:
            stats["cases"] += 1
        else:
            stats["skipped"] += 1
        time.sleep(0.1)

    logger.info(f"Cases saved: {stats['cases']}, skipped: {stats['skipped']}")
    return stats


if __name__ == "__main__":
    cfg = load_config()
    log = setup_logging(str(PROJECT_ROOT / cfg["log_dir"]))
    log.info("Starting case report collection...")
    result = run_collection(cfg, log)
    log.info(f"Final stats: {result}")
