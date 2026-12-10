---
id: wf-rag-and-llm-in-quant-research
title: "LLM 与检索增强（RAG）在投研中的正确定位与幻觉陷阱"
domain: 08-agent-workflows
subdomain: research-ops
kind: architecture
markets: [multi-asset, equities, crypto-spot]
tags: [llm, rag, hallucination, quant-research, nlp, architecture]
evidence: practitioner
sources:
  - "stefan-jansen/machine-learning-for-trading (MIT): NLP & Textual Alpha Extraction Pipelines"
  - "rolling-panda-san/notebooks (MIT): LLM Research Workflows & Financial Document Grounding"
updated: 2026-12-10
summary: "LLM 与 RAG 在量化投研中最适合承担非结构化文献检索、结构化事件抽取与假设生成，但绝不能直接担任数值计算器、无校验回测裁判或实盘下单决策者。"
---

# LLM 与检索增强（RAG）在投研中的正确定位与幻觉陷阱

> **核心判断**：把大语言模型当成**高吞吐非结构化信息编译器与假设生成器**，能成倍提升投研效率；把它当成**金融计算器或无约束的自主交易员**，则是在用概率采样模型做需要 100% 确定性的资金运算。

---

## 1. 清晰的能力分工架构（LLM vs 确定性引擎）

| 投研环节 | 推荐承担者 | 原因与边界 |
|---|---|---|
| 财报/公告/研报/新闻检索与摘要 | **RAG + LLM** | 擅长语义检索、交叉比对与结构化抽取（如管理层指引变化、违约风险条款） |
| 交易假设生成与因子代码脚手架 | **LLM（配合模板）** | 快速把经济直觉翻译为规范的特征工程代码，但必须经人工或单测审计逻辑 |
| 指标计算、回测、风控与订单路由 | **确定性 Python/Rust 引擎** | 数值精度、时点对齐（PIT）、资金校验绝不允许概率模型近似 |
| 统计检验与过拟合裁判 | **确定性脚本** | PSR/DSR、样本外切分与滑点扣除必须由代码硬性执行 |

---

## 2. 金融 RAG 系统的 4 个高频陷阱

1. **忽略文档时间戳导致的前视泄露（Temporal Leakage）**：
   - 在用历史新闻/研报做回测特征时，如果向量数据库没有严格按 `publish_timestamp < decision_time` 做元数据过滤，RAG 会把 2024 年的总结文章检索出来辅助 2022 年的模拟交易，制造虚假高胜率。
2. **数值幻觉与单位混淆**：
   - LLM 极易在长财报表格切分（Chunking）断裂时把“百万美元”读成“亿美元”，或把同比增速当成环比增速。**所有用于因子计算的财务数字必须从结构化数据库或带坐标校验的解析器提取，不直接从 LLM 自由文本读取**。
3. **来源归因缺失与“自信胡编”**：
   - 投研 RAG 必须强制输出原文引用片段与页码/URL（Citation Grounding）；无原文依据的结论一律标记为未证实，禁止直接入库。
4. **把市场普遍共识当作独有 Alpha**：
   - LLM 训练语料里沉淀了大量公开教科书与主流媒体叙事，直接问模型“什么因子最有效”往往只会得到全市场最拥挤的公开策略。

---

## 3. 落地工程规范

- **强制元数据隔离**：向量库每条切片必须索引 `doc_id`、`ticker`、`publish_utc`、`source_type`，检索层在数据库查询时硬过滤时间上界。
- **结构化 Schema 输出**：要求 LLM 输出严格 JSON Schema（含置信度、原文引述、正负面实体），并由确定性校验器做类型与数值合理性检查。
- **只读与可复现日志**：每次研究会话记录检索到的文档 ID 列表与模型版本号，防止同一提示词次日产出不可追溯的结论。

## 4. 常见反面误区（Anti-Patterns）

1. **直接让 LLM 从非结构化 PDF 里算财务比率并写入实盘因子表**：一旦发生小数点或单位幻觉，污染整个截面排名。
2. **用没有时间过滤的通用搜索引擎结果做历史事件回测**：必然引入事后上帝视角，把事后归因当成事前预测信号。
3. **让 Agent 在没有确定性代码审计的情况下直接修改实盘风控参数**：Prompt 漂移或上下文截断可能悄无声息地删掉关键止损约束。
4. **把未去重的新闻情绪重复计数**：同一条突发新闻被多家媒体转载，若不按事件聚类去重，情绪因子会产生虚假的高置信度共振。
5. **用对话上下文替代持久化知识库**：每次新会话从零开始“口头描述策略历史”，极易丢失过往证伪记录并重复踩坑。
6. **忽视大模型 API 延迟与成本波动对高频环节的不可控性**：LLM 只适合低频投研与盘后复盘，严禁接入毫秒级盘口决策路径。
7. **未对检索切片做相关性与冲突裁决**：多份研报观点冲突时，必须保留双方原始出处并由人类或确定性规则裁决，不可由模型强行折中。

---

## 关联卡片

- [AI Agent 加密量化技术栈与确定性边界](../06-research-systems/ai-agent-quant-boundaries.md)
- [平台无关的量化策略 7 步研究流水线](quant-research-pipeline.md)
- [恶意量化审稿清单](hostile-quant-review-checklist.md)
- [行情与因子数据入库前的 8 项质量审计 SOP](data-quality-audit-sop.md)
- [AI Agent 量化知识库渐进式披露架构](agent-knowledge-base-progressive-disclosure.md)
