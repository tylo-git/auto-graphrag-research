# Figure Prompt: KG Sample Subgraph Visualization

**Figure Reference:** Figure 6 in resultreport.md
**Output Path:** `output/figures/fig6_kg_visualization.png`
**Style:** Publication-quality graph visualization, force-directed layout, AEI journal format

## Description

A sample subgraph visualization extracted from the P-M-A knowledge graph, showing a representative traversal path from a GovernancePhase taxonomy node through GovernanceMeasures to CommunityActions, with annotation of actual node names from the KG. This illustrates the multi-hop traversal architecture and entity type color coding.

## Subgraph to Visualize

Use this actual subgraph from the KG (Query Q01 top result):

**Central Path (Phase → Measure → Action → Steps):**
```
GovernancePhase: "预防 (Prevention)"
  --[BELONGS_TO_PHASE]--> GovernanceMeasure: "辖区建筑安全排查"
    --[OPERATIONALIZED_BY]--> CommunityAction: "定期建筑安全排查行动"
      --[HAS_STEP]--> ExecutionStep: "检查建造年代较早的砖混结构建筑"
      --[HAS_STEP]--> ExecutionStep: "检查改扩建后结构可能削弱的建筑"
      --[HAS_STEP]--> ExecutionStep: "检查有明显损坏迹象的建筑"
      --[HAS_STEP]--> ExecutionStep: "检查公共设施建筑"
      --[PERFORMED_BY]--> CommunityOrganization: "社区居民委员会"
      --[PERFORMED_BY]--> CommunityOrganization: "楼栋长"

  --[OPERATIONALIZED_BY]--> CommunityAction: "建立并维护社区地震风险档案"
    --[HAS_STEP]--> ExecutionStep: "记录辖区建筑基本情况"
    --[PERFORMED_BY]--> CommunityOrganization: "社区居民委员会"
```

**Policy Tracing Branch:**
```
PolicyDocument: "社区防震减灾工作指南"
  --[CONTAINS]--> PolicyClause: "建筑安全排查要求"
    --[MANDATES]--> GovernanceMeasure: "辖区建筑安全排查"
```

**Case Evidence Branch:**
```
CommunityAction: "定期建筑安全排查行动"
  --[DOCUMENTED_IN]--> DocumentSource: "社区防震减灾工作指南"
```

## Node Color Scheme
- GovernancePhase (taxonomy): Light blue, diamond shape
- GovernanceMeasure: Orange, large circle
- CommunityAction: Green, medium circle
- ExecutionStep: Light green, small rectangle
- CommunityOrganization: Teal, pentagon
- PolicyDocument: Dark blue, rectangle
- PolicyClause: Medium blue, rounded rectangle
- DocumentSource: Grey, small rectangle

## Edge Label Style
- BELONGS_TO_PHASE: Orange dashed arrow
- OPERATIONALIZED_BY: Orange solid arrow, bold
- HAS_STEP: Green arrow, thin
- PERFORMED_BY: Teal arrow
- CONTAINS: Dark blue arrow
- MANDATES: Blue-to-orange dashed arrow, bold
- DOCUMENTED_IN: Grey thin arrow

## Annotations
- Label each node with: [NodeType] \n "Entity Name"
- Annotate the main traversal path with hop numbers: Hop 1, Hop 2, Hop 3
- Add a path annotation box: "3-hop P-M-A traversal: Prevention → 辖区建筑安全排查 → 定期建筑安全排查行动"

## Legend Box
Color legend for all 7 node types shown in the subgraph.
Edge type legend: MANDATES | OPERATIONALIZED_BY | HAS_STEP | PERFORMED_BY | CONTAINS | DOCUMENTED_IN

## Layout Style
- Force-directed layout (Fruchterman-Reingold)
- Central GovernanceMeasure node as hub
- GovernancePhase at top-left
- PolicyDocument at top-right
- CommunityActions in center
- ExecutionSteps radiating downward
- Organizations at bottom
- Node size proportional to entity importance (GovernanceMeasure and CommunityAction largest)
- White background, thin grey border
- Dimensions: 120mm × 120mm (AEI single-column square figure)
