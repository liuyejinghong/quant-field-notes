---
id: sys-pre-trade-risk-gateway-15c3-5-and-kill-switches
title: "内联前置风控网关：15c3-5 监管蓝本、五道确定性硬校验与四级 Kill Switch"
domain: 06-research-systems
subdomain: risk-gateway
kind: architecture
evidence: practitioner
markets: [multi-asset, equities, futures, crypto-perp, crypto-spot]
tags: [pre-trade-risk, kill-switch, market-access, fat-finger, risk-gateway, oms]
sources:
  - "SEC (2010), Risk Management Controls for Brokers or Dealers with Market Access, 17 CFR § 240.15c3-5, Release No. 34-63241（含 SEC Division of Trading and Markets 的 Rule 15c3-5 FAQs）"
  - "FIA (July 2024), Best Practices for Automated Trading Risk Controls and System Safeguards"
  - "nautechsystems/nautilus_trader (LGPL-3.0, develop)：crates/risk/src/engine/mod.rs、crates/model/src/enums.rs（TradingState：Active = 1 / Reducing = 2 / Halted = 3）、PR #5184、PR #4761"
  - "QuantConnect/Lean (Apache-2.0, master)：Algorithm.Framework/Risk/MaximumDrawdownPercentPerSecurity.py、Common/Brokerages/IBrokerageModel.cs 的 CanSubmitOrder"
  - "价格箍幅度、参考价新鲜度上限、OTR 与拒单风暴阈值属从业者经验参考区间，非监管或交易所规定常量"
updated: 2026-12-13
summary: "前置风控必须是策略之外、同步内联、失败即拒的确定性网关：参考价、价格箍、名义额、最坏情形仓位、reduce-only 五道硬校验，加上不依赖被杀进程的四级 Kill Switch。"
---

# 内联前置风控网关：15c3-5 监管蓝本、五道确定性硬校验与四级 Kill Switch

> **核心判断**：风控失效的根因几乎从不是"校验规则写得不够多"，而是**校验放错了位置**——放在策略里（可被策略绕过或与策略同生共死）、放在回报之后（等消息回来损失已经发生）、放在异步线程里（并发竞态下必然漏单）。可用的前置风控是一段**同步、单线程、无网络依赖、拒绝即停**的校验函数，它看到的不是"订单意图"，而是"订单提交后账户可能达到的最坏状态"。

| 维度 | 结论 |
| :--- | :--- |
| 位置 | 策略进程之外、OMS 发送 socket 之前的同一线程内联；不允许 RPC 往返 |
| 默认姿态 | Fail-Closed：行情过期、账本未同步、校验异常一律拒单 |
| 核心量 | 不是当前仓位，而是**含在途与工作单的最坏情形仓位** |
| 预留释放 | 只在**终态确认**后释放，绝不在"撤单已发出"时释放 |
| 熔断 | 四级状态机（策略暂停→只减仓→全局熔断→独立清算）+ 交易所侧 Cancel-On-Disconnect 兜底 |
| 反面 | 策略内软校验、事后轮询、撤单未确认即释放预留、靠人工下线止血 |

---

## 1. 为什么策略内软校验与异步事后轮询必然失效

一句话：**软校验是建议，不是约束**。策略代码可以分支绕过、可以被热更新覆盖、可以在异常路径里跳过；而事后轮询的观测延迟决定了它只能写复盘报告，无法阻止第 2 笔错单。

2012 年 8 月 1 日的 Knight Capital 事件是这一类的标准样本：一台未完成代码更新的服务器被一枚复用的历史功能开关重新激活，开盘后持续向交易所狂发错误子单，盘前自检虽有告警邮件却没有阻断级别，也没有任何自动断路器，最终只能靠人工定位进程下线止损（细节见[案例尸检](../07-postmortems-cases/case-knight-capital-2012.md)）。它的四个失效点恰好对应本卡的四条设计约束：**开关复用**（配置校验缺失）、**漏部署**（无版本一致性门禁）、**告警不阻断**（Fail-Open）、**无自动熔断**（依赖人工）。

