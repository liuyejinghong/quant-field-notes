---
id: strat-etf-arbitrage-ap-creation-redemption
title: "ETF 一二级市场套利与授权参与人（AP）申赎机制：公允净值、流动性错配与失效边界"
domain: 02-strategies
subdomain: market-microstructure
kind: strategy
markets: [equities, futures, multi-asset]
tags: [etf-arbitrage, authorized-participant, creation-redemption, iopv, nav-discount, custom-basket, rule-6c-11, liquidity-mismatch]
evidence: peer-reviewed
sources:
  - "Ben-David, I., Franzoni, F., & Moussawi, R. (2018). Do ETFs Increase Volatility? Journal of Finance, 73(6), 2471–2535."
  - "Box, T., Davis, R., Evans, R., & Lynch, A. (2021). Intraday Arbitrage between ETFs and Their Underlying Portfolios. Journal of Financial Economics."
  - "Pan, K., & Zeng, Y. (2019/2021). ETF Arbitrage under Liquidity Mismatch. Working Paper."
  - "Haddad, V., Moreira, A., & Muir, T. (2021). When Selling Becomes Viral: Disruptions in Debt Markets in the COVID-19 Crisis and the Fed's Response. Review of Financial Studies."
  - "Shim, J. J., & Todorov, K. (2021). ETFs, Illiquid Assets, and Fire Sales. BIS Working Paper."
  - "SEC Rule 6c-11 (2019, Custom Baskets) & Public Market-Making Disclosures"
updated: 2026-12-11
summary: "ETF 价格锚定底层一篮子资产依赖授权参与人（AP）在一级市场实物/现金申赎与二级市场做市对冲；但债券等流动性错配资产与跨境额度受限品种在极端压力下会出现巨幅折溢价，无 AP 通道的散户不可盲目做折溢价收敛。"
---

# ETF 一二级市场套利与授权参与人（AP）申赎机制：公允净值、流动性错配与失效边界

> **核心判断**：ETF 套利是顶级多资产做市商（如 Jane Street 2025 年录得 396 亿美元交易收入，核心盘子即 ETF 做市申赎与期权做市）最稳定的非方向性盈利引擎之一，但绝不是“看到 $|P_{\text{ETF}} - \text{NAV}| > 0$ 就无风险捡钱”。真正决定套利边界的是**实时篮子公允价建模、授权参与人（AP）一级市场申赎通道、底层流动性错配与资产负债表容量**——缺少一级申赎权的个人投资者贸然交易折溢价，本质是在承担无硬锚的统计收敛风险。

---

## 1. 一二级市场双轨机制与无套利带宽

ETF 之所以能紧贴底层资产净值，依靠**二级市场连续竞价**与**一级市场大宗申购/赎回（Creation / Redemption）** 之间的套利闭环。只有签约的**授权参与人（Authorized Participant, AP）** 能直接向基金发行人以整批“申赎单元（Creation Unit，美股常见 25,000–50,000 份）”进行实物（In-Kind）或现金申赎。

记 ETF 二级市场成交价为 $P_{\text{ETF},t}$，每份 ETF 对应的成分股股数为 $q_i = n_i / N_{\text{CU}}$（$n_i$ 为单个申赎单元内成分 $i$ 的股数，$N_{\text{CU}}$ 为单单元 ETF 份额）、每份对应现金组件为 $\text{Cash}_t$，则底层一篮子实时每股公允价值为 $\text{FV}_{\text{basket},t} = \sum_{i=1}^{M} q_i P_{i,t} + \text{Cash}_t$。套利仅在偏离突破对应方向的**每份全链路摩擦带宽**（$c_{\text{create}}$ 或 $c_{\text{redeem}}$）时触发：

$$\left\lvert P_{\text{ETF},t} - \text{FV}_{\text{basket},t} \right\rvert > c_{\text{ETF}} + c_{\text{basket}} + c_{\text{CR}} + c_{\text{borrow}} + c_{\text{hedge}}$$

其中五项均按每份 ETF 计价，依次为：ETF 二级市场点差与冲击（$c_{\text{ETF}}$）、一篮子成分买入/卖出摩擦（$c_{\text{basket}}$）、发行人申赎固定费与结算费分摊（$c_{\text{CR}}$）、做空腿融券成本（$c_{\text{borrow}}$：溢价申购时为借券卖空 ETF，折价赎回若未先持仓则为做空成分股）以及未完全同步执行期间的代理对冲基差风险（$c_{\text{hedge}}$）；因两方向借券与冲击结构不同，实盘中 $c_{\text{create}}$ 与 $c_{\text{redeem}}$ 通常不对称。

