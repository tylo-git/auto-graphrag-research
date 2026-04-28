# 用 Tacit-Experiential Knowledge Engineering 做 Auto Research

> 作者的思考与观点分享 ｜ 香港理工大学 在读博士

---

## 先做个自我介绍

我从 ChatGPT 3.5 那会儿就开始接触 AI，算是比较早的一批人。本身不是计算机专业，但 AI 的能力确实吸引了我。之后 Cursor、Windsurf、Kiro、Trae、Claude、GPT、Gemini 这些主流模型，加上 Base44、Railway 这种小众产品，基本都用过。在这个过程中，我开始慢慢主动学习相关知识，对 AI 领域有了更深的了解。

补充一点：GPT 诞生之前我就在做 AI 了，那时候的 AI 更多指 machine learning、deep learning、专家系统这些。现在统一叫 **LLM** 比较恰当，而像 Codex、Claude Code、OpenCode 这些，称为 **Agent** 更合适。逢人就说"AI"感觉没那么严谨，哈哈哈哈。

---

## 一个比较深的感悟

最近的感悟是：OpenAI、Anthropic 这些大公司都在搞 AGI，确实很有意义。但**对普通人，尤其是小团队来说，我认为机遇藏在一些垂直领域**——也就是把 LLM"调教"成某个有丰富经验的人。

这可能涉及到 **context engineering**、**harness engineering** 这些专有名词。而且这个"调教"过程并不是所谓的 finetuning 或 prompt，更多的是把"人"干某件事情的逻辑、context、experience 全部转化为类似工作流的东西，然后让 LLM 的 output 非常像人。这也是为什么 AI 叫做 **artificial intelligence** 的原因吧。

---

## 在 Claude Code 源码泄露里得到了验证

上面这个想法，其实在 B 站学习 Claude 泄露源码的过程中得到了验证。Claude Code 现在之所以能成为编程的最佳工具，可能就是一些 top 大佬把自己的经验"调教"进了 Claude Opus，这也是为什么 Claude Code 有很多机制以及多轮的交互。**一个 output，可能是 Opus 多轮交互的结果。**

总体来说，Claude Code 的框架泄露让我看到了很多机会。其实生活中的很多事情、很多任务，都可以作为一个复杂的"工作流"去实现。虽然不能 100% 正确、存在幻觉，但这也正常——毕竟是人工智能，我觉得这些错误可能就对应**人对同一件事情的不同观点**。

---

## 重点：关于 Auto Research 的观点

以上其实更加奠定了我关于 auto research 的研究观点。

现在网络上 Karpathy 以及 FARS、ARIS 等开源的 auto research 框架特别多，这些项目都旨在发表一个**通用性**的 research agent。可是作为科研工作者我们都了解：

> **每个人对于写论文的套路都是不同的，每个人都有自己熟悉的领域。哪怕在同一个领域、同一个研究方向，大家写论文的"套路"也是不一样的。**

因此我觉得，真正合适的 auto research 框架，**一定是某个人或某类人的写作经验、套路、模式驱动的**。

---

## 我提出的概念：TEKE

基于这个思考，我提出一个名词：

> **Tacit-Experiential Knowledge Engineering (TEKE)**
> 隐性经验知识工程

这个名词应当属于 **harness engineering** 和 **context engineering** 的交叉概念，也是之前风靡一时的 **specification coding** 的延伸。

我认为，**应当根据某个人或某类人的经验、隐性知识，从而"调教"出来的 agent 更具实践能力**，而不是泛泛的空谈通用 research agent。

---

## 一个具体的实践：Auto-GraphRAG-Research

基于 TEKE 的思路，我做了一个 auto research 的测试：

- 把自己的写作套路凝练成 **13 个 Skill** 以及 **3 个 SubAgent**
- 配上一套自己的 `CLAUDE.md`、`TASK.md`
- 用来真实地模拟我写论文的过程

这个项目名为 **[Auto-GraphRAG-Research](https://github.com/)**，主要是针对 **"GraphRAG 做 chatbot 应用创新"** 这一选题搭了一套工作流，按照我自己的理解实现 auto research，真正做到所有内容可追溯。

当然，在文献等细节上还是有一些幻觉，不过加上人工的修改，我目测能够达到 **"侥幸 Q2 区"** 的水平。

📺 **演示视频：** https://www.bilibili.com/video/BV1RwAgzkErL/

---

## 一句话总结

> AGI 是大公司的事，普通人和小团队的机会，是把自己的**隐性经验**外化成一套别人也能跑的 agent。
>
> Auto Research 不应该追求"通用"，而应该追求"像我"。

如果你也有自己写论文、做研究的"套路"想通过 AI 实现自动化，欢迎交流。

---

*作者：香港理工大学 在读博士 ｜ 2026.4*
