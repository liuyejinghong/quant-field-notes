---
id: wf-agent-trading-safety-guardrails
title: "AI 交易系统的平台无关安全护栏原则"
domain: 08-agent-workflows
subdomain: safety
kind: checklist
markets: [multi-asset, crypto-perp, crypto-spot, equities]
tags: [guardrails, safety, risk, kill-switch, api-security, paper-trading, audit-log]
evidence: practitioner
sources:
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
  - "AI4Finance-Foundation/FinRL-Trading (Apache-2.0; `src/trading/alpaca_manager.py`、`src/trading/trade_executor.py` 源码审计，仅作反面案例)"
  - "qusong0627/QuantMind (AGPL-3.0; `backend/services/mcp/tools/__init__.py`、`backend/services/trade_shared/trade_config.py`、`backend/services/live_trading/services/broker_client.py` 源码审计)"
  - "himself65/finance-skills (MIT; `opencli-plugins/hyperliquid/lib/api.js`、`opencli-plugins/tradingview/lib/cookies.js` 源码审计)"
  - "alpacahq/alpaca-mcp-server (MIT, v2.4.1; `src/alpaca_mcp_server/{server,security,toolsets,tool_registry,overrides,market_data_overrides,cli,readme_docs}.py` 源码审计)"
  - "Interactive Brokers Official MCP Documentation (`interactivebrokers.com` / `ibkrguides.com`: `mcp-public` 端点、Review & Approve 与现金 AI Partition 隔离机制)"
  - "FMZ Digest 11106, 把熬鹰战法拆成AI状态机，实盘跑了两天聊聊这套框架 (2026-12-04), ianzeng123, https://www.fmz.com/digest-topic/11106（作者 2 天模拟盘架构演示，不构成业绩证据）"
  - "公开社交媒体截图（2026-12-16）：AI 辅助套利机器人 4 条操作规则（image-derived/unverified；无稳定原文链接与实测数据，仅作规则边界讨论）"
updated: 2026-12-20
summary: "把 AI Agent 接入任何行情或交易接口之前必须先建好的 7 条硬护栏：只读先行、默认模拟盘、硬限制写进确定性代码而非提示词、子账户隔离与只追加审计日志。"
---

# AI 交易系统的平台无关安全护栏原则

> **核心判断**：把权限交给 AI Agent 之前，永远假设提示词可能被误解或忽略。凡是涉及真实资金的边界——单笔限额、日内熔断、实盘开关、密钥防泄露——**必须由确定性代码在工具/网关层硬拦截，绝不能只靠 Prompt 口头约束**。

---

## 7 条不可妥协的安全原则

1. **只读先行（Read-Only First）**：研究阶段只给行情、账本查询、只读分析工具；在策略未通过完整离线与模拟盘验收前，不挂载任何可下单工具。
2. **默认模拟盘（Paper by Default）**：实盘下单必须同时满足“显式环境变量开关 + 人工明确范围授权”双条件，默认状态永远 fail-closed 拒绝真实下单。
   - **安全通信同样须 fail-closed**：即便主开关默认关闭，通道鉴权也严禁缺密钥降级。例如 `qusong0627/QuantMind` 在工具边界上做对了“MCP 仅注册 `meta/tasks/training/inference/factor/backtest` 6 组非下单工具、且 `trade_config.py` 默认 `ENABLE_REAL_TRADING=false`”，但 `broker_client.py::create_broker` 在 `QMT_CMD_HMAC_SECRET` 未设置时仅打日志告警并将 `RedisBroker` 降级为不签名模式运行——实盘指令总线缺少签名密钥时必须直接抛错拒启，绝不允许仅告警放行（fail-open）并降级为未签名通道。
3. **硬限制写进代码，不写进提示词**：
   - 单笔名义金额上限（Max Order Notional）；
   - 日内累计亏损熔断（Daily Loss Kill Switch）；
   - 交易时段/白名单标的检查；
   - 未知回执（timeout / 5xx）严禁换 ID 盲目重试，必须先查交易所原订单状态再按实时事实恢复。
   - **开源反面案例**（`FinRL-Trading`，现名 FinRL-X）：`alpaca_manager.py::execute_portfolio_rebalance` 在最新价与持仓均价都取不到时回退占位价 `price = 100.0`，再按 `shares = value / price` 下市价单——占位价直接决定股数，500 美元的标的会被买成 5 倍目标额；同时主 rebalance 路径直接调用该函数，只有 `execute_strategy` 路径经过 `_apply_risk_checks`，README 宣称的 pre-trade 风控在主路径被绕过，且低于 100 美元的买单被静默丢弃。教训：护栏必须在订单网关层拦截“非法 / 占位价格”与“未过风控的下单调用”，而不是靠调用方自觉。
4. **每次外部写操作先确认**：在系统未经过长期稳定验证前，任何发单、改单、撤单、改权限或发版操作必须有明确授权边界。
5. **全量只追加审计日志（Append-Only Audit Log）**：记录每一笔发出的订单意图、参数、交易所原始回执与异常堆栈，不可篡改、不可静默吞错。
6. **零密钥入代码或对话**：API Key/Secret 严格从环境变量或受控密钥管理读取，并在提交门禁中运行静态密钥扫描。
7. **子账户与最小权限隔离**：实盘必须使用独立子账户、小额初始资金，API Key **严禁开启提现权限**并绑定出口 IP 白名单。

