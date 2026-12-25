---
id: strat-prediction-market-category-strategies-and-pricing
title: "预测市场全品类策略图谱：跨市场定价公式、微观实证基准与证伪矩阵"
domain: 02-strategies
subdomain: market-microstructure
kind: strategy
markets: [prediction-markets]
tags: [prediction-markets, polymarket, kalshi, favorite-longshot, liquidity-rewards, digital-options, shin-devig, hazard-rate, calibration]
evidence: empirical
sources:
  - "Becker, J. (2026). *The Microstructure of Wealth Transfer in Prediction Markets.* SSRN 7217640 / jbecker.dev; Jon-Becker/prediction-market-analysis (MIT), src/analysis/kalshi/maker_vs_taker_returns.py 源码审计"
  - "Bürgi, C., Deng, W. & Whelan, K. T. (2025/2026). *Makers and Takers: The Economics of the Kalshi Prediction Market.* SSRN 5502658 / CESifo Working Paper (2026-01-27)"
  - "Snowberg, E. & Wolfers, J. (2010). *Explaining the Favorite-Longshot Bias: Is it Risk-Love or Misperceptions?* Journal of Political Economy, 118(4), 723–746."
  - "Polymarket Official Documentation (docs.polymarket.com, 2026-12-10): trading/fees, programs/maker-rebates, programs/liquidity-rewards"
  - "Kalshi Official Fee Schedule (effective 2026-07-07), https://kalshi.com/docs/kalshi-fee-schedule.pdf"
  - "Owens, W. / Galaxy Research (2026-10-01). *The Behavior of Polymarket Traders: An Onchain Analysis of 2.9 Million Accounts.* https://www.galaxy.com/insights/research/polymarket-trader-behavior-onchain-analysis-retail-profit-loss-specialization (data curated by Stork)"
  - "Polytrading (2026-11-10). *38% of sampled Polymarket wallets have positive lifetime profit.* https://polytrading.app/research/share-of-profitable-wallets (5,900 active wallet sample, 2026-10-14)"
  - "Milgrom, P. R. & Stokey, N. L. (1982). *Information, trade and common knowledge.* Journal of Economic Theory, 26(1), 17–27, DOI: 10.1016/0022-0531(82)90046-1"
updated: 2026-12-25
summary: "系统拆解预测市场按品类划分的定价公式（期权触碰/数字期权、体育去水、期限风险率、先验收缩）与微观实证基准；72.1M 笔 Kalshi 成交证实 Taker 普遍支付乐观税（-1.12%），但源码审计揭示所谓 Maker +1.12% 实为互补镜像恒等式而非独立做市实盘收益。"
---

# 预测市场全品类策略图谱：跨市场定价公式、微观实证基准与证伪矩阵

> **核心判断**：预测市场绝不是同质化赌场——不同盘口品类对应的底层定价锚、费率曲线与对手方结构天差地别。**大样本成交数据证实 Taker 在 99 个价位中的 80 个上长期亏损（热门–冷门偏差 / 乐观税），但绝大多数“看似精巧”的品类策略缺乏公开扣费后正收益验证**；交易前必须先对照官方分类费率与真实可证伪边界，再决定用哪一套定价锚。

| 维度 | 实证画像 |
| :--- | :--- |
| 微观实证基准 | Becker (2026) 72.1M 笔 Kalshi 成交（`$18.26B` 名义额）；Bürgi, Deng & Whelan (2025/2026) 30 万+ 合约 FLB 模型 |
| 费率核心差异 | Polymarket 按品类分档 `fee = C × feeRate × p(1 - p)`：仅 **Geopolitics 免费**，其余 `0.01` 或 `0.05`；**Maker 费率恒为 0** |
| 核心防坑 | ① Becker 的 Maker `+1.12%` 是 Taker `-1.12%` 的零和镜像，非独立做市实盘收益；② 区间阶梯赌注（如 FDV）多数区间获胜 $\ne$ 正期望 |

---

## 1. 微观实证基准与源码级防误读

### 1.1 Kalshi 72.1M 笔成交实证（Becker, 2026 & Bürgi et al., 2025/2026）

