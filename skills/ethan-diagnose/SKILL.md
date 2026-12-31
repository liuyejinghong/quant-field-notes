---
name: ethan-diagnose
description: Run pure-stdlib trade loss forensics when the user has a closed-trade ledger (backtest or live CSV/JSON/JSONL/Parquet) to diagnose losing months, execution shortfall, friction bleed, or stop/entry failures before changing strategy rules (for conceptual questions without ledgers, use ask-ethan). Trigger on "ethan-diagnose", "亏损诊断", "亏损归因", "实盘复盘", "实盘复盘找死因", or legacy alias "trade-autopsy".
---

# Ethan Diagnose (v0.3)

纯 Python 3.11+ 标准库闭环交易亏损归因引擎（不运行状态机回测器，不合成单一总分，严格 fail-closed）。

## 1. 数据接入与执行

- **未知口径先探查**（绝不猜测收益单位、收益基准、费用正负号、K 线开闭口径或时间戳精度）：
  `python3 "<skill-dir>/scripts/trade_autopsy.py" inspect --trades FILE [--bars-fine F] [--bars-anchor A] [--ref R] [--features X] --draft out/draft.json`
  仅向用户确认 `required_answers`；`unresolved` 非空的草稿禁止执行。
- **已知标准口径零 TOML 直跑**：
  `python3 "<skill-dir>/scripts/trade_autopsy.py" run --trades FILE --schema closed-trades-v1 --return-unit decimal --return-basis net --timestamp-format iso8601-aware --out out/run --brief`
- **配置文件或已确认草稿执行**：
  `python3 "<skill-dir>/scripts/trade_autopsy.py" run --config CFG --out out/run --brief`（或 `--draft out/draft.json`；保留旧 `--config CFG --json J --markdown M` 兼容）。

4. 在线可加 `--online`，不足 150 笔跳过 M6。默认 30 笔，配置可设 `analysis.meta_online_min_samples`。
5. 用 `inputs.trades.metadata_cols` 映射 `target_qty`、`qty_step`、`liquidity`（maker/taker）和 `be_swept`。参考账本同样映射角色，费用与资金费须声明单位及正负。
6. M1 细账列出首个极值柱收盘耗秒、净名义收益/MFE、全分位。启用 `analysis.derived_features.enabled` 按入场前趋势分窗。右尾税仅比较触及首盈、有保本扫出标记、同 ID 同入场的原规则参考单。

## 2. 按需下钻与指标溯源

- 优先只读 `--brief`（`out/run/brief.json`），按三维正交状态逐项解读：`signal`（`supports|contradicts|inconclusive|null`）、`coverage`（`full|partial|unavailable`）、`evidence`（`none|descriptive|exploratory|confirmatory`）。
- 免重跑查看细账：`python3 "<skill-dir>/scripts/trade_autopsy.py" show out/run --check M6 [--feature NAME] [--exceptions]`
- 查询公式/文献/局限：`python3 "<skill-dir>/scripts/trade_autopsy.py" explain M6.meta_labeling`（默认报告不内嵌定义，需离线移交时加 `--include-definitions`）。
- 退出码：`0` 正常完成，`2` 配置/输入/口径错误，`3` 未确认草稿或严格前提未满足，`4` 运行时错误。

## 3. 解读红线与套件交接

- **禁止**合成总分/星级，**禁止**将描述性观察写成策略指令或冷静期否决，**禁止**把漏单机会成本混入实盘损益。
- 按 `handoff.json` 路由：
  - `blocked`：优先修复数据卫生、会计守恒或实盘执行落差；
  - `needs_data`：补齐缺失 K 线/参考账本/带时间戳特征；
  - `needs_external_backtest`：将可证伪假设交给外部状态机回测，导出试验池后转 [`ethan-audit`](../ethan-audit/SKILL.md) 验真；
  - 概念/微结构疑问转 [`ask-ethan`](../ask-ethan/SKILL.md)。

## 4. 按需参考（仅需要时读取）

- [`examples/minimal.toml`](examples/minimal.toml) / [`examples/live-autopsy.toml`](examples/live-autopsy.toml) — 最小与实盘配置模板
- [`references/input-schema.md`](references/input-schema.md) — 列映射与 `[provenance]` 口径
- [`references/formulas.md`](references/formulas.md) / [`references/metrics.json`](references/metrics.json) — 数学公式与版本化指标目录
