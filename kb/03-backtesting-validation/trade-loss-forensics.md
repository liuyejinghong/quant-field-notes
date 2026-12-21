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
  - "Perold (1988), The Implementation Shortfall: Paper versus Reality, Journal of Portfolio Management 14(3):4–9, https://doi.org/10.3905/jpm.1988.409150"
  - "John Sweeney (1985/1996), Maximum Adverse Excursion (MAE/MFE)"
  - "Curtis Faith (2007), Way of the Turtle (Edge Ratio)"
  - "Wald & Wolfowitz (1940), On a Test Whether Two Samples are from the Same Population, Annals of Mathematical Statistics 11(2):147–162, https://doi.org/10.1214/aoms/1177731909"
  - "Hanley & McNeil (1982), The Meaning and Use of the Area under a Receiver Operating Characteristic (ROC) Curve, Radiology 143(1):29–36, https://doi.org/10.1148/radiology.143.1.7063747"
  - "López de Prado (2018), Advances in Financial Machine Learning (Purged K-Fold & Meta-Labeling)"
  - "Companion open-source CLI & skill: https://github.com/liuyejinghong/trade-autopsy"
updated: 2026-12-21
summary: "实盘或回测出现亏损时，切忌凭直觉盲目改止损或加过滤；应先通过执行缺口对账、MAE/MFE 死因分型、入场优势比、插针审计、连亏聚簇与因果元标签定位真正病因。"
---

# 改策略前的交易亏损病因体检框架（Trade Autopsy）

> **核心判断**：动任何一行策略规则之前，先做量化尸检。把“执行滑点/漏单问题”、“入场没优势问题”、“止损过紧被插针扫损问题”和“持仓过山车回吐问题”彻底拆开，避免用错药把原本赚钱的右尾砍死。

## 脚本真实契约：M0–M7 总览

模块彼此独立、只输出诊断线索，不合成单一总分，也不直接替代状态机回测。下表对应本仓 `ethan-diagnose` 脚本实现；默认阈值是工具默认值，不是普适统计真理。

| 模块 | 回答的核心问题 | 关键指标与脚本行为 |
| :--- | :--- | :--- |
| **M0 执行缺口与实盘对账** | 亏在策略本身，还是亏在实盘与回测偏差？ | M0a 卫生守恒；M0b 毛净收益守恒、摩擦反杀与 Sizing Drag；M0c 1-to-1 精确匹配实盘与参考回测并拆分执行落差与漏单机会成本。 |
| **M1 MAE / MFE 亏损分型** | 亏单是“一进就错”还是“先赚后吐”？ | 需全包含、无缺口细粒度 K 线或预计算 `mae`/`mfe` 列；按固定优先级把亏损分为五桶，含 `post_tp_reversal`。 |
| **M2 入场优势比（E-Ratio）** | 入场信号本身有没有正向预测力？ | 忽略实际出场，按多个持有窗口计算 MFE/MAE 比；同时输出 raw 与 ATR 归一化双口径。 |
| **M3 盘中插针与平仓后追踪** | 止损是否常被插针扫掉后立刻反转？ | 候选止损对账分列 candidate/audited/unaligned，追踪 reclaim 与真破位多亏幅度，并审计离场后多窗口走势。 |
| **M4 连亏聚簇检验** | 连亏是随机波动还是体制性聚簇？ | 二元亏损游程检验、多域 Holm-Bonferroni、因果事件流条件期望与 block bootstrap 置信区间。 |
| **M5 反手双杀矩阵** | 是否在震荡市被反复多空打脸？ | 反向开仓配对损耗与去重后的独立亏损并报，区分重复计数与真实独立亏损。 |
| **M6 因果元标签特征初筛** | 有无零前视盘前特征可区分盈亏？ | 因果门禁 + Purged & Embargo K-Fold + L2 logistic + 三层证据分级；定位为线索生成器而非策略裁决。 |
| **M7 worst_periods** | 亏损集中在哪些时间段/行情切片？ | 脚本另有 M7：按 UTC 月/周/季聚合最差周期与 Kaufman 效率比、市场背景切片。 |

