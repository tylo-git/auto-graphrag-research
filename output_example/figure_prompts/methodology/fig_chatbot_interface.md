# Figure Prompt: Chatbot Interface Layout

**Figure Reference:** Figure 4 in methodology.md
**Output Path:** `output/figures/fig4_chatbot_interface.png`
**Style:** Screenshot mockup / UI wireframe in publication format

## Description

A schematic representation of the Streamlit chatbot interface showing the three-panel layout with key UI components labeled, incorporating actual demo Q&A content from demo_queries.json.

## Layout

Three-panel Streamlit layout (wide mode):

### Left Sidebar (25% width)
Title: "知识图谱统计"
Metric grid (2×2):
  - 节点数: 2,156 | 关系数: 4,848
  - 治理措施: 448 | 社区行动: 452

Section: "检索模式"
Dropdown: "hybrid ▼" (selected)
Options shown: hybrid | graph_only | vector_only

Section: "治理阶段筛选"
Multi-select chips (unselected): 预防 | 准备 | 响应 | 恢复

Section: "示例问题"
Five button examples:
  - "老旧小区如何进行抗震加固？"
  - "社区应急演练的具体步骤是什么？"
  - "地震后如何组织紧急疏散？"
  - "针对老年人的特殊应急措施有哪些？"
  - "积石山地震有哪些社区治理经验？"

Section: "P-M-A 知识图谱"
Progress bars:
  - 政策层 (Policy): ████░ PolicyDoc:22 | PolicyClause:189
  - 措施层 (Measure): ████████░ GovernanceMeasure:448
  - 行动层 (Action): █████████░ CommunityAction:452

### Main Panel (75% width)
Header: "社区地震治理 Graph RAG 智能问答系统"
Subheader: "基于P-M-A（政策-措施-行动）知识图谱，提供结构化的社区地震治理决策支持"
Stats bar: "2,156 个节点 | 4,848 条关系 | 15 种实体类型 | 15 种关系类型"

Chat History (scrollable):
  User bubble (right-aligned, blue):
  "老旧住宅建筑抗震加固有哪些具体措施和政策依据？"

  Assistant bubble (left-aligned, white):
  "【政策依据】
  - 《建设工程抗震管理条例》...
  - 《建筑抗震鉴定标准》...
  - 国家推进农村房屋抗震改造政策..."

  Confidence badge (green): "置信度: 95% | 图谱路径: 10 | 文本片段: 5 | 耗时: 18.1秒"

  Expandable section (collapsed): "查看检索证据详情 ▼"

Expandable Evidence Panel (shown expanded):
Tabs: [图谱路径] [文本来源] [查询分类]
Active tab: 图谱路径
  路径 1 (phase_to_action):
    "预防 → 老旧住宅建筑抗震加固 → 实施原地抗震加固"
  路径 2 (phase_to_action):
    "预防 → 辖区建筑安全排查 → 定期建筑安全排查行动"

Input bar (bottom): "请输入您关于社区地震治理的问题..."

Footer: "对话轮次: 3 | 数据来源: P-M-A知识图谱 + FAISS向量库"

## Label Annotations (for publication)
Add numbered call-out labels:
  1. → KG Statistics Sidebar
  2. → Retrieval Mode Selector
  3. → Phase Filter
  4. → Example Questions Panel
  5. → P-M-A Layer Visualization
  6. → Structured Response with Evidence
  7. → Confidence Score with Color Coding
  8. → Expandable Evidence Panel (Tabs)
  9. → Graph Path Display
  10. → Chat Input

## Visual Style
- Streamlit default light theme
- Blue header matching Streamlit brand
- Chinese text rendered correctly (use placeholder rectangles if needed)
- Confidence badge: Green filled oval
- Panel borders: Light grey
- Call-out labels: Red circles with white numbers
- Dimensions: 180mm × 120mm (AEI figure, landscape)
