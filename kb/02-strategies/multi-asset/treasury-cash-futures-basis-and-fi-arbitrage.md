---
id: strat-treasury-cash-futures-basis-fi-arbitrage
title: "国债现券-期货基差与资金套利（CTD、IRR 与杠杆基差交易）"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [fixed-income, futures, repo]
tags: [treasury, cash-futures-basis, cheapest-to-deliver, implied-repo-rate, delivery-option, basis-trade, repo-leverage, ofr]
evidence: peer-reviewed
sources:
  - "Barth, D. & Kahn, R. J. (2021). *Hedge Funds and the Treasury Cash-Futures Disconnect.* OFR Working Paper 21-01."
  - "Barth, D. & Kahn, R. J. (2025). *Hedge funds and the Treasury cash-futures basis trade.* Journal of Monetary Economics, 155, 103823."
  - "Burghardt, G. & Belton, T. (2005). *The Treasury Bond Basis: An In-Depth Analysis for Hedgers, Speculators, and Arbitrageurs* (3rd ed.). McGraw-Hill."
  - "Fleckenstein, M., Longstaff, F. A. & Lustig, H. (2014). *The TIPS-Treasury Bond Puzzle.* Journal of Finance, 69(5), 2151-2197."
  - "Du, W., Tepper, A. & Verdelhan, A. (2018). *Deviations from Covered Interest Rate Parity.* Journal of Finance, 73(3), 915-957."
updated: 2026-12-11
summary: "现券-期货基差把交付期权价格、回购融资成本与 CTD 选择压缩进净基差与 IRR 两个数字；裸基差收益 100 天常不足 50bp，必须靠 17 倍级金融杠杆放大，代价是回购展期风险叠加期货追加保证金的流动性螺旋。"
---

# 国债现券-期货基差与资金套利（CTD、IRR 与杠杆基差交易）

> **核心判断**：现券-期货基差不是一条“低风险债券 carry”，而是三个独立价格的合成：交付期权的价格、回购融资的价格、以及可交割券选择权的价值。裸基差在 100 天内很少提供超过 50bp 的收敛，因此这条策略的收益几乎完全由杠杆水平与融资能否展期决定——平稳期它是稳定的仓储费收入，回购市场失灵时它是一个强制平仓的放大器。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🔴 高阶 | 通常在进入交割月前（第一通知日前）提前移仓，持有期 1-3 个月 | 国债现券、国债期货、回购 |

## 核心机制与经济逻辑

**结构的物理形态**：买入可交割现券，同时卖出与现券久期匹配的期货合约（份数由转换因子决定），并用现券抵押在回购市场滚动融资。两条腿在交割日重合：空头用手中的现券交付，基差与融资成本之差就是全部损益。这种“多现券 + 空期货”的组合在业内称为持有基差。

**为什么由对冲基金（HF，Hedge Fund）而不是交易商持有**：交易商持有现券会把久期敞口放进受杠杆率约束的资产负债表，需要为补充杠杆率（SLR，Supplementary Leverage Ratio）与全球系统重要性银行（G-SIB，Global Systemically Important Bank）附加资本付费；对冲基金用回购抵押融资只需支付国债抵押常见的约 3% haircut，同一笔久期敞口的融资成本显著更低。美国财政部金融研究办公室（OFR，Office of Financial Research）把这一分工描述为仓储：HF 为需要久期敞口的一方储存现券，基差即仓储费。

**无套利基准**：OFR 给出的现券-期货平价关系为

$$P^{d}_{t,\tau} = \sum_{u=t}^{T} B_{t,u} c_u + B_{t,T} \text{Inv}_{t,\tau,T}$$

其中 $P^{d}_{t,\tau}$ 为现券脏价，$B_{t,u}$ 为 $t$ 到 $u$ 的贴现因子，$c_u$ 为落在 $u$ 的票息，$\text{Inv}_{t,\tau,T}$ 为到期 $T$ 交割时对应的期货发票价格（OFR 原文记为 $F_{t,\tau,T}$）。这个等式只需要两个假设：任意期限都能按政府借款利率自由借贷，以及期货合约不占用保证金。两者都只在平稳期成立——一旦回购利率出现期限溢价或期货端需要追保，基差就同时包含融资溢价与流动性期权价值。