Jonathan Becker（SSRN 7217640，覆盖 2021-06 至 2025-11-25 已结算且名义额 `≥ $100` 的 768 万市场、72.1M 笔成交、**每笔等权、费前**）与 Bürgi, Deng & Whelan（UCD，SSRN 5502658 / CESifo WP，30 万+ 合约）系统量化了预测市场的财富转移与热门–冷门偏差（Favorite–Longshot Bias, FLB）：

- **全局 Taker 亏损与长尾错价**：Taker 平均超额收益 **`-1.12%`**（95% CI `[-1.13%, -1.11%]`），在 99 个整分价位（1¢–99¢）中有 **80 个为负**；**1¢ 合约** Taker 真实胜率仅 **`0.43%`**（相对 1% 隐含概率错价 `-57%`），**5¢ 合约**胜率 **`4.18%`**，而 **95¢ 合约**胜率 **`95.83%`**（高确定性端轻微正超额）。
- **YES / NO 乐观税不对称**：1¢ `YES` 期望价值 **`-41%`** vs 对应 `NO` **`+23%`**；在 99 个价位中，买 `NO` 在 **69 个价位**上优于买 `YES`；1–10¢ 区间内 Taker 占 `YES` 成交量 `41%–47%`，显示散户更偏好做多低价“彩票叙事”。
- **跨品类 Taker 费前超额收益分化**（体育占总名义量 `72%`、政治 `13%`、加密 `5%`）：

| Kalshi 品类 | 样本成交量（笔） | Taker 费前等权超额收益 | 结构特征 |
| :--- | ---: | ---: | :--- |
| **World Events / Media** | 0.2M / 0.6M | **`-3.66%` / `-3.64%`** | **差距最大的品类**（注意：部分社媒误传为 Geopolitics） |
| **Entertainment** | 1.5M | **`-2.40%`** | 情绪驱动强、散户追热点严重 |
| **Crypto / Weather** | 6.7M / 4.4M | **`-1.34%` / `-1.29%`** | 高波动短周期或模型校准难度大 |
| **Sports** | 43.6M | **`-1.11%`** | 名义量占比最高（`72%`），竞争最激烈 |
| **Politics / Finance** | 4.9M / 4.4M | **`-0.51%` / `-0.08%`** | 机构与外部盘口定价锚最紧密，错价最薄 |

- **体制漂移警示**：该数据在 2023 年底前曾表现为 Taker `+2.0%` / Maker `-2.0%`，直到 2024 Q2 才系统性反转；2024 大选前与选后亦出现显著波动（选前 `-2.9pp` → 选后 `+2.5pp`），表明微观溢价随参与者结构动态演变。
- **源码级防误读（`Jon-Becker/prediction-market-analysis`）**：精读 `src/analysis/kalshi/maker_vs_taker_returns.py` 发现，脚本中的 Maker 头寸并非观测到的真实做市商账本，而是**由 Taker 成交按互补价镜像合成**（`won = taker_side != result`），因此每笔满足 $\text{won}_m - (1 - p) \equiv -(\text{won}_t - p)$。所谓 **“Maker `+1.12%`”是“Taker `-1.12%`”的零和恒等镜像**，既未扣除做市商真实库存成本与逆向选择，也因每笔等权放大小额单影响——绝不能将其直接等同于“挂单做市稳赚 `+1.12%`”的独立实盘证据。

### 1.2 Polymarket 链上钱包盈亏分布与极端集中度（Galaxy & Polytrading 2026）

