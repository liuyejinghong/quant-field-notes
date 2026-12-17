---
id: exec-automated-option-market-making-svi-mass-quote-mmp
title: "期权自动做市（OMM）：无套利 SVI 曲面、组合 Greeks 偏斜与 Mass Quote/MMP 保护"
domain: 04-execution-microstructure
subdomain: options-market-making
kind: concept
markets: [options, crypto-options, index-options]
tags: [market-making, options, svi, ssvi, volatility-surface, greeks, mass-quote, mmp, deribit, risk-control]
evidence: practitioner
sources:
  - "Gatheral, J. & Jacquier, A. (2014), Arbitrage-Free SVI Volatility Surfaces, Quantitative Finance, 14(1), 59-71, DOI: 10.1080/14697688.2013.819986"
  - "Risk-Sensitive Option Market Making with Arbitrage-Free eSSVI (2025), arXiv:2510.04569"
  - "Deribit API Docs, private/set_mmp_config"
  - "Deribit, Mass Quotes Specifications & Starbase Binary API (MassQuoteRequest 130)"
updated: 2026-12-17
summary: "期权自动做市必须以无套利 SSVI 曲面统一整条链的理论价，用组合 Delta/Vega/Gamma 偏斜联动报价，并把批量 Mass Quote 与交易所侧 MMP 熔断作为抵御毒流扫链的最后防线。"
---

# 期权自动做市（OMM）：无套利 SVI 曲面、组合 Greeks 偏斜与 Mass Quote/MMP 保护

> **核心判断**：期权链上数百个行权价与到期日共享同一标的，绝不能孤立地对单张合约挂固定点差。OMM 的生产骨架是：**先用低维无套利 SSVI 曲面统一整条链的理论价，再用组合 Delta/Vega/Gamma 风险偏斜联动刷新所有合约报价，最后通过批量 Mass Quote 与交易所侧 MMP 熔断，在知情毒流扫穿整条链前自动撤单**。但 MMP 只按成交瞬间快照 Greeks 统计窗口流量，对存量持仓的 Gamma-Delta 漂移完全免疫，不能替代本地组合风控。

---

## 1. OMM 实时报价流水线

$$
\text{Fair Value } F_T \longrightarrow \text{Arbitrage-Free SSVI} \longrightarrow \text{Portfolio Greeks Skew}
\longrightarrow \text{Mass Quote Refresh} \longrightarrow \text{Exchange-Side MMP Gate}
$$

每一层都有明确职责：公允价层提供标的锚；曲面层保证同一标的、不同行权价与期限的理论价满足静态无套利；组合 Greeks 层把账本风险转换为整链报价偏移；Mass Quote 层解决延迟与限频；MMP 层在交易所引擎内部提供微秒级最后保护。任何一层缺失，都可能被套利者从蝶式/日历价差或陈旧报价窗口打穿。

---

## 2. 无套利 SSVI 曲面（Gatheral & Jacquier, 2014）

### 2.1 参数化与静态无套利条件

对单只标的，定义对数在值度（log-moneyness）与平值总方差：

$$
k = \ln\left(\frac{K}{F_T}\right), \qquad \theta_T = \sigma_{\text{ATM}}^2(T)\,T
$$

其中 $K$ 为行权价，$F_T$ 为到期 $T$ 的远期/期货价格，$\sigma_{\text{ATM}}(T)$ 为平值隐含波动率，$\theta_T$ 为平值总方差（无量纲）。SSVI 用总隐含方差 $w(k,\theta_T) = \sigma_{\text{BS}}^2(k,T)\,T$（无量纲）参数化为：

$$
w(k,\theta_T) = \frac{\theta_T}{2}\left(1 + \rho\,\varphi(\theta_T)\,k + \sqrt{\left(\varphi(\theta_T)\,k + \rho\right)^2 + \left(1-\rho^2\right)}\right)
$$

