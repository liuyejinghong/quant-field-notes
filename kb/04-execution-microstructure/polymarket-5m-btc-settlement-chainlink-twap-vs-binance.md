---
id: exec-polymarket-5m-btc-settlement-chainlink-twap
title: "Polymarket 5 分钟 BTC 结算微结构：Chainlink 60 秒 TWAP、Binance 基差与最后 60 秒 Brier 反转"
domain: 04-execution-microstructure
subdomain: prediction-markets
kind: concept
markets: [prediction-markets, crypto-spot]
tags: [polymarket, chainlink, twap, binance, brier-score, settlement, oracle-risk, btc, short-horizon]
evidence: practitioner
sources:
  - "crypto.news (@cryptodotnews) (2026-11-18), X post 2123197057296891955（2026-11-18 起小时与日度 Up or Down 市场改用 Chainlink Data Streams 结算，采用 60 秒 TWAP）"
  - "@0xvacola (2026-12-16), X post 2133102595803611481（称 5m/15m/4h 加密 Up/Down 结算于 Chainlink Data Streams 60s TWAP；2026-08-07 从单点快照改 30s TWAP、2026-08-14 改 60s TWAP；BRTI 为 Kalshi/CME 的 60s 均价）"
  - "@Oliver_Asyou (2026-12-16), X post 2133186982708682864（按 seconds_to_close 分段 Brier 实测：60–25s Binance 代理略优、盘口跟随率 72%–88%；最后 20s 反转，70%–96% TWAP 已锁定，Binance–Chainlink 中位基差约 0.4 bp；最后 5s PM 中价 Brier 0.0014 vs Binance 代理 0.0119，跟随率 9%–44%）"
  - "@0xvacola (2026-12-16), X post 2133202628641210851（24h Dublin 采集：未调基差的 Binance 比 Chainlink 高约 37–39 美元（约 8 bp），5m 窗口结算方向不一致 17.63%，紧窗口 ≤25 美元时 46.15%，基差调整后错误率 1.80%）"
  - "@xmayeth (2026-11-16), X post 2122349620151877851（5m BTC 最后一分钟 99¢ 限价 vs 市价：限价约 226 胜 1 负、市价吃 99¢ 卖单约 89 胜 1 负且优势为 0；收盘后窗口 4,560 个仅 2 负；作者自述，无成交审计）"
updated: 2026-12-22
summary: "Polymarket 加密小时与日度 Up/Down 盘自 2026-11-18 改用 Chainlink 60 秒 TWAP 结算；最后 60 秒 Binance 代理价由领先转为失准（最后 5 秒 Brier 差约 8.5 倍），未调基差时 17.63% 的 5 分钟窗口方向不一致。"
---

# Polymarket 5 分钟 BTC 结算微结构：Chainlink 60 秒 TWAP、Binance 基差与最后 60 秒 Brier 反转

> **核心判断**：短周期加密涨跌盘的胜负手不是方向预测，而是「结算价怎么算」。当结算改为 Chainlink Data Streams 的 60 秒 TWAP 后，最后 60 秒里每一秒都在把价格锁进历史：收盘前 60–25 秒 Binance 现货仍领先盘口，最后 20 秒盘口反超并停止跟随 Binance；若继续用未调基差的 Binance 价格推结算，约 17.63% 的 5 分钟窗口会与结算方向不一致。

## 1. 规则变更：从单点快照到 Chainlink 60 秒 TWAP

- **2026-11-18**：crypto.news 报道 Polymarket 的小时与日度加密 Up or Down 市场改用 Chainlink Data Streams 结算，并以 **60 秒 TWAP** 取代 Binance 价格，以降低收盘瞬间价格尖刺的影响。
- **@0xvacola 补充**：5 分钟、15 分钟与 4 小时加密 Up/Down 同样结算于 Chainlink Data Streams 60 秒 TWAP；Polymarket 于 2026-08-07 从单点快照改为 30 秒 TWAP，2026-08-14 改为 60 秒 TWAP（08 月的 TWAP 窗口切换与 11 月的 Chainlink 结算源切换是两次不同变更）；Kalshi/CME 使用的 BRTI 是 60 秒均价。
- **对定价的直接含义**：结算价是过去 60 秒的均值，不是到期瞬间的最后一跳。距到期 $t$ 秒时，已锁定比例为 $(60-t)/60$：剩 30 秒锁定 50%，剩 20 秒锁定 66.7%，剩 10 秒锁定 83.3%，剩 5 秒锁定 91.7%。把整段最后一分钟混在一起统计会掩盖这个分段结构，必须按 `seconds_to_close` 分桶。

