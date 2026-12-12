---
id: strat-cross-asset-carry-global-carry-factor
title: "跨资产套息与全球套息因子（Cross-Asset Carry / GCAR）"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [multi-asset, futures, fx, commodities, bonds, equities]
tags: [multi-asset, carry, cross-asset, global-carry-factor, roll-yield, basis, risk-premia, futures]
evidence: peer-reviewed
sources:
  - "Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. & Vrugt, E. B. (2018). *Carry.* Journal of Financial Economics, 127(2), 197-225."
  - "Baz, J., Granger, N., Harvey, C. R., Le Roux, N. & Rattray, S. (2015). *Dissecting Investment Strategies in the Cross Section and Time Series.* Man Group / SSRN Working Paper 2695101."
  - "Ilmanen, A. (2011). *Expected Returns: An Investor's Guide to Harvesting Market Rewards.* Wiley."
  - "Ilmanen, A. (2022). *Investing Amid Low Expected Returns: Making the Most When Markets Offer the Least.* Wiley."
updated: 2026-12-11
summary: "用“价格不变时还能拿到多少收益”这一无模型定义统一股票、债券、商品、外汇、信用与期权的 carry，做多高套息、做空负套息并按波动率加权合成全球套息因子；单资产夏普约 0.5–0.9，组合层越过 1.0，代价是危机中的跨资产同步回撤。"
---

# 跨资产套息与全球套息因子（Cross-Asset Carry / GCAR）

> **核心判断**：跨资产套息不是“外汇套息的多资产翻版”，而是一个统一的事前定义：把每个资产的当前价格曲线反解成“若价格不变，我还能拿到多少收益”，这一项就是 carry。八类资产的 carry 来源各不相同（债券的期限溢价与滚降、商品的便利收益、外汇的利差、期权的 Theta、信用的违约补偿），但统计结构相同——carry 高的资产未来收益系统性更高，且各资产类别的 carry 相关性低，因此可以合成一条夏普显著高于任何单资产腿的全球套息因子。代价是这条因子在正常期像“卖保险”：高胜率、低赔率，并在全球衰退与流动性危机中跨资产同步回撤，呈现明显厚尾。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中级 | 每月调仓（按合约到期日同步展期） | 全球股指期货、10 年期国债与利率期货、G10 外汇远期、商品期货、信用与期权 |

## 核心机制与经济逻辑

Koijen, Moskowitz, Pedersen & Vrugt (2018) 给出一个不需要任何均衡模型的事前定义：**carry 是“若市场条件（含资产价格）在持有期内不变，投资者可以拿到的收益”**。把下一期收益写成“carry 加价格变动”的形式：

$$r_{t+1} = \frac{S_{t+1} - F_t}{X_t} = C_t + \frac{E_t[\Delta S_{t+1}]}{X_t} + u_{t+1} \quad\Longrightarrow\quad E_t[r_{t+1}] = C_t + \frac{E_t[\Delta S_{t+1}]}{X_t}$$

carry 就是“预期价格变动为零”时的预期收益分量。这个定义的价值在于纯事前可观测：不需要估计任何风险溢价参数，只需要今天的价格、曲线、股息率与利差，因此可以跨资产类别放在同一张横截面表上排序。

- **carry 是时间租金，不是套利**：收租的一方通常在提供某种保险或流动性——债券多头承担久期与再融资风险，商品多头承担库存与仓储风险（对手方是套保的生产商），外汇多头承担危机中的避险货币回流风险，期权空头承担 Gamma 与尾部风险。因此 carry 是风险溢价的现金流形态，而不是无风险收益。
- **它补的是价值与动量看不到的那一维**：价值比较价格与长期锚，动量比较价格与自身过去，carry 只看当前价格曲线隐含的持有收益。Ilmanen (2011, 2022) 将 Value、Momentum、Carry、Defensive 并列为四大系统性风格溢价；同时 Baz et al. (2015) 在股票、债券、外汇与商品上对比了 Carry 等风格的横截面（CS，市场中性相对价值）与时间序列（TS，方向性）两种实现，表明跨资产组合 CS 与 TS 可进一步改善分散化（见 [价值 + 动量无处不在](value-and-momentum-everywhere.md)）。
- **跨资产合成是主要收益来源**：单资产 carry 的夏普只有中位数水平，但不同资产类别的 carry 相关性低，波动率加权合成后的组合夏普显著抬升；抬升来自分散化，而不是单腿变强。

## 精确信号公式与数学定义

### 1. 通用公式与标价约定

$$C_t = \frac{S_t - F_t}{X_t}$$

