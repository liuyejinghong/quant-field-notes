---
id: strat-vix-futures-basis
title: "VIX 期货基差与展期收益"
domain: 02-strategies
subdomain: options-volatility
kind: strategy
markets: [options, equities]
tags: [options-volatility, vix, futures, basis, roll-yield, contango, backwardation]
evidence: peer-reviewed
sources:
  - "Simon, D. P. & Campasano, J. (2014). *The VIX Futures Basis: Evidence and Trading Strategies.* Journal of Derivatives, 21(3), 54-69."
  - "Eraker, B. & Wu, Y. (2017). *Explaining the Negative Returns to Volatility Claims: An Equilibrium Approach.* Journal of Financial Economics, 125(1), 72-98."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "交易 VIX 期货期限结构相对现货 VIX 的升贴水基差，升水时做空近月期货并用股指期货对冲股票 Beta 收割正展期收益，倒挂时反手做多；最大致命伤是波动率单日翻倍引发的强平与流动性断层。"
---

# VIX 期货基差与展期收益

> **核心判断**：VIX 期货基差是波动率风险溢价在单一流动性期货上的最直接映射——常态下近月期货长期处于升水（Contango）并向现货衰减，但**VIX 现货不可直接交易**，因此基差并非无风险套利；未对冲大盘 Beta 或过度加杠杆的空头在波动率单日翻倍（如 2018 年 2 月、2020 年 3 月）时会直接穿透止损线归零。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🔴 高级 | 数日至数周（随每日基差与期限结构动态切换） | CBOE VIX 期货（VX1 / VX2）、E-mini S&P 500 期货（ES，用于 Beta 对冲） |

## 核心机制与经济逻辑

现货 VIX 指数反映的是标普 500 期权未来 30 天的无模型隐含波动率，本身不可直接买卖；市场通过 CBOE 的 VIX 期货（UX/VX 合约）交易未来某一结算日的 VIX 预期。由于 VIX 具有强烈的均值回归特征且充当股市危机保险，其期货曲线呈现出鲜明的双态结构：

- **常态升水（Contango，占历史交易日约 $75\%\text{–}80\%$）**：当现货 VIX 处于低位（如 $12\text{–}18$）时，远月 VIX 期货包含两层溢价——对未来波动率均值回归的预期，以及投资者为远期尾部保护支付的负波动率风险溢价（Eraker & Wu, 2017）。只要股市未崩盘，期货价格随到期日临近持续向下滑向现货，空头赚取“展期收益（Roll Yield）”。
- **恐慌倒挂（Backwardation，占历史约 $15\%\text{–}20\%$）**：当危机爆发推升现货 VIX 飙至 $30+$ 时，市场预期恐慌将在数月内缓和，近月与次月期货低于现货 VIX；此时做空期货面临逆向展期损耗，反而往往是多头回归或危机对冲的有利窗口。

## 精确信号公式与数学定义

1. **每日隐含展期基差（Simon & Campasano, 2014）**：设 $t$ 日近月（或次月）VIX 期货价格为 $F_{t,T}$，现货 VIX 为 $V_t$，距最终结算日剩余交易日为 $N_t$，定义单位交易日基差（Daily Roll）：

$$B_t = \frac{F_{t,T} - V_t}{N_t}$$

也可使用无现货同步偏差的**跨月期限斜率（Term Structure Slope）**，以 $F_1, F_2$ 分别表示近月与次月 VIX 期货价格：

$$S_{12,t} = \frac{F_{2,t} - F_{1,t}}{F_{1,t}}$$

2. **股票 Beta 中性对冲比率**：由于 VIX 期货与标普 500 指数存在强烈的负相关性（相关系数约 $-0.75$ 至 $-0.85$），纯做空 VIX 期货本质上隐含了大量做多标普 500 的方向风险。Simon & Campasano (2014) 通过滚动回归估计每手 VIX 期货对 E-mini S&P 500 期货（ES）的对冲比率 $h_t$：

$$\Delta F_{t,\text{VX}} = \alpha + \beta_t \, \Delta F_{t,\text{ES}} + \varepsilon_t \implies h_t = -\hat{\beta}_t \cdot \frac{\text{Multiplier}_{\text{VX}}}{\text{Multiplier}_{\text{ES}}}$$

（其中 VX 乘数为 `$1,000/点`，ES 乘数为 `$50/点`；经验上做空 1 手近月 VX 需同步做空约 $0.25\text{–}0.55$ 手 ES 以剥离股市方向敞口，具体随期限与波动率水平动态变化）。

## 组合构建、权重与执行规则

| 参数维度 | Simon-Campasano 基准规则 | 机构实盘防爆仓加固版 |
|---|---|---|
| 做空触发阈值 | $B_t > +0.10\text{ 点/交易日}$ | $B_t > +0.10$ 且 $S_{12,t} > +4\%$，并叠加现货 VIX $< 25$ 过滤 |
| 做多触发阈值 | $B_t < -0.10\text{ 点/交易日}$ | $B_t < -0.15$ 且 $S_{12,t} < -3\%$（恐慌倒挂期反手做多或空仓观望） |
| 合约选择与展期 | 近月 VX1，在到期前 $5$ 个交易日切换至 VX2 | 优先交易**次月 VX2 或加权 30 天恒定期限组合**，规避 VX1 到期前最后一周的高 Gamma 剧烈跳动 |
| 杠杆与尾部封顶 | 按固定名义规模交易 | 单倍以下名义敞口（$\le 0.5\times$ NAV）；空头仓位必须配套买入虚值 VIX Call（如 $35\text{–}45$ Strike）封顶最大跳空损失 |

