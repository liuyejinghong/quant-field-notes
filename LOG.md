# LOG — 知识库增量变更日志

只追加（append-only），按时间倒序记录每次入库、修订与巡检动作。

- **2026-12-10** `[expand]`：系统补齐事件驱动交易 5 大板块并完成 `zadescoxp/order-flow-mcp` 源码拆解沉淀——新增 `strat-corporate-events-ma-rebalance-spinoff`（并购负偏态/消失的指数效应/分拆强制抛售）、`strat-regulatory-filings-insider-and-buybacks`（SEC Form 4 集群买入/13D/8-K/回购甄别）、`strat-macro-calendar-fomc-cpi-opex`（Pre-FOMC 衰减/CPI-NFP 波动率塌缩/OpEx 钉扎）、`strat-crypto-token-unlocks-delistings-governance`（Keyrock 16,000+ 解锁实证/永续下架/费用开关）、`bt-event-study-methodology-and-pitfalls`（CAR/BHAR/日历时间组合/聚簇检验），同步在 `ind-volume-profile-and-footprint-microstructure` 与 `sys-open-source-quant-projects-landscape` 沉淀 Spot vs Perp CVD、`Price × OI` 四象限、清算热力图固定杠杆误区及 `edgartools` / `FinBERT` / `order-flow-mcp` 生态定位，全库达 **197 张**。

- **2026-12-10** `[expand]`：补齐高频微结构 4 大实战空白并全面升级 GitHub 量化开源全景卡——新增 `exec-markout-and-adverse-selection-audit`（Markout 曲线与逆向选择实证审计）、`strat-cross-venue-lead-lag-arbitrage`（跨市场 Lead-Lag 套利与做市防御）、`ind-multilevel-ofi-hawkes-and-queue-reactive`（多档 OFI / Stoikov 微价格 / Hawkes 自激过程 / Queue-Reactive）、`sys-deep-lob-and-transformer-microstructure`（DeepLOB / TLOB 架构与实盘落地边界），重写升级 `sys-open-source-quant-projects-landscape` 为覆盖数据/因子/三类回测/组合风控/执行/微结构与避坑区的 GitHub 开源量化生态全景指南，全库达 **192 张**。

- **2026-12-10** `[expand]`：新增 `06-research-systems` 专题卡 `sys-one-person-hedge-fund`（一人对冲基金的商业经济学、能力边界、小资金容量甜蜜区与四类载体成本门槛），全库达 **188 张**；同步完成全库 CommonMark 中日韩加粗贴边与 KaTeX 货币符号门禁治理。

- **2026-12-10** `[expand]`：新增 `04-execution-microstructure` 专题卡 `exec-retail-zero-fee-market-making`（个人小资金零费率高频做市：费率盈亏平衡方程、USDT→USDC Lead-Lag 公允价、GLFT 偏斜、UFR 限频规则与低容量/负偏态黑天鹅约束），补充零费率/UFR/Lead-Lag 同义词组，全库达 **187 张**。

- **2026-12-10** `[quality]`：全库 P0+P1+P2 高密度质量治理——① **P0**：清除早期迁移残留的 30 处 `让 Claude 来写 ↓`（修复 31 张列数错位表格）、9 处 `hft.md`/`quants.md` 推广外链与 44 处免责套话，并在 `scripts/kb.py lint --strict` 中固化残留词、破损表格、摘要/正文最低密度机械门禁；② **P1**：将 8 张已被深度新卡覆盖的冗余薄卡合并退场（`market-making`、`optimal-execution`、`defi-and-amms`、`prediction-market-mispricing`、`position-sizing`、`drawdowns-and-crashes`、`dollar-carry`、`halloween-sell-in-may`）并重定向 48 处站内互链，全库收敛至 **186 张**；③ **P2**：将剩余 50 张偏薄旧卡全部深度重写为含精确 LaTeX 公式、参数/中性化规则与实证失效方式的高密度卡片，全库均值从 `1,854` 字提升至 **`2,785` 字/卡**（最短卡 `1,118` 字、`0` 缺核心判断、`0` 破损表）。

- **2026-12-10** `[expand]`：增补开源指标与图表算法深度审查成果——`09-indicators-factors` 新增 **+3 张**原子卡片（John Ehlers DSP 滤波体系、Nadaraya-Watson 核回归与 Lorentzian k-NN 重绘/过拟合陷阱、Volume Profile 与 Footprint 微结构），补强 `ind-smart-money-concepts-fvg-ob`（SMT 背离与视觉幸存者偏差）及 `ind-technical-indicator-computation-pitfalls`（多周期 `lookahead_on` 未偏移前视、同 K 线乐观撮合与跨休市时间桶暗坑），全库达 **194 张**。

- **2026-12-10** `[expand]`：新增第 9 域 `09-indicators-factors`（技术指标与量化因子库）及 `indicator` 卡片类型，扩充中英量化同义词表；吸收 `tradermonty/claude-trading-skills`、`stefan-jansen/machine-learning-for-trading`、`nkaz001/hftbacktest`、`je-suis-tm/quant-trading`、`rolling-panda-san/notebooks`、`pst-group/pysystemtrade`、`STHSF/alpha101`、`Menooker/KunQuant`、`0xfdf/toraniko`、`joshyattridge/smart-money-concepts`、`SoYuCry/awesome-quant-interview` 等开源量化仓库及经典历史事故复盘，去重扩充 **+108 张**原子卡片，全库达 **191 张**。
- **2026-12-10** `[init]`：初始化 `quant-field-notes` 仓库与零依赖双语 BM25 CLI（`scripts/kb.py`）、外挂 `skill/SKILL.md` 及 CI 门禁；批量清洗改编 `RitOnchain/awesome-claude-trading` 60 张核心卡片（去 Claude Code 绑定与推广外壳，保留 CC BY 4.0 署名）；新增 21 张原创/本土整编卡片（回测引擎真实度 6 大陷阱、6 层反过拟合、交易亏损病因体检、Maker-First 执行、CEX 费率与选币、R-Breaker、量化研究栈与五层加密架构、Qlib/RD-Agent、加密因子层、Transformer vs 树模型、Nefedov 2026 / forex-postmortem / falsification-log / polymarket-autopsy 4 篇硬核案例、平台无关 AI 量化工作流与渐进式知识库范式）。
