---
id: strat-convertible-bond-arbitrage-slow-moving-capital
title: "可转债套利与慢速资本（TF 分解、Delta 中性 Carry 与套利崩溃）"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [convertibles, equities, credit]
tags: [convertible-bond, delta-hedging, bond-floor, conversion-premium, credit-spread, slow-moving-capital, arbitrage-crash, stock-borrow]
evidence: peer-reviewed
sources:
  - "Tsiveriotis, K. & Fernandes, C. (1998). *Valuing Convertible Bonds with Credit Risk.* Journal of Fixed Income, 8(2), 95-102."
  - "Agarwal, V., Fung, W. H., Loon, Y. C. & Naik, N. Y. (2011). *Risk and Return in Convertible Arbitrage: Evidence from the Convertible Bond Market.* Journal of Empirical Finance, 18(2), 175-194."
  - "Mitchell, M., Pedersen, L. H., & Pulvino, T. (2007). *Slow Moving Capital.* American Economic Review, 97(2), 215-220."
  - "Mitchell, M. & Pulvino, T. (2012). *Arbitrage Crashes and the Speed of Capital.* Journal of Financial Economics, 104(3), 469-490."
updated: 2026-12-11
summary: "可转债套利的多头是含信用风险的混合证券、空头是股票与借券：TF 分解把债底按 r+s 贴现、转股价值按 r 贴现，收益来自票息加返息减融资与借券费的正负 carry、Gamma 凸性与便宜度收敛；致命处在融资 haircut 骤升时慢速资本来不及进场，价差可持续数月。"
---

# 可转债套利与慢速资本（TF 分解、Delta 中性 Carry 与套利崩溃）

> **核心判断**：可转债套利（买可转债 + 空对应股票）看起来是市场中性，实际上同时承保了三件事：发行人的信用风险、转债本身的流动性风险、以及借券市场的召回风险。它的收益不是“无风险套利价差”，而是票息与返息减去两笔融资成本后的现金流 carry、Gamma 变现、以及定价便宜度的收敛；而它的死因从来不是模型算错，而是融资端在需要它的那一天恰好收紧——慢速资本意味着价差可以在数月内持续偏离而不被拉回。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中级 | 数周至一年，按 Gamma 与便宜度动态调整 | 可转债、标的股票、股票借券、信用 |

## 核心机制与经济逻辑

可转债（CB，Convertible Bond）是一张含转股期权的公司债：持有人在约定窗口内可按转股比例把债券换成股票，同时保留债券的票息与本金偿付请求权。转股期权使它在大幅上涨时跟随股票、在下跌时被债底托住，因此它的收益曲线是凸的——这既是被定价的期权，也是套利的原料。

**中性结构的两个方向**：买入可转债、按 Delta 做空标的股票，把方向性敞口剥离，留下三样东西：多头持有的信用与流动性风险、空头承担的借券费与召回风险、以及凸性头寸。多头腿的资金来自回购融资，空头腿获得返息（rebate，即现金抵押利息减去借券费），两者之差就是这条策略真正的现金流 carry。

**为什么这条结构的收益需要被拆解**：Agarwal, Fung, Loon & Naik (2011) 用可转债基金的收益拆解发现，被动的“买入并对冲”能解释可转债基金收益的主体，基金是暴露于信用冲击与新发供给冲击的中介；规模更大的基金更依赖主动短仓与借券的规模经济，但在新发供给冲击中反而更脆弱。这条结论把可转债套利从“聪明的相对价值”降格为“带融资摩擦的风险承保”——收益来自承保，脆弱来自中介角色。

**为什么价差不会被迅速抹平**：套利需要三样稀缺资源同时到场——识别机会的研究能力、承接敞口的资产负债表、以及在压力期仍然愿意续作的融资方。三者中最慢的是第三项。Mitchell, Pedersen & Pulvino (2007) 把这种现象称为慢速资本（slow-moving capital）：资金不是被信息延迟阻挡，而是被资金募集与配置流程延迟；Mitchell & Pulvino (2012) 进一步表明，套利崩溃后的修复速度高度受制于新资本的到达速度，而不仅仅取决于价差偏离的幅度。

## 精确公式：转股平价、债底、投资溢价

价格一律以每张债券为单位（$Par = 1000$）；本节债底折现表采用年度复利，下文连续时间偏微分方程则使用连续复利口径的 $r$ 与 $s$。

