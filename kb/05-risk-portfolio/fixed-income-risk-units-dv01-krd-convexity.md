---
id: risk-fixed-income-risk-units-dv01-krd-convexity
title: "固收与利率组合风险单位：DV01、关键利率久期（KRD）与凸性残差"
domain: 05-risk-portfolio
subdomain: fixed-income-risk
kind: concept
markets: [fixed-income, futures, multi-asset, equities]
tags: [dv01, pv01, key-rate-duration, krd, convexity, fixed-income, yield-curve, duration-hedge]
evidence: peer-reviewed
sources:
  - "Tuckman, B., & Serrat, A., Fixed Income Securities: Tools for Today's Markets (DV01, modified/effective duration, convexity, and curve risk)"
  - "Ho, T. S. Y. (1992), Key Rate Durations: Measures of Interest Rate Risks, The Journal of Fixed Income, Fall 1992"
updated: 2026-12-12
summary: "债券 ETF 与国债期货绝不可按名义本金配置：必须以 DV01 对齐基点风险；但总 DV01 为零只防平行移动，非平行曲线扭曲会通过关键利率久期（KRD）暴露产生巨额残差，大冲击下还须计入二阶凸性损益。"
---

# 固收与利率组合风险单位：DV01、关键利率久期（KRD）与凸性残差

> **核心判断**：在股票里 1 美元头寸的直观单位是名义本金，而在债券与利率期货里，**2 年期国债与 30 年期国债同等名义本金的利率风险相差近 10 倍**。独立量化在交易国债 ETF（如 `SHY / IEF / TLT`）或国债期货（`ZT / ZN / ZB`）时，必须改用 **DV01（每基点美元风险）** 做统一度量，同时用 **关键利率久期（KRD）** 捕捉曲线扭曲风险，用 **凸性（Convexity）** 修正大幅利率冲击下的二阶残差。

---

## 1. 从名义本金切换到 DV01 与二阶泰勒展开

依据 Tuckman 与 Serrat（*Fixed Income Securities*）标准定义，债券价格对收益率 $y$ 变动的一阶与二阶近似为：

$$\frac{\Delta P}{P} \approx -D_{\text{mod}}\,\Delta y + \frac{1}{2}\,C\,(\Delta y)^2$$

其中 $D_{\text{mod}}$ 为修正久期，$C = \frac{1}{P}\frac{d^2 P}{dy^2}$ 为凸性（此处 $\Delta y$ 以小数计，如 `+100 bps` 对应 `+0.01`）。将一阶敏感度折算为**收益率平行上升 1 个基点（`0.0001`）时的价格美元变动幅度**，即得到 **DV01**（在互换与信用债语境中常称 **PV01**）：

$$\text{DV01} = -\frac{dP}{dy}\times 10^{-4} \approx P \cdot D_{\text{mod}} \cdot 10^{-4}$$

**期货对冲手数换算**：对于实物交割国债期货（如 CBOT 10 年期国债期货 `ZN`），在最便宜可交割券（CTD）不变的局部假设下，单张期货合约的基点价值近似为：

$$\text{DV01}_{\text{fut}} \approx \frac{\text{DV01}_{\text{CTD}}}{\text{CF}_{\text{CTD}}},\qquad N_{\text{hedge}} = -\frac{\text{DV01}_{\text{port}}}{\text{DV01}_{\text{fut}}}$$

其中 $\text{CF}_{\text{CTD}}$ 为该 CTD 券的转换因子（Conversion Factor）。多资产/风险平价组合若直接把短债 ETF 和长债 ETF 按等名义本金配权，实质上是把几乎全部利率风险押在长债腿上。

---

## 2. 关键利率久期（KRD）：打破“平行移动”幻觉

经典修正久期与单一 DV01 隐含一个脆弱假设：**整条收益率曲线的所有期限同幅度平行移动**。现实中收益率曲线频繁发生**陡峭化（Steepening）、平坦化（Flattening）与蝶式弯曲（Butterfly）**。

