---
id: strat-prediction-market-clob-mm
title: "预测市场 CLOB 做市：三资产库存、A-S/Logit 改造与开源审计"
domain: 02-strategies
subdomain: market-microstructure
kind: strategy
markets: [prediction-markets, crypto-spot]
tags: [prediction-markets, market-making, polymarket, poly-market-maker, logit-space, avellaneda-stoikov, bs-p, poly-maker, liquidity-rewards, inventory]
evidence: practitioner
sources:
  - "Polymarket/poly-market-maker (MIT), poly_market_maker/{constants.py, app.py, price_feed.py, orderbook.py, strategies/{amm,amm_strategy,bands_strategy}.py} 源码审计"
  - "holypolyfoundation/bs-p (MIT, 162★), packages/crates/c_src/{kernel.c, kernel.h, analytics.c}, src/lib.rs 源码审计"
  - "warproxxx/poly-maker (MIT, 1549★), src/polymaker/strategy/{quoting.py, estimators.py} 源码审计"
  - "Polymarket Official Documentation (docs.polymarket.com, 2026-12-10): trading/{fees,place-orders,market-making}, programs/{maker-rebates,liquidity-rewards}, market-data/{market-details,realtime-data}"
updated: 2026-12-10
summary: "预测市场做市是 Yes / No / USDC 三资产有界价格库存问题：官方规则含 p(1-p) 分类费率、双边奖励评分与动态 tick；硬套 A-S 在边界失效，源码审计揭示官方 poly-market-maker 重复报价、bs-p 填充项分母写错 k 且无跳跃项、poly-maker 奖励带夹紧价差压制毒性防守。"
---

# 预测市场 CLOB 做市：三资产库存、A-S/Logit 改造与开源审计

> **核心判断**：预测市场做市不是“单资产对称挂单”，而是 **Yes、No、USDC 三资产有界区间 $[0, 1]$ 的库存转换与激励博弈**——净库存 $q = y - n$ 才是方向风险，$\min(y, n)$ 只是待合并的锁定抵押品。直接搬用经典 Avellaneda–Stoikov（A-S）算术布朗运动会在边界失效，而高星开源做市库同样暗藏公式与风控缺陷（`poly-market-maker` 按链上余额重复报价、`bs-p` 填充项分母写错导致价差缩水一个数量级且无跳跃项、`poly-maker` 奖励带夹紧价差压制毒性防守）。

---

## 1. 三资产库存与 A-S 在 $[0, 1]$ 边界的三大数学缺陷

预测市场状态为 $(c, y, n)$（USDC 抵押品 $c$、`Yes` 份额 $y$、`No` 份额 $n$），结算支付等价于：

$$\text{仓位} \equiv \underbrace{c + \min(y, n)}_{\text{无风险（合并后可用）}} + \underbrace{|y - n|}_{\text{净方向敞口 } q = y - n}$$

| 维度 | 单资产 A-S / GLFT | 预测市场三资产有界做市 |
| :--- | :--- | :--- |
| 风险库存与资金 | 单标量 $q$，成交即转换现金 | $q = y - n$；买 `Yes`@p 等价卖 `No`@(1−p)；$\min(y, n)$ 需链上合并（gas + 延迟）才能变回保证金 |
| 价格边界与终态 | 无硬边界，连续扩散 $dS = \sigma dW$ | $[0, 1]$ 硬边界；到期跳跃至 $0$ 或 $1$，结算前二元期权 $\partial^2 P/\partial S^2 \to \infty$ |

**直接把 A-S 公式 $r = s - q\gamma\sigma^2\tau,\;\delta = \gamma\sigma^2\tau + \frac{2}{\gamma}\ln(1 + \frac{\gamma}{k})$ 硬套到预测市场有三大缺陷**：

1. **短视窗下填充项主导且不防毒流**：当持有期 $\tau$ 极短、满足 $\gamma\sigma^2\tau \ll \frac{2}{\gamma}\ln(1 + \frac{\gamma}{k})$ 时，最优价差退化为静态订单流弹性函数，完全失去对临近结算跳跃波动的敏感度。
2. **伯努利标准差掩盖极端左尾**：二元合约持有至结算的标准差为 $|q|\sqrt{p(1-p)}$。在 $p = 0.95$ 处，$\sqrt{p(1-p)} \approx 0.218$ 不到 $p = 0.50$（$0.50$）的一半——若按固定波动预算 `risk_budget / sqrt(p(1-p))` 设库存上限，会在 95¢ 处允许超 2 倍仓位，把 `95¢` 的单笔归零左尾（$4.4\sigma$ 跳跃）包装成“低波安全敞口”。
3. **算术扩散越界与 Logit 空间正确改造**：为守住 $[0, 1]$ 边界，工程上应先映射至对数赔率空间 $x = \operatorname{logit}(p) = \ln\frac{p}{1-p}$，在 $x$ 空间做保留价偏斜与半价差计算后再经 $\operatorname{sigmoid}$ 映回概率空间：
   $$r_x = x - q\gamma\sigma_x^2\tau, \qquad \delta_x = \frac{1}{2}\gamma\sigma_x^2\tau + \frac{1}{\gamma}\ln\!\left(1 + \frac{\gamma}{k}\right), \qquad b, a = \operatorname{sigmoid}(r_x \mp \delta_x)$$
   但仍需注意：logit 变换不自动消除二元到期跳跃，且映射回价格空间时半价差近似缩放为 $p(1-p)\delta_x$，在 $p = 0.95$ 处被压缩约 5 倍，必须叠加上下文外部公允价与临近结算硬撤单。

