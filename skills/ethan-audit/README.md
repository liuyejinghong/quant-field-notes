# Ethan Audit (v0.3.0)

> **AI 时代的一人量化公共基础设施：一手溯源、挤干水分、先看清失效边界，永久免费开放。**
> [Quant Field Notes](../../README.md) `ethan-*` 量化套件组件（原 `overfit-guard`）：纯 Python 3.11+ 标准库 6 层回测防过拟合验真引擎。

给量化策略回测与多轮参数优化做一次 6 层过拟合体检：复利放大偏差、发现/留出期一致性、极端离群与周期刀切、有效独立试验数与相关结构、非年化 PSR/DSR（含累计试错）、Sharpe 影响函数 + $O(T)$ HAC 稳健推断、边界清洗 CSCV/PBO、Politis–Romano 平稳块自助法、$O(B)$ 流式 Hansen SPA & 联合 maxT 候选选择校正、按轴强制覆盖参数高原悬崖检测，以及交易摩擦与未触碰跨领域零重调“测谎仪”。

工具不输出单一总分或星级排名；输出遵循 **v2 证据契约**（正交三维状态 `signal` / `coverage` / `evidence` + 稳定 `reason_codes` + `provenance` + `handoff`），静态公式与文献统一归档于 [`references/metrics.json`](references/metrics.json) 并支持 `explain` 按需查询。

## 六层检测与原子证据节点

| 层级 | 核心校验 | v2 原子 Check ID |
| --- | --- | --- |
| **L1 复利与逐笔优势** | 复利对数增量 vs 1x 加性增量、复利放大倍数、死区配对 Wilcoxon & 配对 $t$ | `L1.compounding_edge` |
| **L2 发现/留出与子周期** | 发现/留出切分（`holdout_status="touched"` 强制降级 `descriptive`）、滚动子周期胜率 | `L2.era_split`, `L2.rolling_subperiods` |
| **L3 离群与周期刀切** | `exTopK` 极端剔除、$O(P)$ 留一周期法（LOPO）与最大单周期占比 | `L3.outlier_jackknife` |
| **L4 多重检验** | `pool_raw_M` & 累计试错 DSR（含 $V_{\text{floor}}$）、Sharpe 影响函数 $O(T)$ HAC、预算保护 CSCV/PBO、$O(B)$ 流式 Hansen SPA & White RC、联合经验零分布候选 maxT（免疫镜像池 $N_{\text{eff}}=1$ 盲区） | `L4.dsr`, `L4.cscv_pbo`, `L4.spa`, `L4.maxt_joint`, `L4.sr_hac` |
| **L5 参数高原与悬崖** | 邻域留存比 PRR、邻域达标率 NPR、按轴强制邻域补齐与单轴悬崖独立告警 | `L5.parameter_plateau` |
| **L6 摩擦与跨领域迁移** | 2x 精确摩擦留存与盈亏平衡倍率、已验证未触碰目标域中位迁移比 TR | `L6.friction_stress`, `L6.cross_domain_transfer` |

## 快速上手（Agent / CLI 统一入口）

```bash
cd skills/ethan-audit

# 1. 未知口径先探查（生成带 unresolved 锁的草稿，绝不猜填经济语义）
python3 scripts/overfit_guard.py inspect \
  --returns examples/data/period_returns.csv \
  --draft /tmp/audit.draft.json

# 2. 已知口径零 TOML 直跑，输出三层产物并打印紧凑 brief.json
python3 scripts/overfit_guard.py run \
  --returns examples/data/period_returns.csv \
  --schema wide-returns-v1 \
  --candidate trial_07 --baseline baseline --trials-prefix trial_ \
  --return-type log --return-unit decimal --periods-per-year 252 \
  --out /tmp/demo-run --brief

# 3. 使用完整 5 表配置文件跑三层产物（也 100% 兼容旧 `--config --json --markdown` 直调）
python3 scripts/overfit_guard.py run \
  --config examples/overfit-guard.toml \
  --out /tmp/demo-full --brief

# 4. 免重跑下钻细账与查询公式文献
python3 scripts/overfit_guard.py show /tmp/demo-full --check L4
python3 scripts/overfit_guard.py show /tmp/demo-full --exceptions --limit 10
python3 scripts/overfit_guard.py explain L4.maxt_joint
```

- **三层产物目录（`--out DIR`）**：
  - 第 1 层：`brief.json`（紧凑列式决策摘要，按错误码分组不丢异常）
  - 第 2 层：`report.json`（v2 紧凑标准报告）、`report.md`、`handoff.json`、`provenance.json`、`resolved-config.json`
  - 第 3 层：`details/L1.json` .. `details/L6.json`（完整逐试验排名、逐窗口与原始行明细）；传入 `--include-definitions` 时额外导出 `definitions.json`
- **计算配置档**：默认 `--profile core`（超额主口径 + 无 Jacobi 快速 PR）；传入 `--profile extended` 追加绝对收益灵敏度与 Jacobi 谱熵/Top-5 特征值（含 `converged` / `sweeps` / `max_offdiag`）。
- **最小配置与 Schema 文档**：见 [`examples/minimal.toml`](examples/minimal.toml)（13 行）、完整 5 表示例 [`examples/overfit-guard.toml`](examples/overfit-guard.toml)、[`references/input-schema.md`](references/input-schema.md) 与 [`references/formulas.md`](references/formulas.md)。

## 测试

```bash
python3 -m unittest discover -s tests -v
```

## 许可证

与根仓库 [LICENSE](../../LICENSE) 一致：代码与示例（`scripts/`、`tests/`、`examples/`）采用 **MIT + NO CLAUDE License (MITNC-1.0)**；Markdown 与指标目录文档（`SKILL.md`、`README.md`、`references/`）采用 **CC BY 4.0**。