Thomas Ho（1992，*The Journal of Fixed Income*）提出**关键利率久期（Key Rate Duration, KRD）**：在收益率曲线上选取一组关键期限顶点（如 `2Y / 5Y / 10Y / 30Y`），仅将第 $k$ 个顶点的即期利率作局部三角扰动 $\Delta y_k$（向相邻顶点线性衰减至 0），定义该点的局部久期：

$$\text{KRD}_k = -\frac{1}{P}\frac{\partial P}{\partial y_k},\qquad \text{KRDV01}_k = P \cdot \text{KRD}_k \cdot 10^{-4}$$

Ho 框架的核心代数守恒律是**可加性**：全部顶点关键利率久期之和等于债券的有效总久期：

$$\sum_{k} \text{KRD}_k = D_{\text{eff}}$$

由此，非平行冲击向量 $\Delta \mathbf{y} = (\Delta y_1, \dots, \Delta y_K)^\top$ 下的一阶组合损益为向量内积：

$$\Delta \text{PnL}_{\text{1st}} \approx -\sum_{k=1}^{K} \text{KRDV01}_k \cdot \Delta y_k^{\text{(bps)}}$$

---

## 3. 数值算例：总 DV01 = 0 的“子弹 vs 哑铃”在曲线扭曲与大冲击下的双残差

构造一个面向实战的经典对冲组合：**做多 `$1,000,000` 10Y 子弹组合（Bullet）+ 做空等名义额、等总 DV01 的 2Y/30Y 哑铃组合（Barbell）**。

- **Bullet（10Y）**：名义额 `$1,000,000`，$D_{10} = 8.0$，$\text{DV01}_B = 800\ \text{USD/bp}$，凸性 $C_B = 75.0$，KRD 集中于 10Y 顶点 `(0, 8.0, 0)`；
- **Barbell（2Y + 30Y）**：2Y 腿 $D_2 = 1.9, C_2 = 4.5$；30Y 腿 $D_{30} = 18.0, C_{30} = 390.0$。为使总名义额同为 `$1,000,000` 且总久期匹配 `8.0`，解 $1.9 w_2 + 18.0 (1 - w_2) = 8.0$：
  - $w_2 = 10.0 / 16.1 \approx 62.1118\%$（名义 `$621,118`，$\text{KRDV01}_{2Y} = 118.01\ \text{USD/bp}$）；
  - $w_{30} = 6.1 / 16.1 \approx 37.8882\%$（名义 `$378,882`，$\text{KRDV01}_{30Y} = 681.99\ \text{USD/bp}$）；
  - Barbell 总 $\text{DV01} = 118.01 + 681.99 = 800.00\ \text{USD/bp}$，加权凸性 $C_{\text{barbell}} = 0.621118 \times 4.5 + 0.378882 \times 390.0 = 150.56$。

于是“多 Bullet + 空 Barbell”的**净总 DV01 精确等于 `$0.00/bp`**，但它的 KRD 向量与净凸性均严重非零：

| 情景冲击 | 曲线变动 | 总 DV01 预期损益 | 真实一阶 KRD / 二阶凸性损益 | 风险来源 |
| :--- | :--- | ---: | ---: | :--- |
| **平坦化扭曲（Flattener）** | 2Y `+25 bps`、10Y `0`、30Y `-25 bps` | `$0` | **`-$14,099.38`** | 多 2Y 空 30Y 的 KRDV01 错配：`-(+118.01×25 - 681.99×25)` 对空头 Barbell 取反 |
| **陡峭化扭曲（Steepener）** | 2Y `-25 bps`、10Y `0`、30Y `+25 bps` | `$0` | **`+$14,099.38`** | 同上对称符号 |
| **大幅平行上移** | 全曲线 `+100 bps`（`+0.01`） | `$0` | **`-$3,777.95`** | 净凸性为负（$75.0 - 150.559 = -75.559$），$\frac{1}{2}(-75.559)(0.01)^2 \times 10^6$ |