异步轮询的量化不可行性可以直接算：设下单速率 $\lambda = 500$ 笔/秒、账本轮询周期 $T_{\text{poll}} = 1$ 秒，则在两次观测之间最多有 $\lambda T_{\text{poll}} = 500$ 笔订单处于"已发出、未纳入风控视野"的状态。若这 500 笔每笔 1 张合约、乘数 50、价格 5,000，名义额即 $500 \times 50 \times 5{,}000 = 1.25$ 亿美元——单次轮询间隙就足以击穿任何日内的名义额上限。要让它可用，$T_{\text{poll}}$ 必须小于"最小危及间隔"，而"最小危及间隔"在流动性冲击时会被压缩到毫秒级，这实际上等于要求同步校验。

开源实现也踩过同一类坑：NautilusTrader 的 PR #5184（"Fix RiskEngine free balance ignoring unacknowledged orders"）修的就是**未确认订单被可用余额校验忽略**的真实缺陷——已发出但尚未收到回执的订单在风控账本里"不存在"，于是同一笔资金可以被重复占用。这不是理论风险，而是把"已提交"与"已确认"混为一谈的必然结果。

---

## 2. 监管与行业蓝本

**SEC Rule 15c3-5**（`17 CFR § 240.15c3-5`，Release No. 34-63241）给出的是架构级要求，而非参数清单：

1. **下单前**（15c3-5(c)(1)）：对每个账户设信用/资本阈值，并设置错误订单防护（防止进入市场的明显错单与超限单），使订单在进入市场**之前**被拦截；
2. **监管类控制**（15c3-5(c)(2)）：与监管合规相关的订单/交易前置限制；
3. **直接且排他的控制权**（15c3-5(b)）：券商必须对风控与监督程序保持直接且排他的控制，**禁止无过滤的裸接入（naked sponsored access）**——客户不能自带一套"自己说了算"的风控；
4. SEC 交易与市场部 FAQ 明确：Rule 15c3-5 适用于**电子做市报价**，不只是"订单"，任何买入/卖出意愿的电子表示都在范围内。

其中三条核心架构要求翻译成工程语言就是：校验必须在**发送侧**（第 1 条）、由**账户所有者自己拥有**（第 3 条）、并且**覆盖报价**而不只是主动下单（第 4 条）。做市商最容易漏的正是最后一条：报价流往往走独立通道，被当成"非订单"而不经过网关。

**FIA（2024 年 7 月）《Best Practices for Automated Trading Risk Controls and System Safeguards》** 提供了跨衍生品与自动化交易的行业基线，覆盖：单笔最大订单规模、日内持仓限制、价格箍/价格容差、交易所侧波动率控制、断线自动撤单（Cancel-On-Disconnect, COD）、**分级 kill switch**，以及 drop-copy / 事后复核。

注意两点边界：其一，15c3-5 是美国券商-自营/市场准入场景的法规，做期货、加密永续的团队并不直接受其约束，但它的**结构性要求（发送侧、排他控制、覆盖报价）已被 FIA 与各交易所规则吸收**，是通用蓝图而非美国特有惯例；其二，规则只要求"有效的风控"，不规定具体阈值——阈值是每家机构自己的风险偏好决策，必须写进配置并留痕，而不是散落在代码里的魔法数。

---

## 3. 五道确定性内联硬校验

五道校验的调用顺序固定：**先验参考价是否可信，再验价格，再验规模，再验最坏情形仓位，最后验方向语义与频率**。顺序不可交换——用不可信的参考价去算价格箍和名义额，等于把一次行情故障放大成一次下单故障。

### 3.1 参考价新鲜度（Reference Price Freshness）

$$\tau = t_{\text{now}} - t_{\text{ref}}, \qquad \text{reject if } \tau > \tau_{\max} \ \lor\ \neg(P_{\text{ref}} > 0) \ \lor\ \neg\mathrm{isfinite}(P_{\text{ref}}) \ \lor\ P_{\text{bid}} \le 0 \ \lor\ P_{\text{bid}} \ge P_{\text{ask}}$$

