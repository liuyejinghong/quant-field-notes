# Ethan Diagnose (v0.3.0)

> **AI 时代的一人量化公共基础设施：一手溯源、挤干水分、先看清失效边界，永久免费开放。**
> [Quant Field Notes](../../README.md) `ethan-*` 量化套件组件（原 `trade-autopsy`）：纯 Python 3.11+ 标准库回测与实盘交易亏损诊断引擎。

面向**回测亏损体检**与**实盘亏损复盘**双高频场景的纯标准库量化亏损归因引擎。采用统一 **`schema_version = 2` 三维证据契约**（`signal` / `coverage` / `evidence`）、可重放血缘（`provenance`）、跨工具交接（`handoff`）与三层产物（`brief.json` / `report.json` / `details/*.json`）：

- **M0 数据卫生、交易经济学与参考对账**：`missing_policy` 防误删空白行、禁别名覆盖内置/结果列、逐笔毛净费资金守恒校验、等权 vs 名义加权拖累，以及 Perold (1988) 一对一精确 MCMF 对账与 `matched_net_return_gap` 四分量拆解（`entry_price_gap` / `exit_price_gap` / `explicit_cost_gap` / `residual_gap`）。
- **M1–M5 价格路径与序列归因**：John Sweeney MAE/MFE 分型、Curtis Faith E-Ratio、盘中插针与多视野离场走势审计、小样本精确组合 Wald-Wolfowitz 游程检验 + 多域 Holm 校正 + 时间块 95% CI 条件效应（M4），以及区分事件对亏损与去重独立交易亏损的反手双杀归因（M5）。
- **M6 防泄露元标签三层证据**：严格纳秒因果门禁、从 `max(test_exit_ns)` 之后起算的 Purged & Embargoed K-Fold、基准 logit 缓存加速 MDA、训练集 OOF 冻结 Walk-Forward `q20`、重叠持仓事件簇时间块 CI 与 Holm-Bonferroni 校正，区分 `descriptive` / `exploratory` / `confirmatory` 三级证据。
- **M7 最差周期与因果状态切片**：支持 `period_basis = "entry" | "exit"`、按未舍入值排序、多域分域周期明细，以及严格前缀不变的 `expanding_asof` 因果波动率分桶。

## 安装与依赖

需要 Python 3.11+（`tomllib`），**核心零第三方依赖**。原生支持 `.csv`、`.json`、`.jsonl`；输入 `.parquet` 时按需延迟导入可选依赖 `pyarrow`。

## 快速上手

```bash
cd skills/ethan-diagnose

# 1. 探查未知账本口径（生成带 unresolved 锁的草稿，绝不猜测单位/正负号/时间戳）
python3 scripts/trade_autopsy.py inspect --trades examples/data/trades.csv --draft /tmp/draft.json

# 2. 零 TOML 严格直跑（标准 closed-trades-v1 表头）
python3 scripts/trade_autopsy.py run \
  --trades examples/data/trades.csv --schema closed-trades-v1 \
  --return-unit decimal --return-basis net --timestamp-format iso8601-aware \
  --out /tmp/diagnose-zero --brief

# 3. 完整回测演示（三层产物 + 紧凑摘要）
python3 scripts/trade_autopsy.py run --config examples/trade-autopsy.toml --out /tmp/diagnose-demo --brief

# 4. 实盘配对演示（M0 卫生/经济学/对账 + M7 因果状态切片）
python3 scripts/trade_autopsy.py run --config examples/live-autopsy.toml --out /tmp/diagnose-live --brief

# 5. 免重跑下钻细账 & 查询指标公式/文献/局限
python3 scripts/trade_autopsy.py show /tmp/diagnose-demo --check M6 --feature noise_feature
python3 scripts/trade_autopsy.py explain M6.meta_labeling

# 6. 旧直调命令 100% 兼容
python3 scripts/trade_autopsy.py --config examples/trade-autopsy.toml --json /tmp/a.json --markdown /tmp/a.md
```

## 文档与测试

- 操作协议：[`SKILL.md`](SKILL.md)
- 输入 Schema：[`references/input-schema.md`](references/input-schema.md)
- 数学公式与指标目录：[`references/formulas.md`](references/formulas.md) / [`references/metrics.json`](references/metrics.json)
- 最小配置示例：[`examples/minimal.toml`](examples/minimal.toml) / [`examples/live-autopsy.toml`](examples/live-autopsy.toml)

```bash
python3 -m unittest discover -s tests -v
```

## 许可证

与根仓库 [LICENSE](../../LICENSE) 一致：代码与示例（`scripts/`、`tests/`、`examples/`）采用 **MIT + NO CLAUDE License (MITNC-1.0)**；Markdown 文档（`SKILL.md`、`README.md`、`references/`）采用 **CC BY 4.0**。