**为什么套利不会被瞬间打平**：交割由空头决定，空头可以选择交哪只券（**最便宜可交割券（CTD，Cheapest-to-Deliver）** 指使空头交割成本最小的那只可交割券）、在交割月内哪一天交，以及是否行使月末期权与百搭（Wild-Card）期权（四类交割选择权参见 Burghardt & Belton, 2005）。这些选择权具有正价值，因此长期均衡中期货价格低于理论平价，基差不会压到零。转换因子（CF，Conversion Factor）由交易所按名义票息与剩余期限规则给定，不是市场成交价，它决定不同券交割时的发票价格换算。交割环节还涉及应计利息（AI，Accrued Interest），发票价格等于期货价格乘转换因子加交割日应计利息。

**规模**：以 OFR WP 21-01 的 2019 年峰值口径，基差交易规模为 \$400–\$500B（两法分别为 2019 年 9 月净回购差额法 \$505B 与 2017 年 12 月至 2019 年 9 月空头期货增量法 \$409B），占对冲基金国债总敞口 >60%、占其回购借款 >70%、占交易商回购出借 >25%。

> **数据口径说明**：下文美债基差规模与杠杆统计取自 OFR Working Paper 21-01 针对 2017–2020 年监管申报数据的实证口径；裸基差收益受实时回购利差与保证金体制约束，跨周期不宜静态外推。

## 精确公式：毛基差、Carry、净基差与 IRR

价格按每 \$100 面值计，回购融资与隐含回购利率（IRR，Implied Repo Rate）用 ACT/360，票息累计用 ACT/365。记 $P^{c}_t$ 为净价、$AI_t$ 为应计利息、$P^{d}_t = P^{c}_t + AI_t$ 为脏价，$m = T - t$ 为到交割日的实际天数。

$$P^{d}_{t} = P^{c}_{t} + AI_t,\qquad \text{Inv}_T = F_t \cdot CF + AI_T,\qquad \text{GB}^{(d)}_t \equiv P^{d}_{t} - \text{Inv}_T$$

$$\text{Carry} \equiv c\left(1 + r\frac{T-t_c}{360}\right) - P^{d}_{t}\, r\frac{m}{360},\qquad \text{NB} \equiv \text{GB}^{(d)} - \text{Carry}$$

毛基差（GB，Gross Basis）是脏价与发票价格之差；Carry 是持有期内收到的票息（含再投资）减去回购融资成本；净基差（NB，Net Basis）是把 Carry 从毛基差里扣掉后的残余。$c$ 为窗口内票息、$t_c$ 为付息日、$r$ 为该券自身的回购利率（一般抵押或特券）。**Carry 为正表示持有净收入为正**：当券面票息收益率高于回购融资利率时 carry 常为正，低票息或高回购利率环境下 carry 通常为负。

由于卖方持有交付期权，均衡中 $F_t$ 低于平价水平，因此 $\text{NB} \ge 0$，且净基差近似等于卖方交付期权的价值。多头基差的损益（P&L，Profit and Loss，损益）为 $\Pi_{\text{long basis}} = -\,\text{NB}$：多头在开仓瞬间就支付了这笔期权费。

数值自检（$P^{c} = 99.50$、$AI_t = 0.30$、$CF = 0.9500$、$m = 92$、$r = 4.00\%$、半年付息票面 2.5%、$AI_T = 0.30 + 2.5 \times 92/365 = 0.9301$）：

| 输入 $F$ | $\text{Inv}_T$ | $\text{GB}^{(d)}$ | Carry | NB | 结论 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 104.50 | 100.2051 | -0.4051 | -1.0202 | **+0.6150** | NB 为正，无纯套利，多头支付期权费 |
| 105.50 | 101.1551 | -1.3551 | -1.0202 | **-0.3350** | NB 为负，出现纯套利窗口 |

净价口径与脏价口径的换算必须显式写出，否则会把毛基差的符号搞反：$\text{GB}^{(c)} = P^{c}_t - F_t CF = \text{GB}^{(d)} + (AI_T - AI_t)$。上例中 $\text{GB}^{(c)} = 0.2250$，与 $99.50 - 0.95 \times 104.50$ 一致。