变量定义：$\rho \in (-1,1)$ 为偏斜/相关系数参数；$\varphi(\theta_T) > 0$ 为形状函数。公式中 $k$ 与 $\rho$ 均无量纲，故 $\varphi(\theta_T)k$ 无量纲，进而 $w$ 与 $\theta_T$ 同为无量纲总方差。

**极限校验**：令 $k=0$（平值），则 $\varphi(\theta_T)k=0$，根号内为 $\rho^2 + (1-\rho^2)=1$，于是 $w(0,\theta_T)=\frac{\theta_T}{2}(1+0+1)=\theta_T$，与 $\theta_T$ 定义为平值总方差完全一致。再取一组示意参数 $\theta=0.04$、$\varphi=2$、$\rho=-0.5$：两条蝶式充分条件分别给出 $\theta\varphi(1+\lvert\rho\rvert)=0.04\times 2\times 1.5=0.12<4$ 与 $\theta\varphi^2(1+\lvert\rho\rvert)=0.04\times 4\times 1.5=0.24\le 4$，双双满足；若任一条件违背，行权价方向凸性可能破裂并出现负风险中性密度。

Gatheral & Jacquier (2014) 给出的完整静态无套利条件：

1. **无日历套利（Theorem 4.1 充要条件）**：对期限 $T$ 须满足 $\partial_T \theta_T \ge 0$，且函数 $\theta\varphi(\theta)$ 须同时满足下界与上界：
   $$
   0 \le \partial_\theta\big(\theta\,\varphi(\theta)\big) \le \frac{1}{\rho^2}\left(1 + \sqrt{1 - \rho^2}\right)\varphi(\theta)
   $$
   其中当 $\rho = 0$ 时右端上界理解为 $+\infty$。仅校验下界 $\ge 0$ 而遗漏上界并**不足以**保证无日历套利。
2. **无蝶式套利（Theorem 4.2 充分条件，两条必须同时满足）**：
   $$
   \theta\,\varphi(\theta)\left(1 + \lvert\rho\rvert\right) < 4, \qquad \theta\,\varphi(\theta)^2\left(1 + \lvert\rho\rvert\right) \le 4
   $$
   两条不等式共同约束总方差关于行权价的渐近斜率与曲率，避免隐含密度变负。近期工作论文 Zhang (2025, `arXiv:2510.04569`) 探索在无套利 eSSVI 流形上联合控制半价差、对冲强度与曲面微调，但属模拟环境研究且尚无公开实盘资金曲线验证，不可直接照搬其策略参数上线。

### 2.2 Auto-Quoter 曲面刷新

标的价格微秒级跳动时，Auto-Quoter 不需要对每个期权重新做完整非线性校准，而是用低维曲面参数 $(\theta_T, \rho_T, \psi_T)$ 配合最新标的公允价 $F_T$ 重新计算整条链的理论价 $V_j^{\text{theo}}$，保证数百张合约在毫秒内维持全局一致。若曲面参数陈旧或在刷新间隔内被套利者发现违反日历/蝶式约束，组合单（尤其日历与蝶式）会立刻成为对手方的免费套利门票。

---

## 3. 组合 Delta / Vega / Gamma 的整链联动偏斜

设做市商当前期权与标的期货/永续总账本的净风险敞口为 $(\Delta_{\text{port}}, \mathcal{V}_{\text{port}}, \Gamma_{\text{port}})$。对链上第 $j$ 张期权合约，其单位敏感度为 $(\Delta_j, \mathcal{V}_j, \Gamma_j)$。工程上常用线性风险惩罚把组合敞口映射为第 $j$ 张合约的理论价偏移：

$$
\Delta V_j^{\text{skew}} = -\lambda_\Delta\,\Delta_{\text{port}}\,\Delta_j - \lambda_{\mathcal{V}}\,\mathcal{V}_{\text{port}}\,\mathcal{V}_j - \lambda_\Gamma\,\Gamma_{\text{port}}\,\Gamma_j
$$

