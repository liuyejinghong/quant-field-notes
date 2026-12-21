---
id: found-triple-barrier-and-meta-labeling
title: "三栏位标签 Triple-Barrier 与元标签 Meta-Labeling 框架"
domain: 01-foundations
subdomain: afml
kind: concept
markets: [multi-asset]
tags: [afml, triple-barrier, meta-labeling, bet-sizing, classification]
evidence: peer-reviewed
sources:
  - "López de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley (Ch. 3, 10)."
  - "stefan-jansen/machine-learning-for-trading (MIT)"
updated: 2026-12-21
summary: "三栏位标签用动态波动率止盈/止损与最大持仓时间取代固定周期收益率标签；元标签则把方向预测与仓位大小（是否过滤该信号）解耦为两阶段模型。"
---

# 三栏位标签 Triple-Barrier 与元标签 Meta-Labeling 框架

> **核心判断**：传统的「固定未来 $h$ 期收益率正负」标签完全无视路径风险（先爆仓再涨回来也被标成正样本）；Triple-Barrier 让标签对齐真实风控规则，而 Meta-Labeling 让机器学习专注回答「这个交易信号有多大概率赚钱（从而决定下多少仓位）」。

## 核心公式与直觉

### 1. 三栏位标签法（Triple-Barrier Method）

对每个事件触发时刻 $t_0$，在价格-时间平面设置三条边界（触碰任意一条即停止并生成标签）：

1. **上轨（止盈 Profit-Taking）**：价格涨幅达到 $+u \cdot \sigma_{t_0}$（$\sigma_{t_0}$ 为入场时动态估计的波动率，如 EWMA 或 ATR），标为 $y = +1$。
2. **下轨（止损 Stop-Loss）**：价格跌幅达到 $-l \cdot \sigma_{t_0}$，标为 $y = -1$。
3. **垂直轨（最大持仓期 Vertical Barrier）**：到达最大时间 $t_0 + h$ 仍未触碰上下轨，按到期收益符号或设为 $y = 0$（取决于任务设定）。

**核心优势**：
- **路径依赖对齐**：严格模拟真实交易中的止盈止损与时间止损，防止标签与实盘执行脱节。
- **动态波动率缩放**：高波动期栏位自动放宽、低波动期自动收窄，使不同市场体制下的标签分布保持可比性。

**OHLC 第一触碰扫描规则**：入场价取 $t_0$ 收盘价 $P_{t_0}$，波动率 $\sigma_{t_0}$ 只能用 $t_0$ 及之前的数据估计。若在对数价格上设栏位，上下轨为 $B_+=P_{t_0}e^{+u\sigma_{t_0}}$、$B_-=P_{t_0}e^{-l\sigma_{t_0}}$；若在价格单位上设栏位，则为 $P_{t_0}\pm k\sigma^{price}_{t_0}$，二者不能把收益率波动率直接加到价格水平上。从 $t_0+1$ 根 K 线开始逐根扫描：

1. 若某根 K 线的最高价触及上轨且最低价触及下轨，OHLC 无法判断盘中先后顺序；保守约定**同一根 K 线冲突先触发止损**（交易方向的不利栏位优先），避免用未知路径美化标签。
2. 只触及一侧则立即按该侧标记并结束；若到 $t_0+h$ 仍未触碰上下轨，按垂直到期规则标记为 $0$ 或按到期净收益符号标记（需扣除成本门槛）。若数据在 $t_0+h$ 之前结束且尚未触碰上下轨，属于右删失样本，应返回 `NaN` 并剔除，不能把截断点当作垂直到期打标。
3. 若 $\sigma_{t_0}<0$、非有限或等于 $0$（如涨跌停一字板），禁止除零或生成退化栏位，应跳过该事件或标为缺失。
4. 做空方向应把有利/不利栏位对调：做空时价格跌到 $P_{t_0}e^{-u\sigma_{t_0}}$ 才是止盈，涨到 $P_{t_0}e^{+l\sigma_{t_0}}$ 是止损；代码应在交易方向收益空间 $\text{side}\cdot\ln(P_t/P_{t_0})$ 中统一判断。

### 2. 元标签（Meta-Labeling）两阶段架构

直接让 ML 模型同时学「做多还是做空」和「什么时候过滤」往往过拟合严重。Meta-Labeling 将其拆解：

