<div align="center">

<img src="assets/hero-banner.png" alt="Auto-GraphRAG-Research 横幅" width="100%" />

# Auto-GraphRAG-Research

### 全球首例基于 **隐性经验知识工程（Tacit-Experiential Knowledge Engineering）** 的 Auto Research 框架

*与 AI 对话，自动生成一篇完整、可复现、可发表的 Graph RAG 论文。*

[![状态](https://img.shields.io/badge/状态-持续开发中-brightgreen)]()
[![阶段](https://img.shields.io/badge/阶段-早期预览-orange)]()
[![基于](https://img.shields.io/badge/基于-Claude%20Code-8A2BE2)]()
[![模型](https://img.shields.io/badge/模型-Opus%204.6%20%2F%204.7-blueviolet)]()
[![许可证](https://img.shields.io/badge/许可证-MIT-blue)]()
[![演示](https://img.shields.io/badge/演示视频-Bilibili-FF6699?logo=bilibili)](https://www.bilibili.com/video/BV1RwAgzkErL/)

[**English**](README.md) · [**简体中文**](README.zh-CN.md) · [**📺 B 站演示视频**](https://www.bilibili.com/video/BV1RwAgzkErL/#reply116271744095424)

</div>

---

## ✨ 这个项目有什么不同？

> **本项目是首个开源框架，明确将一位研究者的"隐性经验知识"——那些写论文时心知却难以言传的直觉——工程化、显性化，并通过多 Agent 协作流水线自动复用。**

近年的 Auto Research 项目（FARS、ARIS、K-Dense 等）已经证明：*某些*论文写作环节是可以自动化的。**Auto-GraphRAG-Research** 在此之上，问了一个更激进的问题：

> *一位研究者多年积累的、难以言说的写作经验——**如何**选角度、定结构、立创新点、设计实验、呈现结果——是否能被 **编码、外化，并交由 AI 重复执行**？*

我们的假设是：**研究者大约 90% 的隐性写作 know-how，是可以被显性化的**——只要给予恰当的 Skill + SubAgent 架构。本仓库正是这一想法的首次具体落地，应用于 **Graph RAG** 研究领域。

---

## 🧠 什么是"隐性经验知识工程"？

"隐性知识"（Tacit Knowledge）这一概念由哲学家迈克尔·波兰尼（Michael Polanyi）提出，指那些 *"我们知道但无法完全言说"* 的知识。在学术写作中，它体现为：

- 如何选择一个站得住脚的研究角度
- 如何在已有工作中定位自己的贡献
- 如何把方法章节写到审稿人挑不出毛病
- 如何设计真正回答研究问题的评估方案
- 如何把 Discussion 写得像 Q1 论文，而不是技术教程

传统上，这套东西只能靠多年的师徒言传身教。**本项目将一位研究者的"隐性套路"编码进 8 个 Skill 和 3 个 SubAgent**，由 AI 端到端执行——把私人直觉变成可复用、可分享、可审计的工程产物。

---

## 🎬 实际效果演示

**📺 B 站完整演示视频：** **[https://www.bilibili.com/video/BV1RwAgzkErL/](https://www.bilibili.com/video/BV1RwAgzkErL/#reply116271744095424)**

视频中，框架在 **Claude Code + Opus 4.6** 上跑了整整一天。人类的角色被压缩到 *"给 idea，在 checkpoint 处确认"*——零手动写代码、零手动写论文。AI 自动完成了数据收集、知识图谱构建、Graph RAG、效果评估、图表生成、最终论文导出的全流程。

---

## 🏗️ 架构总览

整个系统是 **8 个 Skill**（Slash 命令）+ **3 个 SubAgent**（自治工作者）的确定性流水线，每一步都产出可追溯的工件。

<div align="center">
<img src="assets/knowledge-graph.png" alt="本项目自动构建的知识图谱" width="85%" />
<br/>
<i>图：框架在真实数据上自动构建的知识图谱——每一个节点和边都来自真实文献，并经过 DOI/arXiv/URL 验证（"零虚假来源"政策）。</i>
</div>

> 🌐 **同时提供交互式可视化版本。** 同一张图谱已发布为完整的交互式 HTML → **[`graph.html`](graph.html)**（[下载原始文件](https://raw.githubusercontent.com/tylo-git/auto-graphrag-research/main/graph.html)）。可在本地直接打开，或通过 [htmlpreview.github.io](https://htmlpreview.github.io/?https://github.com/tylo-git/auto-graphrag-research/blob/main/graph.html) 在浏览器中浏览（支持拖拽、缩放、点击节点查看实体与关系详情）。

```
用户 IDEA
   │
   ▼
[skill-1]  Idea 生成              — Q1 标准 + GraphRAG 可行性，输出 3 个候选方向
   │
   ▼
[skill-2]  Idea 验证              — Claude 深度搜索 + GPT-4.5（Codex MCP）独立审稿
   │       → idea01.md
   ▼
[skill-3]  研究规划                — plan04.md（自动更新仪表盘 + 依赖图）
   │
   ├──► [skill-4]  本体设计        — Core/Extended 实体 + 数据可行性探测
   │             → ontology03.md + data_requirements03.md
   │
   ├──► [SubAgent1]  @data-collection-agent
   │             → 论文 + 新闻 + 开放数据 + 来源验证（DOI / arXiv / URL）
   │             → subagent1_data_collection/
   │
   ├──► [SubAgent2]  @kg-graphrag-builder-agent  （4 阶段，每阶段用户确认）
   │             → 阶段 1：知识图谱构建（8 worker 并行抽取，措施原文 ≥50 字）
   │             → 阶段 2：Neo4j 可视化 + 用户检视
   │             → 阶段 3：Graph RAG + Case Study Q&A
   │             → 阶段 4：Streamlit 聊天机器人 + methodology.md + resultreport.md
   │
   ├──► [SubAgent3]  @evaluation-agent
   │             → 5 项评估：抽取 P/R/F1、KG 质量、RAG 检索对比、
   │               Q&A 质量（ROUGE/METEOR/BERTScore + LLM judge）、多模型对比
   │
   └──► [skill-5]  文献综述         — Zotero 基线 + 多数据库补充
                 → literature_review.md + 汇总表 + PRISMA / 分类图
   │
   ▼
[skill-6]  论文写作                — 整合所有上游产物 → paper_draft.md
   │
   ▼
[skill-7]  图表生成                — Nano Banana Pro（Gemini 3 Pro Image）→ 2K PNG
   │
   ▼
[skill-8]  论文文档导出             → final_paper.docx（可直接投稿）
```

---

## 📋 8 个核心 Skill

| # | Skill | 作用 | 关键产出 |
|---|-------|------|---------|
| **1** | `/initial-idea-generation` | 验证 Graph-RAG 适配性，给出 3 个候选方向（应用 / 方法 / 系统创新），每个 2-3 个标题 | 用户确认的 idea |
| **2** | `/idea-checking` | 深度网络搜索（8+ 次查询）+ GPT-4.5 独立审稿（Codex MCP） | `output/ideas/idea01.md` |
| **3** | `/research-planning` | 拆分阶段、生成任务仪表盘、重新生成项目级 `CLAUDE.md` | `output/plans/plan04.md` |
| **4** | `/ontology-design` | 能力问题 → Core/Extended 实体 → 数据可行性探测 → Graph-RAG 对齐 | `ontology03.md` + `data_requirements03.md` |
| **5** | `/review-writing` | Zotero 基线 + Semantic Scholar / arXiv 补充 → 约 20 篇论文，主题综述 + PRISMA + 分类图 | `literature_review.md` + 表格 + 图 prompt |
| **6** | `/paper-writing` | 把所有上游产物整合到一份 `paper_draft.md`，最后写 Discussion + Conclusion + Abstract | `paper_draft.md` |
| **7** | `/figure-generation` | Claude 打磨 prompt → 匹配参考 PNG → Nano Banana Pro REST API → 2K PNG | `output/figures/**/*.png` |
| **8** | `/paper-doc` | 学术格式（Times New Roman 12pt，1.5 倍行距），嵌入图表，格式化引用 | `output/papers/final_paper.docx` |

## 🤖 3 个 SubAgent

| Agent | 作用 | 输出目录 |
|-------|------|---------|
| `@data-collection-agent` | 代码驱动采集，DOI/CrossRef 验证，PDF 全文抽取（PyMuPDF/pdfplumber），新闻 WebFetch 全文，本体覆盖度反馈 | `output/subagent1_data_collection/` |
| `@kg-graphrag-builder-agent` | 4 阶段执行：KG 构建（8 worker 并行）→ Neo4j 检视 → Graph RAG + Case Study → Streamlit 聊天机器人。强制措施原文 ≥50 字。 | `output/subagent2_kg_graphrag/` |
| `@evaluation-agent` | 5 项评估：抽取 P/R/F1、KG 质量、RAG 检索对比（graph vs vector vs hybrid）、Q&A 质量、多 LLM 抽取对比 | `output/subagent3_evaluation/` |

---

## 🔒 不可妥协的核心原则

这些规则被直接写进了 Skill 和 Agent 的指令中：

1. **代码先行，报告其后** — methodology.md / evaluation.md / resultreport.md **只能在**真实代码跑出真实结果之后再写。
2. **零虚假来源容忍** — 每一个 DOI 经 CrossRef 验证，每一个 arXiv ID 解析，每一个 URL HTTP 检查。验证不通过 → 直接丢弃。*5 篇验证过的，胜过 20 篇没验证的。*
3. **措施 / 方案逐字抽取** — 与 RAG 强相关的实体必须是论文原文摘录（≥50 字），绝不允许总结成关键词。这样 RAG 答案才有引用级可信度。
4. **可复现手册** — SubAgent2 始终生成 `manual_evaluation.md`，列出可追溯映射：*论文中每一句结论 → 对应源文件 → 验证命令*。
5. **AEI 学术写作风格** — 每张表格之前先用流畅散文铺垫，包含设计动机、结果解释，绝不只是项目符号堆砌。
6. **每个任务都要用户在场** — 每完成一个主要任务，Agent 主动停下、汇报、等待确认。绝不静默连跑多步。
7. **Plan 驱动执行** — `plan04.md` 是进度的唯一真相来源，每个任务都有明确的依赖。

---

## 🚀 快速开始

### 前置准备

| 阶段 | 首次需要在 | 你需要准备 |
|------|-----------|-----------|
| Idea | skill-2 | OpenAI API key、配置好 **Codex MCP** |
| 数据 | SubAgent1 | （可选）Apify API key |
| KG | SubAgent2 | **Neo4j** 已运行、LLM API key（OpenAI / DeepSeek / Anthropic / Gemini） |
| 综述 | skill-5 | **Zotero** 已运行、配置好 **Zotero MCP** |
| 图表 | skill-7 | Gemini API（Nano Banana Pro / `gemini-3-pro-image-preview`） |
| 文档导出 | skill-8 | `pip install python-docx cairosvg` |

> 完整的 MCP 配置教程见 `Introduction_template.md` 第 7 节（Codex MCP）和第 8 节（Zotero MCP）。

### 安装与运行

```bash
# 1. Clone 仓库
git clone https://github.com/<your-username>/Auto-GraphRAG-Research.git
cd Auto-GraphRAG-Research

# 2. 在 Claude Code 中打开
claude

# 3. 启动流水线
/initial-idea-generation
```

之后跟着提示走即可。每完成一个任务，框架会自动暂停、等待你输入 `continue`——这是有意为之（核心规则 #19：每任务用户交互）。

---

## 📁 你最终会得到什么

```
output/
├── ideas/                          # 验证过的研究 idea
│   └── idea01.md
├── plans/                          # 自动更新的研究计划
│   └── plan04.md
├── ontology/                       # 领域本体 + 数据规范
│   ├── ontology03.md
│   └── data_requirements03.md
├── subagent1_data_collection/      # 验证过的论文、新闻、开放数据
├── subagent2_kg_graphrag/          # KG、Neo4j dump、RAG、聊天机器人、methodology.md
├── subagent3_evaluation/           # 5 项评估结果 + evaluation.md
├── papers/
│   ├── literature_review.md        # 约 20 篇论文综述（PRISMA + 表格）
│   ├── paper_draft.md              # 整合后的论文初稿
│   └── final_paper.docx            # 可直接投稿的 Word 文档
├── figure_prompts/                 # 各章节图 prompt 文件
└── figures/                        # 2K PNG 图（Nano Banana Pro 生成）
```

每个产物都可以追溯到来源。任意一个结论的真实性，都可以打开 `manual_evaluation.md` 独立验证。

---

## 🙏 参考项目与致谢

如果没有开源 Auto Research 社区，这个框架不可能存在。以下项目直接塑造了我们的 Skill 设计、Agent 架构与写作方法论，强烈推荐探索：

| 项目名称 | 核心优势 | GitHub 地址 |
|---------|---------|------------|
| **Research-Paper-Writing-Skills** | 论文分节写作很强，适合 Abstract/Intro/Method/Exp 的结构化改写和自检 | [Master-cai/Research-Paper-Writing-Skills](https://github.com/Master-cai/Research-Paper-Writing-Skills) |
| **baoyu-skills** | 内容生产工具链很全，图文表达和可视化能力强，适合快速把研究内容讲清楚 | [jimliu/baoyu-skills](https://github.com/jimliu/baoyu-skills) |
| **claude-scholar** | 研究流程覆盖面广（文献→实验→结果→写作），偏科研操作系统思路 | [Galaxy-Dawn/claude-scholar](https://github.com/Galaxy-Dawn/claude-scholar) |
| **research-assist** | Zotero 驱动的文献挖掘和筛选很实用，适合持续跟踪领域新论文 | [zhanglg12/research-assist](https://github.com/zhanglg12/research-assist) |
| **AutoRefine** | 偏研究方法与训练范式本身，适合关注检索增强推理技术路线的人 | [syr-cn/AutoRefine](https://github.com/syr-cn/AutoRefine) |
| **research-skills** | 轻量、直接、实用，综述/研究计划/学术汇报场景上手快 | [luwill/research-skills](https://github.com/luwill/research-skills) |
| **claude-scientific-writer** | 科研写作和文档交付链路完整，适合从想法到可交付稿件的端到端协作 | [K-Dense-AI/claude-scientific-writer](https://github.com/K-Dense-AI/claude-scientific-writer) |
| **ARIS (Auto-Research-In-Sleep)** | 强调方法论而非平台，Markdown 技能化、跨模型评审闭环思路很有启发 | [wanshuiyin/Auto-claude-code-research-in-sleep](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) |

特别感谢 **FARS** 的作者们打开了这片空间，也感谢每一位选择把自己的写作"套路"开源出来的研究者。

---

## 🛣️ 后续路线图

- [x] 8 Skill + 3 SubAgent 端到端流水线
- [x] 原文逐字抽取 + 零虚假来源验证机制
- [x] SubAgent2 4 阶段 + Neo4j 检视
- [x] 自动生成可复现手册
- [ ] 拓展更多领域模板（医疗、金融、教育）
- [ ] 增加模型路由层（Sonnet / Opus / Haiku 按需调度）
- [ ] 公开评测套件（论文质量 + 抽取质量）
- [ ] 面向非 Claude-Code 用户的 Web UI
- [ ] 一键 HuggingFace Space 演示

---

## 💬 交流与合作

> *在 AI 时代，每个研究者都可以成为自己领域的"论文工厂"——关键在于你能否把自己的隐性知识显性化。*

如果你也有自己的论文写作"套路"或"隐性知识"想通过 AI 实现自动化，欢迎交流。每个人的研究经验都是独特的，把这些经验和 AI 结合，会爆发出巨大的生产力。

- **B 站（演示 + 后续更新）：** https://www.bilibili.com/video/BV1RwAgzkErL/
- **Issues / 讨论：** 直接在本仓库的 GitHub Issues 提交
- **作者：** 香港理工大学（PolyU）在读博士

---

## ⚠️ 状态与诚实声明

- 本框架仍处于 **早期预览** 阶段。在数据要求较低的 Graph-RAG 类课题上已经端到端跑通，并完成了一次完整的"一日成稿"验证。
- 所编码的"隐性知识"是 **一位研究者的写作套路**，必然存在认知偏差和领域盲区——这是正常的，可通过扩展 Skill 修复。
- 当前为 **Claude Code + Opus 4.6 / 4.7** 优化，其他 Agent harness 暂未支持。
- 还有不少细节在打磨中。欢迎 Issue 与 PR。

---

## 📜 许可证

MIT License — 详见 [LICENSE](LICENSE)。

---

<div align="center">

**如果这个项目对你的研究有帮助，请给仓库点 ⭐ Star，并把演示视频分享给身边的研究者。**

由 PolyU 在读博士用 ☕ 与大量"隐性知识"打造。

</div>
