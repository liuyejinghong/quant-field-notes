---
id: sys-strategy-capacity-ceiling-and-sqrt-impact-decay
title: "中低频策略容量上限估算：平方根冲击律、净夏普衰减曲线与最薄腿瓶颈"
domain: 06-research-systems
subdomain: capacity
kind: concept
markets: [equities, futures, crypto-perp, multi-asset]
tags: [capacity, market-impact, square-root-law, sharpe-decay, turnover, liquidity]
evidence: peer-reviewed
sources:
  - "Frazzini, A., Israel, R. & Moskowitz, T. J. (2018), Trading Costs, SSRN Working Paper 3229719"
  - "Novy-Marx, R. & Velikov, M. (2016), A Taxonomy of Anomalies and Their Trading Costs, Review of Financial Studies, 29(1), 104–147"
  - "Toth, B., Lemperiere, Y., Deremble, C., de Lataillade, J., Kockelkoren, J. & Bouchaud, J.-P. (2011), Anomalous Price Impact and the Critical Nature of Liquidity in Financial Markets, Physical Review X, 1(2), 021006"
  - "Donier, J., Bonart, J., Mastromatteo, I. & Bouchaud, J.-P. (2015), A fully consistent, minimal model for non-linear market impact, Quantitative Finance, 15(7), 1109–1121"
  - "Sato, Y. & Kanazawa, K. (2025), Strict Universality of the Square-Root Law in Price Impact across Stocks: A Complete Survey of the Tokyo Stock Exchange, Physical Review Letters, 135(25), 257401 (arXiv:2411.13965v3)"
  - "Maitrier, G., Loeper, G., Kanazawa, K. & Bouchaud, J.-P. (2026), The double square-root law: Evidence for the mechanical origin of market impact using Tokyo Stock Exchange data, Quantitative Finance, 26(4), 491–503 (arXiv:2502.16246)"
  - "Avramov, D., Bongaerts, D., Crego, J. A. & Kvaerner, J. S. (2026), The Capacity of Equity Anomalies, SSRN Working Paper 7524338 (working paper; 经 Quantpedia 摘要核验，未同行评审)"
updated: 2026-12-21
summary: "平方根冲击律给出中低频策略容量的闭式理论上限：净夏普随 AUM 按平方根下降，换手翻 4 倍令盈亏平衡容量降至 1/64，实际可部署容量还受单笔参与率与最薄腿有效流动性封顶。"
---

# 中低频策略容量上限估算：平方根冲击律、净夏普衰减曲线与最薄腿瓶颈

> **核心判断**：容量不是“资金大了滑点线性变差”，而是平方根冲击律与换手率共同决定的凸形净夏普衰减（$\text{SR}_{\text{net}}(A)=\text{SR}_0-\beta\sqrt{A}$ 二阶导 $>0$，边际衰减先快后慢）。盈亏平衡容量 $A_{\text{BE}}$、目标净夏普容量 $A_{\text{th}}$ 与美元净利最大化容量 $A_{\text{opt}}=\frac{4}{9}A_{\text{BE}}$ 只是闭式理论口径；实际可部署资金取 $\min(\text{闭式容量}, \text{最薄腿/参与率瓶颈})$，单笔 $x/V$ 远超平方根律标定区间时闭式解不可直接部署。

## 1. 平方根冲击律与机械起源证据

对母单美元金额 $Q$、同口径日成交额 $V$、日波动率 $\sigma_d$ 的资产，典型平均价格冲击为：

$$\mathbb{E}\!\left[\frac{\Delta p}{p}\right]=Y\,\sigma_d\sqrt{\frac{Q}{V}}.$$