其中 $t_{\text{now}}$ 与 $t_{\text{ref}}$ 必须取自同一单调或已对齐的时钟域。几个条件缺一不可：用 `!(P_ref > 0) || !isfinite(P_ref)` 而非仅判 `<= 0`，可同时拦截未初始化的 `0` 与浮点 `NaN`（若 $P_{\text{ref}} = 0$ 漏判，买单上界退化为 $0$ 而拒绝一切买入，卖单下界退化为 $0$ 则会**放行一切卖出**，形成半边 Fail-Open；若 `NaN` 漏判则双向比较恒为假）；$P_{\text{bid}} \le 0$ 防止买盘空簿导致中间价腰斩；$P_{\text{bid}} \ge P_{\text{ask}}$ 捕捉交叉/锁定盘口。注：上述乘法型正价约束适用于常规正价现货/期货，对允许负价的跨期价差或极端商品合约须改用按 tick 计量的加法价格箍（参见[大宗商品交割与逼空双极值](../07-postmortems-cases/case-commodity-delivery-extremes-wti-negative-2020-and-lme-nickel-2022.md)）。

$\tau_{\max}$ 取值参考：高流动性美股 250 ms 量级、加密永续 500 ms–1 s 量级（**从业者经验区间**，须按自身行情通道的 p99 延迟标定，取 3–5 倍 p99 而不是均值）。工程上还必须有一个**独立的"刚重连"标志**：断线重连后即使收到第一条快照，也要等盘口完成一次全量重建才允许下单，否则首条增量数据会把参考价算错。

Fail-Closed 的代价是行情抖动时短暂拒单；Fail-Open 的代价是用一个过期价格给所有后续校验"盖章"。前者是可观测、可恢复的可用性损失，后者是不可观测的资本损失。

### 3.2 双向胖手指价格箍（Price Collar）

$$P^{\max}_{\text{buy}} = P_{\text{ref}}\,(1 + c^{+}), \qquad P^{\min}_{\text{sell}} = P_{\text{ref}}\,(1 - c^{-})$$

**方向自检**：买单价越高越激进，故上界用 $1 + c^{+}$；卖单价越低越激进，故下界用 $1 - c^{-}$。取 $P_{\text{ref}} = 63{,}250.00$、$c^{+} = c^{-} = 2\%$：买入上界 $64{,}515.00$，卖出下界 $61{,}985.00$。一笔把价格多打一位零的 632,500 买单被直接拒绝，而不是被交易所的价格带拒掉后被策略当作"网络错误"重试。

必须做非对称（按提交瞬间的盘口 BBO 划分方向）：**穿价方向永远使用紧箍**（买单上界 $P_{\text{ref}}(1+c^{+})$、卖单下界 $P_{\text{ref}}(1-c^{-})$，容忍度通常为 1%–2%），因为穿价风险是"以错误价格立即成交"；**远离市场方向才适用宽箍**（买单下界、卖单上界，可给到 5%–10%，均为**从业者经验区间**），用于拦截离谱深挂单锁死保证金。若把宽箍套用到穿价方向，在途延迟窗内就等价于放宽了胖手指护栏。

配套规则：**禁止裸市价单**。所有"市价"意图在网关内改写为带箍 IOC 限价单：买单上限 $\min(P_{\text{ref}}(1+c^{+}), P_{\text{ask}} + \text{buffer})$，卖单对称。市价单把"价格风险"完全交给对手盘深度，而深度在波动时最不可靠；带箍 IOC 限价单保证最坏成交价有界，未成交部分自然撤销。

### 3.3 单笔名义额与深度/ADV 上限

设单张合约在压力价 $P_i^{\text{stress}}$ 下的名义额函数为 $\nu_i(P_i^{\text{stress}})$（线性合约为 $M_i \cdot P_i^{\text{stress}}$，固定面值反向合约为常量 $F_i$）：

$$N(o) = q_o \cdot \nu_i\!\left(P_i^{\text{stress}}\right) \ \le\ N_{\max}(i), \qquad q_o \ \le\ \kappa \cdot \mathrm{ADV}_i$$

其中线性合约校验名义额时，无论买卖方向均取可成交区间**上沿** $P_i^{\text{stress}} = P_{\text{ref}}(1 + c^{+})$（保证不因卖单下沿而低估空头名义额），$\kappa$ 取 ADV 的 0.5%–2%（**从业者经验区间**）。第一式挡胖手指，第二式挡"合法但打穿容量"的单。

