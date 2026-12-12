# Changelog

## 0.3.1 - 2026-12-12

- **`L4.cscv_pbo` 样本外亏损率门禁**：修复“PBO 偏低（相对排序稳）但 `oos_loss_prob > 0.50`（样本外多数/全部跑输基线）时 `signal` 仍显示 `supports`”的问题；现在 `oos_loss_prob > 0.50` 自动附 `OOS_LOSS_PROB_ABOVE_HALF` 且禁止 `supports`（`>= 0.80` 判 `contradicts`，`(0.50, 0.80)` 判 `inconclusive`）。

## 0.3.0 - 2026-12-12

v2 证据契约、纯标准库性能跃升、统计方法校准与 Agent 低 Token 入口升级：

- **之前坏在哪 / 现在好在哪（v2 证据契约与血缘）**：
  - 之前 JSON 每次内嵌 ~7.6 KB 重复静态定义，且缺少跨工具血缘、留出集污染防护与三维状态区分；现在统一升级为 `schema_version = 2`（含 `provenance`、`handoff` 与 12 个正交三维状态 `signal`/`coverage`/`evidence` 原子 check），静态公式与文献外置至版本化 `references/metrics.json`，默认输出零冗余定义（仅 `--include-definitions` 时内嵌或写出 `definitions.json`），同时移除 `composite_score: null`、重复 `scoring_policy` 与冗余 `dsr_*_primary`。
  - 新增 `[provenance]` 可选段：声明 `holdout_status = "touched"` 时 L2 留出检查自动降级为 `descriptive` + `HOLDOUT_ALREADY_TOUCHED`（绝不给 `confirmatory`）；声明正整数 `trial_count` 时自动加入 L4 `cumulative_provenance` 场景并进入风险判定。
- **之前慢在哪 / 现在快在哪（纯 stdlib 等价优化）**：
  - 之前默认对绝对/超额两套相关矩阵做完整 Jacobi 谱分解、SPA 保存完整 $O(BM)$ 矩阵、CSCV 一次性展开全部组合且保存 $O(MK)$ 排名列表；现在默认 `--profile core` 聚焦超额主口径、无矩阵直接累计 PR（仅 `--profile extended` 运行 Jacobi 并输出 `converged`/`sweeps`/`max_offdiag`）、SPA 改为逐列流式 $O(B)$ 累计、CSCV 支持流式迭代 + `max_cscv_splits` 对称随机抽样预算保护与 $O(M)$ 统计。
  - 手写 Acklam 正态逆 CDF 替换为标准库 `statistics.NormalDist().inv_cdf()`；拆出独立 `report.py` 与 `v2_bundle.py`。
- **之前测得不准在哪 / 现在怎么校准（统计升级）**：
  - L4 新增复用 SPA 共享平稳块自助抽样的**联合经验零分布候选 maxT 校正**（`p_adj_candidate`），免疫正反镜像/负相关策略池的 $N_{\mathrm{eff}}=1$ 盲区，并附最小相关与负相关占比告警。
  - L4 新增 **Sharpe 影响函数 + $O(T)$ HAC 序列依赖稳健标准误/95% CI/p 值**（与原始非年化 PSR 并列展示，不篡改原公式）。
  - L4 撤掉 PR 作为唯一 DSR 主场景，改以 `pool_raw_M` 与声明累计试错为主（缺历史账本标 `observed_pool_only`，未达标触发 `CUMULATIVE_DSR_BELOW_THRESHOLD`）。
  - L5 新增按轴强制邻域覆盖与单轴悬崖独立告警；全面移除 Calmar / Profit Factor 的 `999.0` 哨兵值（改返回 `null` + 原因码），Lo (2002) 分母非正时标 `invalid_variance` 而不静默退回朴素年化。
- **Agent 统一 CLI 与三层产物**：
  - 新增 `inspect`（含 `unresolved` 锁与文件指纹）、零 TOML `run`（支持 `--out` 三层产物、`--brief`、`--profile`、`--validate-only`）、免重跑 `show` 与查公式 `explain`；保留旧 `overfit_guard.py --config ... --json ... --markdown ...` 100% 兼容。
  - `SKILL.md` 瘦身至 ~40 行操作协议，新增 `examples/minimal.toml` 与 `references/input-schema.md`。

## 0.2.0 - 2026-12-09

Statistical integrity and fail-closed hardening:

- **L2 explicit `split_period`**: no longer clamps an out-of-range explicit split date to `n - 2`; returns `unavailable` with requested date and side counts when either side has `< 2` observations.
- **L4 CSCV seam purging**: returns `status = "unavailable"` instead of silently skipping `purge_bars > 0` when any block has `<= 2 * purge_bars + 4` bars; records `requested_purge_bars_per_side`, `applied_purge_bars_per_side`, and `min_block_len`.
- **L4 DSR scenarios**: fail-closed rejects `analysis.trial_count_scenarios` keys colliding with built-in names (`n_eff_pr`, `n_eff_entropy`, `pool_raw_M`).
- **L5 parameter grid**: requires an exact match for explicitly configured `candidate_params` instead of silently substituting the nearest Euclidean grid point.
- **L6 friction stress & cross-domain transfer**: requires an actual `~1x` baseline row before computing 2x retention; removes silent `rows[0]` source fallback so source and untouched target domains stay strictly verified and disjoint; stops defaulting missing/blank explicit `untouched_col` values to `True`.
- **L1/L3 ruin handling & duplicate identity guards**: stops clamping `<= -100%` equity wipeouts to `-0.999999` (marks log-wealth/exTopK unavailable with `ruin_detected = true`); rejects duplicate `period`, `(period, variant)`, `trade_id`, and `domain` rows across wide/long/paired/split loaders.
- Clarified `<skill-dir>/scripts/overfit_guard.py`, path-resolution conventions, Antigravity installation, and companion `trade-autopsy` link in `SKILL.md` and `README.md`.

## 0.1.0 - 2026-11-30

First public release.

- Pure Python 3.11+ standard-library core (CSV/JSON/JSONL native; optional lazy `pyarrow.parquet` loader).
- Fail-closed TOML/JSON configuration validation rejecting unknown keys, invalid types, and out-of-range parameters.
- Six independent overfitting diagnostic layers (no composite score).
