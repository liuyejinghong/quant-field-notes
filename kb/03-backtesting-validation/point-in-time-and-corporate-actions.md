---
id: bt-point-in-time-and-corporate-actions
title: "时点数据 PIT、拆股分红复权与退市偏差"
domain: 03-backtesting-validation
subdomain: data-hygiene
kind: pitfall
markets: [equities, multi-asset, crypto-spot]
tags: [point-in-time, survivorship-bias, delisting, corporate-actions, splits, data-hygiene]
evidence: empirical
sources:
  - "stefan-jansen/machine-learning-for-trading (MIT)"
  - "Shumway (1997), The Delisting Bias in CRSP Data, Journal of Finance"
  - "tradermonty/claude-trading-skills (MIT)"
  - "hello245m/free-stockdb (MIT; `pybao/stock_sdk.py::_apply_fq_in_memory` 源码审计)"
  - "AlphaPilot Data Catalog（`alphapilot.tech/data`，截至 2026-12-14 公开 48 表 Schema 与样本行实读：同平台真/伪 PIT 对照反例）"
  - "A 股慢变量细则转引：中证网 (2021-12-22)、东方财富财富号 (2022-02-14)、《上海证券交易所股票上市规则（2026年4月修订）》（上证发〔2026〕42号）、microsoft/qlib、akfamily/akshare（来源等级与源码行号见 ashare-pit-slow-variables-industry-and-universe-pitfalls.md）"
  - "量化Alin (@alin_alphapilot) (2026-12-20), X post 2134569596275531896 (practitioner self-report; AlphaPilot 平台方自述，未独立复现)"
updated: 2026-12-21
summary: "非时点基本面数据、错误的向前/向后复权方式与缺失退市股票收益，会让股票多因子与选股回测产生严重虚高；必须用 PIT 数据库、总收益复权与强制退市惩罚。"
---

# 时点数据 PIT、拆股分红复权与退市偏差

> **核心判断**：在股票与多币种横截面策略中，**数据卫生比模型复杂度重要十倍**。用事后重述的财报、未计入退市清零的成分股列表，以及混用复权价与原始价下单，都会在不写任何复杂公式的情况下制造出年化 30%+ 的幻影 Alpha。

---

## 1. 时点数据（Point-in-Time, PIT）与财报重述陷阱

