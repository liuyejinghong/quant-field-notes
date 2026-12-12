---
id: wf-agent-knowledge-base-progressive-disclosure
title: "面向人类与 AI Agent 的渐进式按需知识库设计范式"
domain: 08-agent-workflows
subdomain: knowledge-ops
kind: architecture
markets: [multi-asset]
tags: [knowledge-base, progressive-disclosure, llms-txt, llm-wiki, context-management, bm25]
evidence: practitioner
sources:
  - "Andrej Karpathy (2026), LLM Wiki pattern (compile once, query compounding markdown)"
  - "Anthropic (2026), claude-quickstarts/managed-agents/knowledge-wiki"
  - "Answer.AI, llms.txt specification & Agent Skills (AAIF) progressive disclosure"
  - "Tobi Lütke, tobi/qmd local markdown hybrid search architecture"
updated: 2026-12-12
summary: "把大量文档塞进 Agent 上下文既浪费 Token 预算又拉低信噪比；工程上应采用“编译式原子卡片 + 统一 Frontmatter + 自动生成索引 + 三层渐进式按需检索”并配合离线评测基准验证召回。"
---

# 面向人类与 AI Agent 的渐进式按需知识库设计范式

> **核心判断**：给 Agent 喂知识的核心矛盾从来不是“信息不够多”，而是**上下文信噪比与召回精度的权衡**。全量注入数百份文档会大幅推高输入成本并稀释关键护栏；但按需检索本身也会引入漏检风险，因此必须同时具备极薄路由、显式字符预算和离线召回基准。

---

## 1. 为什么“全量塞上下文”和“纯无状态切块 RAG”各有局限

1. **全量塞上下文（Context Bloat）**：
   - 将数百份历史文档与十余个技能全文常驻系统提示，会导致绝大部分非相关文档白白占用上下文预算、增加首字延迟与调用成本，并稀释系统安全指令的注意力权重（具体 Token 与耗时节省幅度取决于知识库规模与任务分布，应通过本库离线评测实测，不应直接外推外部经验数字）。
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

## 3. 检索栈演进与失效边界

- **几十至数百张卡片**：零依赖双语 BM25 + 严格分桶的等价同义词表通常足以覆盖精确术语与中英混排查询，且具备零外部依赖、`git clone` 即用优势；引入 `--compact` / `--max-chars` 可把单次检索输出严格锁在上下文预算内。
- **何时升级混合检索（BM25 + 本地向量/重排）**：不要拍脑袋按篇数切换，而应先用本库**独立标注查询基准**（覆盖口语提问、歧义词、否定词、数学符号与无答案查询）实测 Recall@3、MRR@5、错误召回率与冷启动耗时，只有在词法检索出现明确语义召回缺口时才叠加 `tobi/qmd` 等本地混合检索层。
- **核心失效边界**：
  1. **同义词语义混组污染**：把“相关但不等价”的概念放进同一同义词桶（如将 `DSR/PBO/SPA` 或 `funding/basis/carry` 混组）会拉低精准排序；
  2. **把单次未命中当成“库中不存在”**：单次检索 Top-5 未命中只代表当前检索未命中，Agent 必须先走一次精确别名/分域回退，避免误报盲区或凭空编造。

---

## 关联卡片

- [平台无关的量化策略 7 步研究流水线](quant-research-pipeline.md)
- [独立挑刺审查清单](hostile-quant-review-checklist.md)
