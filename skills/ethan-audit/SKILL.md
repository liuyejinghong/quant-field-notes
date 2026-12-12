---
name: ethan-audit
description: Run a 6-layer pure-stdlib backtest overfitting audit when the user has exported trial-pool period returns, paired trade cycles, parameter grids, friction stress, or cross-domain transfer tables (for conceptual questions without data files, use ask-ethan). Trigger on "ethan-audit", "过拟合审计", "回测验真", "检查过拟合", or legacy alias "overfit-guard".
---

# Ethan Audit — 6 层回测防过拟合验真引擎

> **AI 时代的一人量化公共基础设施：一手溯源、挤干水分、先看清失效边界，永久开源。**
> **你的夏普是在第几次试错之后算出来的？** 用纯 Python 3.11+ 标准库对回测试验池、参数网格与跨资产表现跑 6 层独立统计验真——**不合成总分、不打星级、配置严格 fail-closed**，每项指标附原始文献出处与适用局限。

**最小可用输入**：不需要凑齐全部 5 张表就能跑。只要提供 `[inputs.period_returns]` 即可先跑 L1 / L2 / L4；未收集的 `[inputs.*]` 段直接省略，对应层级会诚实标为 `unavailable`，绝不伪造零值。

数学公式、峰度符号、方差下界、边界清洗与 14 篇原始文献见 [`references/formulas.md`](references/formulas.md)；配套方法论卡片见 [`../../kb/03-backtesting-validation/overfitting-six-layer-audit.md`](../../kb/03-backtesting-validation/overfitting-six-layer-audit.md)。

---

## 执行流程

### 1. 盘点输入数据与历史试错账本
- 确认 Python 3.11+ 可用（`python3 -c 'import tomllib'`，macOS 自带 3.9 需改用 Homebrew / venv Python）。
- 盘点用户已导出的表格：周期收益试验池（务必包含**全量试验池**而非只留赢家）、配对逐笔交易周期、1D/2D 参数网格、摩擦倍率压力表、未触碰跨资产迁移表。
- 主动询问或核查**累计历史试验次数**（`trial_count_scenarios`），防止只按最后一轮扫参低估数据窥探。
- **完成标准**：记录每个可用文件路径、收益口径（`log`/`simple`、`decimal`/`percent`）与累计试验场景。

### 2. 编写严格 Fail-Closed TOML/JSON 配置
- 复制 `<skill-dir>/examples/overfit-guard.toml`（`<skill-dir>` 为本 `SKILL.md` 所在目录），填入 `[project]`、已有 `[inputs.*]`、`[analysis]` 与 `[thresholds]`。
- 未采集的 `[inputs.*]` 整段删除，让对应层输出 `unavailable`。
- 有状态跨周期策略务必设置 `analysis.purge_bars > 0` 清洗 CSCV/PBO 的 IS/OOS 块边界；配对 Wilcoxon 检验设置高于最小变动精度噪声的 `analysis.noise_deadband`。
- 路径规则：`[inputs.*]` 内相对路径以**配置文件所在目录**为基准；CLI 输出参数（`--json` / `--markdown` / `--embed`）以当前工作目录为基准。
- **完成标准**：配置零未知键、零非法范围（脚本遇拼写错直接 fail-closed 报错）。

### 3. 运行验真 CLI 并保存双产物
```bash
python3 "<skill-dir>/scripts/overfit_guard.py" \
  --config path/to/overfit-guard.toml \
  --json out/overfit-audit.json \
  --markdown out/overfit-audit.md
```
- 在任意策略仓调用时，始终指向 `"<skill-dir>/scripts/overfit_guard.py"`，不要假设当前目录存在 `scripts/overfit_guard.py`。
- 可选 `--embed page.html [--embed-id overfit-guard-data]` 将结果安全写入已有 HTML 的 JSON `<script>` 块。内置 Markdown 报告默认中文；若用户使用英文，基于 JSON 输出精炼英文解读。
- **完成标准**：命令退出码为 `0`，JSON 与 Markdown 均已落盘。