## CTD 选择与 Special Repo

隐含回购利率把一笔基差交易的全部现金流折成一个年化收益率：买入现券、持有到交割、按发票价格交付。

$$P^{d}_t\left(1 + \text{IRR}\frac{m}{360}\right) = \text{Inv}_T + c\left(1 + \text{IRR}\frac{m_c}{360}\right),\qquad m_c = T - t_c$$

其中 $m_c$ 为付息日到交割日的天数。该定义假设中途票息按 IRR 自身再投资至交割日，保持内部一致；实务常用的简化式 $\text{IRR}_{\text{simple}} = (\text{Inv}_T + c - P^{d}_t)/P^{d}_t \times 360/m$ 忽略票息再投资，两者之差约为 $\text{IRR} \cdot \frac{c\, m_c}{P^{d}_t\, m}$（下例中为 1.33bp）。

IRR 与净基差是一体两面：$\text{IRR} > r \iff \text{NB} < 0 \iff \Pi_{\text{pure arb}} > 0$。原因是 $\text{NB}(r)$ 对 $r$ 呈线性，斜率为 $\frac{\partial \text{NB}}{\partial r} = \frac{P^{d}_t m - c\, m_c}{360}$；分母 $D = P^{d}_t m - c\, m_c > 0$ 时 $\text{NB}(r)$ 严格递减并在 $r = \text{IRR}$ 处过零。

数值自检：

| 情形 | IRR | 对比 $r = 4\%$ | NB | 一致性 |
| :--- | :--- | :--- | :--- | :--- |
| $F = 104.50$，无中途票息（$AI_t=0.30,\ AI_T=0.9301$） | 1.5885% | 低于 $r$ | +0.6150 | NB 为正 |
| $F = 105.50$，无中途票息（$AI_t=0.30,\ AI_T=0.9301$） | 5.3133% | 高于 $r$ | -0.3350 | NB 为负 |
| $F = 104.50$，含中途付息 $c = 1.25$（$m_c = 62$，$AI_t=1.0445$ 付息后重置为 $AI_T=0.4247$） | 精确 1.5901% / 简化 1.5767% | 低于 $r$ | +0.6140 | 两法差 1.33bp（总应计利息守恒） |

退化边界：当票息在开仓后不久支付（$m_c$ 接近 $m$）且票息现金额不低于 $P^{d}_t m / m_c$ 时，分母 $D = P^{d}_t m - c\, m_c \le 0$（国债实务中几乎不可达）；此时 $\text{NB}(r)$ 斜率变号，$\text{IRR} > r \iff \text{NB} < 0$ 不再成立，应直接折现现金流。

**CTD 的排序规则**在统一的一般抵押回购（GC，General Collateral）下近似等价于最大化 IRR：

$$\text{CTD} = \arg\max_i \text{IRR}_i \approx \arg\min_i \frac{P^{d}_{t,\tau,i} - \sum_u B_{t,u} c_{u,i}}{\text{Inv}_{T,i}}$$

其中 $P^{d}_{t,\tau,i}$ 为债券 $i$ 的现券脏价，$\text{Inv}_{T,i} = F_t \cdot CF_i + AI_{T,i}$ 为其各自的交割发票价格；最小化“扣除中途票息现值后的现券成本与发票价之比”与最大化 IRR 方向一致（微小差异仅来自国库券贴现 vs IRR 再投资假设；OFR WP 21-01 式 (3) 原文分子分母排版与此相反，本卡按经济含义取成本/发票价口径）。该等价关系成立的前提是篮子内所有可交割券面对相同的融资利率，OFR 原文也明确指出这一假设仅在逐券回购利率近似相等时成立。

**特券（Special Repo）会让排序翻转**：当某只券被空头集中抢券，持有该券抵押借现金的成本会显著低于一般抵押（$r_{\text{special}} < r_{\text{GC}}$）。设 A 券 IRR 为 4.60%、$r_{\text{GC}} = 4.00\%$，净利差 +60bp；B 券因抢券抬价使 IRR 降至 4.20%，但其特券回购利率为 2.50%，净利差 +170bp。机械按 $\arg\max \text{IRR}$ 会选 A 券，按逐券融资后的净利差（$\text{IRR}_i - r_i$，等价于最低逐券净基差）应选 B 券。排序翻转来自忽略特券融资溢价，这是篮子维护中最常见的隐性错误。

