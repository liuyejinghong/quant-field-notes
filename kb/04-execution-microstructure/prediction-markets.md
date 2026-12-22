---
id: exec-prediction-markets
title: "预测市场微结构与错价套利"
domain: 04-execution-microstructure
subdomain: onchain
kind: concept
markets: [crypto-spot, defi, prediction-markets]
tags: [onchain, microstructure, prediction-markets, binary-options, arbitrage, lmsr, calibration]
evidence: empirical
sources:
  - "Hanson, R. (2007). Logarithmic Market Scoring Rules for Modular Combinatorial Information Aggregation. Journal of Prediction Markets."
  - "Snowberg, E., & Wolfers, J. (2010). Explaining the Favorite-Longshot Bias: Is it Risk-Love or Misperceptions? Journal of Political Economy."
  - "Practitioner field notes on CLOB binary event contracts and cross-venue resolution basis"
  - "FMZ Digest 10984, 我用了几千万 Token，折腾了一个 Polymarket ETH 15 分钟策略, 发明者量化-小小梦, https://www.fmz.com/digest-topic/10984（作者自述实践，未经独立审计）"
  - "crypto.news (@cryptodotnews) (2026-11-18), X post 2123197057296891955（小时与日度加密 Up or Down 市场改用 Chainlink Data Streams 60 秒 TWAP 结算；经本库 2026-12-22 卡片转引，原帖未独立验证）"
  - "@0xvacola (2026-12-16), X post 2133202628641210851（24h 采集：未调基差时 17.63% 的 5 分钟窗口方向不一致；经本库 2026-12-22 卡片转引，原帖未独立验证）"
  - "Hyperliquid Docs, HIP-4: Outcome markets, https://hyperliquid.gitbook.io/hyperliquid-docs/hyperliquid-improvement-proposals-hips/hip-4-outcome-markets（2026-12-22 读官方文档核验；提案发布日 2026-02-02 见 CoinDesk 报道 https://www.coindesk.com/markets/2026/02/02/hyperliquid-s-hype-higher-by-10-on-plans-to-add-prediction-markets-and-options）"
updated: 2026-12-22
summary: "预测市场是离散事件上的二元期权；超额收益来自优于市场的概率校准、互补合约与跨平台无风险套利以及长尾偏好偏差，但实盘生死往往取决于流动性冲击、资金锁定与结算条款争议。"
---

# 预测市场微结构与错价套利

> **核心判断**：预测市场合约本质是到期支付 $1$ 美元或 $0$ 美元的 **Arrow–Debreu 二元期权**；量化参与的唯一有效命题，是你的**概率校准或跨合约套利速度**能否稳定覆盖买卖价差、手续费、资金锁定机会成本与结算规则基差。

## 定价数学、套利边界与仓位公式

### 1. 二元合约期望值与时间贴现

设事件真实发生概率为 $p$，当前买入 `Yes` 的市场成交价为 $q \in (0, 1)$，双边交易费与滑点合计 $c$，距结算剩余时间为 $T$（年），无风险利率为 $r$。扣除资金时间成本后的净期望收益为：

$$\text{EV}_{\text{net}} = p \cdot e^{-rT} - q - c$$

若 $T = 0.5$ 年、$r = 4.5\%$，即便你确认事件 $100\%$ 发生（$p=1$），$1$ 美元的公允现值也只有 `$0.978`；在 `$0.985` 追买看似「白捡 $1.5\%$」，实则跑输国债。

### 2. 互补合约套利与多结局荷兰账本（Dutch Book）

对于互斥且完备的 $n$ 个结局合约（二元场景即 `Yes` 与 `No`），无套利恒等式要求买盘/卖盘满足：

$$\sum_{i=1}^{n} q_{i,\text{ask}} \ge 1 - c_{\text{fee}}, \qquad \sum_{i=1}^{n} q_{i,\text{bid}} \le 1 + c_{\text{fee}}$$