- **第一阶段（主模型 Primary Model）**：可以是高召回率（High Recall）的传统量化规则（如均线交叉、布林突破、基本面因子），只负责给出方向 $\text{side}_t \in \{-1, +1\}$。
- **第二阶段（元模型 Meta Model）**：以主模型触发的信号为样本，预测该笔交易**在三栏位规则下是否盈利**（二分类 $y_{\text{meta}} \in \{0, 1\}$）。
  - 元模型输出概率 $\hat{p}_t = \mathbb{P}(y_{\text{meta}} = 1 \mid \mathbf{X}_t)$。
  - 若 $\hat{p}_t$ 低于盈亏平衡阈值 $p^*$ 则**过滤放弃（Bet Size = 0）**；高于阈值后按概率置信度映射仓位大小（如 $m_t = 2\hat{p}_t - 1$ 或离散化阶梯）。由于上下轨常不对称，概率门限应取 $p^*$ 而非机械固定为 $0.5$。
  - 主模型产生的方向信号必须来自样本外或嵌套交叉验证预测；若主模型已在全样本上调参，再在同一训练集上拟合元模型，元模型只会学习主模型的样本内过拟合残差，元标签本身已被污染。

## 实战应用

1. **高召回率主策略 + ML 假信号过滤器**：
   - 保留原有经过逻辑验证的趋势或均值回归主策略（方向可解释），仅用元模型学习「哪些市场环境、波动率结构或微结构特征下该信号大概率假突破」，显著提升 F1 分数与夏普比率。
2. **不对称止盈止损与含成本盈亏平衡胜率**：
   - 设交易方向上的毛利止盈幅度为 $u$、毛损止损幅度为 $l$，每笔往返成本为 $c$，则单笔期望净收益为 $\mathbb{E}[\pi]=p(u-c)-(1-p)(l+c)$。令其为零得到
     $$p^*=\frac{l+c}{u+l}.$$
     当 $c=0$ 时退化为 $p^*=\frac{l}{u+l}$，且 $\mathbb{E}[\pi]=pu-(1-p)l=0$；若有 $u=2\sigma$、$l=1\sigma$、$c=0.2\sigma$，则 $p^*=(1+0.2)/3=0.4$。该盈亏平衡式仅在“止盈或止损二结果”下严格成立；若垂直轨产生 $y=0$ 或按到期净收益打标，需按多结果分布重新计算阈值。成本越高门槛越高；若 $c\ge u$，即使胜率 $100\%$ 也无法盈利，应直接放弃该栏位设定。元模型概率必须先在验证集上做 Platt 或 Isotonic 校准，再与 $p^*$ 比较。
3. **配合样本唯一性权重与 Purged K-Fold**：
   - 由于三栏位标签的持有期 $[t_0, t_1]$ 彼此重叠，训练元模型时必须结合 [样本唯一性权重](sample-weights-and-uniqueness.md) 与净化交叉验证（Purged K-Fold）。净化规则是删除训练集中任何标签区间 $[t_i, t_{1,i}]$ 与测试折时间跨度 $[t_{start}, t_{end}]$ 重叠的样本，再在测试折结束后设置 embargo 隔离串行相关；否则测试折附近的高重叠样本会把未来信息泄漏进训练集。并发标签多时应同时按平均唯一性加权。
4. **Meta-Labeling 仓位映射（Bet Sizing）常用策略**：
   - **离散阶梯映射**：$\hat{p}_t < 0.50 \to 0\%$；$0.50 \le \hat{p}_t < 0.65 \to 50\%$；$\hat{p}_t \ge 0.65 \to 100\%$（若 $p^*\ne0.5$，则先按 $p^*$ 截断再做阶梯）。
   - **连续正态分位映射（AFML Ch. 10）**：原书公式 $z_t = \frac{\hat{p}_t - 1/2}{\sqrt{\hat{p}_t(1 - \hat{p}_t)}}$ 隐含以 $p^*=0.5$ 为中性点；若实际盈亏平衡阈值 $p^*\ne0.5$，必须把中心移到 $p^*$，否则 $p^*<0.5$ 时 $\hat p_t\in[p^*,0.5)$ 会被 $\operatorname{clip}$ 成 0 仓位，与上面的 $p^*=0.4$ 例子矛盾。以 $p^*$ 为中心的概率缩放映射为
     $$z_t = \frac{\hat{p}_t - p^*}{\sqrt{\hat{p}_t(1 - \hat{p}_t)}},\qquad m_t = \text{side}_t\cdot\operatorname{clip}\bigl(2\Phi(z_t)-1,\;0,\;1\bigr),$$
     当 $\hat{p}_t< p^*$ 时强制 $m_t=0$。裁剪保证概率接近 $0$ 或 $1$ 时仓位不会越界或反向，再按固定步长（如 `step_size=0.1`）离散化以降低频繁微调仓位的换手磨损。