$F_t$ 为到期于 $t+1$ 的期货（或合成期货）价格，$S_t$ 为现货或与期货到期匹配的滚动价格，$X_t$ 为缩放基数（最常用 $X_t = F_t$，即把 carry 写成名义金额的百分比）。

算例（直接标价，$X_t = F_t$）：若 $S_t = 105$、$F_t = 100$（现货升水，backwardation），则 $C_t = (105 - 100)/100 = +5\%$。经济含义是：以 100 买入期货，到期时现货仍在 105，期货价格收敛到现货，多头赚 5 点，对 100 的名义敞口就是 $+5\%$。反过来 $F_t > S_t$（期货升水，contango）时 carry 为负，做多要付“持有租金”。

**标价方向必须写死**，否则跨资产会出现符号自相矛盾。本卡对汇率一律取**直接标价（每 1 单位外币兑多少 USD）**：若外币利率 $r_i$ 高于 USD 利率，则抛补利率平价给出 $F_t / S_t = (1 + r_{\text{USD}})/(1 + r_i) < 1$，即 $F_t < S_t$、$C_t > 0$——做多外币是正 carry。这与 [外汇套息](../currencies/fx-carry.md) 卡的间接标价（每 1 USD 兑多少外币）互为倒数：该卡记 $\text{fd}_{i,t} = f_{i,t} - s_{i,t} > 0$ 表达的正是同一件事。数值核对：$r_i = 5\%$、$r_{\text{USD}} = 3\%$、间接标价即期 $S = 150$，则间接远期 $F = 150 \times 1.05 / 1.03 = 152.91$，$\text{fd} = \ln(152.91/150) = +1.92\%$；换成直接标价 $S = 0.006667$、$F = 0.006540$，$C_t = S/F - 1 = +1.94\%$。两者同号同量级，差异仅来自对数与简单收益的口径，不存在“一边说正 carry、一边说负 carry”的矛盾。

### 2. 八类资产的 carry 映射

| 资产类别 | 观测口径（$F_t$ 与 $S_t$ 的对应物） | 经济来源 |
|---|---|---|
| 全球股票 | 股息率减短期融资利率 | 股权现金流的时间租金；高股息率同时含价值信息，需剥离 |
| 全球债券 | 零息曲线合成期货：斜率加滚降 | 期限溢价与曲线形态 |
| 美国国债（跨期限） | 同一曲线不同期限的斜率 | 曲线陡峭度溢价 |
| 商品 | 期货基差（近月对远月），便利收益净仓储成本 | 库存稀缺与套保压力 |
| 外汇 | 远期贴水（等价于利差） | 利差与危机中的避险回流 |
| 信用与公司债 | 信用利差加信用曲线滚降 | 违约损失与流动性补偿 |
| 股指看涨期权 | 有限到期期权 carry（见第 4 小节） | Theta 与隐含减实现波动率 |
| 股指看跌期权 | 同上，偏度另一侧 | 尾部保险的保费 |

### 3. 债券：斜率加滚降，两项符号一起看

$$C_t^{\text{bond}} \approx (y_t - r_f) - D_{\text{mod}}\,\Delta y_{\text{roll}}^{\text{ann}}, \qquad \Delta y_{\text{roll}}^{\text{ann}} \equiv \frac{y_{T-\delta}(t) - y_T(t)}{\delta}$$

$\Delta y_{\text{roll}}^{\text{ann}}$ 是持有 $\delta$ 年后债券沿当期零息曲线滚到更短期限的**年化**收益率斜率变化，$D_{\text{mod}}$ 为修正久期（若按单个持有期 $\delta$ 计，则 $C_t^{\text{bond}}(\delta) \approx (y_t - r_f)\delta - D_{\text{mod}}[y_{T-\delta}(t)-y_T(t)]$）。两项必须一起看：向上倾斜的曲线同时给出正的斜率项（票息高于融资成本）和正的滚降项（收益率下行带来价格上行）；倒挂曲线两项同时为负。

算例：10 年期收益率 $4.00\%$、9 年 11 个月 $3.98\%$、$D_{\text{mod}} = 8$、$r_f = 5.25\%$。一个月的滚降 $\Delta y = -0.02\%$，价格项 $-D_{\text{mod}} \Delta y = -8 \times (-0.02\%) = +0.16\%$；月度票息 $4.00\%/12 = 0.333\%$、月度融资 $5.25\%/12 = 0.4375\%$，月度超额 carry $= 0.333\% - 0.4375\% + 0.16\% = +0.056\%$，年化约 $+0.67\%$。用年化口径复核：$\Delta y_{\text{roll}} = -24\text{ bp}$，$(4.00\% - 5.25\%) - 8 \times (-0.24\%) = -1.25\% + 1.92\% = +0.67\%$，两种算法一致。

