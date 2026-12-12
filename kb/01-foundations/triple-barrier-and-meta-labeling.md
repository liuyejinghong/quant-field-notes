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
  - "López de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley (Ch. 3)."
  - "stefan-jansen/machine-learning-for-trading (MIT)"
updated: 2026-12-10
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

### 2. 元标签（Meta-Labeling）两阶段架构

直接让 ML 模型同时学「做多还是做空」和「什么时候过滤」往往过拟合严重。Meta-Labeling 将其拆解：

- **第一阶段（主模型 Primary Model）**：可以是高召回率（High Recall）的传统量化规则（如均线交叉、布林突破、基本面因子），只负责给出方向 $\text{side}_t \in \{-1, +1\}$。
- **第二阶段（元模型 Meta Model）**：以主模型触发的信号为样本，预测该笔交易**在三栏位规则下是否盈利**（二分类 $y_{\text{meta}} \in \{0, 1\}$）。
  - 元模型输出概率 $\hat{p}_t = \mathbb{P}(y_{\text{meta}} = 1 \mid \mathbf{X}_t)$。
  - 若 $\hat{p}_t < 0.5$ 则**过滤放弃（Bet Size = 0）**；若 $\hat{p}_t \ge 0.5$，则按概率置信度映射仓位大小（如 $m_t = 2\hat{p}_t - 1$ 或离散化阶梯）。

## 实战应用

1. **高召回率主策略 + ML 假信号过滤器**：
   - 保留原有经过逻辑验证的趋势或均值回归主策略（方向可解释），仅用元模型学习「哪些市场环境、波动率结构或微结构特征下该信号大概率假突破」，显著提升 F1 分数与夏普比率。
2. **不对称止盈止损与概率校准**：
   - 若设置止盈 $2\sigma$、止损 $1\sigma$，盈亏比约为 $2:1$，此时元模型即使只有 $40\%$ 胜率也期望为正，概率阈值应相应调整为盈亏平衡胜率 $p^* = \frac{l}{u + l}$ 而非死板取 $0.5$。
3. **配合样本唯一性权重使用**：
   - 由于三栏位标签的持有期 $[t_0, t_1]$ 彼此重叠，训练元模型时必须结合 [样本唯一性权重](sample-weights-and-uniqueness.md) 与净化交叉验证（Purged K-Fold）。
4. **Meta-Labeling 仓位映射（Bet Sizing）常用策略**：
   - **离散阶梯映射**：$\hat{p}_t < 0.50 \to 0\%$；$0.50 \le \hat{p}_t < 0.65 \to 50\%$；$\hat{p}_t \ge 0.65 \to 100\%$。
   - **连续正态分位映射（AFML Ch. 10）**：令 $z_t = \frac{\hat{p}_t - 1/2}{\sqrt{\hat{p}_t(1 - \hat{p}_t)}}$，通过标准正态分布 CDF 映射仓位 $m_t = \text{side}_t \cdot (2\Phi(z_t) - 1)$，再按固定步长（如 `step_size=0.1`）离散化以降低频繁微调仓位的换手磨损。

## 失效方式与常见误区

- **垂直栏位直接取收益符号却忽略交易成本**：微小的正收益 $+0.02\%$ 被标为 $+1$，扣掉双边滑点和手续费后实盘其实是亏损；应将成本门槛纳入标签判定（如仅当净收益 $> \text{cost}$ 才标为 $+1$）。
- **用未来波动率 $\sigma$ 设置上下轨**：如果用包含未来数据的窗口或未滞后的当日收盘波动率定栏位，会引入隐蔽前视偏差。
- **忽略主模型与元模型的样本外同步切分**：若主模型参数已经在全样本上调优过，再在同一个训练集上做 Meta-Labeling，元模型只会拟合主模型的样本内残差噪音。
- **正负样本极度不平衡却未做类别校准**：当主模型本身胜率很低或极高时，直接用默认阈值 0.50 切分元模型概率会导致全部过滤或全部放行，必须结合验证集校准概率曲线（Platt / Isotonic）与盈亏比阈值。
- **K 线高低点穿透判定粗糙**：仅用收盘价判断是否触及上下轨会遗漏盘中扫损，回测标签生成应基于真实 High/Low 路径（并留意同根 K 线先触止损还是先触止盈的保守假设）。

## 关联卡片

- [单仓位状态机的零路径偏移条件缩仓与最小名义占位单](../05-risk-portfolio/path-preserving-conditional-sizing.md)
- [样本唯一性与序列自助抽样](sample-weights-and-uniqueness.md)
- [分数阶差分](fractional-differentiation.md)
- [特征重要性 MDI/MDA/SFI](feature-importance-mdi-mda-sfi.md)
- [信息驱动 K 线](information-driven-bars.md)
- [机器学习基础](machine-learning.md)

> [!TIP]
> 在上线前做消融对照时，建议分别对比「无元模型（全接主信号）」、「元模型随机过滤（同开仓率随机丢弃）」与「真实元模型过滤」三条曲线，验证置信度排序确实带来正的夏普与盈亏比提升。