- **站内合并/拆分套利**：在基于条件代币（CTF）的订单簿上，若 $q_{\text{Yes, ask}} + q_{\text{No, ask}} < 1 - c_{\text{total}}$（例如 `$0.47 + $0.50 = $0.97`），同时买入双方并立刻合并赎回 $1$ 美元即可锁定无风险利润；同理当双边卖价之和 $> 1 + c_{\text{total}}$ 时，可抵押铸造整套份额拆分卖出。
- **跨平台套利**：在平台 A 买 `Yes`（$q_A$）同时在平台 B 买 `No`（$1 - q_B$），当 $q_A + (1 - q_B) < 1 - c_{\text{all}}$ 即形成价差，但必须**逐字核对两家平台的结算数据源与裁决条款**；NegRisk 多结局的 $\sum_i P_i = 1$ 荷兰账本、`py-clob-client` 的 `neg_risk` 签名域、按价格建模的 Kalshi 费用曲线与 UMA 预言机争议流程见 [Polymarket 套利实战卡](polymarket-arbitrage-negrisk-and-oracle-risk.md)。

### 3. 概率校准（Brier Score）与二元分数凯利

衡量主观或模型概率预测是否优于市场，必须用严格正常评分规则 **Brier Score** 与市场基准做样本外对比：

$$\text{BS} = \frac{1}{N}\sum_{i=1}^{N}(p_i - y_i)^2 \quad (y_i \in \{0, 1\}), \qquad f^* = \frac{p - q}{1 - q}$$

其中 $f^*$ 为买入 `Yes` 时的全凯利仓位比例（对应赔率 $b = (1 - q)/q$）。因事件概率估计误差极大且存在相关性聚集（如同一选举周期的州级合约高度共振），实务严格采用 **$\frac{1}{8}$ 至 $\frac{1}{4}$ 凯利**，并将单事件簇总敞口封顶。

## 微结构对比：LMSR 自动做市 vs CLOB 订单簿

| 维度 | LMSR（对数市场评分规则 AMM） | CLOB（中央限价订单簿，如主流加密/合规盘） |
|---|---|---|
| **定价函数** | 成本函数 $C(\mathbf{x}) = b\ln\!\sum_i e^{x_i/b}$，瞬时价 $p_i = \frac{e^{x_i/b}}{\sum_j e^{x_j/b}}$ | 撮合买卖限价单；`Yes` 买单 $q$ 镜像等价于 `No` 卖单 $1-q$ |
| **流动性特征** | 永远有报价；流动性深度由参数 $b$ 决定，做市商最大补贴亏损为 $b\ln n$ | 热门事件价差可缩至 $0.2\text{--}1\text{ ¢}$，冷门事件盘口极薄、滑点剧烈 |
| **主要套利形态** | 信息更新滞后后的单向扫货、跨合约概率约束违背 | 互补单拆分合并套利、做市商挂单返佣/价差捕获、新闻延迟套利 |
| **核心执行风险** | 大单价格冲击呈指数级抬升 | 双腿套利**单边成交风险（Legging Risk）** 与抢跑撤单 |

## 实证可捕捉的三类结构性错价

1. **热门–冷门偏差（Favorite–Longshot Bias）**：散户因彩票偏好与乐观税系统性高估极低概率事件。以 Kalshi 72.1M 笔已结算成交为例（Becker, 2026；Bürgi, Deng & Whelan, 2025/2026），**1¢ 合约** Taker 真实胜率仅 `0.43%`（低于隐含概率一半），**5¢ 合约**胜率 `4.18%`，而 **95¢ 合约**胜率 `95.83%`；Taker 在 99 个整分价位中 80 个为负、平均 `-1.12%`。系统性回避低价 `YES` 或做空高估长尾须严控黑天鹅尾损与组合相关性（按品类拆解见 [预测市场全品类策略图谱](../02-strategies/market-microstructure/prediction-market-category-strategies-and-pricing.md)）。
2. **多结局组合约束违背**：例如「某候选人胜选」与「某政党胜选」或「年内降息 $\ge 2$ 次」与「年内降息 $\ge 3$ 次」之间出现违背概率单调性（$P(A) > P(B)$ 当 $A \subset B$）的错价。
3. **非主流盘口的新闻反应滞后**：重大宏观/体育/链上治理事件落地后的 5–120 秒内，尾部关联盘口价格更新显著慢于主盘与衍生品市场。

## 可落地 Python 校准与仓位计算片段

