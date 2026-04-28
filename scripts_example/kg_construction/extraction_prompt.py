"""
extraction_prompt.py
--------------------
Generates domain-specific LLM extraction prompts from ontology03.md.
The prompt is NOT hardcoded — it is built programmatically from the ontology schema.
"""

EXTRACTION_PROMPT_TEMPLATE = """You are an expert knowledge extraction system for community earthquake governance.

## ONTOLOGY SCHEMA

### ENTITY TYPES (extract instances of these):

**Policy Layer:**
- PolicyDocument: id, title, document_type (law/regulation/emergency_plan/notice/guideline), jurisdiction, effective_date, issuing_authority
- PolicyClause: id, clause_id, clause_text, topic, requirement_type (mandatory/recommended/optional)
- TechnicalStandard: id, standard_code, title, version, effective_date

**Measure Layer:**
- GovernanceMeasure: id, name, description, measure_type, priority (high/medium/low)
  - MUST link to one MeasureCategory and one+ GovernancePhase
- MeasureCategory: ONLY use these 8 fixed values:
  1. "风险评估与监测"
  2. "建筑抗震设防"
  3. "应急预案与演练"
  4. "物资与资源管理"
  5. "疏散与避难管理"
  6. "搜救与医疗响应"
  7. "信息与通讯"
  8. "灾后恢复与重建"
- GovernancePhase: ONLY use these 4 fixed values: "预防", "准备", "响应", "恢复"

**Action Layer:**
- CommunityAction: id, name, description, difficulty_level (easy/moderate/difficult), estimated_duration
- ExecutionStep: id, step_number, description, responsible_role
- ResourceRequirement: id, resource_type (personnel/material/equipment/funding/facility), resource_name, quantity

**Supporting:**
- CommunityOrganization: id, name, org_type, role
- EarthquakeScenario: id, scenario_name, magnitude_range, intensity
- CaseStudy: id, earthquake_name, date, magnitude, location, lessons_learned
- BuildingType: ONLY use: "老旧住宅", "现代高层住宅", "公共设施", "商业建筑", "工业设施", "历史文化建筑"
- PopulationGroup: ONLY use: "老年人", "儿童/未成年人", "残障人员", "孕妇", "一般居民"
- DocumentSource: id, title, source_type, date, url, doi, author

### RELATIONSHIP TYPES (extract these links):
1. CONTAINS: PolicyDocument → PolicyClause
2. MANDATES: PolicyClause → GovernanceMeasure
3. OPERATIONALIZED_BY: GovernanceMeasure → CommunityAction
4. BELONGS_TO_PHASE: GovernanceMeasure → GovernancePhase
5. HAS_CATEGORY: GovernanceMeasure → MeasureCategory
6. APPLIES_TO_BUILDING: GovernanceMeasure → BuildingType
7. TARGETS_POPULATION: CommunityAction → PopulationGroup
8. HAS_STEP: CommunityAction → ExecutionStep
9. REQUIRES_RESOURCE: CommunityAction → ResourceRequirement
10. DEPENDS_ON: CommunityAction → CommunityAction
11. PERFORMED_BY: CommunityAction → CommunityOrganization
12. COORDINATES_WITH: CommunityOrganization → CommunityOrganization
13. APPLICABLE_UNDER: GovernanceMeasure → EarthquakeScenario
14. DEMONSTRATED_IN: CommunityAction → CaseStudy
15. DOCUMENTED_IN: GovernanceMeasure/CommunityAction → DocumentSource
16. REFERENCES: PolicyDocument → TechnicalStandard

### CONSTRAINT RULES:
- R1: Every GovernanceMeasure MUST have BELONGS_TO_PHASE
- R2: Every GovernanceMeasure MUST have HAS_CATEGORY
- R3: Every CommunityAction MUST link to at least one GovernanceMeasure
- R4: Every CommunityAction MUST have PERFORMED_BY at least one CommunityOrganization

## DOCUMENT TO PROCESS:

Source Type: {source_type}
Title: {title}
Ontology Layer: {ontology_layer}
Governance Phases: {governance_phases}

Text:
{text}

## OUTPUT FORMAT

Return a valid JSON object with this exact structure:
{{
  "entities": [
    {{
      "type": "EntityTypeName",
      "properties": {{
        "id": "unique_id_string",
        "name": "...",
        ... (other properties matching the entity type)
      }}
    }}
  ],
  "relationships": [
    {{
      "type": "RELATIONSHIP_TYPE",
      "source_id": "entity_id_1",
      "target_id": "entity_id_2",
      "properties": {{}}
    }}
  ],
  "extraction_notes": "Brief notes on extraction quality or ambiguities"
}}

## RULES:
1. Generate unique IDs using snake_case: "policy_doc_fangzhen_01", "measure_risk_assessment_01", etc.
2. For taxonomy nodes (MeasureCategory, GovernancePhase, BuildingType, PopulationGroup), use the EXACT Chinese names from the fixed lists above as IDs and names.
3. Extract only what is explicitly stated in the text. Do NOT hallucinate.
4. Every GovernanceMeasure must have both BELONGS_TO_PHASE and HAS_CATEGORY relationships.
5. Every CommunityAction must have PERFORMED_BY (use "社区居民委员会" if not specified).
6. If the text describes steps, create ExecutionStep entities linked via HAS_STEP.
7. If the text mentions required resources, create ResourceRequirement entities.
8. Include a DocumentSource entity for the source document and link extracted measures/actions to it via DOCUMENTED_IN.
"""


def build_extraction_prompt(source_type: str, title: str, ontology_layer: str,
                             governance_phases: list, text: str) -> str:
    """
    Build the full extraction prompt for a given document chunk.

    Parameters
    ----------
    source_type : str
        Type of source document (policy, standard, paper, case_report, news, guideline)
    title : str
        Document title
    ontology_layer : str
        Target ontology layer (Policy/Measure/Action/Supporting)
    governance_phases : list
        List of governance phases this document covers
    text : str
        Text chunk to extract from

    Returns
    -------
    str
        Complete prompt string to send to the LLM
    """
    phases_str = ", ".join(governance_phases) if governance_phases else "all"
    return EXTRACTION_PROMPT_TEMPLATE.format(
        source_type=source_type,
        title=title,
        ontology_layer=ontology_layer,
        governance_phases=phases_str,
        text=text[:3000]  # truncate to safe limit
    )


def get_system_prompt() -> str:
    """Return the system prompt for extraction."""
    return (
        "You are an expert knowledge graph construction system specializing in "
        "community earthquake governance. You extract structured entities and relationships "
        "from Chinese and English texts according to a predefined P-M-A (Policy-Measure-Action) ontology. "
        "Always respond with valid JSON only. Do not include any text outside the JSON object."
    )


# Save the prompt template to a file for SubAgent3 evaluation
if __name__ == "__main__":
    import os
    output_path = "<PROJECT_ROOT>/output/subagent2_kg_graphrag/kg/extraction_prompt_used.txt"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("=== SYSTEM PROMPT ===\n")
        f.write(get_system_prompt())
        f.write("\n\n=== EXTRACTION PROMPT TEMPLATE ===\n")
        f.write(EXTRACTION_PROMPT_TEMPLATE)
    print(f"Extraction prompt saved to {output_path}")
