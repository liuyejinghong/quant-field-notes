---
id: strat-dividend-payout-and-shareholder-yield
title: "股息率、总派息率与股东回报率：口径、回购替代与 A 股税后检验"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities, china-a]
tags: [dividend-yield, payout-yield, shareholder-yield, buyback, payout-policy, china-a, point-in-time]
evidence: peer-reviewed
sources:
  - "Boudoukh, J., Michaely, R., Richardson, M., & Roberts, M. R. (2007). On the Importance of Measuring Payout Yield: Implications for Empirical Asset Pricing. Journal of Finance, 62(2), 877–915. DOI: 10.1111/j.1540-6261.2007.01226.x"
  - "Fama, E. F., & French, K. R. (1988). Dividend yields and expected stock returns. Journal of Financial Economics, 22(1), 3–25. DOI: 10.1016/0304-405X(88)90020-7"
  - "Grullon, G., & Michaely, R. (2002). Dividends, Share Repurchases, and the Substitution Hypothesis. Journal of Finance, 57(4), 1649–1684. DOI: 10.1111/1540-6261.00474"
  - "Welch, I., & Goyal, A. (2008). A Comprehensive Look at the Empirical Performance of Equity Premium Prediction. Review of Financial Studies, 21(4), 1455–1508. DOI: 10.1093/rfs/hhm014"
  - "Stambaugh, R. F. (1999). Predictive regressions. Journal of Financial Economics, 54(3), 375–421. DOI: 10.1016/S0304-405X(99)00041-0"
  - "U.S. SEC, Division of Trading and Markets. Frequently Asked Questions Concerning Rule 10b-18 (adopted 1982; amended 2003). https://www.sec.gov/rules-regulations/staff-guidance/trading-markets-frequently-asked-questions/division-trading-markets-answers-frequently-asked-questions-concerning-rule-10b-18-safe-harbor"
  - "财政部、国家税务总局、证监会. 关于实施上市公司股息红利差别化个人所得税政策有关问题的通知（财税〔2012〕85号，2013-01-01施行）. 官方来源：财政部/国家税务总局政策法规库（持股超过1年暂按25%计入应纳税所得额，实际税率5%）."
  - "财政部、国家税务总局、证监会. 关于上市公司股息红利差别化个人所得税政策有关问题的通知（财税〔2015〕101号，2015-09-08施行）. 官方来源：财政部/国家税务总局政策法规库（仅对股权登记日在2015-09-08之后的派息，持股超过1年暂免个人所得税）."
updated: 2026-12-21
summary: "股息率只看现金分红，总派息率加入回购，净派息率再扣股权融资；三者须 PIT/TTM 同口径，并显式处理除息、A 股差别化税、回购执行与高股息陷阱。"
---

# 股息率、总派息率与股东回报率：口径、回购替代与 A 股税后检验

> **核心判断**：单看股息率会漏掉回购并误判公司真正的现金返还能力；应并列计算股息率、总派息率与净派息（股东回报率），用 PIT 可得数据统一 TTM 口径，同时扣除 A 股个人投资者的差别化股息税，并把价值/质量/低波暴露与高股息陷阱纳入检验。

## 核心公式与口径

令 $D_t^{TTM}$ 为截至 $t$ 的过去四个季度现金分红，$BB_t^{TTM}$ 为同期实际用于回购普通股的现金，$EI_t^{TTM}$ 为同期普通股发行筹集的现金，$ME_t$ 为 $t$ 时点拆股调整后的总市值：

- **股息率**：$DY_t = D_t^{TTM}/ME_t$（等价于 TTM 每股分红除以同期股价）。
- **总派息率**：$TPY_t = (D_t^{TTM}+BB_t^{TTM})/ME_t = DY_t + BB_t^{TTM}/ME_t$。
- **净派息率（股东回报率）**：$NPY_t = (D_t^{TTM}+BB_t^{TTM}-EI_t^{TTM})/ME_t = TPY_t - EI_t^{TTM}/ME_t$。

三条恒等式在股本未变或同步复权口径下，且必须在同一分母、同一币种、同一股本调整口径下成立；若用每股分红作分子，分母必须是每股价格，不能用总市值混配。$BB_t^{TTM}$ 取现金流量表中“购买普通股”的实际支出，而非董事会授权额度；$EI_t^{TTM}$ 取发行普通股收到的现金，回购与增发必须分别列示，不能只留净额而掩盖双向交易。