- **什么是 PIT**：每一条基本面记录必须携带两个时间戳——**报告期截止日（Fiscal Period End）** 与**实际公告发布日（Filing / Knowledge Date）**。回测在日期 $t$ 只能读取 `knowledge_date <= t` 的最新记录。
- **常见泄漏源**：
  1. **发布滞后（Reporting Lag）缺失**：Q4 财报虽然周期截止 12 月 31 日，但实际要到次年 2–3 月才披露。直接按财报期对齐等于提前 60 天偷看业绩。
  2. **财报重述（Restatement）**：普通行情终端往往只保留经过审计修正后的最终版本；PIT 数据库保留每次修正的快照历史，确保回测看到的是当时市场真正看到的数字。
  3. **指数成分股回溯（Index Membership Lookahead）**：用“今天”的标普 500 或沪深 300 名单去回测 10 年前，天然剔除了所有后来破产或被踢出的失败公司（幸存者偏差）。
     - **A 股实证反例**（平台方自述，未独立复现）：作者称某 A 股消费科技轮动策略挑今天 20 个龙头回测过去 10 年，得到年化 34.6%、10 年 26 倍（作者自报年化 34.6% 与 10 年 26× 互不自洽：26× 对应年化约 38.5%，34.6% 对应约 19.5×）；承认这是前视加幸存者偏差。规则一字不改、仅把股票池换成每日真实沪深 300 历史成分股后，结果只剩总收益 1.18 倍、最大回撤 $-65.4\%$。作者称源码与历史成分数据已公开，但该结果未独立复现。
  4. **同平台异构 PIT 与“伪公告日”塌缩（跨市场聚合源高频暗坑）**：切忌因同一数据平台的部分表满足 PIT 就假定全目录均满足 PIT。以公开多市场聚合目录 `alphapilot.tech/data`（48 表样本实读）为例，同一平台内同时存在三类高危混装：
     - **真历史成分股 vs 当前快照混装**：`index_members/cn` 提供 4 列 `['index', 'symbol', 'start', 'end']` 历史区间（如 `csi1000` 成分股起止日），而同目录 `index_members/us` 仅有 `['index', 'symbol']` 2 列且无起止日期；`metrics_ttm/us`（单日 `date`、标明 as of today）与 `metrics_ttm/{cn,hk}`（102 列无日期列、标明最新估值指标）均为当前截面快照，若不看 Schema 直接拼入历史回测即成全样本前视泄露；
     - **伪公告日零滞后塌缩（`filingDate == period_end`）**：同目录 `financials/us` 具备 SEC 精确到秒的 `available` 时间戳与 `accn`/`form`、`financials/cn` 明确分离报告期 `end` 与公告日 `announced`（如 `2025-12-31` 对应 `2026-03-21`）；但港股 `income/hk` 与 `balance/hk` 虽带有 `acceptedDate` 和 `filingDate` 两列，公开预览的 5 组样本行（`0035.HK`、`0052.HK`、`0057.HK`、`0129.HK`、`0150.HK`）全部塌缩为 `acceptedDate = '2026-09-30 00:00:00'`、`date = '2026-09-30'`、`filingDate = '2026-09-30'`。盲信列名写 `as_of >= filingDate` 会让回测静默提前 1–3 个月偷看财报；
     - **同名列跨表语义反转（`counted` vs `available`）**：同目录 `shares/us`（`source = 'fmp'`）公开样本行将 2015–2016 年历史 `available` 与统一近期日期 `counted = '2026-12-10'`（疑似快照/覆写基准日）并列，与 `share_classes/us` 中 `counted` 早于 SEC `available` 的顺序完全相反，未逐表核对即混用两列会直接倒置时间轴。

- **A 股慢变量与股票池状态表（专项指针）**：除财报公告日外，A 股还须按当时生效状态处理申万 2021 行业分类切换（2021-07-30 发布、2021-12-13 推出 2021 版行业指数）、SSE 2026-04-24 修订版法定披露期限（5.2.2 等条款）、Qlib PIT 采集器在 `PitNormalize.normalize()` 中缺 `pubDate` 时按自然日 +45 回退且未调用交易日历，`PitCollector.get_data()` 仅接受 `quarterly`，年度 +90 分支仅在单独调用 `PitNormalize` 时可达，以及 akshare 指数成分 / 权重接口仅返回最新快照。细则、来源等级与双时态 / 股票池掩码见[A 股 PIT 慢变量与股票池状态表](ashare-pit-slow-variables-industry-and-universe-pitfalls.md)，本卡不重复。

---

## 2. 拆股、分红复权的正确姿势

| 复权方式 | 计算逻辑 | 适用场景 | 致命误区 |
| :--- | :--- | :--- | :--- |
| **向后复权（Backward-Adjusted）** | 保持最新价格不变，把历史价格按分红/拆股比例缩放 | 计算历史收益率、技术指标（MA/RSI）与因子连续性 | 历史价格被压缩变形，**不可**直接用于真实下单股数或低价股过滤（如“剔除 5 美元以下股票”） |
| **向前复权（Forward-Adjusted）** | 保持历史上市首日价格不变，往后乘以复权因子 | 几乎不用于横截面多因子研究 | 最新价格偏离当前真实盘口报价 |
| **双轨分离（Unadjusted + Total Return Factor）** | **研究端推荐**：成交与价格门槛用未复权真实价，收益计算用 Total Return | 机构级股票回测标准架构 | 必须在引擎中显式区分 `signal_price` 与 `execution_price` |