数值示例（ES 期货，$M = 50$，$P = 5{,}000$，单张名义额 $50 \times 5{,}000 = 250{,}000$ 美元）：若 $N_{\max} = 2{,}000{,}000$ 美元，则单笔最多 8 张；若该品种 ADV 为 150 万张、$\kappa = 1\%$，则 $q_o \le 15{,}000$ 张，这一约束在当前规模下不绑定。两条约束谁先绑定取决于品种，必须分别计算而不是只留一条。

**乘数陷阱（两个方向都要防）**：

- **反向/币本位合约**（如以 USD 计面值的 BTCUSD 永续）：每张合约的名义额是固定计价货币金额 $F_i$，故 $N = q_o F_i$，**与价格无关**。若误用线性公式 $q_o M P$ 并把 $M$ 当成 1，在 BTC 价格 60,000 时名义额会被高估约 600 倍（若 $F_i = 100$），于是所有订单都被拒。
- **期权**：乘数通常是 100，但"权利金支出"与"标的名义额"是两个不同的量——成本校验用 $q_o \times 100 \times \text{premium}$，标的名义敞口校验用 $q_o \times 100 \times P_{\text{underlying}}$。若把权利金当成名义敞口，放过的标的名义敞口等于 $P_{\text{underlying}} / \text{premium}$ 倍。

### 3.4 最坏情形在途仓位与保证金预留（核心）

这是五道校验里唯一无法用单笔订单自身属性算出来的量，也是绝大多数自研网关的真实缺口。

设品种 $i$ 的**已成交净仓位**为 $Q_i$（带符号），活跃订单集合 $\mathcal{W}_i^{b}, \mathcal{W}_i^{s}$ **必须同时涵盖已确认挂单与全部未确认在途单**（`PENDING_NEW`、`PENDING_MODIFY`、`PENDING_CANCEL`，呼应前文 PR #5184 的教训），买/卖剩余量之和分别为 $W_i^{b} = \sum_{w \in \mathcal{W}_i^{b}} (q_w - e_w)$ 与 $W_i^{s} = \sum_{w \in \mathcal{W}_i^{s}} (q_w - e_w)$，待校验订单为 $o$（剩余 $q_o - e_o$）：

$$\mathrm{Pos}_i^{\max+}(o) = Q_i + W_i^{b} + \mathbb{1}[\text{side}(o) = \text{buy}]\,(q_o - e_o)$$
$$\mathrm{Pos}_i^{\max-}(o) = Q_i - W_i^{s} - \mathbb{1}[\text{side}(o) = \text{sell}]\,(q_o - e_o)$$
$$E_i^{\text{worst}}(o) = \max\!\left(\mathrm{Pos}_i^{\max+}(o),\ -\mathrm{Pos}_i^{\max-}(o),\ 0\right) \cdot \nu_i\!\left(P_i^{\text{stress}}\right)$$

关键点在于**买工作单与卖工作单绝不能相互抵消**：$\mathrm{Pos}^{\max+}$ 用的是"买单全成、卖单全不成"，$\mathrm{Pos}^{\max-}$ 用的是镜像。两个场景各自合法、各自可能发生（同侧批量成交、对侧被 STP 撤掉、对侧在队列里永不成），取二者的外包络才是可达的最坏状态。若写成 $Q_i + W_i^{b} - W_i^{s} + \cdots$（净额法），就等于假设"卖单一定会成交"，而这个假设在最需要风控的时刻（单边行情、对侧被撤销）恰好最不成立。

**数值自检**：线性合约 $Q_i = 0$、$W_i^{b} = 10$、$W_i^{s} = 6$、新买单 5 张、$M = 50$、$P^{\text{stress}} = 5{,}200$：

- $\mathrm{Pos}^{\max+} = 0 + 10 + 5 = 15$，$\mathrm{Pos}^{\max-} = 0 - 6 - 0 = -6$
- $E^{\text{worst}} = \max(15,\ 6,\ 0) \times 50 \times 5{,}200 = 15 \times 260{,}000 = 3{,}900{,}000$ 美元
- 净额法会得到 $10 - 6 + 5 = 9$ 张 → $2{,}340{,}000$ 美元，**低估 40%**

保证金门禁（手续费缓冲按剩余量计提，且包含当前待审单 $o$）：

$$E_i^{\text{worst}}(o)\, m_i + \underbrace{\sum_{w \in \mathcal{W}_i \cup \{o\}} (q_w - e_w)\,\nu_i\!\left(P_i^{\text{stress}}\right)\,c_{\text{fee}}}_{\text{手续费缓冲}} \ \le\ \mathrm{AvailMargin}_i$$