## 失效方式与常见误区

- **垂直栏位直接取收益符号却忽略交易成本**：微小的正收益 $+0.02\%$ 被标为 $+1$，扣掉双边滑点和手续费后实盘其实是亏损；应将成本门槛纳入标签判定（如仅当净收益 $> \text{cost}$ 才标为 $+1$）。
- **用未来波动率 $\sigma$ 设置上下轨**：如果用包含未来数据的窗口或未滞后的当日收盘波动率定栏位，会引入隐蔽前视偏差。
- **忽略主模型与元模型的样本外同步切分**：若主模型参数已经在全样本上调优过，再在同一个训练集上做 Meta-Labeling，元模型只会拟合主模型的样本内残差噪音；主模型必须使用嵌套交叉验证或严格样本外预测，元模型评估也需独立留出期。
- **正负样本极度不平衡却未做类别校准**：当主模型本身胜率很低或极高时，直接用默认阈值 0.50 切分元模型概率会导致全部过滤或全部放行，必须结合验证集校准概率曲线（Platt / Isotonic）与盈亏比阈值。
- **K 线高低点穿透判定粗糙**：仅用收盘价判断是否触及上下轨会遗漏盘中扫损，回测标签生成应基于真实 High/Low 路径；同一根 K 线同时触及上下轨时，OHLC 不足以还原盘中次序，必须采用保守的先止损假设并单独记录冲突占比。
- **对数栏位与价格栏位混用**：用对数收益率波动率却把 $\pm k\sigma$ 直接加减到价格上，会在高波动或低价股上系统性偏移栏位宽度；反之用价格单位 ATR 去乘 $e^{\pm k\sigma}$ 同样错误。栏位单位、波动率估计单位和收益计算单位必须一致。
- **零波动或缺失行情未保护**：一字涨跌停、停牌复牌或数据缺失时 $\sigma_{t_0}=0$ 或非有限，直接除以 $\sigma$ 或生成零宽栏位会产生退化标签；应显式跳过并记录缺失比例。
- **Purged K-Fold 只做随机切分**：普通 K-Fold 会让持有期重叠的相邻样本同时落入训练与测试折；应同时按标签区间净化并加 embargo，否则交叉验证分数偏乐观。

## Python 验算（纯 numpy）