```python
import math

def binary_kelly_and_arb(p_est, q_yes_ask, q_no_ask, fee_rt=0.005, t_years=0.25, rf=0.045, frac=0.25):
    """检查互补套利空间，并计算扣除时间贴现与费用后的二元分数凯利仓位。"""
    arb_edge = 1.0 - (q_yes_ask + q_no_ask) - fee_rt
    pv_payout = math.exp(-rf * t_years)
    ev_yes = p_est * pv_payout - q_yes_ask - fee_rt
    if ev_yes <= 0 or q_yes_ask >= pv_payout:
        return {"arb_edge": arb_edge, "ev_yes": ev_yes, "kelly_pos": 0.0}
    full_kelly = ev_yes / (pv_payout - q_yes_ask)
    return {"arb_edge": arb_edge, "ev_yes": ev_yes, "kelly_pos": min(frac * full_kelly, 0.10)}
```

## 案例执行协议：Polymarket ETH 15 分钟方向概率（FMZ 10984 作者实践）

以下为社区作者在 Polymarket ETH 15 分钟涨跌二元市场的执行协议与教训，属**作者自述口径，未经独立审计**，不可当作业绩证明：

- **唯一裁判与辅助信号分层**：Chainlink 是最终结算参考源；Binance 只作为领先残差代理，Polymarket CLOB 提供可执行价格与深度。不得把 Binance 报价当作结算源，也不要把跨源价差直接当无风险套利。
- **交易窗口与原始差距**：只在每轮剩余 105 秒至 45 秒（`T+795s` 到 `T+855s`）内评估；`rawGap = direction × ln(Chainlink 现价 / 轮次参考价)`。
- **领先残差折扣与波动缩放**：有利方向的 Binance 领先只按 **35%** 计入，单次调整上限 **3 bp**；不利方向的 Binance 变化全部计入；并额外扣 **2 bp** 保守折扣；剩余波动按 $\sqrt{\text{剩余秒数}+\text{延迟缓冲}}$ 缩放，$z = \text{安全领先距离} / \text{剩余波动}$。若 35% × 领先幅度超过 3 bp，按 3 bp 封顶；扣完 2 bp 后再计入信号。
- **入场门槛**：默认要求 $z \ge 1.45$ 且保守概率 $\ge 86\%$，可成交 `ask` 在普通模式 0.65–0.86、固定 1 USDC 市价模式上限 0.80；连续三次确认合计持续 ≥ 800 ms 且跨越新 tick，避免在同一 stale 报价上重复确认。
- **下单与风控样本**：作者记录每天最多 2 笔、同时最多 1 个未结算仓位、最坏单笔亏损不超过账户 15%、单笔风险 1 USDC、吃深度不超过 15%、入场滑点不超过 1 个百分点、净 edge 不低于 6.5%。这些是作者参数而非通用最优值。
- **Wilson 单侧下界压胜率**：用 Wilson 单侧置信下界而非经验胜率直接外推，样本少时主动压低可用胜率（例：9/10 胜的 95% 单侧下界约 0.65）；未经足够样本验证前不因短期连胜放大仓位。
- **订单 intent / 部分成交状态机**：下单前持久化 order intent，每轮仅允许一个有效 intent；通过订单回报、USER WebSocket、成交 REST 与持仓交叉核对部分成交；任何状态未知或对账不一致时 fail-closed，不盲目补单或假设成交。
- **小资金风险提醒**：作者特别指出，在其约 9 USDC 小账户示例中，1 USDC 的绝对金额虽小，仍可能构成 **11%+** 的最坏单笔风险；金额小不等于百分比风险低，仓位上限应按账户权益而非固定 USDC 设定。

---

## Hyperliquid HIP-4：全额抵押结果市场原语（提案 2026-02-02；2026-12 读文档）

Hyperliquid 的 HIP-4 把「结果市场」（outcome markets）做成通用原语，而非单一预测市场产品：