$m_i = 12\%$ 时，上例占用 $468{,}000$ 美元初始保证金（未计手续费缓冲）；净额法只需 $280{,}800$，差额 $187{,}200$ 就是"以为有额度、实际没有"的那部分。

**撤单-改单的双重计数规则**：在撤单**确认**之前，旧单与新单必须**同时**计入 $W_i$。上例中把 10 张挂单改成 12 张，在撤单回执到达前预留量是 $10 + 12 = 22$ 张。这会让可用额度短暂变紧、可能拒掉本可接受的单——这是**正确**行为。反过来，"撤单请求发出即释放"会让同一份保证金在毫秒级内被占用两次，是自研网关第二大事故源（第一大是 3.1 的过期行情）。

**压力价方向铁律**：无论多头还是空头，线性合约的 $P_i^{\text{stress}}$ 都必须统一取可成交区间**上沿** $P_{\text{ref}}(1 + c^{+})$（或显式 $\ge 1$ 的冲击系数）。若卖单误取下沿 $P_{\text{ref}}(1 - c^{-})$，得到的是最低可成交价，反而系统性**低估**空头名义额与保证金占用（低估幅度最高可达 $c^{-}$）。

### 3.5 严格 Reduce-Only 不变量与下单环断路器

**不变量**：设品种 $i$ 同方向在途/挂出的**非减仓开仓卖单**总量为 $W_i^{s,\text{open}}$、非减仓开仓买单总量为 $W_i^{b,\text{open}}$，则所有在途减仓单必须满足

$$\sum_{r \in \mathcal{R}_i^{\text{sell}}} (q_r - e_r) \le \max\!\left(Q_i - W_i^{s,\text{open}},\ 0\right), \qquad \sum_{r \in \mathcal{R}_i^{\text{buy}}} (q_r - e_r) \le \max\!\left(-Q_i - W_i^{b,\text{open}},\ 0\right)$$

**边界与局限说明**：当 $Q_i > 0$ 时，减仓卖单本身绝不增大 $|Q_i|$；符号保持（不越零翻空）成立的前提是**不存在同向开仓卖单或外部手工/强平成交在减仓单存活期间先把 $Q_i$ 压小**。因此不变量必须扣除同侧开仓卖单 $W_i^{s,\text{open}}$，且一旦收到外部成交导致剩余减仓总量超过当前 $\max(Q_i, 0)$，网关必须立即主动撤销超额减仓单；真正跨网络竞态的原子防翻仓保障只能来自交易所原生 `reduceOnly` 标志。

反例（必须写进设计文档）：$Q_i = +10$，三个策略各自认为"我该平掉我的 10 张"，于是各发一笔 10 张的减仓卖单，合计 30 > 10。若交易所有原生 `reduceOnly`，超额订单在部分场所会被拒单（引发拒单风暴与状态不一致）、在另一些场所会被自动缩量截断（须逐场所核验）；若该场所**没有**原生减仓标志，账户会从 $+10$ 直接翻到 $-20$，一次"平仓"变成反向开仓两倍。因此 **gateway 必须做账户级求和校验**，并把 `reduceOnly` 标志**由网关注入**而不是信任策略传参——交易所侧的原生标志是最后一道网，不是第一道。

**下单环 / 拒单风暴 / OTR 断路器**（阈值均为**经验参考**）：

| 指标 | 触发阈值示例 | 动作 |
| :--- | :--- | :--- |
| 连续拒单 | 同一策略 1 秒内 ≥ 20 笔非预期拒单 | 该策略 `STRATEGY_PAUSED` |
| OTR（订单/成交笔数比） | 60 秒窗口 OTR > 50 且成交 < 10 笔 | 该策略 `STRATEGY_PAUSED`，人工复核 |
| 撤单率 | 60 秒内撤单/下单 > 95% 且持续 3 个窗口 | 该策略 `STRATEGY_PAUSED`（典型报价打转或价格校验互斥） |
| 重复暂停 | 10 分钟内进入 `STRATEGY_PAUSED` 3 次 | 升级 `HALTED` + Cancel-All |

