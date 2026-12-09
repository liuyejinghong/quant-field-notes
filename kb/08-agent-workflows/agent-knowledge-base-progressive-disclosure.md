---
id: wf-agent-knowledge-base-progressive-disclosure
title: "面向人类与 AI Agent 的渐进式按需知识库设计范式"
domain: 08-agent-workflows
subdomain: knowledge-ops
kind: architecture
markets: [multi-asset]
tags: [knowledge-base, progressive-disclosure, llms-txt, llm-wiki, context-management, bm25]
evidence: empirical
sources:
  - "Andrej Karpathy (2026), LLM Wiki pattern (compile once, query compounding markdown)"
  - "Anthropic (2026), claude-quickstarts/managed-agents/knowledge-wiki"
  - "Answer.AI, llms.txt specification & Agent Skills (AAIF) progressive disclosure"
  - "Tobi Lütke, tobi/qmd local markdown hybrid search architecture"
updated: 2026-12-10
summary: "把大量文档塞进 Agent 上下文不仅烧 Token，还会显著拉低安全与准确率；正确做法是“编译式原子卡片 + 统一 Frontmatter + 自动生成索引 + 三层渐进式按需检索”。"
---

# 面向人类与 AI Agent 的渐进式按需知识库设计范式

> **核心判断**：给 Agent 喂知识的核心矛盾从来不是“信息不够多”，而是**上下文信噪比塌陷**。全量注入数百份文档时，实际打开率往往不到 1%，反而会稀释安全边界、推高 Token 消耗与耗时；唯有极薄常驻入口 + 毫秒级按需检索，才能同时做到人类易读与 Agent 高效。

---

## 1. 为什么“暴力塞上下文”和“盲目切块 RAG”都不够好

1. **全量塞上下文（Context Bloat）**：
   - 盲法消融实证表明：将庞大的历史文档库与十余个技能目录常驻注入系统提示后，99% 以上文档从未被打开，且冗长模糊的指令更容易诱发越权操作；相反，精简根目录规范 + 极薄按需路由表在保持高准确率的同时，可降低约 **35%–40% 输入 Token** 与 **50% 耗时**。
2. **传统无状态向量 RAG**：
   - 每次提问都临时对原始长文做切块检索、重新归纳，既无法发现跨文档口径打架，也不会把历史研究结论沉淀成复利。

---

## 2. 四大成熟开源范式的融合架构

| 层级 | 借鉴范式 | 在本知识库中的落地形态 |
| :--- | :--- | :--- |
| **L1 发现层（常驻 ~50 tokens）** | Agent Skills（AAIF）渐进式披露 | 仅注册极薄 `SKILL.md` 触发描述，正文 0 字节进入默认上下文。 |
| **L2 路由检索层（~300 tokens）** | `llms.txt` + `tobi/qmd` 本地检索思路 | 用零依赖 CLI（`kb.py query`）对预编译 `index.json` 做双语 BM25 + 量化同义词检索，1 次命令返回 Top-5 标题、摘要与章节提纲。 |
| **L3 原子正文层（按需 1–3 篇）** | Karpathy `LLM Wiki` + Anthropic `knowledge-wiki` | 每张卡片控制在 100–300 行，带来源、日期、证据等级与反面证据，读完即走。 |
| **维护与防烂层（自动门禁）** | CI Lint + 只追加日志 | `kb.py build` 自动重建 `INDEX.md` / `llms.txt` / `index.json`；`kb.py lint --strict` 机械拦截断链、格式缺失、平台绑定残留与隐私泄露。 |

---

## 3. 什么时候该升级检索栈

- **50–300 张卡片**：纯 Python 标准库 BM25 + 中英双语 bigram 分词 + 领域同义词表已足够在 `< 20ms` 内精准命中，零外部依赖、`git clone` 即用。
- **> 500–1000 张卡片**：因为底层全是标准 Markdown + YAML Frontmatter，可零改造直接挂载本地混合检索引擎（如 `tobi/qmd` 的 BM25 + `sqlite-vec` + MCP），无需重构知识库本身。

---

## 关联卡片

- [平台无关的量化策略 7 步研究流水线](quant-research-pipeline.md)
- [独立挑刺审查清单](hostile-quant-review-checklist.md)