- **理论机制**：Toth et al. (2011, *PRX* 1(2):021006) 从潜在订单簿流动性动力学预测平均供需曲线呈 V 形并在当前价附近消失，对应凹形平方根冲击；Donier et al. (2015, *QF* 15(7):1109–1121) 基于局部线性潜在订单簿（LLOB）建立最小非线性冲击模型，并给出无价格操纵一致条件。二者主要刻画常态流动性，未涵盖极短尺度新闻跳跃与危机期做市商集体撤单的流动性断崖。
- **最新严格普适性证据**：Sato & Kanazawa (2025, *PRL* 135(25):257401) 覆盖东京证交所全部账户、全流动性股票约 8 年数据，在交易员个体层得到冲击幂指数 $\delta$ 的样本均值 $\langle\delta^{(i)}\rangle=0.493\pm0.0050$、离散度 $\sigma=0.177$；股票层与个体层均支持 $\delta=1/2$ 严格普适，并拒绝 GGPS 与 FGLW 非普适模型。但指数普适不等于前置系数 $c_s$ 或 $Y$ 全市场相同；不得把股票样本系数直接套用于加密薄盘。
- **双重平方根与机械起源**：Maitrier et al. (2026, *Quantitative Finance* 26(4):491–503) 提出双重平方根律：子单层冲击对成交量平方根，元订单层再经逆平方根聚合，支持价格冲击的机械起源，与强调信息含量的解释相反；其样本细节不能外推为所有市场常数。
- **实盘成本与异象费用**：Frazzini, Israel & Moskowitz (2018, SSRN 3229719) 使用 `1.7 万亿美元` 实盘成交数据，覆盖 `21` 个发达股票市场、`19` 年；其低成本来自耐心拆单与主动提供流动性，不能外推到散户、激进 Taker 或加密山寨币；分策略容量结果依赖其样本与执行假设，不能当作通用容量表。Novy-Marx & Velikov (2016, *RFS* 29(1):104–147) 系统研究异象扣交易成本后的表现与成本缓释技术，说明毛 Alpha 必须扣除真实换手摩擦后才可讨论容量，但精确美元容量表同样受样本与执行假设约束。

### 异象容量实证（工作论文）

Avramov, Bongaerts, Crego & Kvaerner (2026, SSRN Working Paper 7524338) 用 NYSE TAQ 2010–2023 的股票-日价差、价格冲击与流动性补充估计，测算 35 个特征异象与多空因子的容量（扣除交易成本后市场对冲收益仍高于现金前可部署的资本）。结果显示：毛 Alpha 最高的多头腿各自仅支撑不到 \$20 亿，而毛 Alpha 较低的盈利能力（profitability）与现金流（cash-flow）因子策略可支撑 \$200–330 亿；正容量因子中位数为 \$15.3 亿。价格冲击通过换手与流动性造成分化：短期反转月换手 1.8 次、在 \$100 亿规模下月冲击 1.6%；Amihud 月换手仅 0.12 次，但因流动性差月冲击仍达 1.2%。允许更慢的部分调整（$\tau<1$）会把因子容量中位数提高 13 倍，价值加权 ML 组合从 \$1.77 亿升至 \$190 亿，等权从 \$1,300 万升至 \$13 亿，排名相关系数 0.93。该文为非同行评审工作论文，数字经 Quantpedia 摘要核验；美元容量结论仅限美国股票与 TAQ 样本，不能当作普适容量表。

## 2. 净夏普随 AUM 衰减的严格推导

设策略 AUM 为 $A$（美元），年化换手率 $\text{TO}_{\text{ann}}$（买卖双边合计年成交名义 / AUM；若误代单边口径，因三次方关系会使 $A_{\text{BE}}$ 高估 $2^3=8$ 倍），每年再平衡 $N_d$ 次（如日频 `252`），标的平均日成交额 $V$，策略年化波动率 $\sigma_p$，毛夏普 $\text{SR}_0$。每次再平衡的平均下单金额为：

$$x=\frac{A\,\text{TO}_{\text{ann}}}{N_d}.$$

按平方根冲击律，每次成交的相对冲击成本为 $Y\sigma_d\sqrt{x/V}$；一年 $N_d$ 次成交折算为对 AUM 的年度收益拖累：

$$c(A)=N_d\cdot\frac{x}{A}\cdot Y\sigma_d\sqrt{\frac{x}{V}}=Y\sigma_d\,\text{TO}_{\text{ann}}^{3/2}\sqrt{\frac{A}{N_d V}}.$$

因此净夏普随 AUM 呈平方根衰减：

$$\text{SR}_{\text{net}}(A)=\frac{\text{SR}_0\sigma_p-c(A)}{\sigma_p}=\text{SR}_0-\beta_{\text{cap}}\sqrt{A},\qquad \beta_{\text{cap}}=\frac{Y\sigma_d\,\text{TO}_{\text{ann}}^{3/2}}{\sigma_p\sqrt{N_d V}}.$$