### 4. 逐层独立解读并交付证据链
禁止把 6 层揉成单一总分，逐层核查：
- **L1（复利 vs 逐笔优势）**：核对 1x 加性优势是否与复利对数财富同向、复利放大倍数，以及死区配对 Wilcoxon 与配对 `t` 检验 p 值。
- **L2（发现/留出与滚动子周期）**：核对留出期是否跑赢基线、夏普留存比及子周期胜出广度。
- **L3（离群与周期刀切）**：核对 `exTop1`/`exTop3` 剔除极端暴利后是否仍为正，LOPO 确认非单一牛熊周期主导。
- **L4（多重检验 DSR / PBO / SPA）**：同时对照单轮 `N_eff` 与累计 `trial_count_scenarios` 下的 `dsr`（`V_emp`）与保守下界 `dsr_vfloor`（`max(V_emp, 1/(T-1))`）；核对边界清洗 CSCV `pbo`、`oos_loss_prob`、`degradation_slope`；核对 Hansen SPA `p_consistent`（`p_lower <= p_consistent <= p_upper`）与 HLZ `t_hac`。
- **L5（参数高原与悬崖）**：核对邻域 `prr`、`npr`、`max_cliff_drop_pct` 与 `on_grid_boundary`，区分平缓高原与孤立针尖。
- **L6（摩擦压力与跨领域测谎仪）**：核对 2x 摩擦留存与盈亏平衡倍率；核对未触碰目标域中位迁移比 `TR` 与 `lie_detector_alert`。
- **完成标准**：向用户交付三段式结论——(a) 6 层状态总览（标明哪些层为 `unavailable`），(b) **最致命的 1–2 个风险层**及其具体数据证据与 `definition_metadata` 局限，(c) **下一步动作**（若验真未通过、需要查逐笔亏单根因再改策略，按下方交接载荷转给 `ethan-diagnose`）。

---

## 输入表 Schema 速查

| 配置段 | 期望列 | 格式 |
| :--- | :--- | :--- |
| `[inputs.period_returns]` | 宽表：`period, baseline, trial_1, ...`（可选 `block`, `group`, `return_type`, `return_unit`；`period` 须严格递增且可排序）；长表：`period, variant, return` | `.csv`, `.json`, `.jsonl`, `.parquet`* |
| `[inputs.trade_cycles]` | 配对单表 `file`：`trade_id, baseline_ret, candidate_ret`（可选 `*_equity_col`, `return_unit`）；或双表 `baseline_file` + `candidate_file` | `.csv`, `.json`, `.jsonl`, `.parquet`* |
| `[inputs.param_grid]` | `param_cols = [...]`, `metric_col`（可选 `baseline_metric`, `candidate_params`） | `.csv`, `.json`, `.jsonl`, `.parquet`* |
| `[inputs.friction_stress]` | `multiplier`, `metric`（可选 `baseline_metric`, `extra_bps`, `label`） | `.csv`, `.json`, `.jsonl`, `.parquet`* |
| `[inputs.cross_domain_transfer]` | `domain`, `candidate_metric`（**必须显式提供 `untouched_col` 证明 OOS，缺列一律视作未知拒算**；可选 `baseline_metric`, `is_source`, `source_domain`） | `.csv`, `.json`, `.jsonl`, `.parquet`* |

`*` `.parquet` 按需延迟导入可选依赖 `pyarrow`；CSV / JSON / JSONL 100% 纯标准库。多变体试验池必须在 `[project].candidate` 显式指定候选名称（不再默认取首列）。

---

## 能力边界与套件交接

- **只读导出表，不运行策略回测器**：策略修改、未来函数防护、撮合顺序假设与资金费还原属于外部回测步骤，本工具不替代端到端回测执行。
- **全试验池决定 L4 诚实度**：只喂入精挑细选的幸存变体会系统性低估 PBO、虚高 DSR / SPA。
- **双向交接载荷**（遵循 [`ask-ethan`](../ask-ethan/SKILL.md) 最小 JSON 交接契约）：
  - **验真不通过，需先找亏单根因再改规则** → 转交 [`ethan-diagnose`](../ethan-diagnose/SKILL.md)，携带 `{run_id, strategy_version, dataset_hash, candidate, baseline, return_unit, time_basis, 告警层级, 闭环成交流水路径}`；
  - **排查回测失真/统计概念** → 咨询 [`ask-ethan`](../ask-ethan/SKILL.md)。