OTR 与撤单率的意义在于捕捉"合法但无意义"的流量：每笔单都通过了个体校验，但整体是一个不收敛的循环（价格箍与对手价互斥、状态机在两个目标价之间抖动、STP 终止被误判成普通撤单后立即重发）。这一类不会触发任何单笔上限，只会烧掉配额并放大噪音。

---

## 4. 单线程内存热路径 vs 组合层风控

**热路径必须是单线程、纯内存、无锁、无网络**。它维护的"真相"不是交易所的仓位，而是自己那份**预留账本**（reservation ledger）：每笔未终结订单在账本上记录自身的单笔剩余量 $(q_o - e_o)$ 与增量占用，聚合计算全品种 $E_i^{\text{worst}}$，并只在终态确认后扣减释放。单线程保证"校验-预留-发送"三步之间没有竞态，这是本卡所有公式成立的前提；任何跨线程的额度共享都必须退化为单一所有者的消息队列，而不是共享内存加锁。

NautilusTrader 的 Rust 风控引擎（`crates/risk/src/engine/mod.rs`）是这一层的参考实现之一（本节聚焦其 `TradingState` 状态机与下述两条风控修复，不展开预留账本源码细节），其 `TradingState`（定义在 `crates/model/src/enums.rs`）是三态语义：

| 状态 | 值 | 允许的动作 |
| :--- | ---: | :--- |
| `Active` | 1 | 正常下单、撤单、查询 |
| `Reducing` | 2 | 撤单、查询、**仅**允许符合条件的减仓单提交 |
| `Halted` | 3 | 仅撤单与查询，不允许任何新订单 |

`Halted` 下"连减仓都不许"看起来危险，但它换来的是**状态机不可被策略绕过**。真实的痛点（熔断后仓位裸露却无法退出）用 PR #4761（"Allow verified emergency position exits under a trading halt"）解决：在 `Halted` 下开一个**狭窄的、可验证的**例外 `is_emergency_position_exit`——要求显式 `emergency_exit=true`、数量为正的 reduce-only、命令与订单品种一致、且确有已识别的对应未平仓位。四个条件同时成立才放行。

这个设计取舍值得抄：**不要为了"熔断后还能跑"而给策略一条绕过风控的路，而要在风控内部加一条只做减仓的窄门**。前者的失效模式是熔断形同虚设（策略把普通单标成"紧急"），后者的失效模式只是减仓被拒（可观测、可修）。

**组合层风控是另一层，不能替代这一层**。QuantConnect/Lean 的两个入口恰好代表两种层次：`Algorithm.Framework/Risk/MaximumDrawdownPercentPerSecurity.py` 工作在**组合/目标权重层**——它计算的是"应该把该证券的权重降到多少"，产出的是再平衡目标，而不是逐单门禁；`Common/Brokerages/IBrokerageModel.cs` 的 `CanSubmitOrder` 才是**券商/订单提交层**的准入判断。把回撤控制当成前置风控用，等于用"事后算净值"去拦"毫秒级的错单"；反过来把 `CanSubmitOrder` 当成组合优化器也不可能。

工程分界：

- **内联层**（本卡）：单品种、单账户、可用 O(1) 状态算出的确定性判定；不做跨品种优化、不做相关性假设、不发网络请求。
- **组合层**：跨品种敞口、回撤、因子暴露、容量预算；异步计算，产出**目标**（target）并下发给内联层作为新的预算参数，而不是逐单同步调用。

两层的接口必须是"预算参数 + 状态标志"（例如 `max_gross_notional_i`、`state = Reducing`），而不是"请帮我判断这笔单能不能过"。后者会让热路径产生对组合层的可用性依赖。

---

## 5. 四级 Kill Switch 状态机

四级的分界不是"严重程度"而是**动作语义**的不同：暂停是"不发新单"，减仓是"只允许减小敞口"，熔断是"撤光并锁死"，清算是"由独立进程主动平仓"。

