---
id: bt-trade-loss-forensics
title: "改策略前的交易亏损病因体检框架（Trade Autopsy）"
domain: 03-backtesting-validation
subdomain: forensics
kind: checklist
markets: [multi-asset, crypto-perp, equities, futures]
tags: [forensics, mae, mfe, edge-ratio, implementation-shortfall, runs-test, meta-labeling]
evidence: peer-reviewed
sources:
  - "Perold (1988), The Implementation Shortfall: Paper versus Reality, JPM"
  - "John Sweeney (1985/1996), Maximum Adverse Excursion (MAE/MFE)"
  - "Curtis Faith (2007), Way of the Turtle (Edge Ratio)"
  - "López de Prado (2018), Advances in Financial Machine Learning (Purged K-Fold & Meta-Labeling)"
  - "Companion open-source CLI & skill: https://github.com/liuyejinghong/trade-autopsy"
updated: 2026-12-12
summary: "实盘或回测出现亏损时，切忌凭直觉盲目改止损或加过滤；应先通过执行缺口对账、MAE/MFE 死因分型、入场优势比、插针审计、连亏聚簇与因果元标签定位真正病因。"
---

# 改策略前的交易亏损病因体检框架（Trade Autopsy）

> **核心判断**：动任何一行策略规则之前，先做量化尸检。把“执行滑点/漏单问题”、“入场没优势问题”、“止损过紧被插针扫损问题”和“持仓过山车回吐问题”彻底拆开，避免用错药把原本赚钱的右尾砍死。

---

## 七大诊断模块（先定病因，再谈改动）

| 模块 | 回答的核心问题 | 关键指标与方法 |
| :--- | :--- | :--- |
| **M0 执行缺口与实盘对账** | 亏在策略本身，还是亏在实盘与回测的偏差？ | 1-to-1 匹配实盘与基准回测成交（Perold Implementation Shortfall），拆出等权收益 vs 名义加权收益（Sizing Drag）、费率/资金费占比与漏单机会成本。 |
| **M1 MAE / MFE 亏损分型** | 亏单是“一进就错”还是“先赚后吐”？ | 需提供细粒度 K 线（`ohlcv_fine`）或预计算 `mae`/`mfe` 列；按顺序把亏损分为 4 桶：`post_tp_friction`（触及止盈后被摩擦反杀）、`wick_sweep_stop`（锚定 K 线插针收回）、`instant_adverse`（低 MFE 瞬间不利）、`micro_profit_reversal`（微盈回吐）。 |
| **M2 入场优势比（Edge Ratio）** | 入场信号本身到底有没有正向预测力？ | 计算入场后 $N$ 根 K 线内平均 MFE / 平均 MAE（按波动率 ATR 归一化）；若各窗口均 $\le 1.0$，说明入场本身无边际，改出场救不了。 |
| **M3 盘中插针与平仓后追踪** | 止损是不是经常被瞬间插针扫掉后行情立刻反转？ | 追踪触发止损后多窗口（默认 `1h / 4h / 12h`，可配置）的价格回归比例，以及若改用收盘确认在真破位时会多亏多少（切忌只看“躲过假破位”，忘了“真破位放大亏损”）。 |
| **M4 连亏聚簇检验** | 连续亏损是正常随机波动，还是特定市场体制下的聚集失效？ | 对按时间排序的盈亏序列做 Wald-Wolfowitz 游程检验（多域默认分域检验，不跨标的拼接），判断亏损是否显著聚簇。 |
| **M5 反手双杀矩阵** | 策略是不是在震荡市被反复多空打脸？ | 统计平仓后立即反手开仓的连续双亏频率与损耗占比，区分是全部规则问题还是少数规则在特定状态下的反手问题。 |
| **M6 因果元标签特征初筛** | 有没有严格零前视的盘前特征能预测哪些单子该缩仓？ | 在 Purged K-Fold 交叉验证下评估盘前特征对盈亏的区分度（AUC + 95% Hanley-McNeil 置信区间）；将其定位为**研究线索生成器**——AUC 接近 0.50 说明单特征线性/单调区分弱，但不能单独证伪非线性交互，须结合样本量与置信区间综合判断。 |

---

## 常见误诊与失效边界

1. **把“高胜率 + 少数大亏”误当成止损太宽**：收紧硬止损往往会在插针中提前扫掉大量本该翻盈的大趋势单，实证中常常导致长期复利暴跌。
2. **只看亏损单的盘后反弹**：统计止损后价格收回比例时，必须同时计算“真破位继续单边暴跌”时的额外损失，二者期望相加才是净效应。
3. **先治执行摩擦，再动信号逻辑**：若 M0 暴露执行滑点与 Taker 费吃掉了大半毛利，优化挂单执行（如 Maker-First）的降摩擦收益通常比盲调信号参数更稳健。
4. **覆盖率与对账边界**：若细粒度行情缺失导致 MAE/MFE 零覆盖，或实盘与参考回测双向覆盖率极低，模块必须输出 `unavailable` / `warning` 而非伪 `clear`；诊断引擎只定位线索、不替代状态机回测与 [6 层反过拟合审计](overfitting-six-layer-audit.md)。

---

## 可执行配套工具与关联卡片

- **可执行开源工具**：[ethan-diagnose（原 trade-autopsy）](https://github.com/liuyejinghong/quant-field-notes/tree/main/skills/ethan-diagnose)（已内嵌本仓 `skills/ethan-diagnose/SKILL.md`，纯 Python 标准库 CLI 与 Agent Skill，直接输出结构化 JSON 与诊断报告）。
- 关联卡片：[6 层反过拟合统计审计框架](overfitting-six-layer-audit.md) · [回测引擎真实度 6 大失真陷阱](backtest-engine-realism-pitfalls.md) · [外汇自动化系统 7 个月实盘尸检](../07-postmortems-cases/case-forex-postmortem.md) · [信号事后复盘与交易日志纪律](../08-agent-workflows/signal-postmortem-and-journal.md)