## M0：数据卫生、交易经济与实盘对账

- **M0a 卫生过滤（会计守恒）**：按预先声明的确定性规则排除非策略成交（手动、断线探针、bug 单等），每笔交易最多命中第一条规则，排除原因互斥；`missing_policy` 默认 `keep`。守恒式：
  $$|\mathcal{T}_{\text{raw}}| = |\mathcal{T}_{\text{inc}}| + |\mathcal{T}_{\text{excl}}|, \qquad \sum P_{\text{raw}} = \sum P_{\text{inc}} + \sum P_{\text{excl}}$$
- **M0b 交易经济与结果分类**：包含交易按阈值分为 `substantive_win`（$r>\beta$）、`breakeven_micro_win`（$\delta<r\le\beta$）、`flat`（$|r|\le\delta$）、`loss`（$r<-\delta$）；工具默认 $\delta=0.0001$（0.01%）、$\beta=0.0025$（0.25%）。守恒校验为 $P_{\text{net}}=P_{\text{gross}}+F+U$ 与 $r_{\text{net}}=r_{\text{gross}}+f+u$；缺失毛收益、手续费、资金费或名义本金时对应子项为 `null`/`unavailable`，绝不反推。等权与名义加权收益仅在币种一致、`return_basis=notional_net` 且无口径错配时可比：
  $$\bar r_{\text{EW}}=\frac{1}{n}\sum_i r_i, \qquad \bar r_{\text{NW}}=\frac{\sum_i P_i}{\sum_i N_i}, \qquad \text{Sizing Drag (bps)}=10^4(\bar r_{\text{NW}}-\bar r_{\text{EW}})$$
  同时统计“毛盈利被费用/资金费翻成净亏损”的 `friction_flipped_to_loss` 与赢家集中度（剔除前 1、前 2 大赢家后的净和：`ex_top1_ret_pct`/`ex_top2_ret_pct` 与金额口径 `ex_top1_pnl_amount`/`ex_top2_pnl_amount`）。
- **M0c 实盘 vs 参考回测 1-to-1 对账**：按 `(domain, side)` 分桶，以精确纳秒 `entry_ts` 排序并用 `bisect` 枚举窗口内候选（默认 `entry_window_seconds=3600`，可选 exit 窗口与价格容差），在**完整候选图**上按连通分量求最大基数最小成本二分匹配（SPFA MCMF，`exact_mcmf`）。仅当单个稠密分量超过 `max_component_edges` 时才裁剪/贪心回退，并显式标记 `approximate_pruned` 或 `greedy_dense_fallback`，同时报告 `original_edges` 与 `retained_edges`。多候选重叠计入 `ambiguous_candidates`，`ambiguous_match="fail"` 时直接失败关闭。守恒式为：
  $$|\mathcal{L}|=|\mathcal{M}|+|\mathcal{L}_{\text{only}}|, \qquad |\mathcal{R}|=|\mathcal{M}|+|\mathcal{R}_{\text{only}}|$$
  匹配执行落差为 $\sum_{(l,r)\in\mathcal{M}}(r_l-r_r)$，并按入场价、出场价与显式成本分项拆解。漏掉的参考单机会成本 `missed_reference_only_opportunity` **永不计入实盘已实现 PnL**；未启用版本差异标签时，未匹配实盘单标为 `live_only_unmatched`。

## M1：MAE/MFE 五桶优先级与默认阈值

细 K 线窗口必须满足全包含与精确边界且无内部缺口，否则该单被排除并计入覆盖率/排除原因；若提供预计算 `mae_col`/`mfe_col` 则直接使用。亏损单按以下**互斥优先级**归桶：

1. `post_tp_friction`：曾触及 TP1 且亏损幅度不超过 `friction_loss_cap_pct`（工具默认 0.004，即 0.4%），属止盈后摩擦反杀。
2. `wick_sweep_stop`：在 M3 中被判定为插针收回的止损单。
3. `post_tp_reversal`：显式 `tp_reached=True` 且亏损幅度超过摩擦上限，属触及止盈后大幅反转，**不可与摩擦桶混算**。
4. `instant_adverse`：MFE 低于 `instant_adverse_mfe_pct`（工具默认 0.005，即 0.5%），一进场即逆向。
5. `micro_profit_reversal`：其余有微盈但回吐的亏损单。