```mermaid
stateDiagram-v2
    [*] --> ACTIVE
    ACTIVE --> STRATEGY_PAUSED: 单策略命中 OTR / 拒单风暴 / 人工
    STRATEGY_PAUSED --> ACTIVE: 复位并清空陈旧信号队列
    STRATEGY_PAUSED --> REDUCING: 敞口超限 / 回撤触发 / 对账不平
    ACTIVE --> REDUCING: 品种级风险事件
    REDUCING --> ACTIVE: 敞口回到预算内且状态一致
    REDUCING --> HALTED: 减仓超时 / 行情失效 / 连续对账漂移
    STRATEGY_PAUSED --> HALTED: 升级 10 分钟内 3 次暂停
    ACTIVE --> HALTED: 人工全停 / 交易所侧异常 / COD 缺失告警
    HALTED --> LIQUIDATING: 人工授权或风控策略判定不可持有
    LIQUIDATING --> HALTED: 清算完成或清算守卫中止
    HALTED --> ACTIVE: 双人复核 + 账本重同步 + 行情新鲜度确认 + 清空陈旧信号队列
```

| 级别 | 语义 | 允许的动作 | 触发者 |
| :--- | :--- | :--- | :--- |
| `STRATEGY_PAUSED` | 单策略停手，其他策略不受影响 | 该策略：仅撤单与查询 | 内联断路器、人工 |
| `REDUCING` | 只许减小敞口 | 撤单、查询、合规 reduce-only | 敞口/回撤/对账 |
| `HALTED` | 全局停止，**必须**伴随 Cancel-All | 撤单、查询（+ PR #4761 式窄门） | 人工、看门狗、对账连续失败 |
| `LIQUIDATING` | 由**独立 daemon** 主动平仓 | 带价格箍的 IOC reduce-only | 人工授权为主 |

四条实现约束：

1. **`HALTED` 必须与 Cancel-All 绑定**：只停新单不撤旧单，等于把"停止交易"变成"持仓裸奔"。Cancel-All 失败（超时/限频）必须重试并升级告警，而不是记一条日志（撤单也可能被限频打回，参见[交易所限频治理](exchange-rate-limit-governance-token-buckets-and-priority-queuing.md)的 P0 保留预算）。
2. **`HALTED -> ACTIVE` 前必须清空陈旧信号队列**：熔断期间策略仍在生成信号，若队列被保留，恢复瞬间会把积压的几十笔订单一次性灌进市场——这是"恢复即二次事故"的标准成因。正确做法是恢复时丢弃全部积压信号，只接受新时间戳之后的信号。
3. **`LIQUIDATING` 必须由独立进程执行**：如果执行清算的代码和被熔断的进程是同一个，那么"进程已经死了"这种最常见的原因恰好让清算不可用。独立 daemon 只持有最小权限（撤销 + reduce-only 下单），通过文件/消息与主进程解耦，并独立持有行情连接。
4. **状态必须持久化且带代际号**：崩溃重启后读回状态，但重启期间的交易所事实由对账补齐（见[实盘 OMS 对账与恢复](live-oms-reconciliation-and-recovery.md)）；代际号防止"旧进程的迟到命令"在新代际上被执行。

交易所侧的 COD（Cancel-On-Disconnect）是这一层的**外部兜底**：本地 daemon 死了、机器挂了、网络断了，交易所按要求在心跳缺失后自动撤单。COD 是配置项而不是代码，必须纳入发布检查单——FIA 基线把 COD 与分级 kill switch 并列，正是因为两者覆盖的故障域不同（进程内 vs 进程外）。可观测性与独立心跳见[实盘可观测性、防疲劳告警与交易所死人开关](trading-observability-alerting-and-dead-mans-switch.md)。

---

## 6. 工程陷阱与失效边界

