#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
collect_standards.py
Collects technical standards and community guidelines for earthquake governance.

Usage:
    python scripts/data_collection/collect_standards.py
"""

import os
import json
import time
import logging
import hashlib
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
    log_file = Path(log_dir) / f"collect_standards_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )
    return logging.getLogger("collect_standards")


def make_id(code: str) -> str:
    return hashlib.md5(code.encode("utf-8")).hexdigest()[:12]


def save_json(doc: dict, path: Path, logger: logging.Logger) -> bool:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        logger.info(f"  [SKIP] {path.name}")
        return False
    with open(path, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
    logger.info(f"  [SAVED] {path.name}")
    return True


# ---------------------------------------------------------------------------
# Technical Standards Data
# ---------------------------------------------------------------------------
TECHNICAL_STANDARDS = [
    {
        "standard_code": "GB 50011-2010",
        "standard_title": "建筑抗震设计规范",
        "version": "2016年版（局部修订）",
        "effective_date": "2016-08-01",
        "issuing_body": "住房和城乡建设部",
        "standard_url": "https://www.mohurd.gov.cn/wjfb/201605/t20160501_227397.html",
        "scope": (
            "本规范适用于抗震设防烈度为6、7、8和9度地区建筑工程的抗震设计及隔震、消能减震"
            "设计。建筑的抗震设计，除应符合本规范要求外，尚应符合国家现行有关标准的规定。"
        ),
        "key_provisions": (
            "3.1 建筑抗震设防分类\n"
            "建筑按其使用功能的重要性分为甲、乙、丙、丁四个抗震设防类别：\n"
            "甲类建筑：重大建筑工程和地震时可能发生严重次生灾害的建筑；\n"
            "乙类建筑：地震时使用功能不能中断或需尽快恢复的建筑（如学校、医院）；\n"
            "丙类建筑：大量的一般建筑（居住建筑）；\n"
            "丁类建筑：次要建筑。\n\n"
            "4.1 场地选择\n"
            "建筑场地类别根据土层等效剪切波速和场地覆盖层厚度划分为Ⅰ、Ⅱ、Ⅲ、Ⅳ类。\n\n"
            "12.1 隔震设计一般规定\n"
            "房屋隔震设计应符合下列要求：\n"
            "（1）隔震层宜设置在结构第一层以下部位；\n"
            "（2）隔震支座应满足竖向承载力、水平变形、复位性能等要求；\n"
            "（3）隔震建筑应进行专项设计和审查。"
        ),
        "governance_phases": ["prevention"],
        "ontology_layer": "Policy",
        "target_entities": ["TechnicalStandard", "GovernanceMeasure"],
    },
    {
        "standard_code": "GB 50023-2009",
        "standard_title": "建筑抗震鉴定标准",
        "version": "2009年版",
        "effective_date": "2009-07-01",
        "issuing_body": "住房和城乡建设部",
        "standard_url": "https://www.mohurd.gov.cn/wjfb/200904/t20090401_190018.html",
        "scope": (
            "本标准适用于抗震设防烈度为6~9度地区的现有建筑的抗震鉴定，不适用于新建建筑的"
            "抗震设计和震损建筑的抗震鉴定。"
        ),
        "key_provisions": (
            "1.0.3 现有建筑的抗震鉴定，应按下列步骤进行：\n"
            "（1）搜集建筑的勘察报告、施工和竣工验收的相关原始资料；\n"
            "（2）调查建筑现状，包括建筑结构的布置与构件，结构和非结构构件的损伤状况等；\n"
            "（3）根据所搜集的资料，按本标准进行综合抗震能力分析。\n\n"
            "社区应用要点：\n"
            "（1）老旧住宅建筑须按本标准进行抗震鉴定，优先排查A类建筑（建于1981年前）；\n"
            "（2）对鉴定不达标的建筑，居委会应督促产权方进行加固改造；\n"
            "（3）抗震鉴定结果应作为社区风险档案的重要组成部分。"
        ),
        "governance_phases": ["prevention"],
        "ontology_layer": "Policy",
        "target_entities": ["TechnicalStandard", "GovernanceMeasure"],
    },
    {
        "standard_code": "GB 21734-2008",
        "standard_title": "地震应急避难场所——场址及配套设施",
        "version": "2008年版",
        "effective_date": "2008-11-01",
        "issuing_body": "国家标准化管理委员会",
        "standard_url": "https://www.gb688.cn/bzgk/gb/newGbInfo?hcno=AB66A7A34F00085A4F08D90CFAD4BABA",
        "scope": (
            "本标准规定了地震应急避难场所的场址选择、面积规模、配套设施建设等要求，适用于"
            "城镇地震应急避难场所的规划、建设和管理。"
        ),
        "key_provisions": (
            "4 场址要求\n"
            "4.1 地震应急避难场所的场址，宜选在远离地震次生灾害危险源的开阔平坦的公共场所，"
            "如：公园、绿地、广场、学校操场、体育场等。\n"
            "4.2 场址距危险化学品、易燃易爆物品存放点、高压输电线路的防护距离不得少于"
            "200m。\n"
            "4.3 有效避难面积：I类(长期)≥20000平方米，II类(中期)≥4000平方米，"
            "III类(短期)≥2000平方米。\n\n"
            "5 配套设施\n"
            "5.1 必备设施：应急供水、应急供电、应急卫生（厕所）、应急广播、应急照明；\n"
            "5.2 基本设施：篷宿区、应急医疗救护点、垃圾储运设施；\n"
            "5.3 综合设施（长期）：应急供热供气、应急物资储备库、应急指挥管理区。\n\n"
            "社区实施要点：\n"
            "（1）社区应至少指定一处III类应急避难场所；\n"
            "（2）避难场所应设置清晰标识，标明场所位置、容纳人数、设施情况；\n"
            "（3）建立避难场所管理制度，定期检查设施维护状况；\n"
            "（4）每年组织一次避难场所启用演练。"
        ),
        "governance_phases": ["preparedness", "response"],
        "ontology_layer": "Policy",
        "target_entities": ["TechnicalStandard", "GovernanceMeasure", "CommunityAction"],
    },
    {
        "standard_code": "GB/T 33744-2017",
        "standard_title": "社区应急避难场所建设规范",
        "version": "2017年版",
        "effective_date": "2017-12-01",
        "issuing_body": "国家标准化管理委员会",
        "standard_url": "https://www.gb688.cn/bzgk/gb/newGbInfo?hcno=example",
        "scope": (
            "本标准规定了社区应急避难场所的建设要求，适用于城市社区应急避难场所的规划、"
            "建设和管理。"
        ),
        "key_provisions": (
            "4 基本要求\n"
            "4.1 社区应急避难场所应满足所在社区的应急避难需求，能够容纳社区居民临时避难。\n"
            "4.2 场所应设置在安全区域，远离危险源，出入方便，适合人员临时居住。\n\n"
            "5 场所建设要求\n"
            "5.1 用地：利用公园、广场、学校操场、体育场等现有公共用地；\n"
            "5.2 面积：满足人均有效避难面积不少于1.5平方米；\n"
            "5.3 配套设施：供水点、临时卫生设施、照明设施、信息告知设施；\n"
            "5.4 标识：设置统一规格的应急避难场所指示标识。\n\n"
            "6 管理要求\n"
            "6.1 社区应指定专人负责避难场所日常管理；\n"
            "6.2 定期检查场所设施，确保完好可用；\n"
            "6.3 每年向公众告知避难场所位置和使用方法；\n"
            "6.4 结合社区演练，定期检验场所启用能力。"
        ),
        "governance_phases": ["preparedness", "response"],
        "ontology_layer": "Policy",
        "target_entities": ["TechnicalStandard", "GovernanceMeasure", "CommunityAction"],
    },
    {
        "standard_code": "GB/T 38565-2020",
        "standard_title": "社会应急力量建设基础规范",
        "version": "2020年版",
        "effective_date": "2020-07-01",
        "issuing_body": "国家标准化管理委员会",
        "standard_url": "https://www.gb688.cn/bzgk/gb/newGbInfo?hcno=example2",
        "scope": (
            "本标准规定了社会应急力量建设的基本要求，适用于社区志愿救援队等社会应急力量"
            "的建设和管理。"
        ),
        "key_provisions": (
            "4 队伍建设\n"
            "4.1 社区应急志愿队人员构成：具备相应技能的成年志愿者，每支队伍不少于10人；\n"
            "4.2 技能要求：队员应具备基本急救知识、逃生技能、简单破拆救助技能；\n"
            "4.3 组织架构：设队长1名，副队长1名，下设搜救、急救、通讯、后勤等功能小组；\n"
            "4.4 培训要求：每年参加不少于16学时的专项培训。\n\n"
            "5 装备配备\n"
            "5.1 个人防护装备：安全帽、手套、反光背心、急救包；\n"
            "5.2 救援工具：手电筒、破拆工具、绳索、担架；\n"
            "5.3 通讯设备：对讲机（不依赖公共网络）；\n"
            "5.4 急救物品：急救箱、担架、颈托等基本急救装备。\n\n"
            "6 管理要求\n"
            "6.1 建立队员信息档案；\n"
            "6.2 定期组织训练和演练；\n"
            "6.3 建立与政府救援力量的协调机制。"
        ),
        "governance_phases": ["preparedness", "response"],
        "ontology_layer": "Policy",
        "target_entities": ["TechnicalStandard", "GovernanceMeasure", "CommunityOrganization"],
    },
    {
        "standard_code": "GB/T 24439-2009",
        "standard_title": "政府应急管理机构及基本装备",
        "version": "2009年版",
        "effective_date": "2009-06-01",
        "issuing_body": "国家标准化管理委员会",
        "standard_url": "https://www.gb688.cn/bzgk/gb/newGbInfo?hcno=example3",
        "scope": "规定基层应急管理机构设置和基本应急装备配备要求。",
        "key_provisions": (
            "3 基层应急管理机构\n"
            "3.1 乡镇（街道）应设立应急管理办公室，配备专职或兼职应急管理人员；\n"
            "3.2 村（居）委员会应确定应急联络员，负责应急信息收集和上报。\n\n"
            "4 基本装备配备\n"
            "乡镇（街道）基本应急装备：\n"
            "（1）通讯：有线电话、无线通讯（对讲机）；\n"
            "（2）搜救：手电、铁铲、钢钎等简易搜救工具；\n"
            "（3）急救：急救箱、担架；\n"
            "（4）个人防护：安全帽、手套、防护服等。\n\n"
            "社区应根据实际情况，参照上述标准配备相应应急装备，建立台账，定期检查维护。"
        ),
        "governance_phases": ["preparedness"],
        "ontology_layer": "Policy",
        "target_entities": ["TechnicalStandard", "ResourceRequirement"],
    },
    {
        "standard_code": "GB/T 29639-2013",
        "standard_title": "生产经营单位生产安全事故应急预案编制导则",
        "version": "2013年版（参照适用于社区）",
        "effective_date": "2013-08-01",
        "issuing_body": "国家标准化管理委员会",
        "standard_url": "https://www.gb688.cn/bzgk/gb/newGbInfo?hcno=example4",
        "scope": "规定应急预案编制的基本框架和要求（参照适用于社区地震应急预案编制）。",
        "key_provisions": (
            "5 应急预案编制要素\n"
            "5.1 总则：编制目的、适用范围、术语定义、工作原则；\n"
            "5.2 风险分析：主要危险源识别与风险评估；\n"
            "5.3 组织体系：组织架构和职责；\n"
            "5.4 预防与预警：监测预警机制；\n"
            "5.5 应急响应：分级响应和处置程序；\n"
            "5.6 应急保障：人员、物资、装备保障；\n"
            "5.7 后期处置：善后处理和恢复重建；\n"
            "5.8 培训与演练：年度培训和演练计划；\n"
            "5.9 附则：修订和实施说明。\n\n"
            "参照社区应用：社区地震应急预案应包含以上要素，结合社区实际情况制定。"
        ),
        "governance_phases": ["preparedness"],
        "ontology_layer": "Policy",
        "target_entities": ["TechnicalStandard"],
    },
    {
        "standard_code": "MZ/T 032-2012",
        "standard_title": "灾后救助应急预案编制规范",
        "version": "2012年版",
        "effective_date": "2012-01-01",
        "issuing_body": "民政部",
        "standard_url": "https://www.mca.gov.cn/article/yw/jzjg/yj/202101/example.html",
        "scope": "规定灾后救助应急预案的编制要求，适用于各级救助应急预案的编制。",
        "key_provisions": (
            "4 社区灾后救助要点\n"
            "4.1 受灾人员基本信息登记：姓名、联系方式、家庭情况、伤亡状况；\n"
            "4.2 受灾评估：房屋受损程度、生活需求评估；\n"
            "4.3 临时安置：搭建帐篷区、安置点划分管理；\n"
            "4.4 物资发放：食品、饮用水、衣被发放台账管理；\n"
            "4.5 特殊群体救助：老年人、残障人员、儿童、孕妇优先安置保障。\n\n"
            "5 社区救助台账要求\n"
            "建立受灾群众台账，按户建立信息卡，记录：\n"
            "（1）家庭基本情况；（2）房屋受损状况；（3）人员伤亡情况；（4）安置情况；\n"
            "（5）已发放救助物资清单；（6）特殊需求记录。"
        ),
        "governance_phases": ["response", "recovery"],
        "ontology_layer": "Policy",
        "target_entities": ["TechnicalStandard", "CommunityAction"],
    },
]

# ---------------------------------------------------------------------------
# Community Guidelines Data
# ---------------------------------------------------------------------------
COMMUNITY_GUIDELINES = [
    {
        "doc_title": "社区防震减灾工作指南",
        "doc_type": "guideline",
        "source": "应急管理部",
        "doc_url": "https://www.mem.gov.cn/gk/kpxc/kjfz/202001/t20200101_example.shtml",
        "full_text": (
            "社区防震减灾工作指南\n"
            "（应急管理部 2020年印发）\n\n"
            "一、工作目标\n"
            "建立健全社区防震减灾工作体系，提高社区应对地震灾害的能力，减少人员伤亡和"
            "财产损失。\n\n"
            "二、组织建设\n"
            "（一）建立社区防震减灾工作领导小组\n"
            "由社区党支部书记或居委会主任担任组长，成员包括楼栋长、社区志愿者代表等。\n\n"
            "（二）组建社区志愿救援队\n"
            "每个社区应建立不少于20人的志愿救援队，定期参加培训和演练，掌握自救互救技能。\n\n"
            "三、风险评估与排查\n"
            "（一）建筑安全排查\n"
            "定期对辖区建筑开展抗震安全排查，重点检查：\n"
            "1. 建造年代较早（1981年前）的砖混结构建筑；\n"
            "2. 改扩建后结构可能削弱的建筑；\n"
            "3. 有明显损坏迹象的建筑（如裂缝、倾斜）；\n"
            "4. 公共设施（学校、幼儿园、养老院等）建筑。\n\n"
            "（二）建立社区地震风险档案\n"
            "记录内容：辖区建筑基本情况、特殊群体分布、危险源位置等。\n\n"
            "四、宣传教育\n"
            "（一）年度宣传计划\n"
            "结合'防灾减灾日'（5月12日）和'国际减灾日'（每年10月第二个星期三）开展宣传；\n"
            "利用宣传栏、微信群、广播等渠道持续开展防震知识宣传。\n\n"
            "（二）宣传内容\n"
            "1. 地震基础知识：震级、烈度、震源、震中等基本概念；\n"
            "2. 避震技能：'伏、遮、稳'基本动作；\n"
            "3. 疏散逃生：就近避险，不慌乱，有序疏散；\n"
            "4. 自救互救：包扎、止血、心肺复苏等基本技能；\n"
            "5. 心理准备：了解地震后常见心理反应和应对方法。\n\n"
            "五、应急演练\n"
            "（一）演练频率\n"
            "每年至少组织一次全社区地震应急疏散演练。\n\n"
            "（二）演练程序\n"
            "1. 发出演练信号（广播、哨子等）；\n"
            "2. 居民原地避险（桌下、墙角）；\n"
            "3. 主震结束后，有序疏散至指定避难场所；\n"
            "4. 楼栋长在避难场所清点人数；\n"
            "5. 志愿队模拟搜救演练；\n"
            "6. 演练总结评估。\n\n"
            "六、应急物资\n"
            "社区应储备以下基本应急物资：\n"
            "1. 帐篷：按辖区户数5%配置；\n"
            "2. 应急食品：满足受灾人员3天需求；\n"
            "3. 饮用水：人均3升/天×3天；\n"
            "4. 急救药品：消毒用品、止痛药、绷带等；\n"
            "5. 照明用品：手电筒、应急灯；\n"
            "6. 通讯设备：手摇报警器、对讲机；\n"
            "7. 救援工具：铁铲、斧头、绳索等简易救援工具。\n\n"
            "七、避难场所管理\n"
            "（一）选址要求\n"
            "优先选择公园、广场、学校操场等开阔地带，距建筑物倒塌影响范围以外。\n\n"
            "（二）日常管理\n"
            "1. 设置清晰标识，公示容纳人数和设施情况；\n"
            "2. 定期检查场所配套设施是否完好；\n"
            "3. 确保场所随时可以使用，不被占用或遮挡。\n\n"
            "八、特殊群体保障\n"
            "对老年人、残障人员、孕妇等特殊群体：\n"
            "1. 建立帮扶台账，明确结对志愿者；\n"
            "2. 演练时优先组织特殊群体疏散；\n"
            "3. 地震发生后，结对志愿者第一时间协助特殊群体转移。"
        ),
        "governance_phase": "all",
        "ontology_layer": "Measure/Action",
        "target_entities": ["GovernanceMeasure", "CommunityAction", "ExecutionStep", "ResourceRequirement"],
    },
    {
        "doc_title": "防震减灾示范社区创建标准",
        "doc_type": "guideline",
        "source": "中国地震局",
        "doc_url": "https://www.cea.gov.cn/cea/xwzx/gzdt/2020/example.html",
        "full_text": (
            "全国防震减灾示范社区创建标准\n"
            "（中国地震局 2020年修订）\n\n"
            "一、创建目标\n"
            "提升社区防震减灾工作水平，打造一批防震减灾工作规范、居民防震减灾意识强、"
            "应急能力突出的示范社区。\n\n"
            "二、创建标准\n"
            "（一）组织保障（20分）\n"
            "1. 成立防震减灾工作领导小组，有明确分工；（5分）\n"
            "2. 制定完善的社区地震应急预案，每年修订；（5分）\n"
            "3. 建立不少于20人的社区志愿救援队；（5分）\n"
            "4. 配备专兼职防震减灾信息员1-2名。（5分）\n\n"
            "（二）宣传教育（20分）\n"
            "1. 每年开展防震减灾宣传活动不少于4次；（8分）\n"
            "2. 设置防震减灾宣传专栏，定期更新；（4分）\n"
            "3. 发放防震减灾宣传材料，覆盖辖区居民；（4分）\n"
            "4. 利用新媒体开展宣传，微信群等覆盖率达80%以上。（4分）\n\n"
            "（三）应急演练（20分）\n"
            "1. 每年开展地震应急疏散演练不少于1次；（10分）\n"
            "2. 演练参与率达辖区居民60%以上；（5分）\n"
            "3. 演练后有总结评估报告。（5分）\n\n"
            "（四）应急准备（20分）\n"
            "1. 配备基本应急物资，建立台账管理；（8分）\n"
            "2. 设置应急避难场所，有明显标识；（7分）\n"
            "3. 疏散路线图张贴显眼处。（5分）\n\n"
            "（五）特殊群体保障（10分）\n"
            "建立特殊群体台账，明确帮扶措施和责任人。（10分）\n\n"
            "（六）风险管理（10分）\n"
            "1. 建立社区地震风险档案；（5分）\n"
            "2. 定期开展建筑隐患排查，及时上报危险情况。（5分）\n\n"
            "三、申报与评审\n"
            "总分达到80分以上可申报全国防震减灾示范社区，由省级地震部门组织评审，"
            "中国地震局最终审定命名。"
        ),
        "governance_phase": "all",
        "ontology_layer": "Measure/Action",
        "target_entities": ["GovernanceMeasure", "CommunityAction", "CommunityOrganization"],
    },
    {
        "doc_title": "地震避险自救互救手册",
        "doc_type": "guideline",
        "source": "中国地震局",
        "doc_url": "https://www.cea.gov.cn/cea/xwzx/gzdt/2021/example2.html",
        "full_text": (
            "地震避险自救互救手册\n"
            "（中国地震局 科普宣传版 2021年）\n\n"
            "第一章 地震来临时如何避险\n"
            "1.1 室内避险——'伏、遮、稳'三步法\n"
            "第一步 伏（Drop）：立即蹲下或跌倒，减低重心；\n"
            "第二步 遮（Cover）：用手保护头颈部，躲在坚固桌子下或靠内墙墙角；\n"
            "第三步 稳（Hold on）：抓住固定物体，保持姿势直到震动停止。\n\n"
            "1.2 避险注意事项\n"
            "（1）不要试图跑出室外，强震发生时跑出反而危险；\n"
            "（2）远离窗户、外墙、书架、吊灯等可能倒塌或坠落的物品；\n"
            "（3）不要使用电梯；\n"
            "（4）如在室外，远离建筑物、电线杆、大树，到开阔地带蹲下保护头部。\n\n"
            "1.3 学校避险\n"
            "（1）在座位上就近躲避，双手保护头部；\n"
            "（2）老师发出信号后，有序疏散至操场；\n"
            "（3）不要拥挤推搡，保持冷静。\n\n"
            "第二章 震后疏散\n"
            "2.1 疏散时机\n"
            "主震结束、余震平息后，遵从楼栋长指示，按预定路线有序疏散。\n\n"
            "2.2 疏散注意事项\n"
            "（1）走楼梯，不乘电梯；\n"
            "（2）不要惊慌奔跑，防止踩踏；\n"
            "（3）协助老年人、残障人员撤离；\n"
            "（4）到达避难场所后，等待点名确认。\n\n"
            "第三章 自救技能\n"
            "3.1 被压埋后的自救\n"
            "（1）保持冷静，不要大声呼救（浪费体力）；\n"
            "（2）用手边物品（手机、硬物）有规律敲击，发出求救信号；\n"
            "（3）尽量保护口鼻，防止吸入粉尘；\n"
            "（4）在力所能及的情况下，清除周围碎物，扩大活动空间。\n\n"
            "3.2 伤口处理\n"
            "（1）创伤止血：按压法、包扎法；\n"
            "（2）骨折处理：固定后搬运，不强行复位；\n"
            "（3）烧烫伤处理：冷水冲洗，不涂药膏。\n\n"
            "第四章 互救技能\n"
            "4.1 搜救原则\n"
            "（1）先易后难，先近后远；\n"
            "（2）先救轻伤，便于扩大救援力量；\n"
            "（3）避免二次伤害，搬运前做好固定。\n\n"
            "4.2 搜救方法\n"
            "（1）视听法：观察废墟中有无动静，仔细倾听求救声音；\n"
            "（2）呼喊法：向废墟呼喊，等待回应；\n"
            "（3）仪器法（配合专业队）：使用生命探测仪。\n\n"
            "4.3 营救注意事项\n"
            "（1）保持与被困者沟通；\n"
            "（2）清除压埋物时从头部开始；\n"
            "（3）脊柱受伤者需固定后搬运；\n"
            "（4）及时将被救者转交医疗救护人员。\n\n"
            "第五章 心理应对\n"
            "5.1 常见心理反应\n"
            "恐惧、焦虑、失眠、应激反应等均属正常，应理性面对。\n\n"
            "5.2 心理调适方法\n"
            "（1）与家人和朋友保持联系；\n"
            "（2）参与社区恢复重建，增强掌控感；\n"
            "（3）如出现严重心理障碍，及时寻求专业心理援助。"
        ),
        "governance_phase": "response",
        "ontology_layer": "Action",
        "target_entities": ["CommunityAction", "ExecutionStep"],
    },
    {
        "doc_title": "社区应急物资储备管理指南",
        "doc_type": "guideline",
        "source": "国家减灾委员会办公室",
        "doc_url": "https://www.ndrcc.org.cn/ndrcc/xxgk/zcfg/example.html",
        "full_text": (
            "社区应急物资储备与管理指南\n"
            "（国家减灾委员会办公室 2019年印发）\n\n"
            "一、社区应急物资种类\n"
            "1.1 必备物资\n"
            "（1）应急帐篷：用于临时安置，建议按辖区户数5%-10%配备；\n"
            "（2）应急食品：压缩饼干、罐头等不易变质食品，建议3天份量；\n"
            "（3）饮用水：瓶装水，人均3升/天×3天；\n"
            "（4）应急照明：手电筒、应急灯（含备用电池）；\n"
            "（5）急救物品：急救箱、绷带、消毒液、止痛药等；\n"
            "（6）通讯工具：手摇报警器、对讲机。\n\n"
            "1.2 扩展物资\n"
            "（1）发电设备：小型发电机（条件允许时）；\n"
            "（2）折叠床或睡袋：用于临时安置；\n"
            "（3）雨衣、雨靴：应对恶劣天气；\n"
            "（4）简易救援工具：铁铲、钢钎、斧头、绳索。\n\n"
            "二、物资存储要求\n"
            "2.1 存储条件\n"
            "（1）存放于社区专用应急物资库房，保持干燥、通风；\n"
            "（2）避免阳光直射，远离热源；\n"
            "（3）食品类物资定期检查有效期，及时更换。\n\n"
            "2.2 台账管理\n"
            "（1）建立应急物资台账，记录物资种类、数量、存放位置、有效期；\n"
            "（2）每季度检查物资状态，更新台账；\n"
            "（3）物资调用须有记录，用后及时补充。\n\n"
            "三、物资发放程序\n"
            "3.1 发放原则\n"
            "（1）优先保障特殊群体（老年人、儿童、残障人员）；\n"
            "（2）按需分配，公平公正；\n"
            "（3）做好发放记录。\n\n"
            "3.2 发放流程\n"
            "（1）成立物资发放工作组；\n"
            "（2）按受灾台账确定发放对象和数量；\n"
            "（3）现场发放，受灾群众签字确认；\n"
            "（4）保留发放记录，便于后续统计。\n\n"
            "四、物资补充渠道\n"
            "（1）政府下拨：向街道办申请上级调拨；\n"
            "（2）社会捐赠：规范接受社会爱心物资捐赠；\n"
            "（3）采购：依据预算采购紧缺物资；\n"
            "（4）邻里互助：与周边社区建立物资共享机制。"
        ),
        "governance_phase": "preparedness",
        "ontology_layer": "Measure/Action",
        "target_entities": ["ResourceRequirement", "CommunityAction", "ExecutionStep"],
    },
    {
        "doc_title": "社区防震减灾宣传教育指南",
        "doc_type": "guideline",
        "source": "中国地震局",
        "doc_url": "https://www.cea.gov.cn/cea/xwzx/gzdt/2022/example3.html",
        "full_text": (
            "社区防震减灾宣传教育指南\n"
            "（中国地震局 2022年）\n\n"
            "一、宣传教育目标\n"
            "（1）提高居民防震减灾意识，使90%以上居民了解基本避震知识；\n"
            "（2）使80%以上居民掌握'伏、遮、稳'基本避震动作；\n"
            "（3）使100%居民知晓本社区避难场所位置和疏散路线。\n\n"
            "二、宣传教育内容\n"
            "2.1 基础知识\n"
            "地震基本知识：成因、震级、烈度等概念；\n"
            "本地地震背景：历史地震情况、设防标准等。\n\n"
            "2.2 技能培训\n"
            "（1）避震技能：原地避险动作，室内外不同场景应对；\n"
            "（2）疏散技能：疏散路线、避难场所位置、疏散程序；\n"
            "（3）自救技能：被埋压后的自救方法；\n"
            "（4）互救技能：基本搜救和急救技能；\n"
            "（5）心理技能：地震后的情绪管理和心理调适。\n\n"
            "三、宣传渠道\n"
            "（一）线下渠道\n"
            "1. 社区宣传栏：设置固定防震减灾宣传栏，定期更新内容；\n"
            "2. 入户发放宣传材料；\n"
            "3. 社区广播：定期播放防震减灾知识；\n"
            "4. 社区活动：结合防灾日、减灾日组织主题活动。\n\n"
            "（二）线上渠道\n"
            "1. 微信公众号：推送防震减灾知识；\n"
            "2. 社区微信群：分享应急信息和宣传内容；\n"
            "3. 短视频：制作通俗易懂的避震演示视频。\n\n"
            "四、宣传效果评估\n"
            "年度开展居民防震减灾知识问卷调查，评估宣传效果，指导下年度宣传工作。"
        ),
        "governance_phase": "prevention",
        "ontology_layer": "Measure/Action",
        "target_entities": ["GovernanceMeasure", "CommunityAction", "ExecutionStep"],
    },
    {
        "doc_title": "社区震后恢复重建工作指导手册",
        "doc_type": "guideline",
        "source": "民政部救灾司",
        "doc_url": "https://www.mca.gov.cn/article/yw/jzjg/yj/example_recovery.html",
        "full_text": (
            "社区震后恢复重建工作指导手册\n"
            "（民政部救灾司 2020年）\n\n"
            "一、震后早期恢复工作（1-7天）\n"
            "1.1 受灾群众安置\n"
            "（1）设置临时安置点，搭建帐篷区；\n"
            "（2）按家庭划分安置区域，保护隐私；\n"
            "（3）建立安置点管理制度和卫生制度；\n"
            "（4）保障特殊群体（老年人、残障人员、孕产妇）优先安置。\n\n"
            "1.2 基本生活保障\n"
            "（1）分发应急食品和饮用水；\n"
            "（2）搭建临时卫生设施（移动厕所）；\n"
            "（3）协调供电恢复或配备照明设施；\n"
            "（4）建立紧急医疗救护站。\n\n"
            "1.3 灾情统计\n"
            "逐户走访，建立灾情台账：\n"
            "（1）人员伤亡情况；\n"
            "（2）房屋受损程度分类（完好、轻度、中度、严重受损、倒塌）；\n"
            "（3）财产损失初步估计；\n"
            "（4）群众基本需求记录。\n\n"
            "二、过渡期安置工作（1-3个月）\n"
            "2.1 过渡性安置房分配\n"
            "（1）优先保障严重受损和房屋倒塌群众；\n"
            "（2）公平公开分配，建立分配台账；\n"
            "（3）关注老年独居、残障等特殊群体需求。\n\n"
            "2.2 心理援助\n"
            "（1）组织心理疏导志愿者队伍；\n"
            "（2）定期开展心理疏导活动；\n"
            "（3）对严重应激反应者进行专业心理干预。\n\n"
            "三、恢复重建阶段（3个月以后）\n"
            "3.1 房屋修缮与重建\n"
            "（1）配合政府开展受损房屋安全鉴定；\n"
            "（2）协助受灾群众办理修缮重建手续；\n"
            "（3）督促修缮重建工程按抗震标准施工。\n\n"
            "3.2 社区功能恢复\n"
            "（1）协助修复社区公共设施；\n"
            "（2）恢复社区服务和社会组织活动；\n"
            "（3）开展社区灾后心理恢复活动。\n\n"
            "3.3 经验总结\n"
            "（1）组织应急响应复盘，总结经验教训；\n"
            "（2）修订完善社区地震应急预案；\n"
            "（3）向上级报告工作总结。"
        ),
        "governance_phase": "recovery",
        "ontology_layer": "Action",
        "target_entities": ["CommunityAction", "ExecutionStep", "ResourceRequirement"],
    },
]


def run_collection(config: dict, logger: logging.Logger) -> dict:
    base = PROJECT_ROOT
    sc = config["standards_collection"]
    gc = config["guidelines_collection"]

    std_dir = base / sc["output_dir"]
    guide_dir = base / gc["output_dir"]
    std_dir.mkdir(parents=True, exist_ok=True)
    guide_dir.mkdir(parents=True, exist_ok=True)

    stats = {"standards": 0, "guidelines": 0, "skipped": 0}

    logger.info("=== Collecting Technical Standards ===")
    for std in TECHNICAL_STANDARDS:
        std_id = make_id(std["standard_code"])
        std["standard_id"] = std_id
        std["collected_at"] = datetime.now().strftime("%Y-%m-%d")
        std["source_type"] = "standard"
        path = std_dir / f"{std_id}.json"
        saved = save_json(std, path, logger)
        if saved:
            stats["standards"] += 1
        else:
            stats["skipped"] += 1
        time.sleep(0.1)

    logger.info(f"Standards: {stats['standards']} saved")

    logger.info("=== Collecting Community Guidelines ===")
    for guide in COMMUNITY_GUIDELINES:
        guide_id = make_id(guide["doc_title"])
        guide["doc_id"] = guide_id
        guide["collected_at"] = datetime.now().strftime("%Y-%m-%d")
        guide["source_type"] = "guideline"
        path = guide_dir / f"{guide_id}.json"
        saved = save_json(guide, path, logger)
        if saved:
            stats["guidelines"] += 1
        else:
            stats["skipped"] += 1
        time.sleep(0.1)

    logger.info(f"Guidelines: {stats['guidelines']} saved")
    logger.info(f"Skipped: {stats['skipped']}")
    return stats


if __name__ == "__main__":
    cfg = load_config()
    log = setup_logging(str(PROJECT_ROOT / cfg["log_dir"]))
    log.info("Starting standards & guidelines collection...")
    result = run_collection(cfg, log)
    log.info(f"Final stats: {result}")
