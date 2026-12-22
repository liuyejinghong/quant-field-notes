---
id: exec-onchain-data
title: "链上数据与 PIT 实证边界"
domain: 04-execution-microstructure
subdomain: onchain
kind: concept
markets: [crypto-spot, crypto-perp, defi]
tags: [onchain, microstructure, onchain-data, point-in-time, data-leakage, crypto-signals]
evidence: practitioner
sources:
  - "Neo, H. M. (2026-10-12). *Does Whale Activity Predict Bitcoin? A Pre-Registered Machine Learning Test.* QuantInsti EPAT Project, https://blog.quantinsti.com/does-whale-activity-predict-bitcoin-a-pre-registered-machine-learning-test-epat-project/（2026-12-22 读全文核验）"
  - "Cong, L. W., Li, X., Tang, K., & Yang, Y. (2023). Crypto Wash Trading. Management Science."
  - "Liu, Y., Tsyvinski, A., & Wu, X. (2022). Common Risk Factors in Cryptocurrency. Journal of Finance."
  - "Practitioner field notes on PIT blockchain indexing and entity-label look-ahead bias"
updated: 2026-12-22
summary: "区块链公开透明不等于链上信号天然有效；真正可用的链上量化指标集中在解锁供应、杠杆强平与稳定币流动性，而实体地址标签的事后回填是链上回测最致命的前视泄露。"
---

# 链上数据与 PIT 实证边界

> **核心判断**：公开账本让每一笔转账、铸币、借贷与清算皆可审计，但互联网流传的绝大多数「链上 Alpha」要么是未经检验的叙事故事，要么被**实体地址标签事后回填（Retroactive Labeling）** 严重污染；只有经得起严格时点（Point-in-Time, PIT）还原且机制清晰的指标，才具备实盘价值。

## PIT 链上指标分类与实证强度

将链上数据按「底层经济机制是否闭合」与「历史时点还原难度」分为五类：

| 指标类别 | 核心链上观测量 | 实证可交易性 | PIT 还原难度与主要噪声源 |
|---|---|---|---|
| **供应冲击与解锁** | 合约锁仓悬崖解锁、团队/机构归属释放、通胀排放 | **高**（事件驱动做空/对冲） | **低**（智能合约参数事前可查）；需核对是否已通过 OTC 提前对冲 |
| **借贷与清算结构** | DeFi 借贷健康因子分布、质押率、抵押物清算价格簇 | **中高**（短期流动性瀑布/反转） | **低**（链上区块状态完全确定）；需结合 CEX 永续未平仓量联合评估 |
| **稳定币与跨链流动性** | 稳定币净铸造/销毁、DEX 池深度变化、跨链桥净流入 | **中**（中低频宏观体制过滤） | **中**；部分铸造仅是国库库存调拨，需区分「进流通」与「滞留国库」 |
| **交易所资金流与实体余额** | CEX 充值/提现净流、巨鲸/基金/聪明钱持仓变化 | **低至中**（高度依赖标签质量） | **极高**（实体聚类标签普遍存在事后回填与内部冷热钱包倒腾噪声） |
| **网络活跃与估值叙事** | 活跃地址数、Gas 费、NVT、MVRV、SOPR | **弱**（多为慢变量体制参考） | **中**；空投女巫刷量、L2 迁移与托管合并使历史口径剧烈漂移 |

## 核心量化构造与标准化公式

### 1. 解锁抛压吸收比（Unlock Overhang Ratio）

单纯看解锁金额毫无意义，必须相对当前流通盘与真实二级市场日均成交量（ADV）标准化：

$$\text{UOR}_i = \frac{V_{\text{unlock}, i}}{\text{ADV}_{30d, i}}, \qquad \text{FloatShock}_i = \frac{Q_{\text{unlock}, i}}{Q_{\text{circulating}, i}}$$

实证经验：当机构/投资人份额的单次解锁满足 $\text{FloatShock} > 3\%$ 且 $\text{UOR} > 0.5$ 时，解锁前 14 天至解锁后 3 天往往存在统计显著的负超额收益（需扣除高昂借币/负资金费率成本）。

### 2. 已实现市值与链上持仓成本（MVRV / SOPR）

$$\text{MVRV}_t = \frac{\text{MarketCap}_t}{\sum_{u \in \text{UTXO}_t} q_u \cdot P_{\text{last\_move}(u)}}, \qquad \text{SOPR}_t = \frac{\sum_{u \in \text{Spent}_t} q_u \cdot P_t}{\sum_{u \in \text{Spent}_t} q_u \cdot P_{\text{created}(u)}}$$

这类指标在 BTC 等 UTXO 链上能刻画中长周期（周/月级）浮盈拥挤度（如极端高位 $\text{MVRV} > 3.5$ 或投降低位 $< 1.0$），但**样本独立周期极少**（全历史仅 3–4 轮牛熊），只能作宏观仓位调节因子，绝不能当作高频择时信号。