$$P_{\text{conv}} = C_r S,\qquad \text{Conversion Premium} = \frac{P_{CB}}{P_{\text{conv}}} - 1$$

$$B_f(r+s) = \sum_{t=1}^{T}\frac{c}{(1+r+s)^t} + \frac{Par}{(1+r+s)^T},\qquad \text{Investment Premium} = \frac{P_{CB}}{B_f} - 1$$

$C_r$ 为每张债券可转股数（股/张）、$S$ 为标的股价、$c$ 为年票息现金额、$r$ 为同期限无风险利率、$s$ 为发行人信用利差。转股溢价衡量期权部分的定价水平，投资溢价衡量债券部分相对纯债的溢价水平；一个健康的转债套利标的通常同时具备中等的转股溢价与正的投资溢价。

数值自检（$Par = 1000$、票息 3%（年 30）、$T = 3$、$r = 4\%$、$s = 3\%$、$C_r = 85$、$S = 11.8$、$P_{CB} = 1180$）：

| 量 | 取值 | 含义 |
| :--- | :--- | :--- |
| $P_{\text{conv}} = 85 \times 11.8$ | 1003.00 | 立即转股的价值只占总价的 85% |
| 转股溢价 | 17.65% | 为期权与债底保护付出的溢价 |
| $B_f(r+s)$ | 895.0274 | 按信用利差贴现的债底 |
| 投资溢价 | 31.84% | 转债价格相对纯债的溢价 |
| $B_f(r)$（误用无风险利率） | 972.2491 | 高估 \$77.22，即信用利差租金的现值 |
| $\partial B_f/\partial s$（每 +100bp） | 约 -24.33（占债底 2.72%） | 信用利差跳变的杠杆 |

表中有两处读数尤为关键：误用无风险利率贴现债底会系统性高估债券部分 \$77.22，这是 Tsiveriotis-Fernandes（TF）分解的必要性证据，也是“转债很便宜”这类错误判断的常见来源；而债底对每 +100bp 信用利差的敏感度达 -2.72%（-\$24.33），转债对股票价格与对信用利差的敏感度须分账计量。

## Tsiveriotis-Fernandes（TF）信用分解

Tsiveriotis & Fernandes (1998) 提出的分解把转债价值拆成两个分量：$V = u + v$，其中 $u$ 为股权（转股）分量、按无风险利率 $r$ 贴现，$v$ 为纯现金分量、按 $r + s$ 贴现。原因是信用利差只应作用于“承诺用现金偿还”的现金流，而转股后的股权价值不承担发行人违约风险。耦合的定价方程为

$$\frac{\partial V}{\partial t} + \tfrac{1}{2}\sigma^2 S^2 V_{SS} + (r-q)S V_S - rV - s\,v = 0,\qquad v = V - u$$

机制上只有一句话需要记住：信用利差只乘现金分量。转股区边界为 $V \ge C_r S$（股权分量主导，信用利差不再作用），实务定价需按招募说明书补充强赎触发（如软赎回条件）、回售与违约边界条件。

这条分解在实际定价里最有用的推论是：**同一只转债在不同信用状态下的债底不同，因此“便宜度”必须用与当前利差匹配的债底来衡量**。用无风险利率算债底、再用市场价减债底得到的便宜度，会把信用利差租金误读为定价错误。

## Delta 中性损益（P&L）归因与净年化 Carry

从连续付息的 TF 方程 $\partial_t V + \frac{1}{2}\sigma_{\text{imp}}^2 S^2 V_{SS} + (r-q_{\text{div}})S V_S - rV - s\,v + c_{\text{annual}} = 0$ 出发，对“做多 1 张转债（以 $r_{\text{repo}}$ 融资）+ 做空 $V_S = \Delta_{\text{norm}} C_r$ 股标的（获得返息 $r_{\text{rebate}} \equiv r_{\text{cash}} - f_{\text{borrow}}$ 并补付股息 $q_{\text{div}}$）”的瞬时 Delta 中性组合应用 Itô 引理，股息项 $q_{\text{div}} S V_S$ 与连续票息项 $c_{\text{annual}}$ 在现金流与理论漂移之间精确抵消，得到无重复计数的经济损益（P&L，Profit and Loss）归因：