量纲自检：$[\beta_{\text{cap}}]=\text{美元}^{-1/2}$、$[\sqrt{A}]=\text{美元}^{1/2}$，乘积无量纲；定义域要求 $\text{SR}_0>0$、$A\ge0$，且假设 $\sigma_p$ 不随 AUM 改变。换手率通过 $\text{TO}_{\text{ann}}^{3/2}$ 进入冲击系数，再在容量公式中平方：**换手翻 4 倍使 $\beta_{\text{cap}}$ 乘 $4^{3/2}=8$，盈亏平衡容量按 $4^{-3}=1/64$ 暴跌**。

## 3. 三种容量定义与闭式解

| 容量口径 | 定义 | 闭式解 | 含义 |
| :--- | :--- | :--- | :--- |
| **盈亏平衡容量** | $\text{SR}_{\text{net}}(A)=0$ | $A_{\text{BE}}=\left(\dfrac{\text{SR}_0}{\beta_{\text{cap}}}\right)^2$ | 再放大就转为负净夏普的硬天花板 |
| **目标净夏普容量** | $\text{SR}_{\text{net}}(A)=\text{SR}_{\min}$ | $A_{\text{th}}=\left(\dfrac{\text{SR}_0-\text{SR}_{\min}}{\beta_{\text{cap}}}\right)^2$ | 满足最低可接受净夏普的资金上限；要求 $\text{SR}_{\min}<\text{SR}_0$ |
| **美元净利最大化容量** | $\max_{A\ge0} A\sigma_p\text{SR}_{\text{net}}(A)$ | $A_{\text{opt}}=\dfrac{4}{9}A_{\text{BE}}$ | 绝对美元利润峰值；此时净夏普仍剩 $\text{SR}_0/3$，超出后利润反降 |

推导：年度美元净利 $P(A)=A\sigma_p(\text{SR}_0-\beta_{\text{cap}}\sqrt{A})$，一阶条件

$$P'(A)=\sigma_p\left(\text{SR}_0-\frac{3}{2}\beta_{\text{cap}}\sqrt{A}\right)=0\ \Rightarrow\ \sqrt{A}=\frac{2\text{SR}_0}{3\beta_{\text{cap}}}\ \Rightarrow\ A_{\text{opt}}=\frac{4}{9}A_{\text{BE}},$$

且 $P''(A)=-\frac{3}{4}\sigma_p\beta_{\text{cap}}/\sqrt{A}<0$ 确认最大值。代入 $A_{\text{opt}}$ 得 $\text{SR}_{\text{net}}=\text{SR}_0-\frac{2}{3}\text{SR}_0=\text{SR}_0/3$。因此当目标净夏普恰好设为 $\text{SR}_0/3$ 时，$A_{\text{th}}=A_{\text{opt}}$；若 $\text{SR}_{\min}>\text{SR}_0/3$，目标容量先于利润峰值到达；若 $\text{SR}_{\min}<\text{SR}_0/3$，$A_{\text{th}}>A_{\text{opt}}$，但此时继续加资金已经在牺牲绝对美元利润。上述 $A_{\text{BE}}$、$A_{\text{th}}$、$A_{\text{opt}}$ 均建立在平方根冲击律外推上，只在单笔参与率 $x/V$ 位于该律标定区间内才有意义，因此闭式容量仅为理论上限；实际可部署容量取 $\min(\text{闭式容量}, \text{最薄腿/参与率瓶颈})$。此外，$A_{\text{opt}}$ 仅最大化冲击后美元净利，未扣除资金机会成本/融资成本。

## 4. 多标的篮子最薄腿瓶颈与有效流动性折算

组合包含多个标的时，每个标的 $i$ 的权重为 $|w_i|$、该腿年化换手率为 $\text{TO}_{\text{ann},i}$（以该腿名义 $|w_i|\cdot A$ 为基数）、每年可执行再平衡窗口数为 $N_{\text{rebal}}$、窗口内有效日成交额为 $V_{\text{eff},i}$，单窗口参与率上限为 $\phi_{\max}$；组合总换手关系为 $\text{TO}_{\text{ann}}=\sum_i |w_i|\,\text{TO}_{\text{ann},i}$。要求每条腿的单次调仓金额不超过 $\phi_{\max}V_{\text{eff},i}$，得到：

$$A_{\text{basket}}^{\max}=\min_i\frac{\phi_{\max}\,V_{\text{eff},i}\,N_{\text{rebal}}}{|w_i|\,\text{TO}_{\text{ann},i}}.$$