## 2. 分段实测：最后 60 秒的领先权反转

据 @Oliver_Asyou 按 `seconds_to_close` 分桶的 Brier 分数实测（比较 Polymarket 中间价与「基于 Binance 推算的 60 秒 TWAP 公允价」，越低越准）：

| 距收盘 | Binance 代理 vs PM 中间价 | 盘口跟随 Binance 比例 | 说明 |
| :--- | :--- | :--- | :--- |
| 60–25 秒 | Binance 代理略优 | 72%–88% | 60 秒 TWAP 尚未锁定，现货跳动仍能推动结算价 |
| 最后 20 秒 | 反转，PM 中间价更准 | 停止跟随 | 70%–96% 的 TWAP 已进入历史；@Oliver_Asyou 报告 Binance 与 Chainlink 中位基差约 0.4 bp |
| 最后 5 秒 | PM 中价 Brier 0.0014 vs Binance 代理 0.0119（约 8.5 倍） | 9%–44% | 没有直连 Chainlink Data Streams 60 秒 TWAP 源，用交易所价格推结算近似盲打 |

@0xvacola 用 24 小时 Dublin 采集给出另一组基差量级：

- 未做基差调整的 Binance 价格比 Chainlink 高约 **\$37–39（约 8 bp）**；
- 在 5 分钟窗口里与结算方向不一致的比例为 **17.63%**；在窗口内价格离开盘价 ≤\$25 的紧窗口里升到 **46.15%**（「离开盘价 ≤\$25」据帖文语境推断；紧窗口样本量未披露，46.15% 可能仅十余个窗口）；
- 做基差调整后，错误率降到 **1.80%**。

**口径冲突**：@Oliver_Asyou 报告的**中位**基差约 **0.4 bp** 与 @0xvacola 的约 **8 bp**（\$37–39，未说明是中位还是均值）相差约 **20 倍**；两帖的采样口径与样本期差异未说明，两组基差数字不要混用。8 bp 在 BTC 价格 4.5 万–5 万美元量级约合 \$36–40，与帖子量级一致；基差随 USDT/USD 偏离与场所价差变化，不是常数。

## 3. 尾盘 99¢ 限价与市价的对手方差异

@xmayeth 描述 Polymarket 5 分钟 BTC 最后一分钟的 99¢ 套利：价格已在开盘价正确一侧时，挂 99¢ 限价接提前离场卖单，持有到结算兑成 \$1。作者区分两类对手：

- **限价单**：对手多是不想等到结束的普通卖家，作者称每 226 笔赢只有 1 笔输；
- **市价买 99¢ 卖单**：对手多是自行定价的做市商，公平价往往 ≤99¢，作者称约 89 笔赢对 1 笔输，优势为零；
- **收盘后、结果公布前的缺口**：同样挂 99¢ 接单，作者称 4,560 个窗口只输 2 个。

这些胜率均为作者自述、未附原始成交；但「同一价格、限价与市价的对手不同」的机制与 [做市商逆向选择](maker-first-and-adverse-selection.md) 一致。

## 4. 数值验算（Check 0）

```python
# 1) 60 秒 TWAP 已锁定比例
for sec_left in (30, 20, 10, 5):
    print(sec_left, round((60 - sec_left) / 60, 3))  # 0.5 0.667 0.833 0.917

# 2) Brier 比值与基差量级
print(round(0.0119 / 0.0014, 2))                     # 8.5
for px in (45000, 50000):
    print(px, round(px * 8 / 10000, 1))              # 36.0 40.0 美元

# 3) 99¢ 合约的盈亏平衡胜率与期望（每份：赢 +0.01，输 -0.99；未计 taker 费与滑点）
q = 0.99
print("breakeven p =", q / (q + (1 - q)))            # 0.99（EV = p - q => p_be = q）
for wins, losses in ((226, 1), (89, 1)):
    p = wins / (wins + losses)
    ev = p * 0.01 - (1 - p) * 0.99
    print(wins, losses, round(p, 4), round(ev, 5))   # 226: 0.9956 +0.00559; 89: 0.9889 -0.00111
```