---

## 2. Polymarket 官方规则核查（费率、返佣、奖励与动态 Tick）

以下均经 `docs.polymarket.com`（2026-12-10）核实，切勿沿用社媒“全市场免手续费 / 0.04 边界自动切 0.001”等过时或无据传言：

- **分类费率与 Maker 返佣**：`fee = C × feeRate × p(1 - p)`，**仅 Taker 付费，Maker 费率恒为 `0`**；Taker 费率分三档（Geopolitics `0`，多数常规品类 `0.01`，BTC 5m/15m、Sports、Finance、Tech、Elections、Combos 为 `0.05`）。**Maker 返佣并非人手都有**：按 30 日加权量 $wV = C \cdot p(1-p)$ 分档（`< $200k` 为 `0%`，`$200k–1M` `3%`，`1M–4M` `7%`，`4M–10M` `10%`，`≥ $10M` `15%`），且**免手续费市场与 Combos 不产生返佣**。
- **Liquidity Rewards 平方评分**：$S(v, s) = \left(\frac{v - s}{v}\right)^2 b$（$v$ 为距中价最大有效价差，$s$ 为距规模门槛调整中价的价差，$b$ 为市场乘数）。每个 UTC 日随机每分钟采样（$\le 1440$ 次）。关键规则：中价在 `[0.10, 0.90]` 时单边报价按 `max(min(Q1, Q2), max(Q1, Q2)/3)` 折损计分；**中价落在 `[0, 0.10)` 或 `(0.90, 1]` 时必须双边报价才计分**；带 `150 ms` taker 延迟的市场须挂满同等时长才计分。
- **动态 Tick 与 `post-only` 工程纪律**：最小价位按市场配置（`0.1 / 0.01 / 0.005 / 0.0025 / 0.001 / 0.0001`），官方未公布固定价格切换阈值，必须通过 `GET /tick-size` 读取并订阅 WebSocket `tick_size_change` 事件刷新，违例直接拒单（`breaks minimum tick size rule`）。实盘应一律加 `post-only` 拒绝穿价吃单，并**仅当取整后的目标 tick 变化时才发撤重挂**以节约 API 限频。

---

## 3. 三大开源做市仓库源码审计对比

| 仓库（MIT） | 核心算法与精读路径 | 源码审计发现的真实缺陷与边界 |
| :--- | :--- | :--- |
| **`Polymarket/poly-market-maker`**（331★，2024-07 停更） | `amm.py` / `amm_strategy.py` / `bands_strategy.py`：以 CLOB 中价为中心按 $\sqrt{p}$ 恒定函数生成递增深度阶梯（$L = y/(\sqrt{p_i}-\sqrt{p_l})$），用 `phi` 在 Yes/No 间分配抵押品，差额 $\ge$ `MIN_SIZE=15` 才补单 | ① **`amm_strategy` 重复报价**：直接读取链上 `token_balance_of` 而不扣减在途挂单（同库 `bands_strategy` 却显式扣减 `balance_locked_by_open_*`，会计口径矛盾）；② `< 15` 份补单死区导致小额成交后库存再平衡停滞；③ `Bands` 配置非法时 `try/except` 静默退化为零报价；④ 仅追 CLOB 中价，无外部公允价防守；⑤ 逐步 `round(·, 2)` 累积深度误差 |
| **`holypolyfoundation/bs-p`**（162★，C/Rust SIMD） | `c_src/kernel.c` / `analytics.c`：在 logit 空间算 `r_x = x - q·γσ_b²τ`、`δ_x = ½γσ_b²τ + log1p(γ/k)/k` 再 `sigmoid` 映回；附隐含波动率反推与自适应 Kelly | ① **填充项分母写错**：A-S 原式分母是 $\gamma$，代码写成 `/k`；README 示例（$\gamma=0.08, k=1.2, \sigma=0.2, \tau=0.5$）下原式半价差 `0.807` logit（50¢ 处约 `19¢`），代码仅输出 `0.0546` logit（约 `1.4¢`），且 $\gamma \to 0$ 时价差归零而非 $1/k$；三条 SIMD 路径与隐含波动率反推全用 `/k`，**错误自洽**；② **无任何跳跃项**（`grep -i jump` 仅一行注释），“Logit Jump-Diffusion”名不副实；③ 无 tick 取整、无费用/奖励、无 Yes/No 三资产库存；④ 隐波从对手价差循环反推，对手缩价差时 $\sigma_b \to 0$ 导致库存偏斜消失；⑤ `edge/var` 为均值-方差近似，$p=0.05$ 时比精确 Kelly 大 20 倍 |
| **`warproxxx/poly-maker`**（1549★，Python） | `strategy/quoting.py` / `estimators.py`：归一化库存 $u=(y-n)/q_{\max}$，线性偏斜 `skew = γ·σ_short·u`、`δ = base + c_vol·σ_short + c_tox·toxicity`，`MarkoutTracker` 用 300s 视窗 / 1800s 半衰期 EWMA 负 markout 计毒性 | ① **并非真正 A-S**：偏斜不含 $\tau$ 与 $\sigma^2$，价差为线性加权；② **奖励带夹紧压制风控**：`QUIET` 状态下把半价差硬夹在 `[base, rewards_max_spread/100]` 内，导致盘口毒性上升时无法把价差拉出奖励带外逃逸；本质是为“双边挂单刷流动性奖励”妥协了价差保护 |