工具默认还包括 `loss_deadband=0.0001`、`tp1_threshold_pct=0.011`（1.1%）、`post_exit_horizon_hours=24`（用于分桶离场后反弹率与 M3 已收回单回 TP1 检查）与 `post_exit_horizons_hours=[1,4,12]`（用于 M3 全部亏损单离场后多窗口轨迹）；这些默认值只服务通用起步，须按策略持仓周期校准。每桶同时报告笔数占比、亏损金额占比与离场后反弹率，并按 `rule` 聚合定位问题规则。

## M2：Exit-Independent Entry Edge Ratio（E-Ratio）

忽略实际出场，在配置窗口 $H$（默认 3/6/12/24/48/72h）上取入场后全包含、无缺口窗口的 MFE 与 $|\text{MAE}|$：

$$\text{E-Ratio}_{\text{raw}}(H)=\frac{\frac{1}{N}\sum_i \text{MFE}_{i,H}}{\frac{1}{N}\sum_i |\text{MAE}_{i,H}|}, \qquad \text{E-Ratio}_{\text{ATR}}(H)=\frac{\frac{1}{N}\sum_i \text{MFE}_{i,H}/\text{atr\_pct}_i}{\frac{1}{N}\sum_i |\text{MAE}_{i,H}|/\text{atr\_pct}_i}$$

`atr_pct` 取入场前最后一根已收盘锚定 K 线的 ATR（默认周期 14）除以入场价，并按 `bar_open`/`bar_close` 严格边界查找，杜绝前视。整体 E-Ratio 低于 `edge_ratio_warning=1.0` 报警；分规则判定要求该规则在对应窗口剔除删失与缺口后的有效样本数不低于 `min_rule_trades=10`，且多数有效窗口低于 1.0 才标为逆风规则。结果同时报告每个窗口的 computed/censored/internal_gap 计数与 `partial_boundary`；分母 $|\text{MAE}|$ 为零时输出 `null` 并记入 `zero_mae_horizons`。

## M3：候选止损对账、同 bar 歧义与离场后追踪

- **候选止损对账**：亏损单只有命中 `anchor_stop_reasons`（默认 `anchor_stop`/`structural_stop`）或 `stop_price` 被验证触及才进入候选；仅有止损价但未触及的单计入 `untouched_stop_price_excluded`。候选、可审计（`audited_stop_losses`）与未对齐（`unaligned_stop_losses`）分列，且绝不从含费/含杠杆的净收益反推止损价或出场价。
- **插针收回率 `wick_reclaim_rate`**：以止损所在 enclosing anchor bar 的收盘价与止损位比较（多头收盘高于止损、空头收盘低于止损）；对已收回单再用 `post_exit_horizon_hours`（默认 24h）完整覆盖窗口检查是否回到 TP1（`reclaimed_rebound_to_tp_rate`），同 bar 内同时触 TP 与 SL 记为 `reclaimed_rebound_ambiguous` 并停止该单后续判定。全部亏损单离场后另有 `post_exit_horizons_hours`（默认 1/4/12h）多窗口轨迹，输出 `rebound_above_entry_rate`、`rebound_to_tp1_rate` 与 `continued_adverse_rate`（后者以显式 `exit_price` 为基准，缺价单计入 `missing_exit_price_losers`）。
- **真破位额外损失**：对未收回的止损单，统一用价格收益（不混净收益）计算 `true_breakout_extra_loss_pct = mean(close_price_ret) - mean(intrabar_price_ret)`，报告收盘确认相对盘中止损的均值多亏（并输出 `true_breakout_avg_bar_close_ret_pct`/`true_breakout_avg_intrabar_ret_pct`）；同时输出固定缓冲（默认 0.15%/0.3%/0.5%）的 saved rate。高 reclaim 率不自动等于收盘确认止损净胜，必须与真破位额外损失及硬止损尾部风险一起在状态机回测中比较。