这是“最薄腿瓶颈”：限制组合规模的往往不是平均流动性或最高换手资产，而是 $V_{\text{eff},i}/(|w_i|\text{TO}_{\text{ann},i})$ 最小的那条腿。闭式容量仅为理论上限，最终可部署容量必须取 $\min(\text{闭式容量}, \text{最薄腿/参与率瓶颈})$。加密与薄盘衍生品必须把标称成交量折算为 $V_{\text{eff}}$：扣除对倒刷量、幽灵挂单与危机期撤单后的真实深度。危机期 $\sigma_d$ 线性飙升，而成交量 $V$ 改善只按平方根进入冲击系数；由 $A_{\text{BE}}\propto V/\sigma_d^2$，若 $\sigma_d$ 翻倍而 $V$ 未同步增至 `4` 倍，容量反而缩水（例如 $V\times2$、$\sigma_d\times2$ 时 $A_{\text{BE}}$ 减半）。

```mermaid
flowchart TD
    A["策略毛夏普 SR0 与年换手 TO_ann"] --> B["平方根冲击系数 β_cap"]
    V["有效日成交量 V_eff 与日波动 σ_d"] --> B
    B --> C["净夏普曲线 SR_net(A)=SR0-β√A"]
    C --> D["盈亏平衡容量 A_BE"]
    C --> E["目标净夏普容量 A_th"]
    C --> F["美元净利最优容量 A_opt=4/9 A_BE"]
    D --> G["多标的篮子最薄腿 min_i"]
    E --> G
    F --> G
    G --> H["最终部署上限：min(闭式容量, 最薄腿瓶颈)"]
```

## 5. Python 数值验算

```python
import math

Y, sigma_d, TO, sigma_p, N, V, SR0 = 1.0, 0.02, 4.0, 0.05, 252, 1e8, 1.5  # Y=1.0 为教学示意值
beta = Y * sigma_d * TO**1.5 / (sigma_p * math.sqrt(N * V))
A_BE = (SR0 / beta)**2
A_th = ((SR0 - 0.5) / beta)**2
A_opt = 4 / 9 * A_BE
print("beta", f"{beta:.4e}", "A_BE", f"{A_BE:.4e}",
      "A_th", f"{A_th:.4e}", "A_opt", f"{A_opt:.4e}")
print("SR at opt", round(SR0 - beta*math.sqrt(A_opt), 4))
x_opt, x_be = A_opt * TO / N, A_BE * TO / N
print("participation", "A_opt x/V %", round(x_opt / V * 100, 1),
      "A_BE x/V %", round(x_be / V * 100, 1))

TO4 = 16.0
beta4 = Y * sigma_d * TO4**1.5 / (sigma_p * math.sqrt(N * V))
A_BE4 = (SR0 / beta4)**2
print("turnover x4", round(beta4/beta, 2), f"{A_BE4:.4e}",
      "ratio", round(A_BE4/A_BE, 6))

phi = 0.01
leg1 = phi * 100e6 * 252 / (0.7 * 4.0)
leg2 = phi * 5e6 * 252 / (0.3 * 2.0)
print("legs", f"{leg1:.4e}", f"{leg2:.4e}", "basket", f"{min(leg1, leg2):.4e}")

sigma_c = 0.04
beta_c = Y * sigma_c * TO**1.5 / (sigma_p * math.sqrt(N * 2e8))
A_BE_c = (SR0 / beta_c)**2
print("crisis", f"{A_BE_c:.4e}", "ratio", round(A_BE_c/A_BE, 4))

for mult in (0.5, 1.0, 1.5):
    A = mult * A_opt
    srnet = SR0 - beta * math.sqrt(A)
    print("A/A_opt", round(mult, 2), "SRnet", round(srnet, 4),
          "profit", f"{A*sigma_p*srnet:.4e}")
```