其中 $\lambda_\Delta, \lambda_\mathcal{V}, \lambda_\Gamma > 0$ 为风险惩罚系数（按敞口与合约敏感度量纲校准，使各项均为价格单位）。该式是自动报价器的线性风险惩罚近似，不是 Gatheral-Jacquier 静态曲面定理的一部分；系数须按到期、虚实值与流动性校准。

**符号自检**（空 Vega 回补）：当账本累积大量空 Vega，即 $\mathcal{V}_{\text{port}} < 0$，对高 Vega 的平值/远月期权（$\mathcal{V}_j > 0$）：

$$
-\lambda_{\mathcal{V}}\,\mathcal{V}_{\text{port}}\,\mathcal{V}_j > 0
$$

该合约定价偏移为正，即**同时抬高买价与卖价**：更高的买价鼓励对手方把期权卖给做市商（帮助回补空 Vega），更高的卖价抑制对手方继续从做市商买入期权（减少继续卖出 Vega）。Delta 敞口 $\Delta_{\text{port}}$ 通常优先由底层永续/期货（如 ES 或 BTC-PERPETUAL）高速外部对冲归零；Vega 与 Gamma 缺乏同等流动性代理池，主要靠整链曲面偏斜内部化消化。若组合持有正 Gamma，$\Gamma_{\text{port}} > 0$ 时对高 Gamma 合约的偏移项 $-\lambda_\Gamma\Gamma_{\text{port}}\Gamma_j < 0$，同步下调双边报价以吸引对手方买入、帮助做市商主动卖出多余 Gamma 降低敞口，方向与空 Vega 情形相反。

---

## 4. Mass Quote 批量报单协议

期权链一次底层跳动需同时刷新上百个报价，逐单 `NewOrderSingle` 会触发限频并制造陈旧报价窗口。Deribit 提供两套批量报单协议，其容量与错误语义不同：

| 协议 | 单次容量 | 格式与特性 | 部分失败语义 |
| :--- | :--- | :--- | :--- |
| JSON-RPC `private/mass_quote` | 单次最多 100 个双边报价 | 独立于普通订单的限频配额；每 MMP 组每合约每边仅允许 1 档报价（多层需建多个 MMP 组）；减量保留盘口时间优先级 | 单边独立校验语义 |
| Starbase 二进制 `MassQuoteRequest (130)` | 单包最多 15 组报价 | 每组 44 字节定长；支持 `Price9` 定点价与 `SelfMatchPreventionId` | 任意单边非法数量会拒绝整包 |

**防自成交排序规则**：若同一 Mass Quote 中双边同时上移，撮合引擎**强制先改卖单再改买单**；双边同时下移则**先改买单再改卖单**，防止改价过程中的瞬时交叉自成交。挂单量缩减（`QuantityReduced`）保留盘口时间优先级；重复发送相同报价、频繁撤单或高频触发保护会被限制 Mass Quote 权限。

---

## 5. MMP（Market Maker Protection）熔断机制

每个 Mass Quote 必须绑定一个 `mmp_group`（子账户级隔离）。按标的指数配置滑动窗口与四类触发上限（`private/set_mmp_config`）：

| 参数 | 语义 | 口径要点 |
| :--- | :--- | :--- |
| `interval` | 滑动统计窗口（上限 3600 秒） | 窗口内累计成交量/Greeks 变化 |
| `frozen_time` | 触发后冻结时长；0 表示需手动 `reset_mmp` | 冻结期内该组不能继续报价 |
| `quantity_limit` | 窗口内**方向无关**总成交量上限 | 买单 10 手 + 卖单 10 手 = 20 手计入 |
| `delta_limit` | 窗口内净成交 Delta 绝对变化上限 | 以基础币计 |
| `vega_limit` | 窗口内净成交 Vega 绝对变化上限 | 按成交瞬间快照 Greeks |
| `max_quote_quantity` (MQQ) | 按基础币限制单边单合约挂单总量并预留初始保证金 | 可设得高于 `quantity_limit`，以便部分成交阶段提前触发保护 |

