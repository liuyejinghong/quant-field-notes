# LOG — 知识库增量变更日志

只追加（append-only），按时间倒序记录每次入库、修订与巡检动作。

- **2026-12-10** `[expand]`：新增第 9 域 `09-indicators-factors`（技术指标与量化因子库）及 `indicator` 卡片类型，扩充中英量化同义词表；吸收 `tradermonty/claude-trading-skills`、`stefan-jansen/machine-learning-for-trading`、`nkaz001/hftbacktest`、`je-suis-tm/quant-trading`、`rolling-panda-san/notebooks`、`pst-group/pysystemtrade`、`STHSF/alpha101`、`Menooker/KunQuant`、`0xfdf/toraniko`、`joshyattridge/smart-money-concepts`、`SoYuCry/awesome-quant-interview` 等开源量化仓库及经典历史事故复盘，去重扩充 **+108 张**原子卡片，全库达 **191 张**。
- **2026-12-10** `[init]`：初始化 `quant-field-notes` 仓库与零依赖双语 BM25 CLI（`scripts/kb.py`）、外挂 `skill/SKILL.md` 及 CI 门禁；批量清洗改编 `RitOnchain/awesome-claude-trading` 60 张核心卡片（去 Claude Code 绑定与推广外壳，保留 CC BY 4.0 署名）；新增 21 张原创/本土整编卡片（回测引擎真实度 6 大陷阱、6 层反过拟合、交易亏损病因体检、Maker-First 执行、CEX 费率与选币、R-Breaker、量化研究栈与五层加密架构、Qlib/RD-Agent、加密因子层、Transformer vs 树模型、Nefedov 2026 / forex-postmortem / falsification-log / polymarket-autopsy 4 篇硬核案例、平台无关 AI 量化工作流与渐进式知识库范式）。