## 杠杆基差交易的结构与规模

| 维度 | OFR WP 21-01 口径 |
| :--- | :--- |
| 峰值规模（2019 年峰值口径） | \$400–\$500B，占 HF 国债总敞口 >60% |
| 规模估计（2019 年 9 月两法） | 净回购差额法 \$505B（2019-09 时点）；空头期货增量法 \$409B（2017-12 至 2019-09 增量） |
| 2017-12 至 2019-09 敞口增量 | HF 国债总敞口 \$1.06T → \$2.02T（+\$960B）；空头期货 +\$352B；回购（借入与出借）+\$522B |
| 2017 年末至 2019 年末归因 | 2Y 全市场空头期货 +113%；在“每 \$1 空头期货对应 \$1 现券多头”假设下，73% 的敞口增量可归因于基差交易 |
| 集中度 | 2019 年占 HF 国债敞口 60%–67%、占其回购头寸 73%–80%，但只占 8.5%（回购观测）与 5.9%（国债观测）的样本数 |

杠杆与收益的量级：

- 全样本 HF 平均金融杠杆 1.95；基差交易规模居前的机构中位杠杆 17.6、均值 21、标准差 15.02。国债抵押回购 haircut 常见约 3% 或更低，理论上限杠杆因此超过 30:1。
- 价差收敛的绝对幅度很小：100 天内很少超过 50bp，且这是**不含**回购成本的口径。不加杠杆时这点收敛不足以覆盖研究与运营成本，也不足以吸引资金——这是杠杆存在的结构性原因，不是风格选择。
- 2Y 现券-期货价差对 HF 净回购借款变动的解释度为 33%（OFR WP 21-01 简单线性回归口径）。
- 集中度的反差是这条策略的关键特征：它在机构数量上是少数派（只占观测样本的个位数百分比），在敞口上却是多数派。少数机构的融资状况因此成为系统性风险，而不是个体风险。

## 相邻结构：CIP 偏离与 TIPS–名义国债错价

美债基差背后的资产负债表约束在相邻固收与外汇市场同样反复出现，构成广义“一价定律偏离”的三大机构套利族：

1. **抛补利率平价（CIP，Covered Interest Parity）偏离与交叉货币基差**：Du, Tepper & Verdelhan (2018) 证实，2008 年全球金融危机后日元、欧元兑美元交叉货币基差持续为负（通过外汇互换合成借美元的成本高于直接借美元）；在跨季末的短期限合约（如 1 周、1 个月、3 个月）上，G-SIB 受监管报表日杠杆率约束收缩美元融出，导致季末年化基差出现几十至上百 bp 的尖峰，而中长期限亦存在持续结构性偏离。完整定义、外币/美元标价下的数值核验及对美元套息信号的影响见 [外汇套息与美元套息](../currencies/fx-carry.md)。
2. **TIPS–名义国债错价**：Fleckenstein, Longstaff & Lustig (2014) 记录了美国通胀保值国债（TIPS，Treasury Inflation-Protected Securities）经通胀互换复制后的现金流与同期限名义国债之间的持续定价偏差——名义国债系统性偏贵，极端个券每 \$100 面值的错价超过 \$20，市场总错价一度超过 \$56B（约占 TIPS 存量的 8%）。该错价与慢速资本框架（Mitchell, Pedersen & Pulvino, 2007；详见 [可转债套利与慢速资本](convertible-bond-arbitrage-and-slow-moving-capital.md)）高度呼应：即便套利机会公开可见，资产负债表与融资额度瓶颈仍使价格回归以季度计。

## 失效方式与反面证据