---

## 4. 最小可用会计与防守改造

```python
def net_inventory_and_free_balance(balances, open_orders):
    """链上余额 -> 净库存 q 与空闲余额；必须扣除在途挂单占用，避免重复报价。"""
    locked_c = sum(o.size * o.price for o in open_orders if o.side == "BUY")
    locked_yes = sum(o.size for o in open_orders if o.side == "SELL" and o.token == "YES")
    locked_no = sum(o.size for o in open_orders if o.side == "SELL" and o.token == "NO")
    free = {
        "USDC": balances["USDC"] - locked_c,
        "YES": balances["YES"] - locked_yes,
        "NO": balances["NO"] - locked_no,
    }
    # 买 YES@p 与卖 NO@(1-p) 对净敞口 q 作用等价；min(YES, NO) 链上合并前不可作可用保证金
    return free["YES"] - free["NO"], free
```

**从业防守护栏（经验口径）**：结算窗口内主动撤单或大幅拉宽价差；对同一事件簇（同一选举/比赛的多张合约）合并计算 $|y - n|$ 的 USDC 硬上限（避免按 $\sqrt{p(1-p)}$ 在 95¢ 处加倍放仓）；用外部盘口（Deribit / Pinnacle / 跨所价格）做公允价防守，偏离中价超阈值立即停报而非盲追 CLOB 中价。

---

## 失效方式与反面证据

1. **链上余额 $\ne$ 可用库存**：`poly-market-maker` 的 AMM 策略漏扣在途挂单，活跃成交期会反复超报同档位；且链下成交与链上 `merge` 的确认时差会让资金会计再次漂移。
2. **公式抄错与“错误自洽”**：`bs-p` 把 A-S 填充项分母 $\gamma$ 误写为 $k$ 且连同隐波反推一起写错，单元测试全部通过但实盘报价窄了一个数量级——任何开源做市核上线前必须手工核验量纲与极限行为（如 $\gamma \to 0$ 应收敛至 $1/k$）。
3. **为了刷奖励牺牲毒性逃逸**：如 `poly-maker` 在 `QUIET` 状态下把半价差锁死在奖励带内，一旦突发消息驱动单边扫盘，微薄奖励远不足以覆盖毒流 Markout 失血（见 [Markout 审计](../../04-execution-microstructure/markout-and-adverse-selection-audit.md)）。
4. **误判返佣与费率门槛**：30 日加权量低于 `$200k` 的中小做市者 Maker 返佣为 `0%`，免费品类同样无返佣；把高档返佣当成盈亏平衡前提会导致中小资金实盘持续负漂。
5. **极端价格下按标准差放仓导致左尾爆仓**：在 `p = 0.95` 处仅看 $|q|\sqrt{p(1-p)}$ 会放任头寸翻倍，一次 5% 概率反转即可清空多月盈利。

## 关联卡片

- [预测市场全品类策略图谱：跨市场定价公式、微观实证基准与证伪矩阵](prediction-market-category-strategies-and-pricing.md)
- [做市核心模型：Avellaneda-Stoikov 与 GLFT 库存偏斜报价](../../04-execution-microstructure/avellaneda-stoikov-and-glft-mm.md)
- [Maker-First 被动限价执行与逆向选择控制](../../04-execution-microstructure/maker-first-and-adverse-selection.md)
- [Markout 曲线与逆向选择实证审计](../../04-execution-microstructure/markout-and-adverse-selection-audit.md)
- [预测市场微结构与错价套利](../../04-execution-microstructure/prediction-markets.md)
- [Polymarket 套利实战：NegRisk、py-clob-client 与跨平台 / UMA 风险](../../04-execution-microstructure/polymarket-arbitrage-negrisk-and-oracle-risk.md)
- [Polymarket 实盘解剖：135 倍模拟盘幻觉](../../07-postmortems-cases/case-polymarket-autopsy.md)
- [HftBacktest 架构：队列与延迟仿真](../../06-research-systems/hftbacktest-architecture.md)