**触发动作**：任一阈值被击穿，交易所引擎立即自动撤销该 MMP 组内全部挂单（`CanceledByMmp`），并进入 `frozen_time` 或等待手动 `reset_mmp`。

**致命盲区**（快照 Greeks）：Deribit 评估 MMP 的 Delta/Vega 时**严格采用成交瞬间的快照 Greeks**，而非事后随标的波动重算的实时 Greeks。这意味着：

1. MMP 能拦截窗口内**新成交**把整组敞口推过阈值，从而挡住一次性毒流扫链；
2. 但若标的随后剧烈跳空，导致**存量持仓**因 Gamma 产生新的 Delta/Vega 漂移，且期间没有新成交，MMP **不会**因存量风险变化自动触发；
3. 因此 OMM 必须把交易所 MMP 当作「成交流量保险丝」，同时自建本地组合风控网关，实时重算存量 Greeks 并用标的期货/永续做外部对冲。

| 防线层级 | 触发依据 | 覆盖风险 | 主要盲区 |
| :--- | :--- | :--- | :--- |
| 交易所侧 MMP | 窗口内新成交瞬间快照 Greeks 与成交量 | 多腿/多行权价同时被毒流扫单 | 存量持仓跳空后的 Gamma-Delta 漂移；冻结期失去报价能力 |
| 本地组合风控网关 | 实时重算全账本 Greeks 与限额 | 存量风险漂移、集中度与到期风险 | 依赖本地行情延迟与撤单通道可用性 |
| 标的期货/永续对冲 | 组合 Delta 越限后外部 Taker | 方向性 Delta 暴露 | 基差、冲击成本与相关性断裂；无法直接对冲 Vega/Gamma |

---

## 6. 工程落地要点

1. **曲面层强制约束检查**：每次参数更新后同时校验 Theorem 4.1（$\partial_T\theta_T \ge 0$ 且 $0 \le \partial_\theta(\theta\varphi(\theta)) \le \frac{1}{\rho^2}(1+\sqrt{1-\rho^2})\varphi(\theta)$）与 Theorem 4.2 两条蝶式条件（$\theta\varphi(\theta)(1+\lvert\rho\rvert)<4$ 且 $\theta\varphi(\theta)^2(1+\lvert\rho\rvert)\le 4$）；任一不满足时宁可暂停整链报价或回退上一组可行参数，也不要发出可被日历/蝶式套利的理论价。
2. **组合 Greeks 聚合到子账户级**：Auto-Quoter 必须以整个期权+期货账本的净敞口计算 $\Delta_{\text{port}}, \mathcal{V}_{\text{port}}, \Gamma_{\text{port}}$，不能逐合约独立偏斜；不同到期/行权价共享同一套曲面参数与风险惩罚。
3. **Mass Quote 按协议能力分路**：主力链刷新用 JSON-RPC 100 双边报价并维护独立限频预算；需要极低延迟与二进制定点价时用 Starbase `MassQuoteRequest (130)`，但要接受 15 组上限与「单边非法拒绝整包」的容错语义，不能按 JSON-RPC 逐边成功假设重试。
4. **MMP 参数按策略容量分层**：`quantity_limit`、`delta_limit`、`vega_limit` 与 MQQ 联调，避免设得过紧导致频繁 `CanceledByMmp` 进入冻结甚至被限制权限，也避免设得过松让毒流在窗口内扫穿整条行权链；同时用本地网关覆盖存量 Gamma-Delta 漂移盲区。
5. **到期与 Pin Risk 单独处理**：临近到期时高 Gamma 合约的 Greeks 变化极快，MMP 快照 Greeks 更易失真；应配合到期前减仓、关闭临近到期行权价报价或独立风控限额。

---

## 失效方式与反面证据