```python
import numpy as np
from math import erf, sqrt
def triple_barrier(high, low, close, t0, h, u, l, sigma, side=1, log_barrier=True, expiry="zero", cost=0.0):
    high, low, close = map(lambda a: np.asarray(a, float), (high, low, close))
    if not np.isfinite(sigma) or sigma <= 0 or t0 < 0 or t0 >= len(close) or h <= 0:
        return np.nan
    p0 = close[t0]; t_end = min(t0 + h, len(close) - 1)
    if log_barrier:
        fav_bar = p0 * np.exp((u if side > 0 else -u) * sigma)
        adv_bar = p0 * np.exp((l if side < 0 else -l) * sigma)
    else:
        fav_bar = p0 + (u if side > 0 else -u) * sigma
        adv_bar = p0 + (l if side < 0 else -l) * sigma
    for t in range(t0 + 1, t_end + 1):
        if side > 0:
            fav, adv = high[t] >= fav_bar, low[t] <= adv_bar
        else:
            fav, adv = low[t] <= fav_bar, high[t] >= adv_bar
        if adv:
            return -1.0  # 同 bar 冲突或单边止损均按保守先止损
        if fav:
            return 1.0
    if t0 + h > len(close) - 1:
        return np.nan  # 数据末端截断且未触轨：右删失，不按垂直到期打标
    if expiry == "zero":
        return 0.0
    ret = side * np.log(close[t_end] / p0)
    return 1.0 if ret > cost else (-1.0 if ret < -cost else 0.0)
def breakeven(u, l, c=0.0):
    assert u + l > 0 and c >= 0
    return (l + c) / (u + l)
def bet_size(p, p_star=0.5):
    assert 0.0 < p_star < 1.0
    p = float(np.clip(p, 1e-12, 1 - 1e-12))
    z = (p - p_star) / sqrt(p * (1 - p))
    m = min(1.0, max(0.0, 2 * 0.5 * (1 + erf(z / sqrt(2))) - 1))
    return 0.0 if p < p_star else m
def purged_kfold(times, t1, n_splits=3, embargo=0.0):
    times, t1, idx = np.asarray(times, float), np.asarray(t1, float), np.arange(len(times))
    out = []
    for test in np.array_split(idx, n_splits):
        ts, te = times[test].min(), t1[test].max()
        keep = ~((t1 >= ts) & (times <= te)) & ~((times > te) & (times <= te + embargo))
        out.append((idx[keep & ~np.isin(idx, test)], test))
    return out
T = 12
close = np.full(T, 100.0); high = np.array([101., 106., 104., 103., 101., 102., 101., 101., 101., 101., 101., 101.])
low = np.array([99., 99., 99., 99., 99., 94., 99., 99., 99., 99., 99., 99.])
assert triple_barrier(high, low, close, 0, 5, 2, 2, 0.02) == 1.0
h2, l2 = high.copy(), low.copy(); l2[1] = 95.0
assert triple_barrier(h2, l2, close, 0, 5, 2, 2, 0.02) == -1.0  # 同 bar 冲突先止损
assert triple_barrier(high, low, close, 0, 5, 2, 2, 0.02, side=-1) == -1.0
assert triple_barrier(np.full(T, 101.), np.full(T, 99.), close, 0, 5, 2, 2, 0.02, expiry="zero") == 0.0
assert np.isnan(triple_barrier(high, low, close, 0, 5, 2, 2, 0.0))  # 零波动保护
assert np.isnan(triple_barrier(high, low, close, T - 2, 5, 2, 2, 0.02))  # 末端截断未触轨 -> NaN
assert abs(breakeven(2, 1, 0) - 1 / 3) < 1e-12 and abs(breakeven(2, 1, 0.2) - 0.4) < 1e-12
assert breakeven(2, 1, 3) > 1  # 成本超过止盈不可行
p_zero = breakeven(2, 1, 0)
assert abs(p_zero * 2 - (1 - p_zero) * 1) < 1e-12  # c=0 时 E[pi]=p*u-(1-p)*l=0
p_cost = breakeven(2, 1, 0.2)
assert abs(p_cost * (2 - 0.2) - (1 - p_cost) * (1 + 0.2)) < 1e-12
ms = [bet_size(p) for p in np.linspace(0, 1, 11)]
assert len(ms) == 11 and all(0 <= m <= 1 for m in ms) and all(ms[i] <= ms[i + 1] for i in range(10))
assert bet_size(0.5) == 0.0 and bet_size(0.7, p_star=0.8) == 0.0
assert bet_size(0.45, p_star=0.4) > 0  # p*<0.5 时仍能给出正仓位
assert bet_size(0.4, p_star=0.4) == 0.0 and bet_size(0.5, p_star=0.4) > bet_size(0.45, p_star=0.4)
times = np.arange(10.0); ends = times + 2.0
for tr, te in purged_kfold(times, ends, 3, embargo=1):
    assert np.all((ends[tr] < times[te].min()) | (times[tr] > ends[te].max() + 1))
print("labels OK; p*(2,1,0.2)=", round(breakeven(2, 1, 0.2), 3), "bet_size(0.7)=", round(bet_size(0.7), 3), "bet(0.45|p*=0.4)=", round(bet_size(0.45, p_star=0.4), 3))
```

## 关联卡片

- [单仓位状态机的零路径偏移条件缩仓与最小名义占位单](../05-risk-portfolio/path-preserving-conditional-sizing.md)
- [样本唯一性与序列自助抽样](sample-weights-and-uniqueness.md)
- [分数阶差分](fractional-differentiation.md)
- [特征重要性 MDI/MDA/SFI](feature-importance-mdi-mda-sfi.md)
- [信息驱动 K 线](information-driven-bars.md)
- [机器学习基础](machine-learning.md)

> [!TIP]
> 在上线前做消融对照时，建议分别对比「无元模型（全接主信号）」、「元模型随机过滤（同开仓率随机丢弃）」与「真实元模型过滤」三条曲线，验证置信度排序确实带来正的夏普与盈亏比提升。