| 研究来源与样本 | 关键一手统计 | 重要口径与局限边界 |
| :--- | :--- | :--- |
| **Galaxy Research**（Will Owens, 2026-10-01，Stork 整理全历史 `1.27B` 笔订单 / `3.07M` 钱包 / `$82.8B` 名义额） | 按 `<50` 单/活跃日筛出 **2.9M “人类频率散户”**：**`69.2%` 亏损**，总净亏 **`$338.9M`**（3.389 亿美元）；中位仅亏 **`~$3.00`**（P1 `-$4,804` / P99 `+$3,381`）。另 `125,429` 个自动化账户（占 **`4.1%`**）下单占 **`80.8%`**、名义额 **`41%`**，合计盈利 **`+$246.8M`**（差额 `~$92M` 主要为未结算头寸）。 | 按频率而非资金规模区分“散户”；无法合并同一人的多钱包；全历史混杂 2026 年初引入 Taker 费前后的样本。 |
| **Galaxy 行为与专精拆分** | 亏单中位入场价 **`$0.43`** vs 盈单 **`$0.86`**；输后 30 天内停手率 **`15.2%`** vs 赢后 **`6.1%`**（约 `2.5×`）。`44.1%` 为主题专精（`>60%` 集中在单主题且 `≥5` 市场），整体盈利占比 `28.1%` 略低于通才 `30.4%`（因 `61%` 扎堆体育/政治/文化）；**体育专精最低 `25.1%`**，**金融 `36.8%`**，**科技与科学最高 `41.2%`**（样本较小）。 | “停手”可能只是更换新钱包；亏损者入场价偏低反映 FLB 与散户偏好低价彩票，不能简单解读为“买高价就稳赚”。 |
| **Polytrading**（2026-11-10，采集 `45,107` 活跃地址随机抽样得 `5,900` 条完整 PnL 序列，截至 2026-10-14） | 生命周期 **`38.1%` 盈利 / `61.8%` 亏损**，中位 **`-$10.46`**、均值 **`$3,780.11`**（P10 `-$1,205.12` / P90 `+$1,089.06`）。**前 1%（59 个钱包）占总盈利 `78.5%`**（合计 `$30,771,093`，为全样本净盈利 `$22,302,638` 的 **`138.0%`**，即其余 99% 合计净亏）；**前 10% 占总盈利 `99.4%`**。累计量 `≥ $1M` 组（446 钱包）盈利比例 **`62.3%`**（中位 `+$6,314.71`），而 `$10k–$100k` 组仅 **`30.9%`**。 | 仅采样单晚活跃流，严重偏重高频大户（榜单前 100 仅 2 个落入抽样）；未剔除做市机器人与多钱包；未核实是否扣费/gas，PnL 序列疑似按市价含未平仓。 |

### 1.3 博弈论实战微结构清单

1. **无交易定理（Milgrom & Stokey, 1982, *JET* 26(1):17–27）何时失效**：在共同先验与纯粹信息不对称的理性人之间，**仅因一方愿意交易就足以让另一方拒绝成交**。预测市场持续成交并转移财富（上述 `$338.9M` 散户净亏 vs `$246.8M` 自动化账户净赚），依赖三类非理性/非信息交易对手：**娱乐与彩票偏好散户**（体育、低价 `YES`）、**对冲需求方**与**误读规则/结算源的滞后参与者**。
2. **速度博弈（自动化壁垒）**：`4.1%` 自动化账户发出 `80.8%` 订单，决定了新闻/突发事件后的重定价是毫秒至秒级竞争；没有低延迟撤单与数据源接入能力时，在 `0.05` 费率高频盘口主动挂单或吃单，本质是向专业机器人支付逆向选择税。
3. **薄盘口推动 vs 信息瀑布**：薄盘口大单拉抬未必代表真实私有信息，也可能是制造锚点诱发跟风或利用预言机模糊条款博弈；评估异常跳价前必须核对成交深度、是否伴随一手可验证新闻，以及是否存在跨平台价差套利盘同步修正。
4. **谢林点与主观结算条款风险**： token 投票类预言机在主观模糊规则上并非客观裁判，真实争议案例与风控准则见 [Polymarket 套利实战与 UMA 争议风险](../../04-execution-microstructure/polymarket-arbitrage-negrisk-and-oracle-risk.md)。

---

## 2. 官方费率与流动性激励约束

### 2.1 Polymarket 分类费率与激励

任何策略在 Polymarket 落地前必须先过官方费率公式（`docs.polymarket.com`，2026-12-10 核实）：

$$\text{fee} = C \times \text{feeRate} \times p(1 - p)$$

其中 $C$ 为成交份额数，$p \in (0, 1)$ 为成交价，费用在 $p = 0.50$ 处达峰、向两端对称递减（保留 5 位小数）：