## M4：连亏聚簇游程检验、多域 Holm 与因果条件期望

对同一域按时间排序的二元亏损序列 $X_i=\mathbb{I}(r_i<-\delta)$ 做 Wald-Wolfowitz 游程检验，观测游程数 $R$，令 $n_1$ 为亏损数、$n_0$ 为非亏损数：

$$\mu_R=1+\frac{2n_1n_0}{n}, \qquad \sigma_R^2=\frac{2n_1n_0(2n_1n_0-n)}{n^2(n-1)}, \qquad z=\frac{\text{sign}(R-\mu_R)\max(0,|R-\mu_R|-0.5)}{\sigma_R}$$

- **小样本/不均衡精确检验**：当 $n\le 60$ 或 $\min(n_1,n_0)\le 5$ 时用精确组合分布计算 $p$ 值（`exact_combinatorial`），否则用正态近似；两类缺失或样本过少输出不可检验。除双侧 $p$ 外还报告下尾 `p_lower` 与收益一阶自相关。
- **多域与 FWER**：默认 `per_domain_only`，不把不同标的拼接成合成序列；除非显式开启 `m4_pool_domains`。多域默认对下尾 $p$ 值做 Holm-Bonferroni 校正，仅当校正后 $p_{\text{holm}}$ 低于工具默认 0.05 且 $z<0$ 才标出显著聚簇域。
- **因果事件流条件期望**：统计连亏 0/1/2/3+ 与滚动 48h 窗口内亏损次数时，只允许 `exit_ts <= entry_ts` 的已平仓交易更新状态；重叠持仓单独计数。对 $\Delta_k=\mathbb{E}[r\mid S_{\text{closed}}=k]-\mathbb{E}[r\mid S_{\text{closed}}=0]$ 报告均值/中位数差、剔除最大赢家后的稳健性及时间重叠 block bootstrap 95% 置信区间。
- **定位红线**：游程显著或连亏后条件期望为负只是描述性观察，**不输出 boolean cooldown veto**；是否加冷静期必须交给外部状态机回测验证。

## M5：反向开仓 Whipsaw 归因矩阵

将满足 `reverse_exit_reasons`（默认 `reverse_flat`/`reverse_exit`/`flip`）的亏损单与同域下一笔交易匹配：要求 $0\le t_{\text{entry},i+1}-t_{\text{exit},i}\le\text{whipsaw\_max\_gap\_seconds}$（默认 3600 秒）且方向相反；若下一笔在上一笔平仓前已开仓，先跳过重叠单并计入 `overlapping_ambiguity_count`。核心输出必须同时区分：

- `double_hit_rate` 与 `paired_opposite_entries`（仅分母为有效配对数）；
- `pair_loss_sum`：双亏配对的两笔亏损之和，会重复计入被多个配对共享的交易；
- `unique_trade_loss_sum`、`unique_double_hit_trades` 与 `overlap_trade_count`：按交易 ID 去重后的独立亏损，避免把重复连接误读为独立事故规模；
- 按 `(rule_i -> rule_j)` 的 `top_toxic_pairs`、旧方向离场后反弹率，以及无 `exit_reason` 字段/全空时的 `unavailable`（缺失 `exit_reason` 直接不可用而非伪造 0）。

## M6：因果门禁、Purged+Embargo K-Fold 与三层证据