$$d\Pi \approx \underbrace{\frac{1}{2}S^2 \Gamma_{\text{CB}}\left(\sigma_{\text{real}}^2 - \sigma_{\text{imp}}^2\right)dt}_{\text{Gamma 变现减隐含波动率时间衰减}} + \underbrace{\Big[s\,v + (r - r_{\text{repo}})V + S V_S (r_{\text{rebate}} - r)\Big]dt}_{\text{信用利差租金与融资摩擦}} + \underbrace{\frac{\partial V}{\partial s}\,ds}_{\text{信用利差跳变}} - \underbrace{d(V_{\text{TF}} - V_{\text{mkt}})}_{\text{便宜度收敛（}g=V_{\text{TF}}-V_{\text{mkt}}\text{ 收窄时盈利）}}$$

在无融资摩擦（$r_{\text{repo}} = r_{\text{rebate}} = r$）、$\sigma_{\text{real}} = \sigma_{\text{imp}}$、$ds = 0$ 且定价公允（$V_{\text{mkt}} = V_{\text{TF}}$）时，上式退化为 $d\Pi = s\,v\,dt$，恰好等于风险现金分量 $v$ 应得的信用利差补偿——既不漏项，也不与时间衰减项重复计数；设理论折价 $g = V_{\text{TF}} - V_{\text{mkt}}$，当便宜度收窄（$dg < 0$）时多头兑现正收益 $-dg > 0$。

记号上，$\Delta_{\text{norm}} \in [0, 1]$ 为单股转股敏感度，债券级股数敏感度为 $V_S = \Delta_{\text{norm}} C_r$，债券级凸性 $\Gamma_{\text{CB}} = \partial^2 V/\partial S^2$；每 \$1 转债市值对应的空头股票美元敞口为 $h \equiv \Delta_{\text{norm}} C_r S / P_{CB}$。

现金流净年化 Carry 按每 \$1 转债市值计算，独立于盯市 Theta；由于返息 $r_{\text{rebate}} \equiv r_{\text{cash}} - f_{\text{borrow}}$ 已扣除借券费，计算时不再重复扣减 $f_{\text{borrow}}$：

$$\text{netCarry} = \underbrace{\frac{c_{\text{annual}}}{P_{CB}}}_{\text{票息率}} + \underbrace{h\left(r_{\text{rebate}} - q_{\text{div}}\right)}_{\text{空头腿净返息减补付股息}} - \underbrace{r_{\text{repo}}}_{\text{多头回购融资}}$$

数值自检：$c_{\text{annual}} = 30$、$P_{CB} = 1180$、$C_r = 85$、$S = 11.8$、$\Delta_{\text{norm}} = 0.55$、$r_{\text{repo}} = r_{\text{cash}} = 4.5\%$、$f_{\text{borrow}} = 1.5\%$（故 $r_{\text{rebate}} = 3.0\%$）、$q_{\text{div}} = 1.0\%$，得到 $h = 0.55 \times 85 \times 11.8 / 1180 = 0.4675$、票息率 $= 30/1180 = 2.5424\%$、$\text{netCarry} = 0.025424 + 0.4675 \times (0.03 - 0.01) - 0.045 = -1.0226\%$。

负现金流 carry 在低票息高利率环境下是常态，这不是策略失效，而是策略的收益结构：当票息率与返息之和低于回购融资成本时，组合必须依靠 Gamma 变现与发行折价（便宜度）收敛来覆盖。把 netCarry 当作预期收益是常见的口径错误——它是确定的现金流，而 Gamma 与便宜度是不确定的补偿项。

另一项关键风控指标是信用敏感度：本例中 $\partial B_f/\partial s$ 约为每 +100bp 信用利差导致债底下跌 \$24.33（约占债底 2.72%），单次 +100bp 跳变即相当于约 0.81 年票息收入（\$24.33 / \$30），在负现金流 carry 基础上会迅速放大单日尾部亏损。

## 慢速资本与套利崩溃

Mitchell & Pulvino 的系列工作把可转债套利放进一个跨事件族的框架：可转债套利的崩溃不是孤立事故，而是与 1998 年长期资本管理公司（LTCM，Long-Term Capital Management）的新老券利差、1987 年的并购套利崩盘同类——都是“杠杆化收敛套利在融资端受冲击”的不同外壳。2005 年春季赎回潮与信用冲击引发的可转债抛售、以及 2008 年雷曼倒闭后的主经纪商抵押品折扣率（haircut）骤升与再抵押（rehypothecation）收缩，是这族事件中的代表性案例。