| 品类分组 | Taker `feeRate` | 100 份在 50¢ 处峰值费用 | Maker 费率与返佣资格 |
| :--- | ---: | ---: | :--- |
| BTC 5m/15m Up-Down、Sports、Finance、Tech、Politics-Elections、Combos、Other | **`0.05`** | `$1.25` | Maker 恒为 `0`；30 日加权量 `≥ $200k` 享 `3%–15%` 返佣（**Combos 无返佣**） |
| 其余 Crypto、Politics（非选举/非地缘）、Economics、Culture、Weather、Mentions | **`0.01`** | `$0.25` | Maker 恒为 `0`；满足量级享返佣 |
| **Geopolitics（地缘政治）** | **`0`** | `$0` | **免手续费市场不产生 Maker/Taker 返佣** |

**核心工程含义**：在 `feeRate = 0.05` 的品类里，50¢ 附近主动吃单（Taker）隐含单边 `1.25¢` 摩擦（占本金 `2.5%`），足以击穿绝大多数微弱 Alpha——此类品类原则上**只能走被动限价（`post-only`）**，或结合 **Liquidity Rewards** 平方评分函数 $S(v, s) = \left(\frac{v - s}{v}\right)^2 b$ 赚取做市补贴（详见 [预测市场 CLOB 做市](prediction-market-clob-market-making.md)）。

### 2.2 Kalshi 官方费率（2026-07-07 生效）

Kalshi 官方费率表（effective 2026-07-07）给出两条按价格凹化的公式（`M` 为 series 级乘数，`C` 为成交张数，`P` 为成交价）：

- **Taker 费**（仅对立即与订单簿挂单撮合的订单收取）：`round up(M * 0.07 * C * P * (1-P))`
- **Maker 费**（仅对 resting 订单成交时收取）：`round up(M * 0.0175 * C * P * (1-P))`
- **Taker 的 `M` 默认 `1`**（未列名 series 仍按标准公式 `round up(0.07*C*P*(1-P))` 收费）；**Maker 的 `M` 默认 `0`**（免费），除非费率表对该 series 另行列出；无 settlement fee 与 membership fee。费用按官方公式向上取整到分；按订单还是按 fill 取整官方 PDF 未明确，部分成交须实测。

| Series 举例 | Taker `M` | Maker `M` | 含义 |
| :--- | ---: | ---: | :--- |
| 默认（未列名 series） | `1` | `0` | taker 按标准公式收费，maker 免费 |
| `KXBTCMAX150` | `1` | `1` | 双边均按公式收费 |
| `KXMVECombos` | `1` | `2` | Taker `M=1`；Maker 为 taker 的 50%（`$0.04–$0.88`，对应系数 `0.035`，即 Maker `M=2`）；若引用官方 PDF 扁平列序，其列序为 `Maker, Taker`，以官方网页版费率说明为准 |
| `KXFED` / `KXCPIYOY` | `1` | `1` | 双边均按公式收费（官方 PDF 为 `1/1`） |
| `KXBTCY` / `KXETHY` 等官方全免系列 | `0` | `0` | 免费 |

**向上取整的规模差异**（`P=0.50`、`M=1`；示例将 `C=1` 视为逐张 fill 口径，实际按订单还是按 fill 取整未明确）：

- `C=100` 单笔：taker 原始费 `0.07 × 100 × 0.25 = $1.75` → 取整后 `$1.75`（`1.75¢/张`）；maker 原始费 `0.0175 × 100 × 0.25 = $0.4375` → 向上取整 `$0.44`。
- `C=1` 逐张：taker 原始费 `0.07 × 1 × 0.25 = $0.0175` → 向上取整 `$0.02/张`（100 张拆成逐张成交合计 `$2.00`，比单笔 100 张的 `$1.75` 贵 `$0.25`）；maker `$0.01/张`。