99¢ 买入的赔率极不对称：赚只赚 1¢，亏则亏 99¢，盈亏平衡胜率高达 **99%**；226:1 的胜率（99.56%）才有每份约 +0.56¢ 的薄期望，89:1（98.89%）略负，与作者「市价 edge = 0」的说法一致。以上 EV 未计手续费：按库内已登记口径（[预测市场全品类策略图谱](../02-strategies/market-microstructure/prediction-market-category-strategies-and-pricing.md)）$\text{fee}=C\times\text{feeRate}\times p(1-p)$、Maker 恒 0、BTC 短周期 feeRate 0.05，$p=0.99$ 时约 0.05¢/份，市价腿由 −0.11¢ 变为约 −0.16¢，限价腿（maker）仍约 +0.56¢。另 8.5 倍是 Brier 比值，按均方根概率误差只有约 2.9 倍。

## 5. 失效边界与风险

1. **样本窗口短**：Brier 分段来自单日实测，基差与错误率来自 24 小时采集；不同波动率、不同交易所价差 regime 下数值会漂移，不能把 17.63%/1.80% 当作长期常数。
2. **规则细节依赖二手转述**：2026-11-18 的切换来自 crypto.news 报道与 @0xvacola 帖文；5m/15m/4h 是否同日切换、Polymarket 官方结算文档细节未在卡内独立核对，交易前应查 Polymarket 官方规则与 Chainlink 数据流定义。
3. **基差来源与口径冲突**：Binance 以 USDT 计价、Chainlink 以 USD 计价；基差同时受稳定币偏离、场所价差与指数成分影响，8 bp 不是固定值。两帖基差口径未披露且相差约 20 倍（@Oliver_Asyou 0.4 bp 中位 vs @0xvacola 约 8 bp），以何者为准未解，交易前须用自采数据同时算中位与均值。
4. **99¢ 策略不可直接复制**：胜率、成交率、排队位置、资金锁定与收盘瞬间翻转风险都未披露；一旦方向反转，单笔亏损是盈利的 99 倍，尾部事件会吞掉大量小额盈利。
5. **「跟随率」与 Brier 都是统计口径**：不同中间价定义（mid vs microprice）、不同取样频率会改变结论；且帖子未附原始数据与代码。
6. **结算源延迟与数据订阅**：直连 Chainlink Data Streams 需要订阅与低延迟链路；延迟超过数百毫秒时，最后 20 秒的优势可能已经消失。

## 关联卡片

- [预测市场微结构与错价套利](prediction-markets.md)
- [Polymarket 套利实战：NegRisk 多结局荷兰账本、py-clob-client 下单签名陷阱与跨平台 / UMA 预言机风险](polymarket-arbitrage-negrisk-and-oracle-risk.md)
- [预测市场全品类策略图谱：跨市场定价公式、微观实证基准与证伪矩阵](../02-strategies/market-microstructure/prediction-market-category-strategies-and-pricing.md)
- [预测市场 CLOB 做市：三资产库存、A-S/Logit 改造与开源审计](../02-strategies/market-microstructure/prediction-market-clob-market-making.md)
- [Polymarket 实盘解剖：135 倍模拟盘幻觉](../07-postmortems-cases/case-polymarket-autopsy.md)
- [Maker-First 被动限价执行与逆向选择控制](maker-first-and-adverse-selection.md)
- [组合预测市场套利：边际多面体、Bregman 投影与 Polymarket 链上实证纠偏](combinatorial-prediction-market-arbitrage.md)
- [币安事件合约：对手方结构、AI 波浪纠偏框架与 0.8 赔率盈亏平衡](../02-strategies/crypto/binance-event-contracts-ai-elliott-wave-framework.md)
