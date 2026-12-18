---
id: exec-dealer-inventory-identification-gex-vanna-charm
title: "期权做市商持仓识别：Total OI 启发式、Signed Open-Close 与 GEX / Vanna / Charm 实证边界"
domain: 04-execution-microstructure
subdomain: options-clearing
kind: concept
markets: [options, equities, futures, crypto-options]
tags: [gex, gamma-flip, dealer-inventory, vanna, charm, open-close, gamma-fragility, meme-squeeze]
evidence: empirical
sources:
  - "Gârleanu, N., Pedersen, L. H. & Poteshman, A. M. (2009), Demand-Based Option Pricing, Review of Financial Studies 22(10), pp. 4259-4299, DOI 10.1093/rfs/hhp005."
  - "Barbon, A. & Buraschi, A. (2021), Gamma Fragility, Working Paper (abarbon.com / unisg.ch)."
  - "SEC (2021-10), Staff Report on Equity and Options Market Structure Conditions in Early 2021 (sec.gov)."
  - "Glosten, L. R., Mitts, J., Battalio, R., Brogaard, J., Cain, M. & Kochuba, B. (2022-02), Academic Critique of the SEC's GameStop Report, CLS Blue Sky Blog (columbia.edu)."
  - "rs-monographs/0dte-options-gex-python (Dual License: Code MIT / Editorial ARR), audited scripts/zero-gamma-flip-level-calculation.py & scripts/dealer-gamma-exposure-gex-formula-units.py."
  - "itsfabtrading/Gex-Multi (Apache-2.0), audited gamma_exposure.py."
updated: 2026-12-19
summary: "做市商正负 Gamma 方向取决于真实净库存而非 Total OI。公开 GEX 硬编码 Call=+1、Put=-1，在散户追涨买 Call 或 0DTE 卖波潮中会反转符号；开源脚本常冻结平坦 IV 求 Flip，Vanna/Charm 叙事仍缺顶刊独立证实。"
---

# 期权做市商持仓识别：Total OI 启发式、Signed Open-Close 与 GEX / Vanna / Charm 实证边界

> **核心判断**：同一根下跌 K 线，期权做市商**净负 Gamma** 时越跌越卖（放大趋势），**净正 Gamma** 时越跌越买（压制波动）——但决定买卖方向的不是期权链的“总未平仓量（Total OI）”，而是**带符号的做市商净库存 $N_k$**。公开免费的 GEX 图表把不可见的交易方向硬编码成经验假设，当市场流向反转时，它给出的“阻力墙 / 崩盘线”会直接指反。

---

## 1. 带符号库存下的精确 Delta 对冲流分解

设标的现价为 $S$（USD/股或指数点），第 $k$ 张期权合约（行权价 $K_k$、到期 $T_k$、隐含波动率 $\sigma_k$、合约乘数 $M_k$，美股标准为 $100$）的**做市商真实带符号净持仓张数**为 $N_k \in \mathbb{Z}$（净多头 $N_k > 0$，净空头 $N_k < 0$）。组合总 Delta（单位：股或指数单位）为 $\Delta_{\text{port}} = \sum_k N_k M_k \Delta_k(S, \sigma_k, t)$。

当市场在 $\Delta t$ 内发生现货变动 $\Delta S$ 与隐含波动率变动 $\Delta\sigma_k$ 时，做市商维持 Delta 中性所需执行的**现货/期货美元名义对冲流**（正值买入、负值卖出）为一阶展开取负号：

$$
\text{HedgeFlow}_{\text{USD}} = -S\,\Delta(\Delta_{\text{port}}) \approx -S\sum_k N_k M_k \Big[\underbrace{\Gamma_k\,\Delta S}_{\text{Gamma 流}} + \underbrace{\text{Vanna}_k\,\Delta\sigma_k}_{\text{Vanna 流}} + \underbrace{\text{Charm}_k\,\Delta t}_{\text{Charm 流}} + \underbrace{\text{Vanna}_k\frac{\partial\sigma_k}{\partial S}\,\Delta S}_{\text{曲面联动项}}\Big]
$$