- **单一突发新闻扫穿整条期权链**：若 OMM 未启用交易所侧 MMP，或仅靠本地程序收到成交回报后再发撤单，在网络往返与撤单生效的时间窗内，知情套利者可同时吃光多个行权价与到期日的陈旧报价，瞬间积累灾难性单边 Delta 与巨额空 Gamma。
- **MMP 快照 Greeks 的「假安全」盲区**：Deribit MMP 只统计窗口内新成交瞬间的 Delta/Vega，对存量持仓因标的暴涨暴跌产生的 Gamma-Delta 漂移完全免疫。若做市商仅依赖 MMP 而不做本地实时组合 Greeks 重算与外部对冲，跳空后可能发现 MMP 未触发但账户已严重超限。
- **MMP 参数过紧或协议滥用**：把 `quantity_limit` 或 `delta_limit` 设得过紧导致频繁触发 `CanceledByMmp`，不仅会进入 `frozen_time` 失去流动性供给资格，还面临 Mass Quote 权限被限制；重复发送相同报价、频繁撤单同样触发滥用风控。
- **Mass Quote 部分失败语义混用**：把 JSON-RPC 的单边独立校验假设套用到 Starbase 二进制 `MassQuoteRequest (130)`，会在任意单边数量非法时整包被拒，导致整条链报价意外空缺；反之按整包语义设计 JSON-RPC 重试也会造成部分重复报价。
- **静态无套利不等于动态对冲盈利**：Gatheral & Jacquier (2014) 的 SSVI 条件只保证曲面内部无静态日历/蝶式套利，不提供动态对冲损益最优偏斜，也不处理 FOMC/减半等极端事件日的断点跳变；若把静态无套利误当作动态无风险，会在跳空与波动率曲面重定价中亏损。
- **曲面参数陈旧与跨腿套利**：Auto-Quoter 若未在每次标的跳动后同步刷新 $F_T$ 与曲面参数，理论价会短暂违反静态约束；套利者可利用组合簿（见 [隐含订单与多腿订单簿微结构](implied-orders-and-multi-leg-orderbook-microstructure.md)）的日历/蝶式订单直接吃掉偏差。
- **过度线性化的 Greeks 偏斜**：$\Delta V_j^{\text{skew}}$ 是线性惩罚近似，未刻画深度虚值/深度实值期权的非线性 Gamma、波动率微笑曲率与到期日跳跃；参数 $\lambda$ 跨品种硬套或长期不重标定会造成报价方向与真实边际风险脱节。
- **研究论文参数不可直接上线**：arXiv:2510.04569 的 eSSVI 联合控制与参数约束是在模拟环境下提出的，尚无公开实盘资金曲线验证，不可将其策略参数或 RL 输出直接视为生产配置。

---

## 关联卡片

- [波动率曲面、已实现方差、远期波动率与 VVIX 及交易商流](../02-strategies/options-volatility/vol-surface-rv-forward-vol-vvix-and-dealer-flows.md)
- [SPX 0DTE 微结构：VIX1D 时钟、到期奇异性与做市商对冲流](../02-strategies/options-volatility/spx-0dte-microstructure-and-dealer-hedging-flows.md)
- [期权实盘清算与爆仓防坑：OCC 自动行权、除息提前指派、Pin Risk、AM/PM 结算与 Box Spread](options-exercise-assignment-pin-risk-and-settlement.md)
- [隐含订单与多腿订单簿微结构：CME 隐含引擎、美股期权 COB 与加密组合簿](implied-orders-and-multi-leg-orderbook-microstructure.md)
- [多资产协同做市：协方差交叉库存偏斜、内部化与外部 Taker 对冲边界](multi-asset-market-making-cross-skew-and-hedging.md)
- [做市核心模型：Avellaneda-Stoikov 与 GLFT 库存偏斜报价](avellaneda-stoikov-and-glft-mm.md)
- [自成交预防（STP/SMP）与洗售合规：两层次防御、跨场所原生规格矩阵与防环状态机](self-trade-prevention-stp-smp-and-wash-trade-compliance.md)