曲线形状的符号检验：把 9 年 11 个月收益率改为 $3.90\%$（更陡），滚降项年化 $+9.6\%$，合计 $+8.35\%$；改为 $4.02\%$（倒挂加深），滚降项年化 $-1.92\%$，合计 $-3.17\%$。全线单调陡峭的曲线同时提供正斜率与正滚降，全线单调倒挂的曲线两项同为负；但在局部驼峰或倒挂曲线下（如上例短端 $r_f = 5.25\%$ 高于 10 年期 $4.00\%$，而 9 年 11 个月至 10 年期局部仍向上倾斜），正滚降项仍可部分甚至完全抵消负斜率项，因此两项必须联合计算，不能单凭长短端斜率符号拍板。

### 4. 期权：多头 carry 通常为负

$$C_t^j(\tau, K) = \frac{G^j(\tau-1, K;\, S_t, \sigma_{t,\tau-1})}{(1 + r_t^f)\, G^j(\tau, K;\, S_t, \sigma_{t,\tau})} - 1$$

$G^j$ 为第 $j$ 类（看涨或看跌）期权的价格，$\tau$ 为以持有期为单位计的剩余期限，$K$ 为行权价，$\sigma_{t,\tau}$ 为对应期限的隐含波动率，$r_t^f$ 为**单个持有期的无风险利率**（若年化无风险利率为 $5\%$、持有期 1 个月，则 $1 + r_t^f = 1.05^{1/12} \approx 1.00407$，即月度利率约 $0.41\%$，切勿直接将年化 $5\%$ 代入月度公式）。方向必须说清楚：在 $S_t$ 与波动率不变的条件下，剩余期限缩短使期权价值衰减（Theta），$G^j(\tau-1) < G^j(\tau)$，分母又乘了 $(1 + r_t^f)$，因此**多头期权的 carry 通常为负**——买期权是在付时间租金。算例：$S_t = K = 100$、年化利率 $5\%$（月度复利因子 $1.05^{1/12}$）、$\sigma = 20\%$、剩余 3 个月的平值看涨期权 Black-Scholes 价格约 $4.61$（精确 $4.614$），一个月后（剩余 2 个月、其余不变）约 $3.68$（精确 $3.676$），则 $C_t \approx 3.676/(1.05^{1/12} \times 4.614) - 1 \approx -20.7\%$，即一个月吃掉约两成期权价值。

由此得到方向性结论：**高 carry 的期权策略站在卖方**——卖出时间价值衰减最快（carry 负值最深）的期权，或在行权价与期限两个维度上做多高 carry（时间衰减最慢、负值绝对值最小）、做空低 carry（时间衰减最快、负值绝对值最大）的期权组合。这也解释了期权卖方 carry 承受的是 Gamma 与波动率跳升风险，而非单纯的现货方向风险。

### 5. 预测性回归：carry 会不会被价格变动抵消

$$r_{i,t+1} = a_i + b_t + c\, C_{i,t} + \varepsilon_{i,t+1}$$

$a_i$ 为资产固定效应，$b_t$ 为时间固定效应，$c$ 是 carry 对下一期收益的斜率。$c = 0$ 意味着价格变动完全抵消 carry（无抛补利率平价 UIP 与预期假说 EH 成立）；$c = 1$ 意味着 carry 一比一兑现；$c > 1$ 意味着 carry 方向上还有额外的预期价格升值。跨资产估计 $c$ 的意义在于：它把“carry 究竟是不是风险溢价”变成可检验的横截面命题，而不是叙事。

### 6. 全球套息因子（GCAR）的合成（本卡示意构造）

> 说明：Koijen et al. (2018) 原文跨类别精确加权与样本期细节未在本卡账本核实，下式给出机构实务中常见的“类别内秩标准化多空 + 事前波动率缩放 + 跨类别等风险/波动率加权”示意构造（亦可按 Baz et al. 2015 扩展出时间序列方向性版本）。

在每个资产类别内部按 $C_{i,t}$ 排序，构造秩标准化的零净敞口多空组合：

$$w_{i,t} = \frac{\text{rank}(C_{i,t}) - \bar{r}}{\text{sd}(\text{rank})}, \qquad \sum_i w_{i,t} = 0$$

正权重之和与负权重之和相抵为零（零净敞口，不是零总敞口），再按事前波动率把每个类别缩放到统一风险，最后跨类别加权并在合成层按组合事前波动率再缩放到目标波动率：