**盈亏平衡算例**（`C=100`、`P=0.50`、`M=1`，本金 `$50`）：3 个回合、每回合 2 次吃单共 6 次 taker fill，手续费 `6 × $1.75 = $10.50`（占本金 21%）；若每回合需跨 1¢ 价差成交（隐含假设：价差 1¢、每次吃单付半价差 0.5¢，每回合 2 次吃单合计 1¢），3 回合价差成本 `3 × 100 × $0.01 = $3.00`（6%）；合计 `$13.50`，占本金 **27%**。即每回合需覆盖 `$4.50`（本金 9%）的毛优势才能打平，不计价差时每回合需 7%（`$3.50`）。另外，maker 免费只对默认 `M=0`（未列名）的 series 成立：列名 series 如 `KXBTCMAX150` 在 `M=1` 时 100 张 50¢ 的 maker 费为 `$0.44`，并非永久免费。费率表随日期与 series 更新，上线前必须复核实时 schedule。

```python
import math

def round_up_cent(x):
    return math.ceil(round(x * 100, 9)) / 100.0

def taker_fee(M, C, P):
    return round_up_cent(M * 0.07 * C * P * (1 - P))

def maker_fee(M, C, P):
    return round_up_cent(M * 0.0175 * C * P * (1 - P))

print("taker M=1 C=100 P=0.50 =", taker_fee(1, 100, 0.50))
print("maker M=1 C=100 P=0.50 =", maker_fee(1, 100, 0.50))
print("taker M=1 C=1   P=0.50 =", taker_fee(1, 1, 0.50))
fees = 6 * taker_fee(1, 100, 0.50)
spread = 3 * 100 * 0.01
principal = 100 * 0.50
print("6 fills fees =", fees, "spread =", spread, "total =", fees + spread)
print("total pct = %.1f%%" % ((fees + spread) / principal * 100))
print("breakeven per round pct = %.1f%% ; no spread pct = %.1f%%" % ((fees + spread) / 3 / principal * 100, fees / 3 / principal * 100))
```

验算输出：taker `M=1, C=100` 为 `$1.75`、maker 为 `$0.44`、`C=1` taker 为 `$0.02`；6 次吃单手续费 `$10.50` + 3 回合 1¢ 价差 `$3.00` = `$13.50`，占 `$50` 本金 27.0%；每回合打平毛优势 9.0%，无价差时 7.0%。

---

## 3. 全品类定价公式与跨市场套利框架

以下梳理预测市场八大主流品类的标准定价数学框架（公式为严格数学/统计恒等式，但是否具备扣费后正超额收益须结合第 4 节证伪矩阵审慎评估）：

### 3.1 加密价格盘口（Crypto：One-Touch 障壁 / Digital Call / FDV 区间）

- **触碰型（"BTC hits $X$ before $T$"）**：本质是无漂移近似下的一触即付障壁期权（One-Touch Barrier），从 Deribit 期权曲面取隐含波动率 $\sigma$：
  $$P_{\text{touch}} \approx 2\,\Phi\!\left(-\frac{|\ln(X/S)|}{\sigma\sqrt{T}}\right)$$
- **到期上方型（"Above $X$ at expiry"）**：本质是现金或无数字看涨期权（Digital Call）：
  $$P(S_T > K) = \Phi(d_2), \qquad d_2 = \frac{\ln(S/K) - \tfrac{1}{2}\sigma^2\tau}{\sigma\sqrt{\tau}}$$
  - **基差红线**：必须核对结算数据源差异（例如 Polymarket 结算看 Binance 现货 1m K 线，而 $\sigma$ 取自 Deribit 指数期权）。
- **FDV / 区间阶梯赌注（Range Bet $\ne$ 套利）**：对低阈值买 `YES`、高阈值买 `NO` 构建中间收益驼峰，本质是**做空双边尾部**而非无风险套利。常见认知陷阱是“11 个区间里 9 个都赚钱”，但**区间个数不等于概率质量**——只要市场将双边尾部合计定价高于盈亏平衡概率，组合隐含期望值仍为负。

### 3.2 体育与电竞（Sports & Esports）

- **锐利盘口去水（De-vigging Pinnacle）**：以高流动性低抽水庄家（如 Pinnacle）赔率 $o_i$ 为公允锚，常用三种去水法：
  - 比例法：$p_i = \frac{1/o_i}{\sum_j 1/o_j}$；幂次法：解 $\sum_i (1/o_i)^k = 1$；足球 1X2 三向盘优先用 **Shin 模型** 修正知情交易者偏差。