**TTM 与 PIT 口径**：TTM 是最近四个已披露季度之和，不是自然年累计；PIT 要求在 $t$ 日只使用当时已经公告或报送的数据。分红记录应保留公告日、股权登记日与除息日，回测取数用公告日或可得日 as-of；回购支出来自报表时要等到对应 10-Q/10-K 报送日才可见，不能提前使用财季末数据。拆股、送转、合股必须同步调整历史每股分红和股本，负市值或负净资产等无效分母要显式置空。SEC 8-K/10-Q 中的回购授权公告不等于实际执行；授权额、实际回购现金、期末股本变化是三套不同口径，应分别核对。

## 经验证据与可复现结论

- **Fama–French（1988）** 把股息率作为时变预期收益的经典起点，讨论股息率与预期股票收益的关系；本卡只引用这一方向性结论，不扩写未核验的样本期或系数。
- **Boudoukh 等（2007）** 指出 1980–1990 年代股息与回购存在替代关系；股息价格比的过程发生明显变化，而总派息率变化很小；因此“股息预测力下降”被夸大，总派息在短/长 horizons 与横截面上都有预测含义。上述关于替代关系、过程差异与预测力的两句定性结论源自 SSRN 2003 工作论文摘要；期刊版表格系数与 $R^2$ 未核验，本卡不引用。
- **Grullon–Michaely（2002）** 发现回购成为重要派息方式，资金部分来自原本用于股息的现金；年轻公司更倾向回购，且回购是更偏好的首次派息形式；大型成熟公司通常没有普遍削减股息，替代是渐进的；1983 年前的监管约束抑制了激进回购。本卡不写具体比例或样本汇总数。
- **Welch–Goyal（2008）** 的样本外检验显示，探索过的预测变量中没有单一变量能击败历史股权溢价均值，多数变量反而伤害表现；变量集包含股息价格/收益率/派息率、净发行、账面市值比、利率与消费比率。这说明派息类指标不能自动视为样本外 alpha。
- **Stambaugh（1999）** 指出，用滞后随机回归元（如股息率）预测收益时，扰动项与回归元创新相关，OLS 有限样本性质会明显偏离标准回归设定；这种有限样本偏误来自持续回归元与扰动项创新的相关，**不能**靠 HAC/White 稳健标准误修正（稳健标准误只改变推断口径，不消除斜率与检验统计量的偏差）。须采用偏差修正估计，或在原假设约束下做自助/蒙特卡洛模拟推断，而不能只依赖朴素 OLS $t$ 检验或更换稳健标准误。

## 回购监管与执行口径

美国 SEC **Rule 10b-18** 于 1982 年采用、2003 年修订，为发行人回购提供自愿安全港，涉及《证券交易法》第 9(a)(2) 条、第 10(b) 条及 Rule 10b-5 下的操纵责任。安全港有四项条件：交易方式（manner）、交易时段（timing）、价格（price）与成交量（volume）；成交量条件一般限制每日回购规模不超过 25% ADTV，但规则设有每周一次的大宗交易例外（定性；具体金额门槛未在本次核验范围内展开）。任一条件在某一日不满足，则该日全部回购失去安全港；且安全港不豁免 Rule 10b-5，若发行人掌握重大非公开信息或存在规避计划，仍可能承担责任。本卡不扩写未核验的开收盘窗口或价格细则。

实务上应把“授权回购”“实际执行回购”“净股本变化”分开：授权可能长期不执行，实际回购可能被同期增发抵消，净股本未下降时总派息率与净派息率会给出不同结论。Rule 10b-18 只说明回购执行的合规边界，不证明回购创造了 alpha，也不改变回购支出的现金流口径。

## A 股个人投资者差别化股息税

适用于从公开发行和转让市场取得上市公司股票的个人投资者，税制须按**股权登记日**分段：

- **财税〔2012〕85号（2013-01-01 施行）**：持股期限**超过 1 年**的股息红利暂按 25% 计入应纳税所得额，按 20% 税率，实际税率 $5\%$；**1 个月以上至 1 年（含 1 年）** 暂减按 50% 计入，实际税率 $10\%$；**1 个月以内（含 1 个月）** 全额计入，实际税率 $20\%$。
- **财税〔2015〕101号（2015-09-08 施行）**：仅对**股权登记日在 2015-09-08 之后**的派息，将持股期限**超过 1 年**的股息红利所得暂免征收个人所得税，实际税率 $0$；1 个月以上至 1 年（含 1 年）与 1 个月以内（含 1 个月）档位仍分别为 $10\%$ 与 $20\%$。