1. **行情过期时 Fail-Open**：为了让"系统看起来在跑"而在 $\tau > \tau_{\max}$ 时放行，等于用过期价格给所有后续校验盖章。正确姿态是拒单 + 状态降级 + 告警，而不是降级阈值。
2. **撤单发出即释放预留**：最常见的自研缺陷。释放点必须是**终态确认**（撤单成功回执、或查单确认为终态），且终态集合要包含"非典型终态"——STP 触发的 `EXPIRED_IN_MATCH`、`CancelBySmp`、以及撤单回报中携带 `Tag 378 = 103` 等（详见[自成交预防（STP/SMP）与洗售合规](../04-execution-microstructure/self-trade-prevention-stp-smp-and-wash-trade-compliance.md)）。漏掉一个终态，预留就永久泄漏，表现为"额度越跑越少、重启后恢复正常"。
3. **撤单-改单不做双重计数**：为了让改单顺畅而让旧单在新单校验时"让位"，等价于在毫秒窗口内把敞口放大一倍。
4. **用净额法算最坏仓位**：把买卖工作单相抵，该例低估 40%，买卖工作单等量时低估可达 100%（见 3.4 数值例），且在单边行情中最不准。
5. **多策略净额化与分层风险预算混淆**：若[多策略虚拟子账户](multi-strategy-virtual-subaccounts-attribution-and-internal-netting.md)先在内部抵消再向交易所发送净单，则**账户级保证金预留**按外部净单计算，但**策略级虚拟风控预算**仍须按各策略原始意图独立考核，且在批处理窗口内须覆盖对手方撤回意图导致的未净额化（un-net）敞口风险。
6. **乘数/合约类型误判**：反向合约、期权、以及"面值固定"的外汇合约，用线性公式会得到数量级错误的敞口（见 3.3）。
7. **把 Kill Switch 放在它要杀的那个进程里**：进程崩溃、死锁、GC 长暂停时全部失效。必须有进程外 watchdog + 交易所 COD 两层。
8. **`HALTED` 期间给策略开"紧急"后门**：策略会把普通单标记成紧急。窄门的判定条件必须是**可独立验证的**（有仓位、方向相反、reduce-only、数量不超仓位），而不是策略自报的一个布尔值。
9. **预留账本与交易所仓位长期漂移**：断线、外部手工单、交易所侧强平都会让账本失真。周期性对账必须把漂移当作**状态事件**（降级 + 告警 + 重算），而不是就地静默修正数字——静默修正会把一次可观测的错账变成一次不可解释的越限。

**能力边界**：前置风控只保证"发出的每一笔单都在预算内"，不保证"预算是正确的"。预算参数来自组合层、来自风险偏好、来自对历史极端行情的判断，这三者都可能是错的；前置风控的价值是把"策略错误"限制在**有界**的损失内，而不是消除策略错误。同理，它无法防御市场级的流动性蒸发与跳空——那属于交易所侧波动率控制与仓位结构设计（见[期货与保证金规模测算](../05-risk-portfolio/futures-and-margin-sizing.md)）的范畴。

---

## 关联卡片

- [零到一交易系统装配蓝图：Reuse / Buy / Own 三分红线、四赛道最小栈与渐进交付门禁](zero-to-one-trading-system-blueprint.md)
- [实盘 OMS 对账与恢复：未知回执分类、启动与周期对账、保护单绑定与硬重启损失矩阵](live-oms-reconciliation-and-recovery.md)
- [实盘可观测性、防疲劳告警与交易所死人开关（Dead-Man's Switch）工程](trading-observability-alerting-and-dead-mans-switch.md)
- [NautilusTrader 架构评析：Rust 核心 + Python 绑定与回测实盘同构设计](nautilus-trader-architecture.md)
- [LEAN 引擎架构评析：五阶段 Algorithm Framework、撮合模型分层与自托管摩擦](lean-engine-architecture.md)
- [多策略虚拟子账户、内部净额化与归因：双账本不变量、反逆向选择转移定价与目标-增量聚合](multi-strategy-virtual-subaccounts-attribution-and-internal-netting.md)
- [交易所限频治理：闭环校准限流器、P0 撤单保留预算与四级优雅降级](exchange-rate-limit-governance-token-buckets-and-priority-queuing.md)
- [自成交预防（STP/SMP）与洗售合规：两层次防御、跨场所原生规格矩阵与防环状态机](../04-execution-microstructure/self-trade-prevention-stp-smp-and-wash-trade-compliance.md)
- [案例尸检：Knight Capital 2012（废弃开关复用与漏部署致 45 分钟亏 4.4 亿美元）](../07-postmortems-cases/case-knight-capital-2012.md)
- [交易前纪律门禁与仓位检查表](../08-agent-workflows/pre-trade-discipline-gate.md)
- [期货与永续合约保证金仓位计算：名义杠杆、维持保证金缓冲与跨币种联合保证金](../05-risk-portfolio/futures-and-margin-sizing.md)
- [盘中实时组合风险引擎：双速增量 Greeks、二维压力网格与自动去杠杆防振荡](realtime-portfolio-risk-greeks-and-stress-streaming.md)