```python
w2 = (18.0 - 8.0) / (18.0 - 1.9)
w30 = 1.0 - w2
dv01_2, dv01_10, dv01_30 = 1e6 * w2 * 1.9 * 1e-4, 1e6 * 8.0 * 1e-4, 1e6 * w30 * 18.0 * 1e-4
# Long Bullet (10Y) - Short Barbell (2Y + 30Y): net KRDV01 vector = [-dv01_2, +dv01_10, -dv01_30]
net_krdv01 = (-dv01_2, dv01_10, -dv01_30)
assert abs(sum(net_krdv01)) < 1e-9
flattener_pnl = -(net_krdv01[0] * 25 + net_krdv01[1] * 0 + net_krdv01[2] * (-25))
c_net = 75.0 - (w2 * 4.5 + w30 * 390.0)
conv_pnl_100bp = 0.5 * c_net * (0.01 ** 2) * 1e6
print(f"flattener={flattener_pnl:.2f}, conv_100bp={conv_pnl_100bp:.2f}")  # -14099.38, -3777.95
```

**结论**：只盯总 DV01 等于 0 是一种危险的盲视。净凸性为负的组合在利率双向大幅剧震时都会系统性失血（类似做空 Gamma），而 KRD 敞口不归零的“久期中性”组合实质上是在重仓押注曲线斜率。

---

## 4. 失效方式与反面证据

1. **含权债与 MBS 的负凸性陷阱**：可赎回公司债与美国机构按揭支持证券（MBS）因借款人提前还款期权，在利率下行时久期骤缩、上行时久期拉长（Extension Risk），凸性为负；此时修正久期失效，必须使用期权调整有效久期（Effective Duration）与有效 KRD；
2. **国债期货的 CTD 切换跳跃**：当收益率穿过名义票面利率附近区间时，期货交割篮子里的最便宜可交割券（CTD）会从短久期券跳切至长久期券，导致期货隐含 DV01 发生阶跃变化，静态转换因子对冲比瞬间失真；
3. **信用债的利率久期 vs 信用利差久期（CS01）解耦**：高收益债 ETF（如 `HYG`）在危机中常出现“国债利率下行 + 信用利差暴走”的反向共振；用国债期货按名义 DV01 对冲信用债，在风险爆发日不仅对冲不住，还可能因双腿背离造成双边亏损；
4. **通胀挂钩债（TIPS）的实义久期错配**：TIPS 对冲的是真实利率（Real Yield），其对名义国债利率的敏感度受盈亏平衡通胀（Breakeven Inflation）的经验 Beta 支配，不可直接把 TIPS 实际久期与名义国债久期按 1:1 抵消。

---

## 关联卡片

- [跨资产套息与全球套息因子（含债券修正久期与滚降）](../02-strategies/multi-asset/cross-asset-carry-and-global-carry-factor.md)
- [国债现券-期货基差与固收结构套利](../02-strategies/multi-asset/treasury-cash-futures-basis-and-fi-arbitrage.md)
- [随机波动率、Heston/SABR 与 QuantLib 固收定价](../01-foundations/stochastic-volatility-heston-sabr-and-quantlib.md)
- [VaR、CVaR 与极端压力测试](var-cvar-and-stress-testing.md)
- [国债收益率曲线量化：NS/NSS 拟合、PCA 蝶式与 Repo Specialness](../02-strategies/fixed-income/treasury-yield-curve-pca-butterflies-and-repo-specialness.md)
- [利率互换多曲线、负互换利差、TIPS 通胀错价与 Swaption 波动率立方体](../02-strategies/fixed-income/irs-multicurve-ois-negative-swap-spreads-and-tips-inflation.md)
- [公司债横截面因子、CDS 负基差套利与 TRACE 场外执行微结构](../02-strategies/fixed-income/corporate-bond-factors-cds-negative-basis-and-otc-execution.md)
- [Agency MBS 量化：负凸性、提前偿付 OAS、UMBS TBA 与 Dollar Roll 融资](../02-strategies/fixed-income/agency-mbs-negative-convexity-prepayment-oas-and-tba-rolls.md)