1. **因果门禁**：特征表必须提供 `feature_ts_col` 且逐笔满足 `feature_ts <= entry_ts`（失败关闭）；缺时间戳时返回 `unverified_causality`，除非显式 `allow_unverified_causality=true` 接受静态表。按 `(domain, trade_id)` 连接并报告缺失/孤儿/不匹配计数。
2. **样本门禁**：工具默认要求至少 30 笔可用样本、每类至少 8 笔、每个切片至少 15 笔且每类至少 4 笔（`meta_min_samples=30`、`meta_min_class_count=8`、`meta_min_slice_samples=15`）；主域不足则 `insufficient_sample`。
3. **Purged & Embargo K-Fold**：默认 5 折、`embargo_pct=0.01`；训练集剔除与测试集持有区间重叠的交易，并在测试最大出场时间之后严格 embargo，防持有期信息泄漏。每折用训练集中位数填补与 Z-score 标准化，L2 logistic 默认 `meta_l2_reg=1.0`；全常数折或 OOF 不足时给出明确原因。
4. **walk-forward 与冻结阈值**：按时间切分发现/验证；在训练集内部 Purged K-Fold 的 OOF 预测分布上冻结 `q20` 阈值（无测试集前视），评估验证集 OOS AUC、底部 20% 组合收益与动作诊断。
5. **不确定性、多重检验与 MDA**：单特征验证报告单侧 cluster-robust AUC、time-block 95% CI、Hanley-McNeil 近似 95% CI 与 cached-logit 置换 MDA；跨特征用 Holm-Bonferroni 校正 `p_holm`，并用重叠区间构造有效 block 数。
6. **三层证据与定位**：`descriptive` 仅描述样本；`exploratory` 为线索（未通过统计/因果门禁但满足部分条件）；`confirmatory` 要求方向一致、多切片复制、block CI 通过、Holm 校正后 $p<0.05$ 且因果已验证。`meta_auc_signal_min=0.54` 只是工具默认提醒阈值；输出 `role=diagnostic_lead_generator_not_strategy_verdict`，不得把 exploratory/confirmatory 特征直接当可上线 Alpha，也不得把线性 L2 弱 AUC 解读为不存在非线性信号。

## M7：脚本另有 `worst_periods`

`modules_regime` 提供 M7 周期与市场状态归因：按 UTC `month`/`week`/`quarter` 聚合最差周期，附带锚定 K 线周期收益、振幅、中位振幅、**Kaufman 效率比** $\text{ER}=|C_{\text{end}}-O_{\text{start}}|/(|C_0-O_{\text{start}}|+\sum_{k\ge1}|C_k-C_{k-1}|)$，并可派生严格因果的 `standard_v1` 特征（ATR 百分比、均线距离、布林带宽、Kaufman ER、24h 收益、趋势对齐）。单期最差亏损可能由小样本、杠杆或尾部离群单造成，回看分桶仅为描述性；`expanding_asof` 波动率分桶需预热期。

## 纯 stdlib Python 验算

下面用标准库复核游程检验期望/方差与精确 $p$、Hanley-McNeil AUC 标准误近似，以及 E-Ratio raw/ATR 双口径：

```python
import math

def exact_p(a, b, r_obs):
    max_r = 2 * min(a, b) + (1 if a != b else 0)
    counts = {}
    for r in range(2, max_r + 1):
        if r % 2 == 0:
            k = r // 2
            c = 2 * math.comb(a - 1, k - 1) * math.comb(b - 1, k - 1)
        else:
            k = (r - 1) // 2
            c = math.comb(a - 1, k) * math.comb(b - 1, k - 1) if a - 1 >= k else 0
            c += math.comb(a - 1, k - 1) * math.comb(b - 1, k) if b - 1 >= k else 0
        if c:
            counts[r] = c
    p_obs = counts.get(r_obs, 0)
    return sum(c for c in counts.values() if c <= p_obs) / math.comb(a + b, a)

for seq in ([1, 1, 0, 1, 0, 0, 1, 1], [1, 0, 1, 0, 1, 0, 1, 1]):
    n = len(seq); n1 = sum(seq); n0 = n - n1
    runs = 1 + sum(seq[i] != seq[i - 1] for i in range(1, n))
    mu = 1 + 2 * n1 * n0 / n
    var = 2 * n1 * n0 * (2 * n1 * n0 - n) / (n * n * (n - 1))
    sd = math.sqrt(var); diff = runs - mu
    z = 0.0 if abs(diff) <= 0.5 else (diff - 0.5 if diff > 0 else diff + 0.5) / sd
    print(f"runs={runs} mu={mu:.4f} var={var:.4f} z={z:.4f} p_exact={exact_p(n1, n0, runs):.6f}")

auc, npos, nneg = 0.62, 30, 70
q1 = auc / (2 - auc); q2 = 2 * auc * auc / (1 + auc)
se = math.sqrt((auc * (1 - auc) + (npos - 1) * (q1 - auc * auc)
                + (nneg - 1) * (q2 - auc * auc)) / (npos * nneg))
mfe = [0.012, 0.020, 0.008]; mae = [0.010, 0.015, 0.006]; atr = [0.010, 0.012, 0.008]
mean = lambda xs: sum(xs) / len(xs)
er_raw = mean(mfe) / mean(mae)
er_atr = mean([m / a for m, a in zip(mfe, atr)]) / mean([m / a for m, a in zip(mae, atr)])
print(f"hm_se={se:.6f} ci95=({auc - 1.959964 * se:.4f},{auc + 1.959964 * se:.4f})")
print(f"er_raw={er_raw:.4f} er_atr={er_atr:.4f}")
```