| 偏离方向 | 套利路径 | 二级市场腿 | 一级市场腿（AP 专属） | 核心约束 |
| :--- | :--- | :--- | :--- | :--- |
| **溢价**（$P_{\text{ETF}} > \text{FV}_{\text{basket}} + c_{\text{create}}$） | **申购套利（Creation）** | 融券卖空 ETF | 买入一篮子成分交付发行人，换取新份额还券 | 申购通道开放、成分可买、无额度上限 |
| **折价**（$P_{\text{ETF}} < \text{FV}_{\text{basket}} - c_{\text{redeem}}$） | **赎回套利（Redemption）** | 买入折价 ETF | 向发行人赎回份额，拿到一篮子成分卖出 | 底层流动性充足、成分无跌停/冻结 |

- **实物申赎（In-Kind）与 SEC Rule 6c-11 自定义篮子**：美股 ETF 普遍采用实物申赎，既避免基金内部卖出股票产生资本利得税，又减少现金拖累。2019 年 12 月生效的 **SEC Rule 6c-11** 统一允许合规 ETF 使用**自定义篮子（Custom Baskets）** 而非严格按持仓比例申赎，大幅提升 AP 在债券或流动性分层品种上的库存与风险管理弹性。
- **实时公允价 ≠ 收盘 NAV ≠ 15 秒 IOPV**：交易所每 15 秒广播的参考净值（IOPV / iNAV）对高频做市过于滞后；顶级做市商在股票休市、跨时区或债券无成交时，会用股指期货、同类高流动性 ETF、利率互换或 CDS 指数实时回归预测 $\text{FV}_{\text{basket},t}$。

---

## 2. 日内报价调节 vs 篮子套利与波动率传导实证

围绕“ETF 套利究竟是稳定市场还是放大波动”，顶刊给出了互补且关键的微观机制拆解：

1. **常态日内偏离靠“改报价”而非重度扫篮子收敛（Box, Davis, Evans & Lynch, 2021, *JFE*）**：
   - 高频分钟级实证表明，订单失衡引发的日内 ETF 偏离大多数是通过**做市商迅速调整 ETF 自身报价**吸收消化，而非立即向底层成分股发动大规模篮子对冲；因此分钟级 ETF 交易流对底层个股收益的即时冲击远小于直觉想象。
2. **高 ETF 持股比例在更长窗口向成分股传导非基本面噪声（Ben-David, Franzoni & Moussawi, 2018, *JF* 73(6), 2471–2535）**：
   - 当需求冲击足够持续、跨越套利带宽触发 AP 真实篮子交易与申赎时，ETF 持股占比更高的个股表现出显著更高的日内与日度波动率——套利通道成为将 ETF 端短期流动性冲击向下游个股传导的桥梁。
3. **跨品种流动性错配与 AP 双重身份冲突（Pan & Zeng, 2019/2021；Shim & Todorov, 2021 BIS）**：
   - 当**高流动性 ETF 包装低流动性底层资产**（典型如公司债 ETF）时，AP 同时扮演一级市场套利者与场外债券做市商（Dealer）。在市场承压时，如果套利方向会恶化 AP 自身债券库存风险，AP 会主动收缩申赎意愿，导致无套利带宽成倍拉宽；发行人借助部分/自定义篮子（Fractional / Custom Baskets）虽能缓解部分甩卖冲击，但无法消除资产负债表硬约束。

---

## 3. 压力测试案例与跨市场制度边界

### 2020 年 3 月公司债 ETF（`LQD`）约 5% 深度折价

Haddad, Moreira & Muir（2021，*RFS*）研究了 2020 年 3 月新冠流动性危机期间的“现金争夺（Dash for Cash）”：共同基金等机构被迫集中抛售最易变现的高评级资产，导致投资级公司债 ETF（如 iShares `LQD`）相对官方 NAV 出现约 **5%** 的历史级深度折价。直到美联储在 **2020 年 3 月 23 日** 宣布设立二级市场公司信贷便利（SMCCF，承诺购买公司债与债券 ETF）后，折价才迅速闭合。

> **关键教训**：危机中 `LQD` 的“5% 折价”很大一部分并非免费套利空间，而是因为**底层 OTC 公司债几乎无成交、官方 NAV 基于陈旧的矩阵定价（Stale Matrix Pricing）严重高估**——此时连续交易的 ETF 反而是领先的价格发现场所，盲目“买入折价 ETF 做收敛”实际是在接飞刀。