- **合约定义**：Outcomes 是全额抵押、在固定区间内结算的合约，适用于预测市场与有界期权类工具，不涉及杠杆与强平。每个 outcome 有两个代币（通常 Yes/No），结算时 Yes 兑为 `settleFraction` 报价代币、No 兑为 `1 - settleFraction`；二元 Yes 的 `settleFraction = 1`，二元 No 为 0。
- **合并订单簿与撮合**：同一 outcome 的 Yes/No 订单簿合并共享流动性（买 Yes@p 等价于卖 No@(1-p)）；合并价位上的价格-时间优先推广为「价格-方向-时间」优先——同一合并价位上被动卖单排在所有双单买单之前。用户可手动 split / merge outcomes 在 primary 与 dual 余额间转换。
- **Questions 与多结果**：Question 是一组 outcome 的集合（恰有一个结算为 Yes）；各 outcome 独立订单簿，通过 negate / merge 操作联动；持有不同 outcome 的 No 可提前兑换为报价代币。多结果市场在初始主网上线时尚未支持，后续分阶段推出。
- **首个市场**：一个每日 06:00 UTC 按 HyperCore BTC mark price 结算的周期性二元 outcome；交易 API 与现货类似，资产 ID 机制不同。

## 失效方式与反面证据

1. **结算条款与预言机争议（Resolution Basis Risk）**：跨平台套利最惨烈的死因是**条款细微差异**——例如平台 A 以「官方首次宣称」结算、平台 B 以「正式签署生效」结算，或去中心化乐观预言机（如 UMA 投票）因措辞模糊出现争议裁决，导致双边「无风险对冲」同时归零。
2. **低流动性造成的「纸面正 EV、实盘负滑点」**：很多冷门市场中价看似偏离公允概率 $8\%$，但卖一到卖三总深度不足 `$500`，市价扫货把成交均价推高 $6\%$，叠加提现/赎回摩擦后无利可图。
3. **长锁定期的资金机会成本与提前平仓折价**：距离结算尚有 6–12 个月的远期合约，不仅锁定全部本金（无保证金杠杆，吃掉 $4\%\text{--}5\%$ 无风险利息），而且在到期前若想提前退出，往往要承受宽达 $2\text{--}5\text{ ¢}$ 的买卖价差惩罚。
4. **相关事件簇的隐藏集中度爆仓**：交易者以为自己分散买了 15 个不同市场的「高概率稳赚单」，实则全挂钩于同一宏观利率决议或同一行业监管走向，一次意外结果导致多张合约同步归零。
5. **结算源变更改变尾盘定价**：Polymarket 加密小时与日度 Up/Down 盘于 2026-11-18 改用 Chainlink Data Streams 60 秒 TWAP 结算（5m/15m/4h 盘据用户帖文同样结算于该源，切换日期未核），最后 20 秒 Binance 代理价不再跟随结算，未调基差的交易所价格会把 17.63% 的 5 分钟窗口方向推错——详见 [Polymarket 5 分钟 BTC 结算微结构](polymarket-5m-btc-settlement-chainlink-twap-vs-binance.md)。

## 关联卡片

- [交易者的概率论](../01-foundations/probability.md)
- [凯利公式与仓位管理](../05-risk-portfolio/kelly-criterion.md)
- [限价订单簿队列优先级与微观价格](lob-queue-priority-and-microprice.md)
- [流动性做市模型：Avellaneda-Stoikov 与 GLFT](avellaneda-stoikov-and-glft-mm.md)
- [链上数据与 PIT 实证边界](onchain-data.md)
- [Polymarket 套利实战：NegRisk 多结局、py-clob-client 陷阱与跨平台 / UMA 风险](polymarket-arbitrage-negrisk-and-oracle-risk.md)
- [组合预测市场套利：边际多面体、Bregman 投影与 Polymarket 链上实证纠偏](combinatorial-prediction-market-arbitrage.md)
- [预测市场全品类策略图谱：跨市场定价公式、微观实证基准与证伪矩阵](../02-strategies/market-microstructure/prediction-market-category-strategies-and-pricing.md)
- [预测市场 CLOB 做市：三资产库存、A-S/Logit 改造与开源审计](../02-strategies/market-microstructure/prediction-market-clob-market-making.md)
- [Polymarket 实盘解剖案例](../07-postmortems-cases/case-polymarket-autopsy.md)
- [Polymarket 5 分钟 BTC 结算微结构：Chainlink 60 秒 TWAP、Binance 基差与最后 60 秒 Brier 反转](polymarket-5m-btc-settlement-chainlink-twap-vs-binance.md)