---

## 工具风险分级标签规范

在为 Agent 配置任何外部交易插件、MCP 或脚本时，先按资金风险贴清三级标签：
- **🟢 Read-Only（只读）**：仅获取行情、财报、链上数据或只读持仓快照。注意“无下单接口”不等于“零凭据风险”：例如 `himself65/finance-skills` 中 `opencli-plugins/hyperliquid` 仅调用公开只读 `POST /info` 且明确不触碰 `/exchange`，属于标准只读侧车；但同仓 `opencli-plugins/tradingview/lib/cookies.js` 通过本地桌面端 CDP `Storage.getCookies` 抓取浏览器登录态 Cookie 直连扫描接口以绕过 CORS——此类开启调试端口并读取会话 Cookie 的“只读”采集器，必须与主浏览器及实盘资金账户物理隔离。
- **🟡 Paper-First（仅模拟）**：支持模拟盘发单与组合仿真，无法触达真实资金。
- **🔴 Can Trade Live（可实盘）**：具备真实下单/改仓能力——挂载前必须先通过上述全部 7 条硬护栏测试。

---

## 官方券商 MCP 实证对照：软信封护栏 vs 账户侧物理分区

随着主流券商推出官方 MCP Server，“让 Agent 通过 MCP 直接查账与下单”成为常见叙事，但一手源码审计与券商规则对照表明，**MCP 协议本身不提供确定性交易风控**：

1. **开源本地券商 MCP 审计（`alpacahq/alpaca-mcp-server` v2.4.1，MIT）**：
   - **已做到的工程防线**：`security.py::TrustBoundaryMiddleware` 把全部工具输出包进 `_alpaca_mcp_security` 信任边界信封（区分 `api_structured` 与 `external_text`，对 `get_news` 和文档工具打上防提示注入警告）；`cli.py` 在 `streamable-http`/`sse` 模式下默认绑定 `127.0.0.1` 并启用 `host_origin_protection=True`（SSE 附加严格 `HostOriginGuardMiddleware`）；`overrides.py::_post_order` 显式捕获 `httpx.ReadTimeout`（30 秒）并提示调用方先查在途单勿盲目重试。
   - **仍缺失的硬护栏（切勿直接裸连实盘）**：
     - **默认全量挂载与权限混装**：未配置 `ALPACA_TOOLSETS` 时，`_parse_toolsets()` 返回 `None` 并一次性加载全部 11 组工具（64 个 OpenAPI 操作含 6 个历史行情覆写 + 3 个下单覆写 + 5 个文档工具，共 72 个工具），使高注入风险的 `get_news`（`external_text`）与 `place_stock_order` / `place_crypto_order` / `place_option_order` / `close_all_positions` / `update_account_config` / `create_locate` 共处于同一上下文；`TrustBoundaryMiddleware` 属于软提示词信封，无法在代码层硬阻断间接提示注入触发写操作；
     - **下单层无前置风控且默认市价单**：三项下单覆写均默认 `type="market"`，包装层无单笔名义额上限、无数量上限、无标的清单、无日内亏损熔断；`client_order_id` 仅为可选参数（`Optional[str] = None`）而非强制自动生成，模型漏传时遇超时仍存在重复下单风险；
     - **实盘开关 fail-open 与行情默认未复权**：`server.py::_get_trading_base_url()` 使用 `os.environ.get("ALPACA_PAPER_TRADE", "true").lower() in ("true", "1", "yes")`（未调用 `.strip()`），任何拼写误差或多余空白都会静默切向 `https://api.alpaca.markets` 实盘端点；`market_data_overrides.py::get_stock_bars` 默认 `adjustment="raw"`，直接做收益计算会引入除权除息跳空误判。
2. **托管券商 MCP 的账户侧物理隔离范式（Interactive Brokers 官方 MCP）**：
   - IBKR 托管端点（`https://api.ibkr.com/v1/api/mcp-public`）在券商侧将写权限拆分为两档：**Review & Approve**（Agent 仅起草委托单，必须人工确认放行）与 **Autonomous Trading**（限定在独立出资的现金 **AI Partition** 内运行，仅限合格个人非融资账户，允许股票/ETF/上市期权的基础订单类型，在券商侧硬性禁用仙股、卖空、碎股与依赖保证金的复杂期权策略，且可在 Client Portal 随时撤销授权）。
3. **落地铁律**：若在工作流中接入本地开源券商 MCP，研究阶段必须通过环境变量白名单（`ALPACA_TOOLSETS` 按工具组粒度过滤）**彻底剔除含写操作的工具组（`trading`、`account`、`locates` 及 `watchlists`）**，将外部文本/新闻抓取与任何可下单会话物理拆分为独立进程与凭证；任何实盘自动写操作必须落在券商物理现金分区或独立确定性前置风控网关之后，绝不依赖 MCP 输出信封里的警告文本兜底。

---

