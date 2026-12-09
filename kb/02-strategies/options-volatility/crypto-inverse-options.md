---
id: strat-crypto-inverse-options
title: "币本位反向期权 Inverse Options 的非线性 Delta 与损益结构"
domain: 02-strategies
subdomain: options-volatility
kind: strategy
markets: [options, crypto]
tags: [crypto, inverse-options, delta, convexity, deribit, collateral]
evidence: practitioner
sources:
  - "Deribit Options Documentation & Pricing Specification"
  - "Clark, I. J. (2011). *Foreign Exchange Option Pricing*."
updated: 2026-12-10
summary: "币本位反向期权以 USD 计价但以 BTC/ETH 结算，导致币本位损益曲线呈现 S/(S) 非线性双曲特征，现货与永续对冲时必须扣除期权自身的币本位价值 Delta。"
---

# 币本位反向期权 Inverse Options 的非线性 Delta 与损益结构

> **核心判断**：在币本位反向期权（如 Deribit BTC/ETH 期权）中，由于保证金与盈亏均以标的币种（BTC/ETH）而非美元结算，期权的美元收益会再次被币价 $S_T$ 除一次，导致「币本位 Delta」与传统 USD 计价的「Black-Scholes Delta」存在结构性偏差。

## 核心公式与直觉

### 1. 币本位到期损益的双曲结构

设标的现货美元价格为 $S$，行权价为 $K$（USD 计价）。一张合约名义价值为 1 枚标的币：

- **美元本位到期收益**：$\text{Payoff}_{\text{USD}} = \max(S_T - K, 0)$（Call）或 $\max(K - S_T, 0)$（Put）。
- **币本位到期收益（实际入账数量）**：
  $$\text{Payoff}_{\text{Coin}}^{\text{Call}} = \frac{\max(S_T - K, 0)}{S_T} = \max\left(1 - \frac{K}{S_T}, 0\right)$$
  $$\text{Payoff}_{\text{Coin}}^{\text{Put}} = \frac{\max(K - S_T, 0)}{S_T} = \max\left(\frac{K}{S_T} - 1, 0\right)$$

**直观后果**：
- **Call 的币本位收益有上限**：即便 $S_T \to \infty$，1 张 Call 最多赚取 1 枚币（币本位上行凹性）；但换算成美元时，那 1 枚币本身也随着 $S_T$ 暴涨。
- **Put 的币本位收益无上限（凸性爆炸）**：当 $S_T \to 0$ 时，$K/S_T \to \infty$，卖出裸 Put 的币本位亏损呈双曲发散，且抵押品 BTC/ETH 本身也在暴跌，极易引发连环强平。

### 2. 币本位 Delta 与美元本位 Delta 的精确换算

设 $V_{\text{USD}}(S)$ 为期权的美元价值，$V_{\text{Coin}}(S) = \frac{V_{\text{USD}}(S)}{S}$ 为币本位价值（即交易所盘口报价的 BTC 权利金）。若用**现货或币本位永续合约**对冲，真正需要中和的是**期权美元总值对 $S$ 的敏感度**或**持仓净币本位 Delta**：

- **Black-Scholes 美元 Delta**：$\Delta_{\text{USD}} = \frac{\partial V_{\text{USD}}}{\partial S}$
- **账户净币本位持仓（含未实现权利金）下的等效对冲量**：
  $$\Delta_{\text{Coin}} = \Delta_{\text{USD}} - V_{\text{Coin}} = \frac{\partial V_{\text{USD}}}{\partial S} - \frac{V_{\text{USD}}}{S}$$
  这是因为你手里收/付的权利金本身也是以币计价的——权利金本身自带 1 倍现货 Delta！

## 实战应用

1. **正确对冲 Delta（防止过度或不足对冲）**：
   - 在 Deribit 等币本位平台，若同时使用**币本位反向永续**对冲期权组合，应跟踪交易所提供的 `Adjusted Delta`（即 $\Delta_{\text{USD}} - V_{\text{Coin}}$），而非直接拿 BS $\Delta_{\text{USD}}$ 去下单，否则深度实值 Call 或高权利金远期期权会产生明显残余方向暴露。
2. **卖方保证金与币价下跌的「双杀效应」**：
   - 卖出 BTC Put 时，如果 BTC 下跌 30%，你的保证金抵押品美元价值缩水 30%，同时 Put 的币本位亏损按 $K/S_T$ 非线性放大，两者叠加导致维持保证金率恶化速度远超 USD 结算期权。
3. **跨平台套利与保证金分离**：
   - 将币本位期权与 USDC 结算（Linear）期权对比隐含波动率时，需考虑抵押品币种自带的 Quanto/复合波动率差异及资金占用成本。
4. **实盘数值示例（直觉验证）**：
   - 假设 BTC 现价 $S = 100{,}000$ USD，你买入 1 张平值 Call（$K = 100{,}000$），权利金 $V_{\text{Coin}} = 0.05\text{ BTC}$（即 5,000 USD），美元 Black-Scholes Delta $\Delta_{\text{USD}} \approx 0.52$。
   - 若直接用币本位永续合约做空 $0.52\text{ BTC}$ 名义仓位，你实际上**过度做空了 $0.05\text{ BTC}$**（因为你支付了 $0.05\text{ BTC}$ 权利金，本身已减少了 $0.05\text{ BTC}$ 多头敞口）。
   - 正确对冲量应为 $\Delta_{\text{Coin}} = 0.52 - 0.05 = 0.47\text{ BTC}$ 空单；若你是期权卖方收到 $0.05\text{ BTC}$ 权利金，则需多空 $0.05\text{ BTC}$ 以中和收到币的现货敞口。

## 失效方式与常见误区

- **直接套用美股 BS 公式的 Delta 对冲**：忽略权利金本身的币本位价值 $V_{\text{Coin}}$，在 Gamma Scalping 中会导致多头 Call 实际净多币、多头 Put 实际净空币的隐蔽方向敞口。
- **用美股思路评估币本位卖 Put 风险**：在美股市场，1 张 50% 虚值 Put 的最大美元亏损有限且现金担保确定；在币本位市场，以币作保卖 Put 属于「错向风险（Wrong-way Risk）」，标的大跌同时摧毁抵押品价值。
- **混淆标记价格（Mark Price）计价单位**：做波动率曲面对齐时，混用 USD 计价权利金与 BTC 计价权利金会直接算错隐含波动率。
- **忽视组合保证金（Portfolio Margin）下的相关性折算**：在极端插针行情中，交易所风控引擎可能临时上调反向期权的维持保证金因子，即便 Delta 账面中性也可能触发强平。
- **交割前 30 分钟的流动性真空**：加密期权统一结算窗口附近，现货指数与盘口隐含波动率常出现剧烈滑点，临近交割的高 Gamma 持仓应提前平仓或展期。

## 关联卡片

- [Gamma Scalping](gamma-scalping.md)
- [波动率偏度与尾部保护](options-skew-and-tail-hedging.md)
- [交易者的期权数学](../../01-foundations/options-math.md)
- [跨式与宽跨式交易](options-straddle-and-strangle.md)

> [!WARNING]
> 若账户同时持有美元稳定币（USDC）结算与币本位反向结算期权，跨币种统一组合保证金下必须显式监控现货暴跌引发的维持保证金非线性跳升。