$$r_t^{\text{GCAR,raw}} = \sum_{k} \omega_k \frac{\sigma_{\text{target}}}{\hat{\sigma}_{k,t-1}}\, r_{k,t}^{\text{carry}}, \qquad \sum_k \omega_k = 1, \qquad r_t^{\text{GCAR}} = \frac{\sigma_{\text{target}}}{\hat{\sigma}_{\text{GCAR},t-1}}\, r_t^{\text{GCAR,raw}}$$

## 组合构建、权重与执行规则

| 环节 | 机构做法 | 关键约束 |
|---|---|---|
| 信号口径 | 每个资产类别只用该类别可观测的曲线量：基差、远期贴水、股息率、信用利差、期权 Theta | 各类别 carry 量纲不同，必须先做类别内排序，禁止跨类别直接比大小 |
| 权重 | 类别内秩标准化零净敞口多空；类别间按波动率或风险预算加权 | 防止高波动类别（能源、新兴市场外汇）吃掉全部风险预算 |
| 缩放 | 单类别与合成组合都缩放到目标波动率（常见 $8\%\text{–}10\%$） | 缩放必须用事前波动率，事后缩放会引入前视偏差 |
| 再平衡 | 月度；曲线采样点固定（如固定 3 个月与 12 个月） | 采样点漂移会把曲线形状的机械变化误读为 carry 变化 |
| 组合角色 | 独立 ARP 袖套，或与趋势、价值、动量按风险预算合成 | 与趋势的互补性取决于崩盘速度，不是无条件成立（见 [管理期货 CTA 基金层架构](managed-futures-cta-architecture.md)） |

```python
import numpy as np
import pandas as pd

def carry_scores(rf, bond_y, bond_y_shorter, d_mod, fx_spot_usd, fx_fwd_usd,
                 cmdty_front, cmdty_back, horizon_years=1 / 12, dt_cmdty_years=1.0):
    """逐标的年化 carry（统一直接标价口径）。bond_y_shorter 为同一时点 t 曲线上短 horizon_years 期限的当前收益率 y_{T-δ}(t)（非未来收益率，零前视）。"""
    # 债券：年化斜率（票息减融资）加年化滚降
    dy_roll_ann = (bond_y_shorter - bond_y) / horizon_years
    c_bond = (bond_y - rf) - d_mod * dy_roll_ann
    # 外汇：直接标价（每单位外币兑 USD）下的年化远期贴水
    c_fx = (fx_spot_usd / fx_fwd_usd - 1.0) / horizon_years
    # 商品：年化对数基差（近月相对远月，跨期长度 dt_cmdty_years）
    c_cmdty = np.log(cmdty_front / cmdty_back) / dt_cmdty_years
    return c_bond, c_fx, c_cmdty

def rank_weights(score):
    """类别内秩标准化零净敞口权重：与 §6 公式一致，保证 sum(w) = 0 且毛敞口 sum(|w|) = 1。"""
    s = score.dropna()
    r = s.rank()
    z = (r - r.mean()) / r.std(ddof=0)
    return z / z.abs().sum()
```

## 市场摩擦与数据需求

- **融资口径必须与 carry 口径对齐**：carry 是“融资成本之上”的收益。用期货持有要扣期货价格里隐含的融资价差，用保证金买 ETF 要扣券商借款利率，两者不可混用（推导与算例见 [风险平价](risk-parity.md) 的融资价差一节）。
- **曲线采样点与展期时点**：商品与债券的 carry 都对采样点敏感。商品在深度 contango 时远月盘口极薄，必须用跨年曲线算信号、用主力合约做执行；债券要用零息曲线合成期货，直接用票息债的到期收益率会在高票息品种上系统性高估斜率项。
- **期权 carry 的波动率口径**：公式中的 $\sigma_{t,\tau}$ 必须取同一时点的隐含波动率曲面；若用实现波动率替代，carry 会混入波动率风险溢价的变化，而不是纯粹的 Theta。
- **数据需求**：全期限曲线（至少前 6–12 个交割月）、1 个月与 3 个月远期点数、股息率与除息日历、信用曲线（CDS 或公司债零息曲线）、期权链的隐含波动率曲面，以及与之匹配的无风险利率（SOFR / T-Bill）用于扣除融资。

## 学术与实证表现边界

Koijen et al. (2018) 在八类资产上报告：单资产类别的多空 carry 组合年化夏普比率典型落在约 $0.5\text{–}0.9$（商品 carry 约 $0.63$）；跨资产 carry 的无条件相关性偏低，因此波动率加权的全球套息因子（GCAR）组合年化夏普显著高于 $1.0$（多资产分散规格约 $1.2\text{–}1.4$，经典规格约 $1.41$）。该组合的风险画像很特殊：无条件看像市场中性，但收益分布有显著超额峰度（厚尾），并在全球宏观衰退与流动性危机中跨资产同步回撤——夏普漂亮与尾部危险是同一枚硬币的两面。

