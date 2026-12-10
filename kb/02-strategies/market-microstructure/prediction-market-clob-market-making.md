---
id: strat-prediction-market-clob-mm
title: "预测市场 CLOB 做市：Yes / No / 抵押品三资产库存、sqrt 恒定函数阶梯报价与结算前逆向选择"
domain: 02-strategies
subdomain: market-microstructure
kind: strategy
markets: [prediction-markets, crypto-spot]
tags: [prediction-markets, market-making, polymarket, poly-market-maker, inventory, amm, adverse-selection]
evidence: practitioner
sources:
  - "Polymarket/poly-market-maker (MIT), poly_market_maker/{constants.py, app.py::get_balances, price_feed.py::PriceFeedClob.get_price, orderbook.py, strategies/amm.py::{AMM.__init__, set_price, phi, _buy_size, _sell_size, AMMManager.get_expected_orders, collateral_allocation}, strategies/amm_strategy.py::get_orders, strategies/bands_strategy.py::get_orders} 源码审计（gh api, 2026-12-10）"
  - "Practitioner field notes on binary-event market making near resolution（结算前 gamma 跳跃、外部公允价防守为经验口径）"
updated: 2026-12-10
summary: "预测市场做市是 Yes / No / 抵押品三资产库存问题：官方 poly-market-maker 用 sqrt 恒定函数阶梯、15 份最小补单与 CLOB 中价目标，但 AMM 策略按链上余额报价不计在途挂单会重复报价，配置非法时静默不报价，中价追踪在结算前被逆向选择。"
---

# 预测市场 CLOB 做市：Yes / No / 抵押品三资产库存、sqrt 恒定函数阶梯报价与结算前逆向选择

> **核心判断**：预测市场做市不是"在一个资产上挂双边"，而是 **Yes、No、USDC 三种库存之间的转换与对冲**——净库存 $q = y - n$ 才是方向性风险，$\min(y, n)$ 只是以份额形式持有的抵押品，用之前要先付一次链上合并的代价。Polymarket 官方 `poly-market-maker` 给出了一条可读的参考实现（sqrt 恒定函数阶梯 + 15 份最小补单 + CLOB 中价目标），但它的 AMM 策略按链上余额报价、不计在途挂单，bands 配置非法时静默退化，目标价只会追中价——在结算前的二元跳跃里，这三点分别对应重复报价、单边敞口与被信息流扫单。

| 维度 | 结论 |
|---|---|
| 参考实现 | `Polymarket/poly-market-maker`（MIT，331★，最后推送 2024-07）：`amm_strategy` 与 `bands_strategy` 共用同一套"期望订单集 → 差集撤单 / 补单"同步循环 |
| 定价 | 目标价 = CLOB 中价（`PriceFeedClob`）；围绕目标价按 `spread` / `delta` / `depth` 生成阶梯，每档数量由 $\sqrt{p}$ 恒定函数曲线给出 |
| 规模纪律 | `MIN_TICK = 0.01`、`MIN_SIZE = 15.0`、`MAX_DECIMALS = 2` |
| 适合 | 理解预测市场做市的库存结构与订单簿同步循环；作为被审计对象 |
| 不适合 | 结算前高 gamma 阶段裸挂；把链上余额当可用库存的实盘 |

---

## 1. 三资产库存：与单资产 A-S / GLFT 的本质差异

Avellaneda-Stoikov 与 GLFT 的状态是（现金, 单一风险资产）：库存 $q \in [-Q, Q]$，保留价 $r = s - q\gamma\sigma^2\tau$，报价围绕 $r$ 偏斜。预测市场的状态是 $(c, y, n)$：USDC 抵押品 $c$、`Yes` 份额 $y$、`No` 份额 $n$，结算支付为