因此，回测跨 2013-01-01 或 2015-09-08 必须按股权登记日分段计税，不能把全样本统一套用 101 号的 0% 免税；2013-01-01 之前的更早税制不在本卡默认公式覆盖范围内，须另行核验。对持股期限在 1 年以内（含 1 年）的，上市公司派息时暂不扣缴个人所得税，待转让时按持股期限计算应纳税额；多笔买入按先进先出（FIFO）结转持股期限。短周期策略应使用税后股息 $D_t^{after}=D_t(1-\tau(h_t))$ 评估信号与收益，并在卖出时保留应补缴税款；不能假设每次派息都即时按 20% 扣缴，也不能忽略混合持仓下的 FIFO 分批税负。

## 策略构造、重叠与失效边界

1. **信号构造**：只用 PIT 可得分红与回购现金流；剔除一次性特别股息后再计算可持续派息；检查派息覆盖率（股息/自由现金流或盈利、回购是否依赖举债）；在行业内做市值、波动、估值与质量中性化；按月或按季度调仓，计入换手、交易成本与税负。
2. **高股息陷阱**：股价下跌会机械抬高股息率；周期盈利见顶、自由现金流恶化、削减或暂停股息、举债回购、以及行业集中都会让“高股息”变成价值陷阱；必须看派息可持续性与现金流覆盖，而非单看静态收益率。
3. **与价值/质量/低波重叠**：高股息组合常伴随高账面市值比、低波动与特定盈利能力/质量暴露；若不检验因子重叠，收益可能来自价值、低波或质量补偿而非股息率本身。应做暴露分解、行业中性与因子中性化对照。
4. **样本外与推断风险**：Welch–Goyal（2008）提醒历史关系未必样本外成立；Stambaugh（1999）提醒滞后随机回归元的有限样本偏误须用偏差修正或原假设约束下的自助/蒙特卡洛，稳健标准误无法修正；分红政策变化、税制变化、回购监管变化与样本期选择都会影响结论。
5. **数据陷阱**：用财季末而非公告日会前视；用授权额代替实际回购会高估总派息；未复权价格会制造假除息缺口；负市值、负盈利、极端小市值与退市样本会造成分母爆炸或幸存者偏差。

## Python 验算（纯 numpy/stdlib）