- **分红再投资（Dividend Reinvestment）**：做空高股息股票时，分红除权日空头必须**支付**现金股利，若引擎忽略分红现金流，做空策略会凭空多赚股息跌幅。
- **动态前复权会改写整段历史**：以"最新复权因子 ÷ 当前因子"为比例、保持最新价不变的前复权，每次除权后全历史价格都会被重算；若特征与标签落库时未冻结快照，同一训练样本在不同日期取值漂移，这是典型的 PIT 违规。具体反例：`hello245m/free-stockdb` 的 `pybao/stock_sdk.py::_apply_fq_in_memory` 按 `ratio = f_latest / f_current` 缩放 `open / high / low / close / pre_close`，**成交量与成交额不随送转调整**，缺因子代码静默返回不复权价——量价因子在除权日前后会凭空出现假跳变。

---

## 3. 退市偏差（Delisting Bias）与下架币种处理

1. **美股退市清零风险**：公司因破产或私有化退市时，最后一个交易日之后价格序列直接中断。若回测在最后一个有效报价日自动平仓，会漏掉退市清算导致的 $-30\%$ 至 $-100\%$ 尾盘暴跌（CRSP 研究表明缺失退市收益可高估小盘价值策略年化 2%–4%）。
2. **加密市场下架币种**：CEX 归零或下架山寨币常在最后几小时流动性枯竭、盘口点差扩至 10% 以上。全市场横截面回测必须保留已下架交易对历史，并在下架前强制按极高滑点或归零惩罚结算。

---

## 4. 实战检查清单

- [ ] 基本面与链上指标全部绑定 `available_at`（发布时间戳），严禁按 `period_end` 对齐；**入库前必须抽样核验 `filingDate - period_end > 0` 的经验分布**，若大量记录滞后为 0 天（伪公告日塌缩），须按该市场法定最晚披露期加保守安全缓冲或改换真 PIT 源。
- [ ] 股票/指数宇宙使用动态历史成分股快照（`constituents_as_of(date)`），包含所有已退市标的。
- [ ] 价格过滤条件（如最小股价、最小市值）使用**未复权历史真实价格**；收益率、技术指标与回撤计算使用含股息总收益复权序列。
- [ ] 退市事件设定显式兜底清算规则（如美股 OTC 折价惩罚或归零处理）。

---

## 失效方式与常见陷阱

- **用复权价做“低于 \$1 美元退市过滤”**：10 年前经过多次拆股或分红的优质股在向后复权图上显示只有 \$0.40，导致被错误过滤掉，严重扭曲小盘股回测样本。
- **跨数据源拼接时区错位**：美股盘后发布的 10-K 财报被记在当天日期，导致当天收盘调仓模型偷看了盘后才发布的盈利数据。

---

## 关联卡片

- [12 个回测陷阱](twelve-backtest-pitfalls.md)
- [回测引擎真实度 6 大失真陷阱与修复准则](backtest-engine-realism-pitfalls.md)
- [回测发车前检查清单](preflight-checklist.md)
- [实盘与回测偏差的系统排查手册](live-backtest-discrepancy-debugging.md)
- [证券主数据与历史身份映射：PERMNO、FIGI、代码复用与双时态重放](../06-research-systems/security-master-and-historical-identifiers.md)
- [宏观时点状态变量：双时态 Vintage 矩阵、顺序标准化与 JPMaQS 工程边界](../06-research-systems/pit-macro-quantamental-state-variables-jpmaqs.md)
- [A 股 PIT 慢变量与股票池状态表：申万 2021 切换、法定披露期限、指数调样与 PE 负值](ashare-pit-slow-variables-industry-and-universe-pitfalls.md)
- [股息率、总派息率与股东回报率：口径、回购替代与 A 股税后检验](../02-strategies/equities/dividend-payout-and-shareholder-yield.md)