- **核心检验指标（CLV）**：赛前 0.5–3 小时被动挂单，用 **收盘线价值** $\text{CLV} = p_{\text{close}} - p_{\text{entry}}$ 检验长期定价优势；足球 1X2 同时支持 NegRisk 荷兰账本检查（$\sum \text{YES}_{\text{ask}} + \text{fees} < 1$）。
- **电竞 BO3 映射**：用 Elo（$P(A) = \frac{1}{1 + 10^{(R_B - R_A)/400}}$）或 Bradley–Terry 估计单图胜率 $p$，三局两胜制（独立同分布近似）映射为 $P(\text{BO3}) = p^2(3 - 2p)$，实务需叠加赛区权重与地图池修正。

### 3.3 政治与地缘政治（Politics & Geopolitics）

- **期限阶梯风险率（Hazard Rate）**：对同一事件按不同截止日期挂牌的“by date”系列合约，检验日期单调性（$P_{\text{late}} \ge P_{\text{early}}$），并拆出边际区间条件发生率：
  $$h = \frac{P_{\text{late}} - P_{\text{early}}}{1 - P_{\text{early}}}$$
  对照历史基准率（Base Rate）识别被短期新闻情绪过度推高的特定期限合约，倾向系统性卖出过贵尾部（买 `NO`），但须接受单次黑天鹅 **`100%` 本金全损** 的非对称尾部。
- **民调聚合框架**：$P = \Phi\!\left(\frac{\text{margin}}{\sigma_{\text{error}}}\right)$，须计入州级/全国民调系统性相关误差，不可假定各州独立。

### 3.4 宏观、财报、气象、提及与组合盘口

| 品类 | 核心定价锚 / 数学模型 | 关键基差与结构陷阱 |
| :--- | :--- | :--- |
| **Finance / Economics** | 行权阶梯单调性；近月期权 IV 算 $N(d_2)$；互斥结局加总与联储降息次数一致性 | **FedWatch vs Polymarket 非套利**：FedWatch 反映联邦基金期货月均利率，Polymarket 结算离散 FOMC 会议，仅近月单次会议可做相对价值参考 |
| **Earnings（财报超预期）** | 经验贝叶斯收缩：$p_{\text{shrunk}} = w \cdot p_{\text{ticker}} + (1 - w) \cdot p_{\text{base}}$（历史 8–12 季向大盘基率收缩） | 结算锚定**市场创建时的 Non-GAAP EPS 一致预期**；大量标的为中小盘股，直接套用标普 500 历史 Beat Rate 会系统性高估 |
| **Weather（气象桶）** | 正态分箱积分：$P(\text{bucket}) = \Phi\!\left(\frac{\text{hi}-\mu}{\sigma}\right) - \Phi\!\left(\frac{\text{lo}-\mu}{\sigma}\right)$，结合 NBM 与数值集合预报 | 气象盘口已被专业天气模型高度定价，同日短期天气信息优势几乎归零，原始集合模型对数损失往往劣于市场价 |
| **Mentions（发言提及）** | 基于历史逐字稿频率向发言人/品类均值收缩 | 价差收窄后价格通常已反映公允值；**跨平台规则致命分歧**：Polymarket 与 Kalshi 对“仅指定发言人”还是“同台任一嘉宾”的计数条款可能不同 |
| **Pop Culture / Combo** | 社媒发帖计数存在严重过离散（方差 $\gg$ 均值），泊松分布严重失真，须用负二项分布；Combo 近似 $\prod_i p_i$ 加相关性修正 | **Pop Culture 极端情绪与不可预测跳变**；Combo 费率 `0.05` 且**无 Maker 返佣**，多腿隐含相关性极难准确估计 |

---

## 4. 跨品类证据分级与反面证伪矩阵（从业口径）

严格区分“数学上成立的定价公式”与“扣除滑点费率后已被实证跑通的策略”，避免被无回测支撑的策略清单误导：