$$\text{Yes 胜}:\; c + y, \qquad \text{No 胜}:\; c + n \quad\Longrightarrow\quad \text{仓位} \equiv \underbrace{c + \min(y, n)}_{\text{无风险}} + \underbrace{|y - n|}_{\text{单边敞口，方向由 } \mathrm{sign}(y-n)}$$

由此得到三条与单资产做市不同的规则：

| 维度 | 单资产 A-S / GLFT | 预测市场三资产做市 |
|---|---|---|
| 风险库存 | $q$ 一个量 | $q = y - n$；$\min(y, n)$ 是待合并的抵押品，不是可用保证金 |
| 现金 ↔ 资产 | 成交即转换 | 拆分 / 合并是链上交易（gas + 确认延迟）；买 `Yes`@p 与卖 `No`@(1−p) 对库存的作用相同、现金流方向相反 |
| 价格边界 | 无硬边界 | $[0, 1]$ 硬边界；接近 0 / 1 时 0.01 tick 占价格的比例剧增，报价分辨率不足 |
| 终态 | 无到期 | 到期跳跃至 0 / 1，扩散假设失效 |
| 模型假设 | 价格连续、库存惩罚二次 | 价格是终态 0 / 1 的鞅 + 跳跃；库存惩罚应作用于 $\lvert y-n\rvert$ 而不是份额数 |

`poly-market-maker` 的 `AMMManager` 正是围绕这条规则构造的：它为 `Token.A`（Yes）与 `Token.B`（No）各建一个 AMM 阶梯，再用 `collateral_allocation` 把抵押品在两侧之间分配，使两侧的（卖出库存 + 买入抵押品）大致对称。

---

## 2. `poly-market-maker` 代码审计

### 2.1 阶梯生成：`AMM.set_price`

以目标价 $p_i$ 为中心：

$$p_u = \mathrm{round}\big(\min(p_i + d,\, p_{\max}),\, 2\big), \qquad p_l = \mathrm{round}\big(\max(p_i - d,\, p_{\min}),\, 2\big)$$

买阶梯从 $p_i - s$ 起每次减 $\delta$、直到 $< p_l$；卖阶梯从 $p_i + s$ 起每次加 $\delta$、直到 $> p_u$；每一步都 `round(·, 2)`。构造函数在 `spread >= depth` 时直接抛出 `Depth does not exceed spread`。逐步取整使实际深度与配置相差至多（档数 × 0.005），`depth` 只有几档时不可忽略。

### 2.2 sqrt 恒定函数曲线：`_buy_size` / `_sell_size` / `phi`

给定抵押品 $y$ 与卖出库存 $x$，累计规模曲线为