### 不同市场的制度性套利陷阱

| 市场 / 品类 | 常见套利表面机会 | 真实结构性摩擦与失效机理 |
| :--- | :--- | :--- |
| **美股债券 / 信用 ETF** | 极端抛售期出现 2%–5% NAV 折价 | 底层 OTC 矩阵定价陈旧 + AP 资产负债表受限；ETF 价格领先于 NAV 反映真实清算价 |
| **A 股股票 ETF（T+0 申赎）** | 指数急涨/急跌或停牌股复牌套利 | 涨跌停成分股无法买/卖被迫走“现金替代”，实际成交价偏离预设替代价导致基差失控 |
| **A 股跨境 QDII ETF** | 场内持续 10%–30% 高溢价 | 外汇额度受限导致一级市场暂停/限额申购，ETF 退化为封闭式基金，溢价可长期维持后突然补跌 |
| **加密现货 ETF（现金申赎模式）** | 美盘收盘价与 24/7 现货价差 | 仅现金申赎（Cash-Only）时，基金托管行须在收盘窗口集中买卖现货，产生时点滑点与周末跳空风险 |

---

## 4. 失效方式与反面证据

1. **把陈旧 NAV 当真实公允价（Stale NAV 幻觉）**：在跨时区（如美股交易的亚洲/欧洲 ETF）或低频 OTC 底层（公司债、高收益债、市政债）上，公开 NAV 滞后数小时甚至数日；按 `P_ETF < NAV` 下单做多折价，实盘往往是 NAV 次日补跌向 ETF 靠拢。
2. **无 AP 通道的“伪套利”（收敛风险无界）**：普通量化交易者无法直接向发行人按 NAV 申赎。若一级市场因额度（QDII）、节假日或底层流动性冻结而关闭，二级市场溢价可以从 10% 涨到 30% 再瞬间腰斩，空头会先被逼空爆仓再看到回归。
3. **代理对冲基差撕裂（Proxy Hedge Basis Blowup）**：成分股过多或部分停牌时，交易者常用主指期货（如 ES/IF）替代完整篮子对冲；遇到行业极端分化或贴水剧烈扩张（如 2024Q1 A 股中小盘指数期货深度贴水），对冲腿本身会造成远超初始溢价的亏损。
4. **把机构 AP 的资本/税制/费率优势误当个人可复制策略**：Jane Street 等顶级做市商依赖免借券摩擦、极低清算资本占用、全市场期权/期货交叉保证金与微秒级多所路由才能压窄 $c_{\text{CR}} + c_{\text{basket}}$；个人高费率账户只能吃到机构留下的尾部流动性错配风险。

---

## 关联卡片

- [跨市场领先-滞后（Lead-Lag）套利与防御](cross-venue-lead-lag-arbitrage.md)
- [做市核心模型：Avellaneda-Stoikov 与 GLFT 库存偏斜](../../04-execution-microstructure/avellaneda-stoikov-and-glft-mm.md)
- [市场冲击理论：Kyle's Lambda、Amihud 与平方根冲击定律](../../04-execution-microstructure/market-impact-kyle-amihud-sqrt.md)
- [交易成本分析 TCA：价差、延迟、市场冲击与逆向选择四项拆解](../../04-execution-microstructure/slippage-decomposition-tca.md)
- [美股订单路由、Wholesaler 内部化与 PFOF](../../04-execution-microstructure/us-equity-order-routing-pfof-and-internalization.md)
- [数字资产财库（DAT）币股 mNAV 溢价与稀释博弈](../equities/digital-asset-treasury-mnav-and-dilution.md)
- [A 股场内 ETF 与 LOF 套利微结构：PCF 四类现金替代、IOPV 失真与 QDII 限购双杀](china-etf-pcf-cash-substitution-and-lof-qdii-arbitrage.md)
- [港股量化微结构：牛熊证 MCE 残值与对冲冲击、CAS 两阶段价限与阶梯价位表新规](../../04-execution-microstructure/hkex-microstructure-cbbc-mce-cas-and-trading-frictions.md)
- [指数期现无套利带、ADR/DLC 跨时区偏离与高频 StatArb 的 Epps 失真](../multi-asset/index-cash-futures-adr-dlc-and-intraday-statarb-epps-effect.md)
- [被动指数重构、需求弹性与现代对手方实证账本：量化到底在赚谁的钱](../../04-execution-microstructure/passive-indexing-reconstitution-elasticity-and-counterparty-ledger.md)