```python
import numpy as np
from datetime import date, timedelta

# 1) 三种 yield 恒等式（同一分母/币种/股本口径）
D = np.array([2.0, 3.0, 1.5])
BB = np.array([4.0, 0.0, 2.0])
EI = np.array([1.0, 1.0, 0.5])
ME = np.array([100.0, 120.0, 80.0])
dy = D / ME
tpy = (D + BB) / ME
npy = (D + BB - EI) / ME
assert np.allclose([dy[0], tpy[0], npy[0]], [0.02, 0.06, 0.05])

# 2) 除息日价格调整与总回报
p_cum, div = 100.0, 2.5
p_ex_mech = p_cum - div
adj_factor = 1.0 - div / p_cum
assert np.isclose(p_ex_mech / adj_factor, p_cum)
p_ex_mkt = 98.0
raw_ret = p_ex_mkt / p_cum - 1.0
tot_ret = (p_ex_mkt + div) / p_cum - 1.0
assert np.isclose(tot_ret, raw_ret + div / p_cum)
assert np.isclose(tot_ret, 0.005)

# 3) A 股差别化股息税（按股权登记日分段；月数为持有期离散近似，按批次计税，不模拟 FIFO 卖出结转）
def tax_rate(months, record_date):
    d = date.fromisoformat(record_date)
    assert d >= date(2013, 1, 1)  # 更早税制不在本示例范围
    if months > 12:
        return 0.0 if d > date(2015, 9, 8) else 0.05
    if months > 1:
        return 0.10
    return 0.20

def after_tax_dividend(lots, dps, record_date):
    return sum(shares * dps * (1.0 - tax_rate(m, record_date)) for shares, m in lots)

lots = [[100, 1], [50, 6], [80, 13]]
cash_85 = after_tax_dividend(lots, 2.0, "2014-06-30")
expected_85 = 100 * 2.0 * 0.80 + 50 * 2.0 * 0.90 + 80 * 2.0 * 0.95
assert np.isclose(cash_85, expected_85)
cash_101 = after_tax_dividend(lots, 2.0, "2016-06-30")
expected_101 = 100 * 2.0 * 0.80 + 50 * 2.0 * 0.90 + 80 * 2.0 * 1.00
assert np.isclose(cash_101, expected_101)
assert tax_rate(13, "2014-06-30") == 0.05
assert tax_rate(13, "2015-09-08") == 0.05  # 仅股权登记日在该日“之后”的派息免税
assert tax_rate(13, "2015-09-09") == 0.0
assert tax_rate(1, "2014-06-30") == 0.20 and tax_rate(2, "2014-06-30") == 0.10

# 4) as-of 无前视 + 最近 12 个月滚动窗口 + 特别股息剔除 + 分母保护
events = [
    ("2023-01-10", 7.0),   # 超过 12 个月，asof=2024-07-01 时应剔除
    ("2023-12-20", 0.8),   # 跨年但仍在窗口内；到 2025-01-15 超出 12 个月后剔除
    ("2024-03-01", 1.0),
    ("2024-06-01", 1.2),
    ("2024-09-01", 1.5),
    ("2024-12-01", 2.0),
]
def ttm_asof(asof, events):
    end = date.fromisoformat(asof)
    start = end - timedelta(days=365)
    return sum(amount for day, amount in events
               if start < date.fromisoformat(day) <= end)
assert np.isclose(ttm_asof("2024-07-01", events), 3.0)  # 0.8 + 1.0 + 1.2
assert np.isclose(ttm_asof("2024-07-01", [("2023-01-10", 7.0)]), 0.0)  # 超 12 个月的旧事件被剔除
assert np.isclose(ttm_asof("2025-01-15", events), 5.7)  # 剔除跨年但超 12 个月的 0.8
assert np.isclose(ttm_asof("2025-01-15", [("2023-12-20", 0.8)]), 0.0)  # 跨年事件超 12 个月后被剔除
regular = np.array([1.0, 1.0, 5.0, 1.0])
special = np.array([0.0, 0.0, 5.0, 0.0])
assert np.allclose(regular - special, [1.0, 1.0, 0.0, 1.0])
def safe_yield(num, me):
    return np.where(me > 0, num / np.where(me > 0, me, 1.0), np.nan)
assert np.isnan(safe_yield(2.0, 0.0))

# 5) 固定种子合成截面：高股息与 B/P、波动、ROE 的重叠方向
# 合成设定：dy/bp/roe 对同一 latent 正载荷、vol 负载荷，相关方向是人为构造
rng = np.random.default_rng(7)
n = 400
latent = rng.normal(size=n)
bp = 0.7 * latent + 0.3 * rng.normal(size=n)
vol = -0.6 * latent + 0.4 * rng.normal(size=n)
roe = 0.5 * latent + 0.5 * rng.normal(size=n)
dy = 0.8 * latent + 0.4 * rng.normal(size=n)
assert np.corrcoef(dy, bp)[0, 1] > 0.2
assert np.corrcoef(dy, vol)[0, 1] < -0.2
assert np.corrcoef(dy, roe)[0, 1] > 0.1
hi = dy >= np.quantile(dy, 0.8)
assert bp[hi].mean() > bp[~hi].mean()
assert vol[hi].mean() < vol[~hi].mean()
print("dividend/payout verification passed")
```

以上合成相关仅验证重叠检验的计算方向，不代表任何真实市场估计；其中股息率与 ROE 的正相关、股息率与 B/P 的正相关以及股息率与波动的负相关均由共享 latent 的合成设定人为构造（`dy`/`bp`/`roe` 正载荷、`vol` 负载荷），不是经验结论。真实研究应使用 PIT 面板并报告因子中性化后的增量。

## 关联卡片

- [净股票发行与预注册留出期](net-share-issuance-and-preregistered-holdout.md)：从股本变化角度检验年度净发行异象，与本卡的现金股息/回购/增发的派息口径互补。
- [价值因子：账面市值比](value-book-to-market.md) · [质量与盈利能力因子](quality-profitability.md) · [低波动率因子](low-volatility.md)
- [监管申报、内部人与回购](regulatory-filings-insider-and-buybacks.md) · [跨资产价值与动量](../multi-asset/value-and-momentum-everywhere.md)
- [A 股 PIT 慢变量、行业与股票池陷阱](../../03-backtesting-validation/ashare-pit-slow-variables-industry-and-universe-pitfalls.md) · [PIT 与公司行动](../../03-backtesting-validation/point-in-time-and-corporate-actions.md)