### 3. 交易所净流入标准化（防极端单笔内部归集干扰）

$$\text{NetflowZ}_t = \frac{\text{Inflow}_t - \text{Outflow}_t - \text{Median}_{90d}(\Delta F)}{\text{MAD}_{90d}(\Delta F) \times 1.4826}$$

必须使用中位数与绝对中位差（MAD）替代均值/标准差，防止单笔数亿美元冷钱包迁移把 Z-Score 撑爆。

## 实体地址标签的 PIT 过滤实现

**地址标签事后泄露**是链上回测最隐蔽的作弊：某分析平台在 2025 年把地址 `0xABC` 标注为「某高胜率基金」或「交易所热钱包」，并在数据库里回溯应用到 2022–2024 年。你在 2023 年回测时「跟随聪明钱买入」，本质是用了 2025 年才知道的赢家名单（严重幸存者偏差 + 前视泄露）。

```python
def filter_pit_entity_events(transfers, label_registry, decision_ts):
    """严格按时点过滤链上实体转账，禁止使用 decision_ts 之后才发现或修订的地址标签。"""
    valid_labels = {
        addr: meta["entity"]
        for addr, meta in label_registry.items()
        if meta["first_published_ts"] <= decision_ts
    }
    return [
        tx for tx in transfers
        if tx["finalized_ts"] <= decision_ts and (tx["from"] in valid_labels or tx["to"] in valid_labels)
    ]
```

## 失效方式与反面证据

1. **「聪明钱」标签的幸存者与前视泄露**：第三方榜单天然只把「过去两年赚到钱的地址」打上 Smart Money 标签；用当前榜单回测历史跟单，相当于用已知彩票中奖号码反推选号规则，样本外胜率立刻回归 50% 以下（扣滑点与 MEV 夹子后显著亏损）。
2. **交易所冷热钱包内部整理制造假巨鲸报警**：交易所定期把用户归集地址资金转入新冷钱包，链上监控会误报「数亿美元大额转入/转出交易所」，引发跟风程序在毫无真实卖压的情况下反向吃单止损。
3. **区块重组（Reorg）、确认延迟与 Mempool 幻觉**：在 PoS/高吞吐链上使用未终局（Unfinalized）区块或 Mempool 待确认交易触发策略，既可能遭遇交易被替换/回滚，又极易被套利机器人用虚假大额挂单/转账钓鱼诱多。
4. **女巫空投刷量与 DEX 洗盘扭曲活跃度**：激励挖矿与积分空投期，链上日活地址、TVL（循环借贷重复计算）与 DEX 成交量可被虚增 $3\text{--}10$ 倍；未剥离递归质押与刷量地址的链上因子在空投快照结束后会断崖失灵。

## 2026 增量：BTC 巨鲸活动的预注册 ML 证伪（QuantInsti 2026-10-12）

QuantInsti（Hui Min Neo, 2026-10-12）预注册 30 组配置（3 模型 × 5 特征组 × 2 阈值），2020-11-15–2026-05-07 共 1,747 个交易日、20 折扩展前推、15 bps/边：开发期 15 组常规阈值全负；胜出组合逐折中位净 Sharpe +0.125（logistic regression + derivatives 特征，阈值 0.58/0.42；15 组全负为 0.55/0.45 阈值下的开发期结果），远低于 $N=30$ 的 DSR 门槛 +0.836；锁定留出期（197 天）净 Sharpe −1.37（毛 −1.07，95% CI −2.86 至 +0.28），仅约 3% 时间在场造成 −6.1% 低回撤幻觉。结论：在该设计（次日方向、15 bps/边）下未证实免费链上代理（非实体标签巨鲸流）对 BTC 有可用预测力，作者亦说明阴性结果不能证明巨鲸数据无用。

## 关联卡片

- [MEV、PBS 与订单流保护](mev-pbs-and-orderflow-protection.md)
- [Uniswap V3、LVR 与 JIT 流动性](uniswap-v3-lvr-and-jit.md)
- [加密清算瀑布反转策略](../02-strategies/crypto/crypto-liquidation-cascade-reversal.md)
- [加密永续资金费率与基差套利](../02-strategies/crypto/funding-rate-basis.md)
- [时点数据与公司行为处理](../03-backtesting-validation/point-in-time-and-corporate-actions.md)
- [数据源与券商接口全景](../06-research-systems/data-sources-and-brokers.md)
- [案例尸检：链上聪明钱跟单 OOS 审计——4,721 笔样本、刷量清洗与 3 天新系统](../07-postmortems-cases/case-onchain-smart-money-copy-trading-oos-audit.md)