1. **2020 年 3 月的平仓链条**：CFTC 持仓数据显示，2020-02-18 至 2020-03-17 期间 2Y/5Y/10Y 空头期货合计从 \$659B 降至 \$554B（其中 2Y 单合约减少超过 \$71B）；Form PF 月末口径显示，2020 年 2 月末至 3 月末规模居前的基差交易者现券多头从 \$756B 降至 \$652B（-\$104B），净回购借款从 \$515B 降至 \$424B（-\$91B）。OFR WP 21-01 的判断是回购市场失灵与追加保证金构成套利活动的约束，3 月平仓更像是压力的结果与放大器而非最初主因；美联储的无限量回购、国债购买与 SLR 豁免**很可能阻止了**保证金追缴与抛售之间演化为完整的流动性螺旋。
2. **展期风险与 haircut 螺旋**：策略的融资期限远短于期货到期日，每一次展期都是一次重新定价。当抵押品 haircut 从 3% 抬升到 5%，同一笔 \$1 现券能借到的现金下降，缺口只能靠卖出最流动的资产补齐——卖出压低价格、压低价格又抬高 haircut。
3. **把净基差当免费收入**：净基差为正意味着多头在支付交付期权费。若把 $\text{NB} > 0$ 误读为“无风险收益”，会在错误的方向上放大杠杆；只有在 $\text{IRR} > r$（即 $\text{NB} < 0$）时才是纯套利。
4. **特券融资溢价回落**：基差多头依赖抵押特券获得低于 GC 的廉价融资（$r_{\text{special}} < r_{\text{GC}}$），一旦空头抢券结束、特券回归一般抵押，融资成本跳升会迅速吞噬基差净利差；而基差空头在标的进入特券时则会遭遇逆回购利率骤降与借券挤压。必须在篮子里逐券跟踪特券状态，而不是用一条 GC 曲线代替。
5. **交割不能作为退路**：以未平仓合约（OI，Open Interest）口径，只有 2.6% 的国债期货最终进入实物交割（CME 口径）。这意味着基差交易退出几乎全靠平仓完成，流动性与自己同向的参与者一样稀缺时，“等到交割自然收敛”不是可执行的选项。
6. **资本约束的单向性**：交易商回购出借的收缩、SLR 豁免的撤回、以及监管对杠杆基差交易的关注，都只会抬高融资成本，不会降低基差的风险。政策缓解能切断螺旋，但不能替代交易者自己的保证金缓冲。

## 工程实现与数据需求

- **输入数据**：现券中间价与应计利息、交易所公布的转换因子与交割日历、期货结算价、逐券回购利率（GC 与特券分开）、票息日历与再投资口径。
- **篮子维护**：每个交易日重算逐券 NB 与 IRR，按 $\text{IRR}_i - r_i$ 排序而不是按 IRR 排序，并记录特券状态的进出。
- **期限错配监控**：回购加权期限与期货交割日的距离、haircut 的历史分位、追保频率三个指标一起看；任一指标恶化都意味着可用杠杆被动下降。
- **风控口径**：净基差（期权费）、回购 rollover 风险与期货追保必须同时进入压力测试，三者不是独立风险而是同一条链条的三个环节。