| 证据状态 | 对应品类 / 策略 | 核心证伪结论与实务建议 |
| :--- | :--- | :--- |
| **实证较强（仅限结构与执行层面）** | 互补拆分/合并、NegRisk 荷兰账本、系统性规避低价 `YES` 彩票单 | 有 Becker (2026) / Bürgi et al. 大样本与合约恒等式支撑，但收益天花板受限于腿深、抢跑、费率与 UMA 预言机争议 |
| **存在机制但缺公开扣费正收益证据** | Crypto Deribit IV 对比 / $N(d_2)$ 挂单、Finance 0DTE 映射、Earnings 贝叶斯收缩、Geopolitics 期限 Hazard Rate、Esports 次级联赛 Elo、Mentions 宽价差早期挂单 | 公式逻辑自洽，但**缺乏公开可复现的扣费后 Polymarket 实盘/样本外回测**；严禁未经实盘微额试单直接上仓位 |
| **从业社区高频证伪 / 负期望重灾区（heuristic）** | **Weather**（公开 walk-forward 显示模型 log-loss 劣于市场、扣费后微利近零）、**Pop Culture**（Taker 追单大幅亏损）、**短周期 Crypto 15m Up-Down**（高费率 `0.05` + 剧烈逆向选择）、**FDV 区间做空尾部**、**Combo 串关** | 市场定价效率远高于新手直觉，或费率/逆向选择结构天然不利于散户；作为默认避坑区，除非拥有独特低延迟数据源或专有模型优势 |

---

## 失效方式与反面证据

1. **把 Kalshi 实证直接平移到 Polymarket**：Kalshi 72.1M 笔数据（`-1.12%` Taker / 各品类分布）受 CFTC 法币用户结构与 Kalshi 自身费用曲线影响，不能假设 Polymarket 具有相同幅度的错价或相同的品类排序。
2. **误把“镜像合成 Maker 收益”当真实做市收益**：如第 1.1 节源码审计所证，Becker 数据集中的 Maker `+1.12%` 是零和对称定义，未计入真实被动挂单的撤单延迟、队列末位毒流与结算前二元跳跃损失。
3. **忽略分类费率导致正毛利变负净利**：在 `feeRate = 0.05` 的加密短周期、体育、选举与 Combo 市场中主动吃单，50¢ 处单边摩擦即达 `1.25¢`，微弱模型边际会被瞬间吃光。
4. **跨平台结算条款与数据源错配**：无论是 Crypto 的 Binance 现货 vs Deribit 指数、Economics 的 FedWatch 月均 vs 离散会议，还是 Mentions 的“发言人范围”差异，只要条款定义不完全等价，相对价值交易就可能演变为单边黑天鹅亏损。
5. **长尾做空（买 `NO`）的隐蔽相关爆仓**：在政治、地缘或 FDV 盘口批量卖出低价尾部看似高胜率，但一旦宏观或监管突发事件同时引爆多张相关合约，单次归零足以抹平全年小额累积。

## 关联卡片

- [预测市场 CLOB 做市：三资产库存、A-S/Logit 改造与开源审计](prediction-market-clob-market-making.md)
- [预测市场微结构与错价套利](../../04-execution-microstructure/prediction-markets.md)
- [Polymarket 套利实战：NegRisk、py-clob-client 与跨平台 / UMA 风险](../../04-execution-microstructure/polymarket-arbitrage-negrisk-and-oracle-risk.md)
- [Polymarket 实盘解剖：135 倍模拟盘幻觉](../../07-postmortems-cases/case-polymarket-autopsy.md)
- [凯利公式与仓位管理](../../05-risk-portfolio/kelly-criterion.md)
- [交易者的概率论](../../01-foundations/probability.md)
- [Polymarket 5 分钟 BTC 结算微结构：Chainlink 60 秒 TWAP、Binance 基差与最后 60 秒 Brier 反转](../../04-execution-microstructure/polymarket-5m-btc-settlement-chainlink-twap-vs-binance.md)
- [币安事件合约：对手方结构、AI 波浪纠偏框架与 0.8 赔率盈亏平衡](../crypto/binance-event-contracts-ai-elliott-wave-framework.md)