机制链条在三处断开：

1. **haircut 与再抵押**：可转债多头以债券抵押融资，空头以现金抵押借券。当主经纪商提高 haircut 或收缩再抵押额度，同一份抵押品的融资能力同时下降，组合被迫降杠杆，且必须在流动性最差的时刻卖出流动性最差的资产。
2. **资本到达速度**：价差扩大后，理论上新的套利资金应该进场把它压回去。但资金要经过募集、尽调、配置、建仓流程，慢速资本意味着这段延迟以季度计。价差因此可以持续偏离数月，而不是数日。
3. **供给冲击**：新发转债集中上市会同时压低同类券的价格，而基金作为中介必须承接；Agarwal et al. (2011) 的证据表明大基金更依赖主动短仓与借券规模经济，但在面对转债新发供给冲击时往往更脆弱。

这三点共同决定了一个不直观的结论：**可转债套利的风险不是价差会不会收敛**，而是**在收敛之前融资还在不在**。这也是慢速资本理论的实际含义：套利限制不是信息不对称，而是资本配置的物理速度。

## 失效方式与反面证据

1. **融资 haircut 骤升与强制降杠杆**：2005 年春季赎回潮与信用冲击、以及 2008 年下半年主经纪商融资收紧引发的崩溃均表明，价格下跌与 haircut 上升会互相强化，形成与国债基差同构的流动性螺旋。
2. **借券召回（buy-in）**：空头腿依赖可借券源，热门套利标的的借券费率会飙升，或在最不利的时点被强制召回，使组合瞬间暴露为裸多头。
3. **把高 Gamma 误读为高 Carry**：转债的凸性在低波动期看起来像“稳定的收益来源”，但 Gamma 变现要求实现波动率高于隐含波动率；当实现波动率持续低于隐含波动率（$\sigma_{\text{real}} < \sigma_{\text{imp}}$）时，Gamma 收益不足以覆盖隐含波动率时间衰减，净凸性项 $\frac{1}{2}S^2\Gamma_{\text{CB}}(\sigma_{\text{real}}^2 - \sigma_{\text{imp}}^2)\,dt$ 持续为负。
4. **信用利差跳变冲击**：发行人评级下调或行业冲击会让债底按 $r+s$ 重估，每 +100bp 利差跳变约导致债底下跌 \$24.33（约相当于 0.81 年票息），且无法被纯股票 Delta 对冲抵消。
5. **新发供给冲击**：集中发行的新券会压低同类存量券的价格，持仓结构在供给冲击前后必须重新评估，而不是线性外推便宜度。
6. **把“便宜”当作安全边际**：用无风险利率贴现的债底会系统性高估债券部分（上例 \$77.22），从而把信用利差租金误读为定价错误；便宜度的分子与分母必须用同一信用口径。

## 工程实现与数据需求

- **定价与分解**：每张券维护转股比例、票息日程、赎回与回售条款、信用利差曲线；债底用 $r+s$ 贴现，转股价值用 $r$ 隐含的期权框架，二者不得混用同一贴现率。
- **对冲与执行**：$\Delta_{\text{norm}}$ 由定价模型给出并随股价与信用状态更新；空头股数按 $\Delta_{\text{norm}} C_r$ 计算，每日重设；同时监控 $h$ 与借券可用量、借券费率。
- **融资台账**：多头回购的 haircut 与期限、空头现金抵押的返息、借券费三项分账记录，才能算出真实的 netCarry；任何一项被并入“其他成本”都会导致杠杆误判。
- **压力测试口径**：把 haircut 上升、借券召回、信用利差跳变三个情景同时施加，而不是各自的独立情景——它们在同一次事件中同时发生。

