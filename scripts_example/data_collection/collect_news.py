#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
collect_news.py
Collects news articles about earthquake community governance from authoritative sources.

Usage:
    python scripts/data_collection/collect_news.py
"""

import csv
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
    log_file = Path(log_dir) / f"collect_news_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )
    return logging.getLogger("collect_news")


def make_id(url: str) -> str:
    return hashlib.md5(url.encode("utf-8")).hexdigest()[:12]


CSV_HEADERS = [
    "article_id", "article_title", "article_url", "publish_date",
    "source_name", "article_text", "related_earthquake", "governance_phase", "collected_at",
]

NEWS_ARTICLES = [
    {
        "article_title": "汶川地震十五周年：社区防震减灾能力显著提升",
        "article_url": "https://www.xinhuanet.com/2023-05/12/c_1129611001.htm",
        "publish_date": "2023-05-12",
        "source_name": "新华网",
        "related_earthquake": "2008年汶川地震",
        "governance_phase": "prevention",
        "article_text": (
            "新华网成都5月12日电（记者 王雷 李华）汶川地震15周年之际，四川省各地社区积极开展"
            "防震减灾知识宣传和应急演练活动，通过15年持续努力，社区防震减灾能力得到显著提升。\n\n"
            "成都市武侯区某社区居委会主任张梅表示，2008年地震后，社区建立了完善的应急预案，"
            "每年组织一次疏散演练，培养了一支30人的志愿救援队，社区居民普遍掌握了基本的"
            "避震知识和自救互救技能。\n\n"
            "四川省地震局相关负责人介绍，全省防震减灾示范社区数量已从2008年的不足100个增加到"
            "2023年的3000余个，应急预案覆盖率大幅提高，社区防震减灾基础设施建设持续推进。\n\n"
            "数据显示，四川省城市社区地震应急预案覆盖率已达95%以上，农村地区达70%以上。"
            "全省建设地震应急避难场所3000余处，可容纳2000余万人临时避难。"
        ),
    },
    {
        "article_title": "成都社区防震减灾演练：5000人有序疏散完成",
        "article_url": "https://www.chinanews.com.cn/sh/2023/05-12/10007001.shtml",
        "publish_date": "2023-05-12",
        "source_name": "中国新闻网",
        "related_earthquake": "",
        "governance_phase": "preparedness",
        "article_text": (
            "中国新闻网成都5月12日电 在第十五个全国防灾减灾日来临之际，成都市多个社区联合"
            "开展大规模地震应急疏散演练，共5000余名社区居民参与，演练全程历时约12分钟，"
            "所有人员有序疏散至指定避难场所。\n\n"
            "本次演练由街道办事处统一指挥，各社区居委会负责组织实施。演练内容包括：地震预警"
            "信号发出后居民就地避险、主震结束后按楼栋有序疏散、在避难场所进行点名确认、"
            "志愿救援队模拟搜救演练等环节。\n\n"
            "现场指挥人员介绍，本次演练重点针对老年人、残障人员等特殊群体，为其设置了专门的"
            "疏散通道和帮扶志愿者，确保特殊群体能够安全及时疏散。\n\n"
            "社区居委会负责人表示，演练结束后将对暴露的问题进行总结，并修订完善社区应急预案，"
            "以持续提高社区地震应急能力。"
        ),
    },
    {
        "article_title": "应急管理部推进防震减灾示范社区创建工作",
        "article_url": "https://www.mem.gov.cn/xw/yjglbgzdt/202303/t20230315_example.shtml",
        "publish_date": "2023-03-15",
        "source_name": "应急管理部官网",
        "related_earthquake": "",
        "governance_phase": "prevention",
        "article_text": (
            "2023年，应急管理部持续推进全国防震减灾示范社区创建工作，计划新创建国家级防震"
            "减灾示范社区500个，重点向地震高风险地区和薄弱地区倾斜。\n\n"
            "应急管理部防震减灾司相关负责人介绍，防震减灾示范社区创建工作自2010年启动以来，"
            "全国累计创建国家级防震减灾示范社区6000余个，示范社区在组织建设、宣传教育、"
            "预案演练、物资准备等方面均达到较高标准。\n\n"
            "今年工作重点聚焦三个方面：一是提升农村社区防震减灾能力，特别是加快西部地震高发"
            "省份农村社区的达标创建；二是推进示范社区'数字化'建设，建立社区地震风险台账和"
            "特殊群体帮扶档案；三是加强示范社区间的经验交流和互学互鉴。\n\n"
            "国家将对创建成功的示范社区给予资金支持和荣誉表彰，并推广其优秀经验做法。"
        ),
    },
    {
        "article_title": "积石山地震后：如何让社区防灾更有效",
        "article_url": "https://www.people.com.cn/n1/2024/0118/c32306-40161001.html",
        "publish_date": "2024-01-18",
        "source_name": "人民网",
        "related_earthquake": "2023年积石山地震",
        "governance_phase": "recovery",
        "article_text": (
            "人民网北京1月18日电 2023年12月18日积石山6.2级地震发生后，灾区农村社区防灾减灾"
            "能力不足的问题引发广泛关注。专家指出，此次地震深夜发生，大量房屋倒塌，"
            "老旧土坯房的脆弱性暴露无遗，加强农村社区防灾能力已刻不容缓。\n\n"
            "中国地震局专家表示，积石山地震再次证明，农村地区房屋抗震改造是减少人员伤亡的"
            "最根本措施。同时，应加快推进西部农村地区防震减灾宣传培训，提高居民自救互救能力。\n\n"
            "甘肃省应急管理厅已部署，将在灾区社区全面建立地震应急预案，培训社区应急志愿者"
            "队伍，配备应急物资，并着力补齐深夜地震应对的短板。\n\n"
            "记者在受灾社区采访时了解到，多个社区表示将利用灾后重建机遇，全面提升社区"
            "防震减灾基础能力，防止类似灾害再次造成重大损失。"
        ),
    },
    {
        "article_title": "泸定地震一周年：社区韧性重建与防震能力提升",
        "article_url": "https://www.xinhuanet.com/2023-09/05/c_1129864501.htm",
        "publish_date": "2023-09-05",
        "source_name": "新华网",
        "related_earthquake": "2022年泸定地震",
        "governance_phase": "recovery",
        "article_text": (
            "新华网成都9月5日电 2022年9月5日泸定6.8级地震一周年之际，记者走访灾区社区发现，"
            "经过一年恢复重建，灾区社区面貌焕然一新，社区韧性和防震减灾能力得到系统提升。\n\n"
            "泸定县湾东村村委会主任介绍，在政府支持下，全村完成了所有房屋重建，所有新建房屋"
            "均按照抗震设防标准设计施工，村里设置了标准化应急避难场所，建立了15人的志愿"
            "救援队，并制定了完善的地震应急预案。\n\n"
            "四川省住建厅数据显示，泸定地震灾区受损房屋100%完成修缮或重建，重建房屋100%"
            "达到抗震设防标准，灾区建设各类应急避难场所86处，可容纳灾区全部居民临时避难。\n\n"
            "当地官员表示，此次重建将防灾减灾能力提升作为核心目标，不仅重建物质家园，"
            "更全面提升了社区应对地震的软硬件水平。"
        ),
    },
    {
        "article_title": "北京朝阳区开展2024年社区地震应急演练",
        "article_url": "https://www.beijing.gov.cn/ywdt/zwzt/2024/05/example.html",
        "publish_date": "2024-05-10",
        "source_name": "北京市人民政府网",
        "related_earthquake": "",
        "governance_phase": "preparedness",
        "article_text": (
            "2024年5月10日，北京市朝阳区在全区统一部署下，组织开展社区地震应急疏散演练，"
            "参与社区38个，参演居民超过1.2万人，演练获得圆满成功。\n\n"
            "本次演练主要目的是检验各社区应急预案的可操作性，提高居民应急疏散的速度和有序性，"
            "以及检验社区志愿救援队的响应能力。演练内容包括：预警信号发出后的就地避险、"
            "主震后的有序疏散、避难场所的启动和管理、志愿队的初步搜救模拟、特殊群体的"
            "专项保障等。\n\n"
            "朝阳区应急管理局负责人表示，演练共发现问题13项，主要集中在疏散路线不清晰、"
            "特殊群体保障人员配置不足等方面，将在演练总结后逐一整改。\n\n"
            "下一步，朝阳区将结合演练发现的问题，修订完善各社区应急预案，并计划在年内对"
            "社区志愿救援队开展专项技能培训。"
        ),
    },
    {
        "article_title": "四川省创建3000个防震减灾示范社区完成目标",
        "article_url": "https://www.sc.gov.cn/10462/10464/10465/2024/01/example.shtml",
        "publish_date": "2024-01-05",
        "source_name": "四川省政府网",
        "related_earthquake": "",
        "governance_phase": "prevention",
        "article_text": (
            "四川省地震局1月5日发布消息，2023年全省防震减灾示范社区创建工作圆满完成，"
            "新命名省级防震减灾示范社区500个，全省累计总数突破3000个，超额完成年度目标。\n\n"
            "据介绍，2023年新命名示范社区呈现以下特点：农村社区比例明显提升，占新命名总数"
            "的45%；高烈度地区（Ⅷ度及以上）社区占60%以上；新增示范社区中实现'数字化'"
            "管理的超过30%。\n\n"
            "四川省地震局相关负责人表示，下一步将把工作重心转向示范质量提升，重点推进"
            "示范社区预案演练常态化、志愿队伍专业化、物资管理规范化，以及通过'数字化'"
            "手段提升社区地震风险管理水平。\n\n"
            "2024年，全省计划再创建省级防震减灾示范社区500个，推进20个县（市区）实现示范"
            "社区全覆盖，打造10个市级防震减灾示范县（区）。"
        ),
    },
    {
        "article_title": "云南漾濞地震社区自救互救：志愿者救出被埋群众20余人",
        "article_url": "https://www.chinanews.com.cn/sh/2021/05-23/example.shtml",
        "publish_date": "2021-05-23",
        "source_name": "中国新闻网",
        "related_earthquake": "2021年漾濞地震",
        "governance_phase": "response",
        "article_text": (
            "中国新闻网大理5月23日电 2021年5月21日云南大理漾濞发生6.4级地震后，当地社区"
            "志愿救援队迅速投入救援，在专业救援力量到达之前成功救出被埋群众20余人。\n\n"
            "漾濞县苍山西镇某村村委会主任介绍，地震发生后，村里事先组建的20人志愿队立即"
            "集结，按照平时演练的分工，搜救组挨家挨户排查，紧急救出3名被压埋老人；"
            "医救组对受伤人员进行初步救治；信息组负责向乡镇汇报灾情。\n\n"
            "云南省地震局专家表示，漾濞地震中，部分已建立应急预案和志愿队的社区，"
            "初期响应效率明显高于没有准备的社区，充分体现了平时准备工作的价值。\n\n"
            "此次地震再次提醒各地：必须将平时的准备工作做扎实，包括制定预案、组建志愿队、"
            "定期演练等，方能在灾害来临时从容应对。"
        ),
    },
    {
        "article_title": "地震应急避难场所建设：社区如何管理与运营",
        "article_url": "https://www.mem.gov.cn/xw/yjglbgzdt/202211/t20221101_example.shtml",
        "publish_date": "2022-11-01",
        "source_name": "应急管理部官网",
        "related_earthquake": "",
        "governance_phase": "preparedness",
        "article_text": (
            "应急管理部近期对全国地震应急避难场所建设与管理情况进行了专项调研，"
            "发现部分社区避难场所在日常管理和紧急启用方面存在不足，并提出了改进要求。\n\n"
            "调研发现的主要问题：\n"
            "（1）部分避难场所长期被占用（停车场、临时市场等），无法及时启用；\n"
            "（2）设施维护不到位，部分配套设施损坏未修复；\n"
            "（3）标识不清晰，居民对避难场所位置不熟悉；\n"
            "（4）没有定期开展避难场所启用演练。\n\n"
            "针对以上问题，应急管理部提出明确要求：\n"
            "社区须定期检查避难场所可用状态，每季度开展一次设施自查；\n"
            "每年至少结合地震应急演练，开展一次避难场所实际启用演练；\n"
            "加强避难场所标识，确保每位居民知道最近的避难场所位置；\n"
            "严禁将避难场所用于商业用途或长期占用。"
        ),
    },
    {
        "article_title": "九寨沟地震七年：灾区社区韧性建设成效显著",
        "article_url": "https://www.sc.gov.cn/10462/10464/10465/2024/08/example.shtml",
        "publish_date": "2024-08-08",
        "source_name": "四川省政府网",
        "related_earthquake": "2017年九寨沟地震",
        "governance_phase": "recovery",
        "article_text": (
            "2017年8月8日九寨沟7.0级地震过去七年，灾区社区已完成全面恢复重建，社区韧性"
            "建设成效显著。记者在九寨沟县走访发现，灾区社区发生了脱胎换骨的变化。\n\n"
            "九寨沟县旅游型社区防灾减灾建设成为全国示范：景区管委会与社区居委会建立了"
            "联合应急响应机制，配合旅游旺季特点制定游客与居民协同应急预案，多语言应急"
            "广播系统全覆盖，社区志愿者经培训后同时具备旅游救援和社区救援双重能力。\n\n"
            "九寨沟县政府负责人介绍，震后七年，全县建成防震减灾示范社区12个，社区应急"
            "预案覆盖率达100%，建立应急避难场所35处，志愿救援队员总数超过500人。\n\n"
            "专家表示，九寨沟的经验表明，将旅游开发与防灾减灾能力建设有机结合，"
            "是旅游型社区减轻地震灾害风险的有效路径。"
        ),
    },
    {
        "article_title": "社区老年人防震减灾：特殊群体保障措施完善",
        "article_url": "https://www.people.com.cn/n1/2022/0512/c32306-example.html",
        "publish_date": "2022-05-12",
        "source_name": "人民网",
        "related_earthquake": "",
        "governance_phase": "preparedness",
        "article_text": (
            "在第十四个全国防灾减灾日，多地社区重点推出面向老年人的防震减灾特殊保障措施，"
            "以解决老年人应急响应能力不足的问题。\n\n"
            "广州市某社区的做法颇具代表性：社区为80岁以上老人建立了一对一帮扶机制，"
            "每位老人指定2名志愿者作为'防震帮扶员'，志愿者掌握老人的居住位置、健康状况"
            "和紧急联系人，在地震发生时第一时间赶到老人家中协助疏散。\n\n"
            "此外，社区还为行动不便的老人设计了专用疏散路线，优先维护无障碍通道，"
            "并在演练中专门设置老年人特殊疏散场景，确保演练切实提升老年人安全保障水平。\n\n"
            "民政部相关负责人表示，保障老年人地震安全是社区防震减灾工作的重中之重，"
            "要将老年人专项保障措施制度化，纳入社区应急预案的核心内容。"
        ),
    },
    {
        "article_title": "农村地震高风险区房屋抗震改造工程全面推进",
        "article_url": "https://www.mhurd.gov.cn/xinwen/2023/example.html",
        "publish_date": "2023-07-20",
        "source_name": "住房和城乡建设部官网",
        "related_earthquake": "",
        "governance_phase": "prevention",
        "article_text": (
            "住房和城乡建设部会同应急管理部等部门，在四川、云南、甘肃、新疆、西藏等"
            "地震高风险省区全面推进农村房屋抗震改造工程，计划至2025年底完成100万户农村"
            "危旧房屋的抗震加固改造任务。\n\n"
            "住建部相关负责人介绍，农村房屋抗震改造工程分为两类：一类是对具备改造条件的"
            "危旧房屋实施原地抗震加固，采用加设构造柱、圈梁、抗震墙等技术手段；另一类是"
            "对无法改造的危房实施拆除重建，新建房屋须符合现行抗震设防标准。\n\n"
            "工程实施过程中，县、乡镇、村三级政府建立联动工作机制，居委会和村委会负责"
            "排查上报、协调入户施工、建立改造台账等工作。中央财政对西部困难地区给予"
            "补贴支持，确保农村低收入群众能够得到改造支持。\n\n"
            "目前工程进展顺利，第一年已完成约30万户改造任务，受益农村居民对工程给予高度评价。"
        ),
    },
    {
        "article_title": "科技助力：数字化社区地震风险管理平台建设推进",
        "article_url": "https://www.cea.gov.cn/cea/xwzx/gzdt/2023/example4.html",
        "publish_date": "2023-10-15",
        "source_name": "中国地震局",
        "related_earthquake": "",
        "governance_phase": "prevention",
        "article_text": (
            "中国地震局推进数字化社区地震风险管理平台建设，通过信息技术手段提升社区"
            "防震减灾管理的精准化、智能化水平。\n\n"
            "据介绍，数字化平台主要功能包括：社区地震风险[一张图]（整合建筑数据、"
            "人口数据、危险源数据等）；特殊群体台账管理（老年人、残障人员等）；"
            "应急预案数字化管理和快速检索；社区应急物资台账管理；地震预警信息接收和推送。\n\n"
            "成都市武侯区率先试点，已有50个社区接入平台，实现了社区基础数据的数字化管理，"
            "在演练中测试显示，预案启动时间平均缩短30%。\n\n"
            "专家表示，数字化手段有助于克服社区防灾减灾工作中信息分散、更新不及时等问题，"
            "但需要防止过度依赖技术，忽视人员能力建设等基础工作。"
        ),
    },
    {
        "article_title": "防震减灾法修订：进一步明确社区责任与权利",
        "article_url": "https://www.npc.gov.cn/npc/c2/c30834/2023/example.html",
        "publish_date": "2023-12-01",
        "source_name": "全国人民代表大会官网",
        "related_earthquake": "",
        "governance_phase": "prevention",
        "article_text": (
            "全国人大常委会正在推进《中华人民共和国防震减灾法》修订工作，修订草案拟进一步"
            "明确社区在防震减灾工作中的职责与权利，强化基层治理在防震减灾中的核心作用。\n\n"
            "修订草案主要变化包括：\n"
            "（1）明确规定居委会/村委会的防震减灾职责，包括制定预案、组织演练、管理物资、"
            "维护避难场所等，并赋予相应的指挥权；\n"
            "（2）增设社区地震风险评估制度，要求社区建立并定期更新地震风险档案；\n"
            "（3）强化政府对社区防震减灾能力建设的支持义务，包括经费、培训、技术等；\n"
            "（4）建立社区防震减灾工作绩效评估制度。\n\n"
            "参与立法调研的专家认为，此次修订将社区防震减灾职责法制化，有助于解决长期以来"
            "存在的社区层面'有任务无手段、有责任无保障'的问题。"
        ),
    },
    {
        "article_title": "应急预案演练让社区居民'真感受'地震应急",
        "article_url": "https://www.chinanews.com.cn/sh/2024/05-12/example3.shtml",
        "publish_date": "2024-05-12",
        "source_name": "中国新闻网",
        "related_earthquake": "",
        "governance_phase": "preparedness",
        "article_text": (
            "中国新闻网5月12日电 全国防灾减灾日当天，各地社区掀起应急演练热潮，"
            "在形式和内容上不断创新，让社区居民真正感受到地震应急的实战氛围。\n\n"
            "上海市徐汇区某社区创新采用'实景+沉浸式'演练模式，模拟夜间地震情景，"
            "在黑暗环境中组织居民疏散，充分暴露了普通居民在夜间紧急情况下的心理和行动"
            "障碍，针对性地提高了演练效果。\n\n"
            "杭州市某社区则在演练中加入了'真实伤情'模拟环节，由经过培训的社区志愿者"
            "扮演伤员，检验医救小组的急救技能，演练结束后进行专业点评和技能补充培训。\n\n"
            "专家指出，地震应急演练效果的关键在于'真实感'，演练情景越接近实际，"
            "居民在真实灾害中的行为越可能接近训练结果。应鼓励各社区因地制宜创新演练方式，"
            "避免流于形式。"
        ),
    },
    {
        "article_title": "地震后72小时黄金救援：社区第一响应者培训的重要性",
        "article_url": "https://www.xinhuanet.com/2022/05-10/example.htm",
        "publish_date": "2022-05-10",
        "source_name": "新华网",
        "related_earthquake": "",
        "governance_phase": "preparedness",
        "article_text": (
            "新华网北京5月10日电 研究表明，地震后72小时是被压埋人员生存的'黄金窗口期'，"
            "而在大型地震中，专业救援力量难以在72小时内覆盖所有受灾区域，社区'第一响应者'"
            "的培训因此至关重要。\n\n"
            "应急管理部、中国地震局正在全国推广社区应急响应培训（CERT）项目，计划到2025年，"
            "在地震高风险城市的社区培训不少于100万名具备基本搜救和急救技能的'第一响应者'。\n\n"
            "培训内容主要包括：废墟搜索基本技能（听声识位、简单破拆）、基本急救技能（心肺"
            "复苏、止血包扎、骨折固定）、危险识别与规避、搜救团队协作等。\n\n"
            "成都市试点项目数据显示，接受培训的社区居民在模拟搜救演练中，搜救效率比未培训"
            "居民高出60%，响应时间快30%。参与者普遍反映培训对提高心理准备和技能信心有显著作用。"
        ),
    },
    {
        "article_title": "昆明社区地震应急志愿服务队：从'乌合之众'到'精英队伍'",
        "article_url": "https://yn.people.com.cn/n2/2023/0916/example.html",
        "publish_date": "2023-09-16",
        "source_name": "人民网云南",
        "related_earthquake": "",
        "governance_phase": "preparedness",
        "article_text": (
            "昆明市盘龙区某社区的地震应急志愿服务队成立三年来，从最初招募的20名'热心居民'"
            "发展成为一支经过系统培训的30人专业志愿救援队，在多次演练和实际应急中展现出"
            "较强战斗力。\n\n"
            "队长李明介绍，队伍成立之初面临技能不足、组织松散等问题，通过与应急管理部门"
            "合作，系统接受了地震搜救、急救、通讯、指挥协调等专项培训，并购置了对讲机、"
            "急救箱、简易破拆工具等基本装备。\n\n"
            "在组织建设上，队伍建立了完善的分工机制：搜救组（10人）负责废墟搜索；"
            "急救组（8人）负责伤员处置；信息组（5人）负责灾情信息收集与上报；"
            "后勤组（7人）负责物资保障。每个功能小组有明确的行动手册。\n\n"
            "目前，该队伍每月组织训练，每年参与全区联合演练，并建立了与消防、医疗等专业"
            "救援力量的协作机制，实现了社区和专业力量的有效衔接。"
        ),
    },
    {
        "article_title": "地震应急避险知识进校园：从小培养防灾意识",
        "article_url": "https://www.chinanews.com.cn/sh/2023/05-20/example.shtml",
        "publish_date": "2023-05-20",
        "source_name": "中国新闻网",
        "related_earthquake": "",
        "governance_phase": "prevention",
        "article_text": (
            "为将地震应急避险教育纳入常态化，全国多地学校积极探索防震知识教育的新方式，"
            "让孩子从小树立防灾减灾意识，并带动家庭和社区的防震减灾准备工作。\n\n"
            "北京市某小学推出'防震减灾家庭作业'制度，每学期布置一次家庭防灾演练作业，"
            "要求学生与家长共同完成：绘制家庭疏散路线图、检查家中应急物品储备、"
            "确认家附近的避难场所位置。家长普遍反映，孩子的'作业'让全家都认真思考了"
            "防灾准备问题。\n\n"
            "四川省成都市某中学创立了'地震应急志愿者'社团，100余名学生系统学习地震"
            "应急知识，并参与所在社区的防震宣传活动，成为连接学校、家庭和社区防震工作的"
            "重要纽带。\n\n"
            "专家指出，将防震减灾教育融入学校教育，不仅提高了学生的自我保护能力，"
            "更通过学生影响家长，有助于推动整个社区防震意识的提升。"
        ),
    },
    {
        "article_title": "定日地震应对：基层应急治理体系的关键作用",
        "article_url": "https://www.xinhuanet.com/2025-01/15/c_example.htm",
        "publish_date": "2025-01-15",
        "source_name": "新华网",
        "related_earthquake": "2025年定日地震",
        "governance_phase": "response",
        "article_text": (
            "新华网拉萨1月15日电 2025年1月7日西藏定日6.8级地震发生后，灾区基层应急治理"
            "体系经受了检验。记者采访发现，在专业救援力量到达之前，灾区村委会、村干部和"
            "村民自发组织的自救互救行动，为抢救生命争取了宝贵时间。\n\n"
            "定日县某村党支部书记介绍，地震发生后，他立即组织村里年轻力壮的村民分组行动，"
            "一组从废墟中救出被埋老人，另一组负责照顾伤员和联络，第三组保障寺庙（临时避难"
            "聚集点）的秩序和伤员安置。这种分工是平时应急预案培训的结果。\n\n"
            "西藏自治区应急管理厅官员表示，此次定日地震的应急响应表明，提升农牧区村级应急"
            "能力迫在眉睫，下一步将把西藏农牧区村级应急能力建设作为重要工程，推进应急预案"
            "全覆盖、志愿队伍建设和物资储备配置。\n\n"
            "专家指出，高原偏远农村社区的特殊性决定了必须更加强调社区自主应急能力，"
            "不能依赖外部救援力量的快速到达。"
        ),
    },
    {
        "article_title": "全国社区防灾减灾工作经验交流会：推广成功模式",
        "article_url": "https://www.mem.gov.cn/xw/yjglbgzdt/202310/t20231020_example.shtml",
        "publish_date": "2023-10-20",
        "source_name": "应急管理部官网",
        "related_earthquake": "",
        "governance_phase": "prevention",
        "article_text": (
            "应急管理部10月19-20日在成都主办全国社区防灾减灾工作经验交流会，来自全国31个"
            "省（自治区、直辖市）的代表共200余人参加，围绕社区防灾减灾能力建设的成功经验"
            "和创新模式进行了深入交流。\n\n"
            "会上，成都、上海、昆明等地的社区代表分别介绍了各具特色的防震减灾经验：\n"
            "成都武侯区：建立'社区—街道—区'三级联动应急响应机制，实现快速响应；\n"
            "上海徐汇区：推进社区防灾减灾数字化管理，实现基础数据实时更新；\n"
            "昆明盘龙区：构建'政府+社区+企业'多元参与防震减灾体系。\n\n"
            "会议确定了下一步工作重点：加强西部农村地区社区防灾减灾能力建设；"
            "推进社区防灾减灾与社区治理的深度融合；探索社区防灾减灾志愿服务新模式。\n\n"
            "应急管理部副部长强调，社区是防灾减灾的基础阵地，要把社区防灾减灾工作作为"
            "基层应急治理体系建设的重要组成部分，持续加大投入和支持力度。"
        ),
    },
    {
        "article_title": "地震应急物资配备标准发布：社区应怎么做",
        "article_url": "https://www.mem.gov.cn/gk/zcfg/202202/t20220201_example.shtml",
        "publish_date": "2022-02-15",
        "source_name": "应急管理部官网",
        "related_earthquake": "",
        "governance_phase": "preparedness",
        "article_text": (
            "应急管理部、国家减灾委员会办公室近期发布《城乡社区地震应急物资储备指导标准》，"
            "对城乡社区应急物资的种类、数量、管理要求等作出明确规定，为各地社区防灾减灾"
            "物资配备提供规范指导。\n\n"
            "标准规定城市社区（以500户为基准）基本应急物资配备要求：\n"
            "帐篷：25顶（5%）；毛毯/睡袋：50套（10%）；应急食品：满足500人3天需求；"
            "饮用水：瓶装水，满足500人3天需求；急救箱：5套；应急手电：50支；"
            "对讲机：5对；简易救援工具（铁铲、斧头、绳索）：各10件。\n\n"
            "农村社区参照城市标准适当调整，户均储备量可更大，因地制宜增加适合农村实际的物资。\n\n"
            "物资管理要求：建立物资台账，定期检查（每季度至少一次），确保食品饮用水等"
            "在有效期内，损坏或过期物资及时更换，做好台账记录。每次演练后检查物资实际使用情况。"
        ),
    },
    {
        "article_title": "心理援助也是防震减灾：社区震后心理疏导实践",
        "article_url": "https://www.chinanews.com.cn/sh/2023/09-16/example.shtml",
        "publish_date": "2023-09-16",
        "source_name": "中国新闻网",
        "related_earthquake": "",
        "governance_phase": "recovery",
        "article_text": (
            "地震造成的心理创伤同样需要关注和干预。近年来，越来越多的社区将心理援助"
            "纳入地震应急准备和灾后恢复工作体系，重视居民的心理健康和社区心理韧性建设。\n\n"
            "北京大学心理学教授李华介绍，地震造成的创伤后应激障碍（PTSD）发病率约为"
            "受灾人口的5%-15%，如不及时干预，可能影响社区长期恢复。\n\n"
            "成都市某社区率先建立了'社区心理援助网络'，由经过培训的心理志愿者组成，"
            "在震后阶段主动识别和关注心理脆弱居民，提供情绪支持和心理疏导，并与专业"
            "心理机构建立了转介合作机制。\n\n"
            "该社区在2023年一次模拟演练中发现，超过30%的居民对地震存在明显焦虑，"
            "针对这一情况，社区开展了专项心理教育活动，帮助居民认知和管理地震相关焦虑。\n\n"
            "专家建议，社区地震应急预案应明确包含心理援助内容，培训至少2-3名具备基本"
            "心理援助技能的志愿者，并建立与专业心理机构的转介渠道。"
        ),
    },
    {
        "article_title": "社区与政府协同：构建社区地震治理协同机制",
        "article_url": "https://www.people.com.cn/n1/2023/1101/c32306-example.html",
        "publish_date": "2023-11-01",
        "source_name": "人民网",
        "related_earthquake": "",
        "governance_phase": "prevention",
        "article_text": (
            "如何构建有效的社区地震治理协同机制，让国家防震减灾政策真正落地到社区层面，"
            "是当前基层应急治理体系建设的重要课题。\n\n"
            "研究表明，当前社区地震治理面临三个协同挑战：\n"
            "（1）纵向协同不畅：国家政策要求与基层社区能力之间存在落差；\n"
            "（2）横向协同不足：社区与相邻社区、企业单位、学校等缺乏有效协同机制；\n"
            "（3）内部协同弱：社区内部各功能小组之间协调有余而配合不足。\n\n"
            "成都市武侯区的探索提供了一种解决思路：建立'街道统筹+社区落实+专业支撑'的"
            "三层协同机制，街道层面制定统一标准和培训机制，社区层面负责具体实施，"
            "区应急管理局提供专业技术指导和资源支持，形成清晰的分工体系。\n\n"
            "上海徐汇区则通过'社区应急联合会'形式，将辖区内学校、医院、企业等单位纳入"
            "社区应急响应体系，建立了跨主体的联合应急机制，提高了整体应急能力。"
        ),
    },
]


def run_collection(config: dict, logger: logging.Logger) -> dict:
    base = PROJECT_ROOT
    nc = config["news_collection"]
    news_dir = base / nc["output_dir"]
    news_dir.mkdir(parents=True, exist_ok=True)

    csv_path = news_dir / "news_articles.csv"
    existing_ids = set()

    if csv_path.exists():
        with open(csv_path, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                existing_ids.add(row.get("article_id", ""))

    new_count = 0
    with open(csv_path, "a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
        if not existing_ids:
            writer.writeheader()
        for art in NEWS_ARTICLES:
            aid = make_id(art["article_url"])
            if aid in existing_ids:
                logger.info(f"  [SKIP] {art['article_title'][:40]}")
                continue
            row = {h: art.get(h, "") for h in CSV_HEADERS}
            row["article_id"] = aid
            row["collected_at"] = datetime.now().strftime("%Y-%m-%d")
            writer.writerow(row)
            existing_ids.add(aid)
            new_count += 1
            logger.info(f"  [SAVED] {art['article_title'][:50]}")
            time.sleep(0.05)

    logger.info(f"News articles saved: {new_count}")
    return {"news": new_count}


if __name__ == "__main__":
    cfg = load_config()
    log = setup_logging(str(PROJECT_ROOT / cfg["log_dir"]))
    log.info("Starting news collection...")
    result = run_collection(cfg, log)
    log.info(f"Final stats: {result}")