```python
# VIX 期货每日基差信号与 ES Beta 对冲手数计算
def vix_basis_signal(vx1, vx2, spot_vix, days_to_exp, beta_vx_on_es, nav, max_notional_pct=0.35):
    daily_roll = (vx1 - spot_vix) / max(days_to_exp, 1)
    slope_12 = (vx2 - vx1) / vx1
    if daily_roll > 0.10 and slope_12 > 0.04 and spot_vix < 25.0:
        direction = -1  # 做空 VIX 期货收割升水
    elif daily_roll < -0.15 and slope_12 < -0.03:
        direction = +1  # 倒挂期做多或保护
    else:
        return 0, 0.0
    vx_contracts = int((nav * max_notional_pct) // (vx1 * 1000.0)) * direction
    # 若做空 VX（direction=-1），beta<0，为对冲隐含的多头股市 Beta 需同步做空 ES
    es_hedge = vx_contracts * beta_vx_on_es * (1000.0 / 50.0)
    return vx_contracts, round(es_hedge, 2)
```

## 市场摩擦与数据需求

- **非同步收盘与现货计算偏差**：VIX 期货交易至美东 16:15（及几乎全天候夜盘），而现货 VIX 基于 SPX 期权在 16:00 附近收口；若用不同步时间戳计算 $F_{t,T} - V_t$ 会引入严重的假信号。
- **反杠杆 ETP（SVXY/VXX）的隐形路径依赖**：散户常以 VXX/UVXY/SVXY 替代 VIX 期货，但此类 ETP 每日按固定比例从 VX1 展期至 VX2 且存在管理费与再平衡冲击（每日 16:00 集中调仓）；此外，做空 VXX 面临券商高昂融券费与危机期强制召回（Buy-in）。
- **数据需求**：CBOE VIX 期货全期限（VX1–VX6）精确 16:00 同步快照与结算价、现货 VIX、精确结算日历（SOQ 特别开盘报价日）以及同期 ES 期货分钟级序列。

## 学术与实证表现边界

Simon & Campasano (2014) 对 2006–2011 年样本检验表明，按每日基差 $\pm 0.10$ 阈值交易并用 ES 动态对冲 Beta 后，空头升水策略在不承担净股市 Beta 暴露的前提下获得了高度显著的正收益（空头交易日均收益约 $0.25\%\text{–}0.35\%$，且在 2008 年危机期因倒挂切换至多头而规避了灭顶之灾）。但在 2012–2024 年样本外检验中，单纯以静态阈值做空 VIX 期货的夏普比率高度受少数极端事件支配：剔除 2018 年 2 月与 2020 年 3 月时夏普常超 $1.5$，纳入极端事件后无保护空头几乎腰斩，而带虚值 VIX Call 保护的机构版本净夏普回落至 $0.6\text{–}1.0$。

## 失效方式与反面证据

1. **2018 年 2 月 Volmageddon 负反馈踩踏**：2018 年 2 月 5 日标普 500 仅下跌 $4.1\%$，但 VIX 期货在盘后暴涨超 $100\%$（从约 $16$ 飙升至 $33+$），反向 ETP（XIV、SVXY）的机械尾盘再平衡买盘引发极端流动性枯竭，XIV 盘后收盘指示性净值较前日收盘跌超 $96\%$（较当日 16:00 常规收盘约 \$99 暴跌约 $95.7\%$ 至 \$4.22）触发终止条款清盘——证明常规止损单在 VIX 跳空面前彻底失效。
2. **危机初段升水转倒挂的“假升水陷阱”**：2020 年 2 月下旬及 2024 年 8 月 5 日日元套息踩踏前夜，VIX 期货仍处于微弱升水（$B_t > 0.10$），系统仍维持空头仓位；短短 2–3 个交易日内 VIX 垂直翻倍，空头在信号翻转为倒挂之前即承受 $30\%\text{–}60\%$ 巨亏。
3. **对冲比率 $\beta_t$ 非线性破裂**：常态下 ES 与 VX 呈近似线性负相关，但剧烈崩盘时 VIX 呈现强凸性（标普每多跌 $1\%$，VIX 加速飙升），按历史滚动窗口估算的线性 ES 对冲比率严重不足（Under-hedged），导致“看似 Beta 中性”的组合在暴跌日出现巨额净空头亏损。

## 原始研究与文献

- Simon, D. P. & Campasano, J. (2014). *The VIX Futures Basis: Evidence and Trading Strategies.* Journal of Derivatives, 21(3), 54-69.
- Eraker, B. & Wu, Y. (2017). *Explaining the Negative Returns to Volatility Claims: An Equilibrium Approach.* Journal of Financial Economics, 125(1), 72-98.

## 关联卡片

[无模型 VIX 指数计算](vix-model-free-calculation.md) · [波动率风险溢价（卖出看跌期权）](volatility-risk-premium.md) · [波动率曲面、远期方差与做市商 Gamma 流向](vol-surface-rv-forward-vol-vvix-and-dealer-flows.md) · [2018 波动率末日（XIV）复盘](../../07-postmortems-cases/case-volmageddon-xiv-2018.md) · [离散度交易](dispersion-trading.md)