运行输出：`runs=5 mu=4.7500 var=1.4732 z=0.0000 p_exact=1.000000`、`runs=7 mu=4.7500 var=1.4732 z=1.4418 p_exact=0.107143`；`hm_se=0.063014 ci95=(0.4965,0.7435)`；`er_raw=1.2903 er_atr=1.2889`。注意 Hanley-McNeil 区间在 AUC 接近 0.5 时跨过 0.5，单凭该样本不能宣称区分能力显著；ATR 归一化只改变尺度、不改变样本选择偏差，仍需同时看 censored/gap 覆盖。

## 常见误诊与失效边界

1. **把“高胜率 + 少数大亏”误当成止损太宽**：收紧硬止损往往会在插针中提前扫掉大量本该翻盈的大趋势单，实证中常常导致长期复利暴跌。
2. **只看亏损单的盘后反弹**：统计止损后价格收回比例时，必须同时计算“真破位继续单边暴跌”时的额外损失，二者期望相加才是净效应。
3. **先治执行摩擦，再动信号逻辑**：若 M0 暴露执行滑点与 Taker 费吃掉了大半毛利，优化挂单执行（如 [Maker-First 被动执行](../04-execution-microstructure/maker-first-and-adverse-selection.md)）的降摩擦收益通常比盲调信号参数更稳健。
4. **覆盖率与对账边界**：若细粒度行情缺失导致 MAE/MFE 零覆盖，或实盘与参考回测双向覆盖率极低（默认低于 50% 警告、低于 80% 谨慎），模块必须输出 `unavailable`/`warning` 而非伪 `clear`；诊断引擎只定位线索、不替代状态机回测与 [6 层反过拟合审计](overfitting-six-layer-audit.md)。
5. **把默认阈值与诊断线索当普适规则**：0.01% 死区、0.25% 微盈上限、0.5% 瞬间不利 MFE、0.4% 摩擦上限、AUC 0.54 与样本门禁 30/8/15 都是工具默认值；不同资产波动与费用结构下必须重标定，不能把 M4/M6 输出直接写成停机或仓位过滤规则。
6. **M0c 匹配率与 M6 线性局限**：低匹配率时 matched 子集并不代表全量实盘，报表须同时看 live_only/reference_only 与机会成本；M6 的 L2 logistic 只筛查单调线性信号，AUC 接近 0.50 不能证伪非线性/交互信号。

## 可执行配套工具与关联卡片

- **可执行开源工具**：[ethan-diagnose（原 trade-autopsy）](https://github.com/liuyejinghong/quant-field-notes/tree/main/skills/ethan-diagnose)（已内嵌本仓 `skills/ethan-diagnose/SKILL.md`，纯 Python 标准库 CLI 与 Agent Skill，直接输出结构化 JSON 与诊断报告）。
- 关联卡片：[6 层反过拟合统计审计框架](overfitting-six-layer-audit.md) · [回测引擎真实度 6 大失真陷阱](backtest-engine-realism-pitfalls.md) · [Maker-First 被动限价执行与逆向选择控制](../04-execution-microstructure/maker-first-and-adverse-selection.md) · [外汇自动化系统 7 个月实盘尸检](../07-postmortems-cases/case-forex-postmortem.md) · [信号事后复盘与交易日志纪律](../08-agent-workflows/signal-postmortem-and-journal.md)