**量纲与符号数值校验**（标准 BSM，无跳空）：
- $\Gamma_k = \partial\Delta_k/\partial S$（单位：$\text{USD}^{-1}$）；当做市商净多 Gamma 时，上涨 $\Delta S > 0$ 对应 $\text{HedgeFlow}_{\text{USD}} < 0$（涨卖跌买）。
- $\text{Vanna}_k = \partial\Delta_k/\partial\sigma_k = -e^{-qT}\phi(d_1)d_2/\sigma_k$（每单位年化波动率小数）；取 $S=5000$、下行虚值 Put 行权价 $K=4750$、$T=30/252$、$r=4\%$、$q=1.5\%$、$\sigma=20\%$，得 $d_1 \approx 0.8209$、$d_2 \approx 0.7519 > 0$，经公式前负号得解析与中心差分 $\text{Vanna} = -1.0689$（**下行虚值 Put 通常满足 $d_2 > 0$，故 Vanna 为负；若深实值 Put 或高行权价 Call 使 $d_2 < 0$，Vanna 才转为正**）。若做市商**净空 `1,000` 张**该 Put（$N_k = -1000, M_k = 100$），发生 IV Crush $\Delta\sigma = -0.05$（波动率跌 5 点）：
  - 线性近似对冲流：$-5000 \times (-1000)(100)(-1.0689)(-0.05) = +26.72\text{M USD}$（买回期货）；
  - 精确 Delta 重算校验：Put Delta 由 $-0.2055$ 升至 $-0.1411$（$\Delta\Delta_P = +0.0644$），故做市商精确买入 $-5000 \times (-1000)(100)(+0.0644) = +32.21\text{M USD}$ 期货；
  - 方向翻转警告：**若下跌伴随 IV 飙升（$\Delta\sigma > 0$）**，同一净空 OTM Put 账本的 Vanna 流变成**负值（卖期货）**，与负 Gamma 同向砸盘而非“托盘”。
- $\text{Charm}_k = \partial\Delta_k/\partial t = -\partial\Delta_k/\partial\tau$，其与 Speed 的无分红 PDE 精确抵消恒等式详见 [SPX 0DTE 微结构](../02-strategies/options-volatility/spx-0dte-microstructure-and-dealer-hedging-flows.md)。

**有效波动率反馈直觉**：如 Barbon & Buraschi (2021) 刻画的 Gamma 脆弱性渠道，做市商净负 Gamma 在底层流动性越差时通过顺势对冲放大日内动量、波动率与闪崩风险，而净正 Gamma 则促成日内反转——且该机制**独立于信息摩擦与融资流动性摩擦**。

---

## 2. GEX 与 Gamma Flip Point：单位约定与开源源码实读审计

### 2.1 真实带符号口径 vs 朴素 OI 启发式口径

每 1% 现货变动触发的美元对冲名义额（单位：USD / 1% move）为：

$$
\text{GEX}_{1\%}^{\text{true}}(S) = \sum_k N_k^{\text{dealer}}\,M_k\,\Gamma_k(S,K_k,T_k,\sigma_k)\,S^2\cdot 0.01
$$

算术锚点：取 $S = K = 5000$、$T = 1/252$、$r = 5\%$、$q = 1.5\%$、$\sigma = 16\%$、$M = 100$，做市商净多 `1,000` 张 1 日平值期权对应 $\text{GEX}_{1\%}^{\text{true}} = +197.86\text{M USD}$ / 1% 波动（即标的上涨 `+1%` 时需逆势**卖出**同等名义额，与前文对冲流符号一致），折合 E-mini S&P 500 期货（乘数 `50`）约 **`791.4` 手** ES。

由于公开行情只提供非负总持仓量 $\text{OI}_k \ge 0$，**Naïve OI 启发式**人为硬编码“客户卖 Call、买 Put”，强行写为：

$$
\text{GEX}_{1\%}^{\text{naive}}(S) = \sum_i \Gamma_i(S)\,M_i\,S^2\cdot 0.01\cdot(\text{OI}_{C,i}-\text{OI}_{P,i})
$$

Call 与 Put 多头自身的 $\Gamma$ **恒为正**，公式里的负号纯粹来自经验假设。**Zero-Gamma Flip** 即满足 $\text{GEX}_{1\%}(S_{\text{flip}}) = 0$ 的标的价位根。

### 2.2 开源 GEX 仓库源码审计