输出校验：基准算例取 $Y=1.0$ 仅为教学示意值（并非普适实测常数）；$\beta_{\text{cap}}=2.0158\times10^{-5}$、$A_{\text{BE}}=5.5371\times10^9$ 美元、$A_{\text{th}}=2.4609\times10^9$ 美元、$A_{\text{opt}}=2.4609\times10^9$ 美元，且 $\text{SR}_{\text{net}}(A_{\text{opt}})=0.5000=\text{SR}_0/3$，验证 $A_{\text{opt}}=\frac{4}{9}A_{\text{BE}}$ 与目标净夏普 `0.5` 时的 $A_{\text{th}}=A_{\text{opt}}$。单笔下单占日成交额比例 $x/V$ 在 $A_{\text{opt}}$ 处为 `39.1%`、在 $A_{\text{BE}}$ 处为 `87.9%`，远超平方根律常规标定区间与 `market-impact-kyle-amihud-sqrt.md` 的 `0.5% ADV` 准入线，故闭式容量仅为理论上限，实际可部署容量取 $\min(\text{闭式容量}, \text{最薄腿/参与率瓶颈})$；$A_{\text{opt}}$ 未扣除资金机会成本。换手从 `4` 倍升至 `16` 倍后 $\beta$ 乘 `8`，$A_{\text{BE}}$ 降至 `8.6517e7` 美元（原值 `1/64`）。最薄腿算例两腿容量分别为 `9.0000e7` 与 `2.1000e7` 美元，组合上限 `2.1000e7` 美元。危机情景 $V$ 翻倍且 $\sigma_d$ 翻倍时 $A_{\text{BE}}$ 降至 `2.7686e9` 美元（减半）。美元净利在 $0.5A_{\text{opt}}$、$A_{\text{opt}}$、$1.5A_{\text{opt}}$ 分别为 `4.8782e7`、`6.1523e7`、`5.0804e7`，验证超过 $A_{\text{opt}}$ 后绝对利润反降。

## 6. 失效方式与边界

1. **把指数普适当系数普适**：Sato & Kanazawa 支持 $\delta=1/2$ 严格普适，但前置系数 $c_s$ 或 $Y$ 跨标的、跨市场异质；直接把股票样本系数套到加密薄盘会系统性偏乐观。
2. **用顶级机构实盘成本外推**：Frazzini et al. 的 `1.7 万亿美元` 账本包含耐心拆单与被动执行，不能外推到散户、激进 Taker、山寨币或高紧迫度止损；其分策略容量结果不能脱离样本与执行假设直接外推。
3. **忽略危机流动性断崖**：LLOB 与平方根冲击模型主要刻画常态；危机期做市商集体撤单、$\sigma_d$ 线性飙升与 $V_{\text{eff}}$ 塌缩会让真实容量远低于回测按标称 ADV 估算值。
4. **标称成交量与刷量**：加密与薄盘衍生品的标称 24h 成交量含对倒刷量与幽灵深度，直接代入 $V$ 会高估 $A_{\text{BE}}$ 与最薄腿容量。
5. **模型假设边界**：推导假设固定 $\sigma_p$、固定换手、单次再平衡一笔母单、冲击仅由 $\delta=1/2$ 平方根律主导；多日累积永久冲击、跨资产共同冲击、拥挤导致 $\text{SR}_0$ 衰减与冲击幂指数 $\delta$ 非 `1/2` 都会改变闭式解；且闭式容量仅为理论上限，单笔参与率 $x/V$ 远超 `0.5% ADV` 标定区间时平方根律外推失效。
6. **仓位与阈值口径**：$A_{\text{th}}$ 要求 $\text{SR}_{\min}<\text{SR}_0$，否则无正容量；$A_{\text{opt}}=\frac{4}{9}A_{\text{BE}}$ 依赖线性平方根衰减与正 $\text{SR}_0$，不能用于负毛夏普或无约束杠杆外推，且未扣除资金机会成本；最终部署还须取 $\min(\text{闭式容量}, \text{最薄腿/参与率瓶颈})$。

## 关联卡片

- [夹缝市场理论：机构容量约束、资金规模递减效应与一人量化的 10k–500k 美元结构性甜蜜区](capacity-constrained-niche-markets-and-small-capital-edge.md)
- [市场冲击理论：Kyle's Lambda、Amihud 非流动性与平方根冲击定律](../04-execution-microstructure/market-impact-kyle-amihud-sqrt.md)
- [母单冲击动力学：传播子模型、潜在订单簿（LLOB）与大样本慢衰减实证](../04-execution-microstructure/metaorder-propagator-latent-liquidity-impact-decay.md)
- [多期组合优化与交易成本：SPO / MPC、aim portfolio 与交易净额化](../05-risk-portfolio/multi-period-portfolio-optimization-and-transaction-costs.md)
- [单笔极值主导收益的统计审计：区分真实右尾结构与单笔运气过拟合](../03-backtesting-validation/outlier-dominated-returns-and-right-tail-verification.md)
- [信号所与执行所分离：跨所价格发现（IS/CS）、瞬时基差跳脱与解耦净滑点](../04-execution-microstructure/cross-venue-signal-execution-decoupling-and-price-discovery.md)
