"""
taxonomy_initializer.py
-----------------------
Creates predefined taxonomy nodes in the graph.
Taxonomy categories are FIXED and defined in ontology03.md.
They must be created before any extraction-based entities are imported.
"""

import logging
from graph_builder import GraphBuilder

logger = logging.getLogger(__name__)


class TaxonomyInitializer:
    """Initialize all fixed taxonomy nodes from the P-M-A ontology."""

    GOVERNANCE_PHASES = [
        {"id": "phase_prevention", "name": "预防", "name_en": "Prevention",
         "description": "Proactive risk reduction before earthquakes: 风险评估, 隐患排查, 抗震加固, 宣传教育"},
        {"id": "phase_preparedness", "name": "准备", "name_en": "Preparedness",
         "description": "Capacity building: 应急预案编制, 演练, 物资储备, 避难场所设置, 志愿者培训"},
        {"id": "phase_response", "name": "响应", "name_en": "Response",
         "description": "Immediate actions during/after earthquake: 紧急疏散, 搜救, 信息上报, 临时安置"},
        {"id": "phase_recovery", "name": "恢复", "name_en": "Recovery",
         "description": "Post-earthquake restoration: 损失评估, 临时安置, 重建, 心理援助"},
    ]

    MEASURE_CATEGORIES = [
        {"id": "cat_risk_assessment", "name": "风险评估与监测", "name_en": "Risk Assessment & Monitoring",
         "description": "地震风险评估, 前兆监测配合, 风险档案建立"},
        {"id": "cat_building_seismic", "name": "建筑抗震设防", "name_en": "Building Seismic Fortification",
         "description": "抗震鉴定, 加固改造, 设防标准执行"},
        {"id": "cat_emergency_planning", "name": "应急预案与演练", "name_en": "Emergency Planning & Drilling",
         "description": "预案编制修订, 演练组织实施"},
        {"id": "cat_resource_supply", "name": "物资与资源管理", "name_en": "Resource & Supply Management",
         "description": "应急物资储备, 资金管理, 设备维护"},
        {"id": "cat_evacuation", "name": "疏散与避难管理", "name_en": "Evacuation & Shelter Management",
         "description": "疏散路线规划, 避难场所选址标识管理"},
        {"id": "cat_rescue_medical", "name": "搜救与医疗响应", "name_en": "Search, Rescue & Medical Response",
         "description": "社区搜救, 伤员转运, 医疗急救"},
        {"id": "cat_information", "name": "信息与通讯", "name_en": "Information & Communication",
         "description": "信息上报, 居民通知, 心理安抚, 舆情管理"},
        {"id": "cat_recovery", "name": "灾后恢复与重建", "name_en": "Post-Disaster Recovery",
         "description": "损失评估, 房屋修缮, 重建规划, 经验总结"},
    ]

    BUILDING_TYPES = [
        {"id": "bld_old_residential", "name": "老旧住宅", "name_en": "Old Residential",
         "seismic_requirement": "优先鉴定加固，可能不满足现行标准"},
        {"id": "bld_modern_highrise", "name": "现代高层住宅", "name_en": "Modern High-Rise",
         "seismic_requirement": "符合现行标准，需关注电梯和高层疏散"},
        {"id": "bld_public_facility", "name": "公共设施", "name_en": "Public Facility (School/Hospital)",
         "seismic_requirement": "重点设防类，标准高于一般建筑"},
        {"id": "bld_commercial", "name": "商业建筑", "name_en": "Commercial Building",
         "seismic_requirement": "人员密集，需特殊疏散方案"},
        {"id": "bld_industrial", "name": "工业设施", "name_en": "Industrial Facility",
         "seismic_requirement": "需防范危化品泄漏等次生灾害"},
        {"id": "bld_historical", "name": "历史文化建筑", "name_en": "Historical Structure",
         "seismic_requirement": "保护性加固，不可破坏原貌"},
    ]

    POPULATION_GROUPS = [
        {"id": "pop_elderly", "name": "老年人", "name_en": "Elderly",
         "special_needs": "行动辅助、用药保障、优先转移"},
        {"id": "pop_children", "name": "儿童/未成年人", "name_en": "Children",
         "special_needs": "学校疏散预案、家长联络机制"},
        {"id": "pop_disabled", "name": "残障人员", "name_en": "Disabled",
         "special_needs": "无障碍疏散通道、辅助设备"},
        {"id": "pop_pregnant", "name": "孕妇", "name_en": "Pregnant Women",
         "special_needs": "医疗优先、特殊安置条件"},
        {"id": "pop_general", "name": "一般居民", "name_en": "General Population",
         "special_needs": "标准措施适用"},
    ]

    EARTHQUAKE_SCENARIOS = [
        {"id": "eq_minor", "name": "小震 (M4.0-4.9)", "magnitude_range": "4.0-4.9",
         "intensity": "IV-V度", "affected_area_type": "局部地区",
         "typical_damage": "轻微损坏，无人员伤亡", "response_level": "一般响应"},
        {"id": "eq_moderate", "name": "中等地震 (M5.0-5.9)", "magnitude_range": "5.0-5.9",
         "intensity": "VI-VII度", "affected_area_type": "城乡",
         "typical_damage": "部分建筑损坏", "response_level": "较大响应"},
        {"id": "eq_strong", "name": "强震 (M6.0-6.9)", "magnitude_range": "6.0-6.9",
         "intensity": "VIII-IX度", "affected_area_type": "较大范围",
         "typical_damage": "大量建筑破坏，人员伤亡", "response_level": "重大响应"},
        {"id": "eq_major", "name": "大地震 (M7.0+)", "magnitude_range": "7.0+",
         "intensity": "X度及以上", "affected_area_type": "大范围",
         "typical_damage": "严重破坏，重大伤亡", "response_level": "特别重大响应"},
    ]

    def __init__(self, graph_builder: GraphBuilder):
        self.gb = graph_builder
        self._count = 0

    def initialize_all(self):
        """Initialize all taxonomy nodes."""
        self._init_governance_phases()
        self._init_measure_categories()
        self._init_building_types()
        self._init_population_groups()
        self._init_earthquake_scenarios()
        self._init_default_organizations()
        logger.info(f"Taxonomy initialization complete: {self._count} nodes created/merged")

    def _init_governance_phases(self):
        for phase in self.GOVERNANCE_PHASES:
            self.gb.merge_node("GovernancePhase", phase["id"], phase, "taxonomy")
            self._count += 1

    def _init_measure_categories(self):
        for cat in self.MEASURE_CATEGORIES:
            self.gb.merge_node("MeasureCategory", cat["id"], cat, "taxonomy")
            self._count += 1

    def _init_building_types(self):
        for btype in self.BUILDING_TYPES:
            self.gb.merge_node("BuildingType", btype["id"], btype, "taxonomy")
            self._count += 1

    def _init_population_groups(self):
        for group in self.POPULATION_GROUPS:
            self.gb.merge_node("PopulationGroup", group["id"], group, "taxonomy")
            self._count += 1

    def _init_earthquake_scenarios(self):
        for scenario in self.EARTHQUAKE_SCENARIOS:
            self.gb.merge_node("EarthquakeScenario", scenario["id"], scenario, "taxonomy")
            self._count += 1

    def _init_default_organizations(self):
        """Initialize common CommunityOrganization nodes."""
        orgs = [
            {"id": "org_community_committee_default", "name": "社区居民委员会",
             "org_type": "community_committee", "role": "社区地震治理主责单位",
             "jurisdiction": "community"},
            {"id": "org_property_management", "name": "物业管理公司",
             "org_type": "property_management", "role": "建筑设施维护与居民协调"},
            {"id": "org_volunteer_team", "name": "社区志愿者救援队",
             "org_type": "volunteer_team", "role": "应急响应与互救"},
            {"id": "org_fire_department", "name": "消防救援队",
             "org_type": "fire_department", "role": "专业搜救与灭火"},
            {"id": "org_medical_station", "name": "社区卫生服务中心",
             "org_type": "medical", "role": "医疗急救与卫生保障"},
            {"id": "org_street_office", "name": "街道办事处",
             "org_type": "government", "role": "统筹协调社区应急工作"},
        ]
        for org in orgs:
            self.gb.merge_node("CommunityOrganization", org["id"], org, "taxonomy")
            self._count += 1

        # Add COORDINATES_WITH relationships
        coord_pairs = [
            ("org_community_committee_default", "org_volunteer_team"),
            ("org_community_committee_default", "org_street_office"),
            ("org_volunteer_team", "org_fire_department"),
            ("org_community_committee_default", "org_medical_station"),
        ]
        for src, tgt in coord_pairs:
            self.gb.merge_edge(src, tgt, "COORDINATES_WITH", {})

    def get_count(self) -> int:
        return self._count

    def get_phase_id(self, phase_name: str) -> str:
        """Map Chinese phase name to node ID."""
        mapping = {
            "预防": "phase_prevention", "prevention": "phase_prevention",
            "准备": "phase_preparedness", "preparedness": "phase_preparedness",
            "响应": "phase_response", "response": "phase_response",
            "恢复": "phase_recovery", "recovery": "phase_recovery",
        }
        return mapping.get(phase_name.lower(), "phase_prevention")

    def get_category_id(self, category_name: str) -> str:
        """Map Chinese category name to node ID."""
        mapping = {
            "风险评估与监测": "cat_risk_assessment",
            "建筑抗震设防": "cat_building_seismic",
            "应急预案与演练": "cat_emergency_planning",
            "物资与资源管理": "cat_resource_supply",
            "疏散与避难管理": "cat_evacuation",
            "搜救与医疗响应": "cat_rescue_medical",
            "信息与通讯": "cat_information",
            "灾后恢复与重建": "cat_recovery",
        }
        return mapping.get(category_name, "cat_risk_assessment")