```python
import math


def treasury_basis_metrics(clean_price, accrued_now, accrued_delivery, conv_factor,
                           futures_price, days_to_delivery, repo_rate,
                           coupon=0.0, coupon_to_delivery=0):
    """单只可交割券的毛基差、Carry、净基差与 IRR。

    价格按每 $100 面值；回购融资与 IRR 用 ACT/360，票息累计用 ACT/365。
    coupon 为交割前落入持有窗口的票息现金额（每 $100 面值），
    coupon_to_delivery 为付息日到交割日的天数 m_c；无票息时两者均为 0。
    """
    if not all(math.isfinite(v) for v in (
        clean_price, accrued_now, accrued_delivery, conv_factor,
        futures_price, days_to_delivery, repo_rate, coupon, coupon_to_delivery,
    )):
        raise ValueError("all numeric inputs must be finite")
    if days_to_delivery <= 0:
        raise ValueError("days_to_delivery must be > 0")
    if conv_factor <= 0 or futures_price <= 0 or repo_rate <= -1.0:
        raise ValueError("conv_factor/futures_price must be > 0 and repo_rate > -1")
    if accrued_now < 0 or accrued_delivery < 0:
        raise ValueError("accrued interest inputs must be >= 0")
    dirty_price = clean_price + accrued_now
    if dirty_price <= 0:
        raise ValueError("dirty price must be > 0")
    if coupon < 0 or not 0 <= coupon_to_delivery <= days_to_delivery:
        raise ValueError("coupon / coupon_to_delivery inconsistent with window")

    invoice = futures_price * conv_factor + accrued_delivery
    gross_basis = dirty_price - invoice
    carry = (coupon * (1 + repo_rate * coupon_to_delivery / 360.0)
             - dirty_price * repo_rate * days_to_delivery / 360.0)
    net_basis = gross_basis - carry

    denom = dirty_price * days_to_delivery - coupon * coupon_to_delivery
    if denom <= 0:
        raise ValueError("IRR denominator <= 0: coupon too large for the window")
    irr_exact = 360.0 * (invoice + coupon - dirty_price) / denom
    irr_simple = ((invoice + coupon - dirty_price) / dirty_price) * (360.0 / days_to_delivery)
    return invoice, gross_basis, carry, net_basis, irr_exact, irr_simple


if __name__ == "__main__":
    ai_t = 0.30 + 2.5 * 92 / 365.0
    for f in (104.50, 105.50):
        inv, gb, carry, nb, irr, _ = treasury_basis_metrics(99.50, 0.30, ai_t, 0.95, f, 92, 0.04)
        print(f"F={f:.2f}  Inv={inv:.4f}  GB={gb:+.4f}  Carry={carry:+.4f}  NB={nb:+.4f}  IRR={irr:.4%}")
    ai_t_coupon = 1.25 - 2.5 * (92 - 62) / 365.0
    ai_T_coupon = 2.5 * 62 / 365.0
    inv, gb, carry, nb, irr, irr_s = treasury_basis_metrics(
        99.50, ai_t_coupon, ai_T_coupon, 0.95, 104.50, 92, 0.04,
        coupon=1.25, coupon_to_delivery=62)
    print(f"coupon=1.25  Inv={inv:.4f}  GB={gb:+.4f}  Carry={carry:+.4f}  NB={nb:+.4f}  IRR={irr:.4%}  simple={irr_s:.4%}")
```

上述脚本复现了正文两张表的全部核心数值：$F = 104.50$ 无中途付息时 $\text{Inv}_T = 100.2051$、$\text{GB}^{(d)} = -0.4051$、$\text{NB} = +0.6150$、$\text{IRR} = 1.5885\%$；$F = 105.50$ 时 $\text{Inv}_T = 101.1551$、$\text{NB} = -0.3350$、$\text{IRR} = 5.3133\%$；含 1.25 中途付息（付息后应计利息重置）的情形 $\text{Inv}_T = 99.6997$、$\text{GB}^{(d)} = +0.8449$、$\text{NB} = +0.6140$、精确 IRR 为 1.5901%（简化 1.5767%）。

## 关联卡片

- [跨资产套息与全球套息因子](cross-asset-carry-and-global-carry-factor.md)
- [可转债套利与慢速资本](convertible-bond-arbitrage-and-slow-moving-capital.md)
- [外汇套息与美元套息](../currencies/fx-carry.md)
- [案例尸检：LTCM 1998（高杠杆收敛套利）](../../07-postmortems-cases/case-ltcm-1998.md)
- [VaR、CVaR 与极端尾部压力测试](../../05-risk-portfolio/var-cvar-and-stress-testing.md)
- [公司行为事件套利：并购负偏态、消失的指数效应与分拆强制抛售](../equities/corporate-events-ma-rebalance-spinoff.md)
- [国债收益率曲线量化：NS/NSS 拟合、PCA 蝶式与 Repo Specialness](../fixed-income/treasury-yield-curve-pca-butterflies-and-repo-specialness.md)
- [利率互换多曲线、负互换利差、TIPS 通胀错价与 Swaption 波动率立方体](../fixed-income/irs-multicurve-ois-negative-swap-spreads-and-tips-inflation.md)
- [Agency MBS 量化：负凸性、提前偿付 OAS、UMBS TBA 与 Dollar Roll 融资](../fixed-income/agency-mbs-negative-convexity-prepayment-oas-and-tba-rolls.md)
