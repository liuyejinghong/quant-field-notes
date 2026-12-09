---
id: case-falsification-log
title: "案例拆解：raphaelbgr/falsification-log（假设证伪日志与执行现实主义）"
domain: 07-postmortems-cases
subdomain: postmortem
kind: case-study
markets: [crypto-spot, crypto-perp, prediction-markets]
tags: [falsification, kill-filter, execution-realism, postmortem, microstructure]
evidence: empirical
sources:
  - "raphaelbgr/falsification-log (https://github.com/raphaelbgr/falsification-log)"
updated: 2026-12-10
summary: "以“主动证伪而非寻找证据”为核心的量化研究纪律：通过 12 项杀伤测试与 8 步否决清单在投入开发前快速枪毙脆弱假设，并警惕 K 线采样频率与真实轮询执行脱节。"
---

# 案例拆解：raphaelbgr/falsification-log（假设证伪日志与执行现实主义）

> **核心判断**：量化研究的核心产出往往不是“发现 1 个有效策略”，而是**低成本、不可逆地证伪 99 个看似诱人的假信号**，并把证伪边界封箱记录下来，防止半年后重蹈覆辙。

---

## 1. 核心机制：假设杀伤滤网（Hypothesis Kill Filter）

面对一个新交易想法（来自论文、社区帖子或盘感），在写完整回测之前先过两道硬筛：
1. **8 步快速否决清单（Discard Checklist）**：检查是否存在清晰的对手方与经济机制、是否依赖未复权/幸存者数据、成本翻倍后是否必然归零、容量是否远低于目标资金、是否依赖无法实现的盘口成交假设。
2. **12 项证伪测试（Kill Tests）**：为每项测试事前设定明确的 `FAIL` 阈值（如执行现实主义、样本外坍塌、单笔离群依赖、费用敏感度、时间错位），触发任意核心硬否决项即立刻归档为 `DEAD`，停止投入算力。

---

## 2. 经典反面教训：K 线定价 vs 轮询执行的模型崩塌

案例中一个高频剥头皮策略在实盘 66 笔真实成交后出现账本级亏损，核心根因属于**事前本可测量的执行模型失败**：
- 回测按 1 分钟 K 线价格假设成交；
- 实盘则是每 30 秒轮询一次，而高波动资产在单根 1 分钟 K 线内部就已经发生剧烈闪崩，导致真实成交价远劣于 K 线采样价。
- **教训**：当策略的持仓周期或止损宽度接近 K 线颗粒度时，OHLCV K 线回测完全不可信，必须下沉到逐笔成交（tick/aggTrades）或盘口微结构回放。

---

## 3. 工程化落地建议

- **建立“证伪封箱清单”**：每次证伪一个方向，记录标的、时间窗、核心证伪指标与失效原因；未来再有人提出类似点子时，先查封箱清单，除非底层市场结构发生根本变化，否则严禁重测。
- **先测反面，再测正面**：写完假设后，优先设计最容易把它证伪的测试（例如 2× 摩擦 + 跳空穿价 + 未触碰标的盲测），能活下来再做精细优化。

---

## 关联卡片

- [回测引擎真实度 6 大失真陷阱](../03-backtesting-validation/backtest-engine-realism-pitfalls.md)
- [6 层反过拟合统计审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)
- [案例拆解：clee12111/polymarket-autopsy](case-polymarket-autopsy.md)
- [独立挑刺审查清单](../08-agent-workflows/hostile-quant-review-checklist.md)