需要克制的地方：该文的单资产夏普与 $c$ 的点估计不宜外推到其他样本、其他权重规格或更短子区间；$1.41$ 是特定经典规格的结果，不是“跨资产 carry 的固有夏普”。

## 失效方式与反面证据

1. **全球衰退与流动性危机中的跨资产同步回撤**：carry 的分散化在正常期成立，在资金流动性收紧时失效——2008 年秋全球金融危机、2020 年 3 月美元流动性枯竭与 2024 年 8 月日元套息平仓都出现多资产 carry 腿同步亏损（见 [2024 日元套息交易踩踏复盘](../../07-postmortems-cases/case-carry-trade-unwind-yen-2024.md)）。此时相关性趋 1，组合回撤接近单腿回撤，杠杆越高越危险。
2. **高胜率、低赔率的负偏度结构**：carry 组合多数月份小赚，少数月份巨亏。若用月度胜率或年度正收益比例评估，会系统性高估其质量；必须看偏度、超额峰度与最大回撤的恢复时间。
3. **商品 carry 的季节性与仓储伪信号**：天然气、农产品的新旧作切换会让近次月斜率反映固定季节差而非库存松紧；2020 年 4 月 WTI 负价格则说明极端仓储约束下“深 contango 做空”会遭遇结算机制失效（见 [商品套息](../commodities/commodity-term-structure.md)）。
4. **融资与执行摩擦吃掉信号**：零售端融资加价、期权买卖价差、远月合约滑点都直接冲减 carry；当单资产 carry 只有 1–2 个百分点而双边成本超过 50 bp 时，因子在扣除成本后可能归零。
5. **规格挖掘**：曲线采样点、滚降口径、是否做季节性调整、外汇用直接还是间接标价（符号错一次就整体反向），每一个选择都能显著改变横截面排序。跨资产 carry 的“稳健”来自多类别共识，不来自单一类别的最优参数。
6. **空头腿被政策转向逼空**：深度 contango 的空头腿在央行放水、供给中断或地缘冲突时被快速逼空，亏损速度远超正展期收益的积累速度。

## 原始研究与文献

- Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. & Vrugt, E. B. (2018). *Carry.* Journal of Financial Economics, 127(2), 197-225; NBER Working Paper No. 19325.
- Baz, J., Granger, N., Harvey, C. R., Le Roux, N. & Rattray, S. (2015). *Dissecting Investment Strategies in the Cross Section and Time Series.* Man Group / SSRN Working Paper 2695101.
- Ilmanen, A. (2011). *Expected Returns: An Investor's Guide to Harvesting Market Rewards.* Wiley.
- Ilmanen, A. (2022). *Investing Amid Low Expected Returns: Making the Most When Markets Offer the Least.* Wiley.

## 关联卡片

[外汇套息与美元套息](../currencies/fx-carry.md) · [国债现券-期货基差与资金套利](treasury-cash-futures-basis-and-fi-arbitrage.md) · [商品套息（期限结构 / Carry）](../commodities/commodity-term-structure.md) · [期货展期与连续合约构建](../commodities/futures-roll-and-continuous-contracts.md) · [价值 + 动量无处不在](value-and-momentum-everywhere.md) · [系统宏观与宏观动量](systematic-global-macro-and-macro-momentum.md) · [管理期货 CTA 基金层架构](managed-futures-cta-architecture.md) · [时间序列动量（TSMOM）](time-series-momentum.md) · [风险平价](risk-parity.md) · [固收与利率组合风险单位：DV01、关键利率久期（KRD）与凸性残差](../../05-risk-portfolio/fixed-income-risk-units-dv01-krd-convexity.md) · [相关性崩塌与分散化失效](../../05-risk-portfolio/correlation-breakdown-and-diversification.md) · [2024 日元套息交易踩踏复盘](../../07-postmortems-cases/case-carry-trade-unwind-yen-2024.md) · [国债收益率曲线量化：NS/NSS 拟合、PCA 蝶式与 Repo Specialness](../fixed-income/treasury-yield-curve-pca-butterflies-and-repo-specialness.md) · [利率互换多曲线、负互换利差、TIPS 通胀错价与 Swaption 波动率立方体](../fixed-income/irs-multicurve-ois-negative-swap-spreads-and-tips-inflation.md)