```python
import math


def cb_decomposition_and_carry(par, coupon_rate, maturity_years, risk_free, credit_spread,
                               conv_ratio, spot, price_cb, delta_norm,
                               repo_rate, cash_rate, borrow_fee, div_yield):
    """可转债平价、债底（分部贴现）、对冲比与现金流净年化 Carry。

    par / price_cb 为每张债券的货币金额；coupon_rate、risk_free、credit_spread、
    repo_rate、cash_rate、borrow_fee、div_yield 为年化小数、年度复利；
    maturity_years 须为正整数年；delta_norm 为单股转股敏感度（0 到 1）。
    """
    nums = (par, coupon_rate, maturity_years, risk_free, credit_spread,
            conv_ratio, spot, price_cb, delta_norm,
            repo_rate, cash_rate, borrow_fee, div_yield)
    if not all(math.isfinite(v) for v in nums):
        raise ValueError("all numeric inputs must be finite")
    if par <= 0 or price_cb <= 0:
        raise ValueError("par and price_cb must be > 0")
    if conv_ratio <= 0 or spot <= 0:
        raise ValueError("conv_ratio and spot must be > 0")
    if maturity_years < 1 or not float(maturity_years).is_integer():
        raise ValueError("maturity_years must be an integer >= 1")
    if risk_free <= -1.0 or risk_free + credit_spread <= -1.0:
        raise ValueError("risk_free and risk_free + credit_spread must be > -1")
    if not 0.0 <= delta_norm <= 1.0:
        raise ValueError("delta_norm must be within [0, 1]")

    n = int(maturity_years)

    def bond_floor(rate):
        cash = sum(coupon_rate * par / (1 + rate) ** t for t in range(1, n + 1))
        return cash + par / (1 + rate) ** n

    conv_value = conv_ratio * spot
    conv_premium = price_cb / conv_value - 1.0
    floor_tf = bond_floor(risk_free + credit_spread)
    floor_naive = bond_floor(risk_free)
    invest_premium = price_cb / floor_tf - 1.0

    hedge = delta_norm * conv_ratio * spot / price_cb
    rebate = cash_rate - borrow_fee
    net_carry = (coupon_rate * par / price_cb + hedge * (rebate - div_yield) - repo_rate)

    bump = 1e-4
    credit_sens = (bond_floor(risk_free + credit_spread + bump)
                   - bond_floor(risk_free + credit_spread - bump)) / (2 * bump)
    return {"conv_value": conv_value, "conv_premium": conv_premium,
            "floor_tf": floor_tf, "floor_naive": floor_naive,
            "floor_overstatement": floor_naive - floor_tf,
            "invest_premium": invest_premium, "hedge": hedge,
            "net_carry": net_carry, "credit_sens_per_100bp": credit_sens * 0.01}


if __name__ == "__main__":
    out = cb_decomposition_and_carry(
        par=1000.0, coupon_rate=0.03, maturity_years=3, risk_free=0.04, credit_spread=0.03,
        conv_ratio=85.0, spot=11.8, price_cb=1180.0, delta_norm=0.55,
        repo_rate=0.045, cash_rate=0.045, borrow_fee=0.015, div_yield=0.01)
    pct_keys = {"conv_premium", "invest_premium", "net_carry"}
    for key, val in out.items():
        fmt = f"{val:+.4%}" if key in pct_keys else f"{val:+.6f}"
        print(f"{key:24s} {fmt}")
```

脚本输出与正文一致：转股价值 1003.000000、转股溢价 17.65%、债底 895.027358、误用无风险利率的债底 972.249090（高估 \$77.22）、投资溢价 31.84%、对冲比 0.467500、净年化 carry -1.0226%，每 100bp 信用利差敏感度约 -24.33。

## 关联卡片

- [Gamma 剥头皮与凸性变现](../options-volatility/gamma-scalping.md)
- [期权数学基础](../../01-foundations/options-math.md)
- [信用到股票与跨资产溢出](credit-to-equity-and-cross-asset-spillovers.md)
- [空头利息与融券摩擦](../equities/short-interest.md)
- [国债现券-期货基差与资金套利](treasury-cash-futures-basis-and-fi-arbitrage.md)
- [案例尸检：LTCM 1998（高杠杆收敛套利）](../../07-postmortems-cases/case-ltcm-1998.md)
- [数字资产金库 mNAV 与稀释](../equities/digital-asset-treasury-mnav-and-dilution.md)
- [利率互换多曲线、负互换利差、TIPS 通胀错价与 Swaption 波动率立方体](../fixed-income/irs-multicurve-ois-negative-swap-spreads-and-tips-inflation.md)
- [公司债横截面因子、CDS 负基差套利与 TRACE 场外执行微结构](../fixed-income/corporate-bond-factors-cds-negative-basis-and-otc-execution.md)
- [A 股可转债量化：T+0 微结构、强赎 / 下修 / 回售条款博弈、双低拆解与信用排雷](china-convertible-bonds-clauses-double-low-and-credit-risk.md)