| 仓库 / 许可证 | 实读文件与具体实现 | 审计发现（机制与隐患） |
| :--- | :--- | :--- |
| `rs-monographs/0dte-options-gex-python`（双许可：代码 MIT / 文案 ARR） | `scripts/zero-gamma-flip-level-calculation.py` 与 `dealer-gamma-exposure-gex-formula-units.py` | ① 两脚本均采用朴素 `call_oi - put_oi` 启发式，无签名持仓入口；② 双行权价**示意基准**（$K_1=95$ 配 `6,000` 张 Put，$K_2=105$ 配 `4,000` 张 Call，$T=5/252$，$\sigma=0.20$，$r=q=0$）解析解与 `brentq` 数值根均落在 $S_{\text{flip}} \approx 100.1568$，但脚本将 $\sigma$ **冻结为平坦常数 `0.20`**，未在假想现价移动时重算隐含偏斜曲面 $\sigma(S')$。 |
| `itsfabtrading/Gex-Multi`（Apache-2.0） | `gamma_exposure.py` | 硬编码 `option_chain_long.loc[idx_puts,'gammaExposure'] *= -1`，同样属于无签名 Total OI 启发式；在日内高散户买 Call 或指数卖 Put 场景下符号将整体翻转。 |

---

## 3. 如何识别真实库存：Signed Open-Close 与 2021 GME 争议

- **学术基准（Gârleanu, Pedersen & Poteshman, 2009 *RFS*）**：使用带交易方方向标签的签名持仓数据建立需求驱动期权定价模型，证实终端客户需求压力通过做市商**不可完全对冲的方差/协方差**进入定价核，系统性塑造指数与个股期权的昂贵度与 Skew。该文样本早于 0DTE 与免佣散户期权时代，**不可僵化外推为“2020s 个股做市商永远净多 Gamma”**。
- **交易所签名数据边界**：真实库存重构需依赖区分客户 / 专业客户 / 自营 / 经纪商 / 做市商身份与开平仓方向的 **Signed Open-Close 数据**（逐笔累加至到期清零）。但 SPX 等单一交易所独家品种覆盖度高，而 **SPY 与个股分散在十余家美股期权交易所**——只买单所 Open-Close 无法看见跨所另一腿对冲，依然会产生错误净库存。
- **跨市场对比（加密期权与低透明市场）**：主流加密期权交易所通常不披露监管级账户分类 Open-Close 报告，公开看板只能靠逐笔主动成交方向（Aggressor Side）近似累加，容易把客户间撮合或做市商主动吃单误记为被动库存变化。
- **监管级数据下仍存在口径争议（2021 GME 案例）**：SEC (2021-10) Staff Report 结论认为 2021 年 1 月 GME 暴涨主要由散户情绪与买入推动，而非传统空头挤压或 Gamma Squeeze；但 Glosten、Mitts、Battalio、Brogaard、Cain & Kochuba (2022-02) 委员会在 CLS Blue Sky Blog 反驳称，SEC 报告低估了借券回补量，且评估 Gamma/Delta Squeeze 时**必须同时纳入 Put 与 Call 两侧做市商的 Delta 对冲流**。这证明：即便拥有监管全量数据，库存归因仍高度依赖口径与净额边界。

---

## 4. 失效边界与反面证据

1. **Naïve GEX 系统性符号反转**：散户追涨狂买 Call（高动量科技股 / Meme 股）时做市商实为 Short Call（负 Gamma 加速区），但启发式公式仍标为“正 Gamma Call Wall 阻力”；指数端客户净卖 Put / 0DTE 双边平衡流时同理会将支撑误标为崩盘区。
2. **冻结平坦 IV 求 Gamma Flip**：真实股指偏斜显著向下倾斜；在假想现价 $S'$ 下不更新 $\sigma(S')$ 会系统性偏移 Gamma Flip 根的位置。
3. **假设做市商“每跳必瞬时对冲”**：真实交易台普遍采用容忍带、跨期限净额抵消与策略性择时对冲（事件先后顺序为：终端客户下单 → 做市商建库存 → 现价/IV/时间变动 → 做市商权衡滑点与库存风险择时对冲），并非每 1 美分就机械扫单。
4. **Vanna / Charm 社媒叙事缺乏顶刊独立因果证实**：现有核心顶刊实证（Gârleanu et al. 2009、Barbon & Buraschi 2021 等）聚焦需求压力与 Gamma 对冲流；剥离常规月末再平衡与宏观事件日历后的“每日固定 Vanna/Charm 必买 X 亿美元”说法缺乏大样本同行评审 $t$ 检验支撑，常态下也易被期货/ETF 大额流动性淹没。
5. **用单一静态 Gamma 指标做方向择时**：即使真实净 Gamma 为负，它刻画的是**波动放大倾向与自相关符号**，而非“必然下跌或必然上涨”；忽视基本面与流动性深度直接押注方向极易在逼空或震荡中受损。

---

## 关联卡片

- [SPX 0DTE 微结构：VIX1D 时钟、到期奇异性与做市商对冲流](../02-strategies/options-volatility/spx-0dte-microstructure-and-dealer-hedging-flows.md)
- [波动率曲面无套利、远期方差、VVIX 与做市商 Gamma 流向](../02-strategies/options-volatility/vol-surface-rv-forward-vol-vvix-and-dealer-flows.md)
- [动态对冲的影子希腊字母：曲面动态、Vanna-Volga 与已实现波动率估计器](../02-strategies/options-volatility/dynamic-hedging-shadow-greeks-and-rv-estimators.md)
- [自动赎回 / 雪球结构化产品的交易商对冲流与跨市场踩踏](../02-strategies/options-volatility/autocallable-snowball-dealer-hedging-and-crashes.md)
- [系统化期权供给端：JHEQX 季度 Collar 展期、Covered-Call 与 Buffer ETF](../02-strategies/options-volatility/systematic-option-supply-jheqx-collar-and-covered-call-etfs.md)
- [跨族群规则化资金流同步耦合与联合去杠杆反应函数](systematic-cohorts-coupled-flows-and-deleveraging.md)
- [宏观日历与期权结构事件：Pre-FOMC 漂移衰减、CPI/NFP 波动率塌缩与 OpEx 钉扎](../02-strategies/multi-asset/macro-calendar-fomc-cpi-opex.md)
- [期权实盘清算与爆仓防坑：OCC 自动行权、Pin Risk 与结算](options-exercise-assignment-pin-risk-and-settlement.md)
