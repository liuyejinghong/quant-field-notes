# Ethan Audit

> **AI 时代的一人量化公共基础设施：一手溯源、挤干水分、先看清失效边界，永久开源。**
> [Quant Field Notes](../../README.md) `ethan-*` 量化套件组件（原 `overfit-guard`）：纯 Python 3.11+ 标准库 6 层回测防过拟合验真引擎。

给量化策略回测与多轮参数优化做一次 6 层过拟合体检。输入试验池收益矩阵、逐笔交易周期、参数网格、交易摩擦扰动与未触碰跨资产迁移表，一次性算出复利放大偏差、发现/留出期一致性、极端离群与周期刀切、有效独立试验数（$N_{\text{eff}}$）、非年化 PSR/DSR、边界清洗 CSCV/PBO、Politis–Romano 平稳块自助法、Hansen SPA 检验、参数高原悬崖检测与跨领域零重调“测谎仪”。

工具不输出单一总分或星级排名；每个指标都附带原始文献出处、阈值来源与适用局限，方便人按风险维度独立裁决。配套方法论卡片见 [6 层反过拟合统计审计框架](../../kb/03-backtesting-validation/overfitting-six-layer-audit.md)。

可直接以命令行运行，也可通过本仓 Skill 挂接让 Agent 自动写配置、执行审计并逐层解读。与同套件的 [**`ethan-diagnose`**](../ethan-diagnose/README.md) 组成闭环：改策略前先用 `ethan-diagnose` 诊断亏损死因，改策略后再用 `ethan-audit` 审查优化试验池的过拟合风险。

## 六层检测架构

| 层级 | 检验内容 | 核心指标 |
| --- | --- | --- |
| **L1 复利与逐笔优势** | 区分复利路径放大幻觉与真实逐笔超额 | 对数财富增量、1x 加性增量、复利放大倍数、死区配对 Wilcoxon & 配对 $t$ 检验 |
| **L2 发现/留出与子周期** | 检验时间切分留存与跨阶段广度 | 发现期 vs 留出期 $\Delta\log$、留出夏普留存比、滚动子周期胜率 |
| **L3 离群与周期刀切** | 排查少数暴利交易或单一牛熊年份主导 | `exTop1/3/5` 剔除后剩余收益、LOPO（留一周期法）与最大单周期占比 |
| **L4 多重检验** | 修正试验池规模、相关性与非正态尾分布 | Jacobi 谱参与比/谱熵 $N_{\text{eff}}$、Lo (2002) 夏普、PSR/DSR（含 $V_{\text{floor}}$）、边界清洗 CSCV/PBO、平稳块自助法、Hansen SPA（$p_l \le p_c \le p_u$）与 White RC |
| **L5 参数高原与悬崖** | 识别孤立优化尖峰与网格边界贴边 | 1D/2D 邻域留存比 PRR、邻域达标率 NPR、最大悬崖跌幅、单轴敏感度 |
| **L6 摩擦压力与跨领域迁移** | 验证微观成本韧性与零重调跨资产泛化 | 2x 摩擦留存比、线性插值盈亏平衡倍率/基点、未触碰目标域中位迁移比 TR 与测谎仪警报 |

## 输出示例（可一键复现）

下面是对内置合成数据集（运行 `python3 examples/generate_demo_data.py` 生成：20 个候选变体、600 个日频周期、5×5 参数网格与 3 个未触碰跨资产测试域）执行 `overfit-guard.toml` 的**真实原样输出节选**：

```markdown
| 层级 | 维度 | 状态 | 核心观测 |
| --- | --- | --- | --- |
| L1 复利与逐笔优势 | `layer1_compounding_edge` | 正常 (clear) | Δlog=+0.5067, 1xΔ=+51.23%, 放大=1.82x, Wilcoxon p=0.0000 |
| L2 发现/留出与子周期 | `layer2_temporal_consistency` | 正常 (clear) | 发现/留出 Δlog=+0.531/+0.147，子周期胜出 8/8 (100.0%) |
| L3 离群与周期刀切 | `layer3_outlier_jackknife` | 正常 (clear) | exTop3=正，exTop5=正；LOPO 3/3 正（最大单期 44.5%） |
| L4 多重检验 (DSR/PBO/SPA) | `layer4_multiple_testing` | 正常 (clear) | DSR(exc,V_fl)=0.982，PBO=0.0%，SPA p_c=0.0005，t_HAC=6.20 |
| L5 参数高原与悬崖 | `layer5_parameter_plateau` | 正常 (clear) | PRR=0.96，NPR=100%，最大跌幅=4.5%，悬崖=False |
| L6 摩擦压力与跨领域迁移 | `layer6_friction_and_transfer` | 正常 (clear) | 2x摩擦留存=77.0%；跨领域中位TR=0.72（测谎警报=False） |
```

每次运行输出两份结果：JSON 包含全部统计量、场景表、`definitions` 和带文献链接的 `definition_metadata`；Markdown 是一页中文摘要。