$$L = \frac{y}{\sqrt{p_i} - \sqrt{p_l}}, \quad \text{buy}(p_t) = L\left(\frac{1}{\sqrt{p_t}} - \frac{1}{\sqrt{p_i}}\right); \qquad L' = \frac{x}{1/\sqrt{p_i} - 1/\sqrt{p_u}}, \quad \text{sell}(p_t) = \frac{L'}{\sqrt{p_u}} - \frac{L'}{\sqrt{p_t}} + x$$

每档数量取累计曲线的一阶差分（`diff`）并向下取整到 2 位。曲线对 $p_t$ 是凸的：**离中价越远，档位规模越大**——形式上与 Uniswap v3 集中流动性的 $\sqrt{p}$ 储备曲线同构，是"用一份库存给一段价格区间提供递增深度"的离散化。`phi = buy(p_i − s) / y` 是押在最优买价上的抵押品份额，$1/\phi$ 就是阶梯的深度倍数。

抵押品在两侧的分配：

$$y_A = \frac{x^{(1)}_A - x^{(1)}_B + y\,\phi_B}{\phi_A + \phi_B}, \quad \text{clip 到 } [0, y], \quad y_B = y - y_A$$

其中 $x^{(1)}$ 是各侧最优卖单规模：卖库存更大的一侧分到更少的买入抵押品，使总敞口对称；库存失衡到一侧分到 0 时，该侧只剩卖单、不再挂买单——这是阶梯版的库存偏斜，而不是 A-S 式的连续偏斜。

### 2.3 同步循环与四个陷阱：`amm_strategy.get_orders`

循环先算期望订单集，按 `(price, side, token)` 做差集：不在期望集里的挂单撤掉；同一订单类型下若挂单总量 > 期望量则全撤，否则只补差额，且**只有差额 ≥ `MIN_SIZE = 15.0` 时才下单**。

1. **重复报价（在途挂单不计入余额）**：`orderbook.balances` 来自 `app.get_balances` → 链上 `token_balance_of`；挂单不会减少链上余额。`get_expected_orders` 用 `min(balances[Collateral], max_collateral)` 算买单、用链上份额余额算卖单，于是挂单被重复计入"可用量"，成交在途时会对同一档位反复补单。对照组 `bands_strategy.get_orders` 显式扣减 `balance_locked_by_open_buys` / `balance_locked_by_open_sells` 得到 free balance——同一仓库里两种策略的会计口径不一致。
2. **最小补单死区**：差额 < 15 份永不下单。小额成交后阶梯长期欠量，库存再平衡停滞；15 份 × 0.50 = \$7.5 的最小下单额本身就大于很多预测市场的一档深度。
3. **配置非法时静默不报价**：`Bands(config.get("bands"))` 包在 `try/except` 里，失败只写一条日志（"Config is invalid ... Treating the config as if it has no bands."）后继续运行，结果是静默不报价而不是显式失败。
4. **中价追踪**：`PriceFeedClob.get_price` 直接返回 `clob_api.get_price(token_id)` 的中价，没有任何外部公允价值防守；每次成交后阶梯围绕新中价重新居中。

---

## 3. 结算前逆向选择与二元跳跃风险

A-S 的最优价差假设价格是扩散过程；二元事件合约临近结算时价格是收敛到 0 / 1 的跳跃过程：以二元期权近似，$P = N(d_2)$，平值附近 $\partial^2 P / \partial S^2 \to \infty$（$t \to T$），单位新闻引起的价格跳变越来越大。此时中价追踪的报价会在被信息流扫单后才跟着移动——成交永远在错误的一侧，然后围绕新中价重报。

从业护栏（经验口径，非实证）：

- 结算窗口内撤单或把 `spread` / `depth` 拉宽到"跳变一个 tick 也吃不掉我"的量级；
- 对 $|y - n|$ 设按 USDC 计的硬上限，并对同一事件簇（同一选举、同一场比赛的多张合约）合并计算；
- 用相关市场、跨平台价格或模型概率做外部公允价，偏离中价超过阈值时停报，而不是盲追中价；
- 对 NegRisk 事件检查 $\sum_i P_i$，偏离 1 过大时先怀疑自己的目标价而不是市场；
- 把买 `Yes`@p 与卖 `No`@(1−p) 视为同一笔流动性：库存会计按 $y - n$ 记账，否则一次互补成交会被记成两次。

---

## 4. 最小可用改造：按净库存与空闲余额记账

把上面的事实压成两段会计代码，就是 AMM 策略与 bands 策略的差别：

```python
def net_inventory(balances, open_orders):
    """链上余额 -> 净库存 q 与空闲余额；挂单占用量必须显式扣减。"""
    locked_c = sum(o.size * o.price for o in open_orders if o.side == "BUY")
    locked_yes = sum(o.size for o in open_orders if o.side == "SELL" and o.token == "YES")
    locked_no = sum(o.size for o in open_orders if o.side == "SELL" and o.token == "NO")
    free = {"USDC": balances["USDC"] - locked_c,
            "YES": balances["YES"] - locked_yes,
            "NO": balances["NO"] - locked_no}
    # 买 YES@p 与卖 NO@(1-p) 对 q 的作用相同：成交回报统一折算到 q
    q = free["YES"] - free["NO"]
    return q, free  # 阶梯围绕 q 偏斜；min(free["YES"], free["NO"]) 合并前不可当保证金

def ladder_depth_multiplier(spread, phi):
    """phi = buy(p_i - spread) / y；1/phi 即最优档占抵押品的倍数，决定阶梯"厚度"。"""
    return 1.0 / phi if phi > 0 else float("inf")
```

两处要点：① 空闲余额扣减必须与 `bands_strategy` 一致，否则就是第 2.3 节的重复报价；② 阶梯"厚度"由 $1/\phi$ 与 `depth` 共同决定，结算前应同时压低两者而不是只拉宽 `spread`。

---

## 5. 失效方式与反面证据

1. **链上余额 ≠ 可用库存**：AMM 策略的重复报价不是边界情况而是常态——只要有挂单在簿，期望订单集就会把同一档位再算一遍；成交越活跃，超报越严重。
2. **最小补单死区让库存偏斜失灵**：阶梯靠补单来响应成交，差额 < 15 份的补单永远不发，小额多次成交后实际挂单与期望脱节。
3. **静默退化**：配置文件一处非法就变成"零报价机器人"，只有日志里一条异常；做市系统必须把"不报价"当成需要告警的状态。
4. **中价追踪 = 逆向选择**：目标价唯一来源是 CLOB 中价，结算前 gamma 跳变阶段没有防守；见 [Markout 与逆向选择审计](../../04-execution-microstructure/markout-and-adverse-selection-audit.md) 的测量方法。
5. **逐步取整的累积偏差**：`round(·, 2)` 在 `set_price` 的每一步执行，深度与档位数量都偏离配置；`depth` 不足 10 档时偏差占比可观。
6. **拆分 / 合并的链上延迟**：$\min(y, n)$ 要变成可用抵押品需要一次 Polygon 交易，成交（链下）与合并（链上）之间的时差会让会计口径再次漂移。
7. **模型层假设不匹配**：A-S 的扩散 / 二次库存惩罚在终态 0 / 1 的合约上不成立；把单资产做市参数平移到预测市场，等于用错误的 gamma 定价跳跃风险。
8. **审计范围**：本卡基于 `amm.py`、`amm_strategy.py`、`bands_strategy.py`、`orderbook.py`、`price_feed.py`、`constants.py`、`app.py` 的精读；`clob_api.py` 的下单与 `lifecycle.py` 未精读，订单生命周期管理的事实不在本卡范围。

## 关联卡片

- [做市核心模型：Avellaneda-Stoikov 与 GLFT 库存偏斜报价](../../04-execution-microstructure/avellaneda-stoikov-and-glft-mm.md)
- [Maker-First 被动限价执行与逆向选择控制](../../04-execution-microstructure/maker-first-and-adverse-selection.md)
- [Markout 曲线与逆向选择实证审计](../../04-execution-microstructure/markout-and-adverse-selection-audit.md)
- [预测市场微结构与错价套利](../../04-execution-microstructure/prediction-markets.md)
- [Polymarket 套利实战：NegRisk、py-clob-client 与跨平台 / UMA 风险](../../04-execution-microstructure/polymarket-arbitrage-negrisk-and-oracle-risk.md)
- [跨市场领先-滞后套利与防御](cross-venue-lead-lag-arbitrage.md)
- [个人小资金零费率高频做市](../../04-execution-microstructure/retail-zero-fee-market-making.md)
- [集中流动性 AMM、LVR 与 JIT 流动性博弈](../../04-execution-microstructure/uniswap-v3-lvr-and-jit.md)
- [HftBacktest 架构：队列与延迟仿真](../../06-research-systems/hftbacktest-architecture.md)
- [Polymarket 实盘解剖：135 倍模拟盘幻觉](../../07-postmortems-cases/case-polymarket-autopsy.md)
- [GitHub 量化开源生态全景与选型](../../06-research-systems/open-source-quant-projects-landscape.md)