## 事件驱动 AI 状态机 + 确定性风控外壳（FMZ 11106）

FMZ 11106（作者 ianzeng123，2026-12-04）把主观“熬鹰”交易流程拆成事件驱动状态机：新闻与盘面异动先经本地清洗与路由，大模型只负责推演方向与理由，仓位、止损和下单全部锁在确定性代码层。

- **消息分层与观察哨只做路由**：接入实时新闻、宏观快讯/财经日历与每 15 秒全市场永续异动扫描；本地按编号去重、丢弃超过 30 分钟的旧闻，并用实体词典映射到对应合约。热池（上限 8 个）负责当前活跃事件，冷池（40 槽位）保存被标记为 `structural` 或 `sector` 的中长期苗头最长 48 小时，独立苗头观察哨提供 12 个名额、最长保留 36 小时。这些池子与哨位只决定“哪些消息送审、何时唤醒”，不是下单信号。
- **AI 只输出候选与理由**：每次送审附带多周期 K 线计算出的价格位置（如 4 小时/48 小时区间百分位与 1 小时平均振幅），但大模型只产出方向候选（做多/做空/观望）、触发确认位与逻辑失效位及文字理由；系统允许其把跨板块联想标的写入 `discovered_symbols` 再补采数据二次研判，但**不授予直接下单权**。
- **入场前的确定性硬门禁**：真实下单前代码逐项校验白名单标的池、盘口点差（原文阈值 `0.30%` 超限拦截）、短线偏离度（超过 `6%` 禁止追高），再按总权益 `3%` 最大止损预算、最小止损距离 `0.3%` 叠加手续费缓冲、单笔名义敞口上限与可用保证金计算下单量，越界或算量不达门槛即拒单。
- **成交后核对与原生条件止损**：市价单发出后严格核对 `DealAmount` 真实成交量并校验成交滑点未穿破止损，随后立刻调用交易所原生条件单接口挂上按 `TickSize` 取整的条件止损（`CreateConditionOrder`），并做全量持仓对账兜底。（注：延伸至生产级护栏，遵循本卡原则 3，当订单未确认、回执异常或状态不明时亦须 fail-closed 暂停后续动作并核对真实仓位；原文未单列该分支。）
- **样本量声明**：作者于 12 月 2 日起在币安 U 本位永续模拟盘（初始 10000 U）裸跑两天多，仅 3 笔成交（两赚一亏，最大回撤 `0.41%`）。**2 天模拟盘运行仅作架构演示，不构成业绩证据**。

---

## AI 辅助套利机器人 4 条操作规则的正反边界（practitioner）

某公开社交媒体截图（2026-12-16，`[image-derived/unverified]`，无稳定原文链接与实测数据；本节仅讨论规则边界，不对作者实绩或动机作评价）列出 4 条操作规则，其中两条可作为正向参考，两条有明确危险边界：

- **正向参考**：① 在硬损限极低的套利参数微调中，小额真实资金比长周期 paper run 更能暴露真实盘口微结构与滑点；② 结论发出前用异构模型 review，打破单模型错误闭环。
- **危险边界**：③ “决策永远不考虑开发时间/工作量”易诱发过度工程与维护熵爆炸——复杂度、依赖与状态面失控本身就是风险；④ “跳过 shadow run”绝不适用于高杠杆、跨链桥、未审计合约或不可逆资金损失路径。
- **落地约束**：本卡的 7 条硬护栏与“只读先行 / 默认模拟盘”不变；小额实盘微调必须放在独立子账户、硬损限与确定性 kill switch 内，异构模型 review 只能作为补充而非放行依据。

---

## 失效方式与边界

- **把“工具输出防注入信封”误当权限隔离**：只要同一 Agent 会话同时持有外部不可信文本工具（如新闻/网页/文档）与资金写工具，间接提示注入的风险面就依然存在，唯有在工具挂载层做物理拆分才能根除。
- **把模拟盘默认开关当绝对保险**：若环境变量解析呈 fail-open（仅白名单匹配才走模拟盘，其余全部落入实盘），且运行环境中恰好注入了实盘 API 密钥，一次配置拼写错误即可触发真实发单；密钥本身必须按模拟/实盘彻底隔离。

---

## 关联卡片

- [平台无关的量化策略 7 步研究流水线](quant-research-pipeline.md)
- [AI Agent 加密量化技术栈与确定性边界](../06-research-systems/ai-agent-quant-boundaries.md)
- [GitHub 量化交易高含金量开源生态全景与选型指南](../06-research-systems/open-source-quant-projects-landscape.md)
- [回撤与崩盘数学](../05-risk-portfolio/drawdown-circuit-breakers-and-exit.md)
- [TradingView Pine Script 回测真实度陷阱：Broker Emulator 4 路径启发式、request.security 重绘矩阵与合成 K 线成交幻觉](../03-backtesting-validation/tradingview-pinescript-backtest-and-repaint-pitfalls.md)
- [量化代码自动化验证矩阵：前缀截断防前视单测、性质/差分测试与纸盘-实盘统计等价验收](../03-backtesting-validation/automated-leakage-property-and-paper-live-testing.md)