## 安装

需要 Python 3.11+（`tomllib`），**核心零第三方依赖**。原生支持 `.csv`、`.json`、`.jsonl`；若输入 `.parquet` 文件，会按需延迟导入可选依赖 `pyarrow`（未安装时给出明确提示，不影响标准库路径）。

本工具已作为单一事实来源内置于 `quant-field-notes` 仓库，请按仓库根 [README.md](../../README.md) 一键克隆并软链全套 `ethan-*` Skill（勿再单独克隆旧仓库，以免产生重复 Skill）。

挂接完成后，向 Agent 提供导出的试验池/参数网格/收益表路径，直接说：“用 `ethan-audit` 审计这批回测试验池的过拟合风险。”

> 为保持 CLI 脚本与既有配置/测试向后兼容，脚本文件名 `scripts/overfit_guard.py` 与示例配置名 `examples/overfit-guard.toml` 保持不变。

## 快速试跑与使用

```bash
# 直接在 quant-field-notes 仓库内运行内置 5 表合成演示（零外部数据）
cd skills/ethan-audit
python3 scripts/overfit_guard.py \
  --config examples/overfit-guard.toml \
  --json /tmp/demo-audit.json \
  --markdown /tmp/demo-audit.md

# 若需重新生成内置示例数据（seed=42）
python3 examples/generate_demo_data.py
```

在其它策略仓库调用时，把路径换成 `python3 <skill-dir>/scripts/overfit_guard.py --config path/to/your-config.toml`。

- 只写 `--json` 或 `--markdown` 中的一个也可以；都不写时，严格 RFC 8259 JSON 输出到终端。
- `[inputs.*]` 内的相对数据路径以**配置文件所在目录**为基准，`--json` / `--markdown` / `--embed` 以当前工作目录为基准。
- `--embed page.html` 把结果安全写进已有 HTML 页面里的 `<script type="application/json" id="overfit-guard-data">` 块（`--embed-id` 可改 id），不生成页面。
- 配置与加载严格 **fail-closed（v0.2.0 加固）**：未知键名、类型错误、奇数 `cscv_blocks`、覆盖内置 DSR 场景名（`n_eff_pr`/`n_eff_entropy`/`pool_raw_M`）及重复身份行（`period`/`(period,variant)`/`trade_id`/`domain`）均直接报错；显式 `split_period` / `candidate_params` 未命中、短块无法完成 `purge_bars` 清洗、缺 `1x` 摩擦基线、未命中源域或显式 `untouched_col` 缺值均返回 `unavailable` 而不静默回退；交易权益归零（`<= -100%`）不再钳位虚构复利（L1/L3 标 `ruin_detected=true`）。

## 配置

复制 [`examples/overfit-guard.toml`](examples/overfit-guard.toml) 再修改。主要配置段：

| 配置段 | 内容 |
| --- | --- |
| `[project]` | 项目名、目标候选名 `candidate`、基线名 `baseline` |
| `[inputs.period_returns]` | 周期收益矩阵（支持宽表/长表、`log`/`simple`、可选 `block_col`/`group_col`） |
| `[inputs.trade_cycles]` | 逐笔交易周期表（配对单表，或 `baseline_file` + `candidate_file` 双表） |
| `[inputs.param_grid]` | 1D/2D+ 参数网格表、参数列、目标指标列、基线门槛与候选坐标 |
| `[inputs.friction_stress]` | 交易摩擦倍率压力表（`multiplier`、`metric`、可选 `extra_bps`） |
| `[inputs.cross_domain_transfer]` | 未触碰跨资产/跨领域迁移表（`domain`、`candidate_metric`、源域标记） |
| `[analysis]` | 年化周期数 `periods_per_year`、死区 `noise_deadband`、发现/留出切分、`cscv_blocks`、`purge_bars`、自助抽样数与累计历史试验场景 `trial_count_scenarios` |
| `[thresholds]` | 各层参考提示阈值（均透明可配，不合成总分） |

所有 `[inputs.*]` 均可按实际数据按需启用；未提供的层在报告中标为 `unavailable`，不伪造零值。

## 数学口径与文献

完整公式、实现防护（原始皮尔逊峰度 `(γ4-1)/4` 符号检查、同频非年化不变性、$V_{\text{floor}} = \max(V_{\text{emp}}, 1/(T-1))$ 保守下界、有状态策略边界清洗 `purge_bars`、Hansen SPA 一致重中心化序关系 $p_l \le p_c \le p_u$）及 14 篇原始文献链接见 [`references/formulas.md`](references/formulas.md)。

## 测试

```bash
python3 -m unittest discover -s tests
```

## 许可证

与根仓库 [LICENSE](../../LICENSE) 一致：代码与示例（`scripts/`、`tests/`、`examples/`）采用 **MIT License**；Markdown 文档（`SKILL.md`、`README.md`、`references/`）采用 **CC BY 4.0**。
