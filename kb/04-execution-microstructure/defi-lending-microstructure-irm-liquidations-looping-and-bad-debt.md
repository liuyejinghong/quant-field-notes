---
id: exec-defi-lending-microstructure-irm-liquidations-looping-and-bad-debt
title: "DeFi 借贷协议微结构：利率曲线拐点、清算激励、循环贷与坏账边界"
domain: 04-execution-microstructure
subdomain: onchain
kind: concept
markets: [defi, crypto-spot]
tags: [defi-lending, aave-v3, morpho-blue, adaptive-curve-irm, liquidation, bad-debt, looping, capo-oracle]
evidence: empirical
sources:
  - "Aave DAO, aave-dao/aave-v3-origin v3.7.0 (commit cff15de6d1271b0c800fc001f4aea4c263e8a597, 2026-09-09), root LICENSE BUSL-1.1; DefaultReserveInterestRateStrategyV2.sol (MIT), LiquidationLogic.sol / GenericLogic.sol / ValidationLogic.sol (BUSL-1.1)."
  - "Morpho Labs, morpho-org/morpho-blue commit 83799b8e7be640380ddce82c60a6f6a0b3dc9f39 (main, 2026-12-16; not the v1.0.0 tag snapshot), root LICENSE GPL-2.0 plus LICENSE-MIT; src/Morpho.sol (GPL-2.0-or-later), src/libraries/ConstantsLib.sol (MIT), src/periphery/adaptive-curve-irm/AdaptiveCurveIrm.sol (MIT)."
  - "Morpho Labs, archived morpho-blue-irm commit 58ce91fd04840372443a7080a5b32067b17b3d60 (2026-11-09, MIT), README states migration and unchanged compiled bytecode."
  - "Heimbach, Schertenleib & Wattenhofer (2023), Short Squeeze in DeFi Lending Market: Decentralization in Jeopardy?, FC 2023 International Workshops, LNCS, pp. 337-351, DOI 10.1007/978-3-031-48806-1_22, arXiv:2302.04068."
  - "Perez, Werner, Xu & Livshits (2021), Liquidations: DeFi on a Knife-Edge, Financial Cryptography and Data Security (FC 2021), LNCS, pp. 457-476, DOI 10.1007/978-3-662-64331-0_24, arXiv:2009.13235."
  - "Lehar & Parlour (2022, rev. 2023), Systemic Fragility in Decentralized Markets, SSRN 4164833."
  - "Heimbach & Huang (2024-03-13), DeFi leverage, BIS Working Papers No. 1171."
  - "Aave Governance BGD CAPO proposal (2024) & Chaos Labs Post-Mortem (2026-03-11); The Block (2026-03-10)."
  - "Kirillov & Chung (2022), StableSims: Optimizing MakerDAO Liquidations 2.0 Incentives via Agent-Based Modeling, arXiv:2201.03519."
  - "Heimbach, Schertenleib & Wattenhofer (2023), DeFi Lending During The Merge, AFT 2023, LIPIcs pp. 9:1-9:25, DOI 10.4230/LIPIcs.AFT.2023.9, arXiv:2303.08748."
  - "Compound III Docs, Liquidation."
updated: 2026-12-17
summary: "DeFi 借贷的风险不在静态 LTV 数字，而在利率曲线拐点、利用率锁死、健康因子与清算激励的耦合；E-Mode 循环贷把脱锚容忍度压到约 3.5%，预言机/清算冲击则决定坏账由孤立市场存款人还是跨市场承担。"
---

# DeFi 借贷协议微结构：利率曲线拐点、清算激励、循环贷与坏账边界

> **核心判断**：链上借贷的“超额抵押”不是静态安全垫，而是一组**分段非线性利率曲线 + 利用率/流动性约束 + 健康因子与清算激励 + 预言机口径**共同组成的动态系统。最危险的组合不是正常行情下的 LTV 偏紧，而是利用率逼近 100% 导致提款锁死、利率指数抬升与抵押脱锚/预言机错配同时发生，再被清算抛售的 DEX 冲击放大为坏账。

---

## 0. 源码版本、许可与转述边界

本卡全部协议逻辑来自对开源合约的**行为转述**，不摘录 Solidity 源码；只列文件名、版本、常量与公式，以便审计复核。

| 协议与版本 | 仓库与 commit / tag | 许可边界（根 LICENSE 与文件 SPDX） |
| :--- | :--- | :--- |
| Aave v3 | `aave-dao/aave-v3-origin` tag `v3.7.0`，commit `cff15de6d1271b0c800fc001f4aea4c263e8a597`（2026-09-09） | 根 `LICENSE` 为 **BUSL-1.1**（Change Date 取 2027-03-06 与 `v37.aavelicense.eth` 上 `change-date` 记录（若设置）孰早；Change License MIT）；`DefaultReserveInterestRateStrategyV2.sol` 为 **MIT**；`LiquidationLogic.sol`、`GenericLogic.sol`、`ValidationLogic.sol` 为 **BUSL-1.1** |
| Morpho Blue | `morpho-org/morpho-blue` commit `83799b8e7be640380ddce82c60a6f6a0b3dc9f39`（`main`，2026-12-16，非 `v1.0.0` tag 快照） | 根 `LICENSE` 为 **GPL-2.0**，另附 `LICENSE-MIT`；`src/Morpho.sol` 为 **GPL-2.0-or-later**；`src/libraries/ConstantsLib.sol` 与 `src/periphery/adaptive-curve-irm/AdaptiveCurveIrm.sol` 为 **MIT** |
| Morpho Adaptive Curve IRM | 活跃路径在 `morpho-blue` 的 `src/periphery/adaptive-curve-irm/`；历史仓 `morpho-blue-irm` commit `58ce91fd04840372443a7080a5b32067b17b3d60`（2026-11-09 归档，MIT） | 历史仓 README 称已迁移且编译字节码不变；本卡公式按活跃路径与归档说明转述 |

**引用纪律**：根仓许可与单文件 SPDX 必须分开看；`DefaultReserveInterestRateStrategyV2.sol` 和 `AdaptiveCurveIrm.sol` 为 MIT 并不意味着整个仓库是 MIT，反之根仓 BUSL-1.1/GPL-2.0 也不代表所有单文件同一许可。

---

## 1. 利率曲线与利用率：Aave v3 分段拐点 vs Morpho AdaptiveCurveIRM

### 1.1 Aave v3 `DefaultReserveInterestRateStrategyV2`

策略参数以 **bps** 存储（`uint16 optimalUsageRatio`、`uint32` 三档利率），读入后经 `_bpsToRay` 乘 $10^{23}$ 转换为 ray（$10^{27}$ 表示 100%）：因为 $1\,\text{bps}=10^{-4}$，$10^{-4}\times10^{27}=10^{23}$。常量与校验：`MAX_BORROW_RATE=1000_00` bps（1000%）、`MIN_OPTIMAL_POINT=1_00`（1%）、`MAX_OPTIMAL_POINT=99_00`（99%）；要求 `optimal∈[1%,99%]`、`slope1<=slope2`、`base+slope1+slope2<=MAX_BORROW_RATE`。

合约区分两个利用率：

$$
U_{\text{borrow}}=\frac{\text{totalDebt}}{\text{availableLiquidity}+\text{totalDebt}},
\qquad
U_{\text{supply}}=\frac{\text{totalDebt}}{\text{availableLiquidity}+\text{totalDebt}+\text{unbacked}}
$$

在 `v3.7.0` 中，`availableLiquidity` 为虚拟余额会计（`virtualUnderlyingBalance + liquidityAdded - liquidityTaken`）；`ReserveData.unbacked` 字段已弃用，当前 IRM 传入的 `unbacked` 实为 `reserve.deficit`，即已确认无法由储备抵押覆盖的债务；它使存款人实际可计息基数低于借款利用率。借款利率和存款利率为：

$$
R_b(U_{\text{borrow}})=
\begin{cases}
\text{base}+\text{slope1}\cdot\dfrac{U_{\text{borrow}}}{U_{\text{opt}}}, & U_{\text{borrow}}\le U_{\text{opt}} \\[6pt]
\text{base}+\text{slope1}+\text{slope2}\cdot\dfrac{U_{\text{borrow}}-U_{\text{opt}}}{1-U_{\text{opt}}}, & U_{\text{borrow}}>U_{\text{opt}}
\end{cases}
$$

$$
R_d = R_b \cdot U_{\text{supply}}\cdot(1-\text{reserveFactor})
$$

数值演示：以下参数仅为公式演练（非任何在营储备的治理默认）：base $=0$、slope1 $=4\%$、slope2 $=75\%$、$U_{\text{opt}}=80\%$、reserveFactor $=10\%$。则

| 借款利用率 $U_{\text{borrow}}$ | 50% | 80% | 90% | 100% |
| :--- | ---: | ---: | ---: | ---: |
| 借款利率 $R_b$ | 2.50% | 4.00% | 41.50% | 79.00% |

若 `totalDebt=90`、`availableLiquidity=10`、`unbacked=20`，则 $U_{\text{borrow}}=90/(10+90)=90\%$、$U_{\text{supply}}=90/(10+90+20)=75\%$；$R_b=41.50\%$，而 $R_d=41.50\%\times75\%\times0.90=28.0125\%$。这说明未覆盖债务会直接压低存款人收益，并非只影响借款利率。当 $U_{\text{borrow}}\to100\%$ 时 `availableLiquidity` 趋零，提款被锁死，利率沿陡峭斜率冲向 `base+slope1+slope2`（协议级上限 `MAX_BORROW_RATE = 1000%`）。

### 1.2 Morpho Blue `AdaptiveCurveIRM`

每个 Morpho Blue 市场是一个孤立市场 `(loan, collateral, oracle, irm, lltv)`；AdaptiveCurveIRM 用指数目标利率调节，核心常量为 `CURVE_STEEPNESS=4e18`（4）、`ADJUSTMENT_SPEED=50e18 / 365 days`、`TARGET_UTILIZATION=0.9e18`（90%）、`INITIAL_RATE_AT_TARGET=0.04e18 / 365 days`（4%/年）、`MIN_RATE_AT_TARGET=0.001e18 / 365 days`（0.1%/年）、`MAX_RATE_AT_TARGET=2.0e18 / 365 days`（200%/年）。内部以每秒速率存储，下式为年化表述。

利用率定义为 $U=\text{totalBorrowAssets}/\text{totalSupplyAssets}$。误差归一化后，目标利率按指数演化：

$$
\text{errNorm}=\begin{cases}0.1,&U>0.9\\0.9,&U\le0.9\end{cases},
\qquad
\text{err}=\frac{U-0.9}{\text{errNorm}},
\qquad
r_{\text{target}}(t+\Delta t)=\operatorname{clamp}\!\left(r_{\text{target}}(t)\exp(50\cdot \text{err}\cdot\Delta t_{\text{yr}}),\,0.1\%,\,200\%\right)
$$

借款利率曲线（相对目标利率的倍数为）：

$$
r_b(U)=\begin{cases}
\big[(1-\tfrac14)\,\text{err}+1\big]\,r_{\text{target}}, & \text{err}<0 \\
\big[(4-1)\,\text{err}+1\big]\,r_{\text{target}}, & \text{err}\ge0
\end{cases}
$$

数值对照：$U=0/50\%/90\%/95\%/100\%$ 时，曲线倍数分别为 $0.25/0.6667/1.0000/2.5000/4.0000$ 倍 $r_{\text{target}}$；因目标利率夹在 $0.1\%$–$200\%$，借款利率理论范围约 $0.025\%$–$800\%$。区间平均利率合约用 $N=2$ 梯形近似 $(r_{\text{start}}+r_{\text{end}}+2r_{\text{mid}})/4$，这是近似而非精确积分。

**7 天持续 $U=100\%$ 数值例**：误差 $\text{err}=1$，$\Delta t_{\text{yr}}=7/365=0.019178$，指数项 $\exp(50\times1\times7/365)=\exp(0.958904)=2.6088$；若初始 $r_{\text{target}}=4\%$，7 天后（第 7 天期末）目标利率升至 $4\%\times2.6088=10.4353\%$，对应第 7 天期末**瞬时借款利率**为 $4\times r_{\text{target}}=41.74\%$。但合约计息并非全程按期末瞬时利率，而是以 $N=2$ 梯形近似 $(r_{\text{start}}+r_{\text{end}}+2r_{\text{mid}})/4$ 计算区间平均：代入 $t=0,3.5,7$ 天，得 7 日计息**平均年化借款利率** $4\%\times(1+\exp(50\times7/365)+2\exp(50\times3.5/365))/4\times4\approx27.36\%$。若持续到 $r_{\text{target}}$ 触及 $200\%$ 上限，需要 $\ln(200/4)/50\times365=28.56$ 天；相反 $U=50\%$（$\text{err}=-0.4444$）持续 7 天，目标利率因子为 $\exp(50\times(-0.4444)\times7/365)=0.6530$，$4\%$ 降至约 $2.61\%$。这种“低利用率缓慢下调、超过 90% 后指数加速”的设计把利率波动集中在 $U>90\%$ 区域，与 Aave 固定拐点类似，但参数更少、调节连续且市场隔离。

---

## 2. 健康因子、清算激励与坏账生成

### 2.1 Aave v3 `LiquidationLogic` / `GenericLogic` / `ValidationLogic`

健康因子按抵押与债务的 8 位美元计价汇总：

$$
\mathrm{HF}=\frac{\sum_i C_i P_i \mathrm{LT}_i}{\sum_j D_j P_j}
$$

其中 $C_i$ 为抵押数量、$P_i$ 为预言机价格、$\mathrm{LT}_i$ 为清算阈值，$D_j$ 为债务数量。零债务时返回最大 uint；`ValidationLogic` 仅在 $\mathrm{HF}<1$ 时允许清算。清算参数与规则：

- `DEFAULT_LIQUIDATION_CLOSE_FACTOR=0.5e4`（50%）；`CLOSE_FACTOR_HF_THRESHOLD=0.95e18`；`MIN_BASE_MAX_CLOSE_FACTOR_THRESHOLD=2000e8`（8 位美元计价下 \$2,000）；`MIN_LEFTOVER_BASE=1000e8`（\$1,000，即 `MIN_LEFTOVER_BASE = MIN_BASE_MAX_CLOSE_FACTOR_THRESHOLD / 2`）。
- 仅当抵押与债务均不低于 \$2,000 且 $\mathrm{HF}>0.95$ 时，单笔最多清算**用户跨全部债务储备合计总债务（`totalDebtInBaseCurrency`）的 50%**；仅当单一债务储备或该储备占比超过总债务一半时才表现为该储备的 50% 封顶，否则可清算全部债务（100%）。尘埃规则要求清光或双边剩余不低于 \$1,000 门槛。

数值例：抵押 \$10,000、$\mathrm{LT}=80\%$。若债务 \$8,200，则 $\mathrm{HF}=8,000/8,200=0.9756>0.95$ 且两侧均超 \$2,000，单笔最多清算 50% 债务；若债务 \$9,000，则 $\mathrm{HF}=0.8889<0.95$，可清算全部债务。注意 $0.95<\mathrm{HF}<1$ 时虽然可清算，但 close factor 仍受 50% 限制，清偿速度慢于深度资不抵债状态。

### 2.2 Morpho Blue `Morpho.sol` 与激励系数

`ConstantsLib.sol` 关键常量：`MAX_FEE=0.25e18`、`ORACLE_PRICE_SCALE=1e36`、`LIQUIDATION_CURSOR=0.3e18`、`MAX_LIQUIDATION_INCENTIVE_FACTOR=1.15e18`。Morpho 的清算激励因子（LIF）为：

$$
\mathrm{LIF}=\min\!\left(1.15,\;\frac{1}{1-0.3(1-\mathrm{LLTV})}\right)
$$

数值对照（每偿还 \$1,000 债务可扣押的抵押价值）：

| 市场 LLTV | 86% | 91.5% | 94.5% | ≤56.5217%（封顶区，如 50%） |
| :--- | ---: | ---: | ---: | ---: |
| 未截断公式值 | 1.043841 | 1.026167 | 1.016777 | ≥1.15 |
| 实际 LIF | 1.0438 | 1.0262 | 1.0168 | 1.1500 |
| 可扣押抵押价值 | \$1,043.84 | \$1,026.17 | \$1,016.78 | \$1,150.00 |

可见高 LLTV 的孤立市场（如 86%–94.5%）清算奖励仅约 1.7%–4.4%，对 Gas 与 DEX 冲击非常敏感；只有 LLTV 低于约 56.52% 时 1.15 的上限才生效。

`Morpho.sol` 的 `liquidate` 只在市场不健康（`!_isHealthy`）且 `exactlyOneZero(seizedAssets, repaidShares)` 时执行（必须精确指定抵押扣押量或债务偿还量之一）；计息后若强平使抵押清零，剩余借股按 `badDebtAssets` 同时扣减 `totalBorrowAssets` 与 `totalSupplyAssets`——即**坏账由该孤立市场的存款人直接承担**，不会跨市场传染，但也意味着同一市场的存款人没有跨市场分摊。合约支持 `onMorphoLiquidate` 回调，使清算人可在同一交易内用闪电贷完成原子清算，降低本金门槛却放大 Gas 与 MEV 竞争。

### 2.3 其他协议清算机制对照

| 协议 | 清算机制 | 关键激励 / 风险 |
| :--- | :--- | :--- |
| MakerDAO Liquidations 2.0 | 荷兰拍，预言机锚定起始价，同一区块即时结算并支持闪电贷，持续过久或价格跌幅过大可重启拍卖 | `chip` 按债务比例激励、`tip` 为固定费用激励 keeper（StableSims 2022 的 agent-based 模型）；相对 1.2 英式拍卖修复近零初始出价被网络拥堵利用的问题（2020-03-12/13 Black Thursday 暴露） |
| Compound III | `absorb()` 将账户债务转入协议、减少现金储备还款并把抵押品纳入协议资产；储备低于 `targetReserves` 时 `buyCollateral` 允许折价购买，达到目标后停止；记录清算人 points | 折扣公式 `DiscountFactor = StoreFrontPriceFactor * (1e18 - Asset.LiquidationFactor) / 1e18`（即 `mulFactor(storeFrontPriceFactor, 1e18 - liquidationFactor)`）；各市场具体参数由治理配置 |

### 2.4 清算人利润与坏账生成不等式

对单笔清算，设偿还债务为 $\Delta D$、清算奖励率为 $b$（如 Aave 的 liquidation bonus 或 Morpho 的 $\mathrm{LIF}-1$），清算人需在 DEX 卖出扣押抵押 $\Delta D(1+b)$，并支付基础 Gas 与 MEV 竞争贿赂：

$$
\Pi_{\text{liq}} = \Delta D\cdot b - \mathrm{Impact}_{\text{DEX}}\!\big(\Delta D(1+b)\big) - G_{\text{base}} - \mathrm{Bribe}_{\text{MEV}}
$$

数值例（仅演示，非特定市场参数，金额单位为美元）：$\Delta D=100{,}000$、$b=5\%$，毛奖励 5,000；若卖出 105,000 抵押的 DEX 冲击为 3%（3,150）、基础 Gas 50、MEV 贿赂 1,000，则 $\Pi_{\text{liq}}=800>0$。若奖励率只有 $b=2\%$，毛奖励 2,000，但 3% 冲击对应 3,060，净利为 $-2{,}110$——清算人不会执行，抵押继续下跌直至坏账。清算激励存在**正反馈阈值**：当抵押抛售的 DEX 冲击叠加 MEV 竞争超过奖励时，清算停滞，坏账随后由存款人承担。Lehar & Parlour (2022/2023) 的样本覆盖 Compound（约 \$9bn 抵押）与 Aave（>\$11bn），考察 9 家 DEX，清算总额 \$2,487,543,624，并记录到单笔清算向矿工支付 0.85 ETH Gas、净利 0.45 ETH（约 \$878.76），同一清算人当日另清算 42 笔贷款；这与 [MEV、PBS 与链上订单流保护](mev-pbs-and-orderflow-protection.md) 的 Builder 贿赂与私有订单流机制直接相连。

---

## 3. E-Mode 递归循环贷：杠杆几何、脱锚与利率倒挂

循环贷把同一抵押资产反复存入、借出、再换成抵押并加杠杆；设目标杠杆 $L=C/E$（抵押余额/权益），借款权益比 $D/E=L-1$，在最大 LTV 下：

$$
L_{\max}=\frac{1}{1-\mathrm{LTV}}
$$

若 LTV $=93\%$，则 $L_{\max}=1/0.07=14.2857\times$，借款/抵押 $D/C=1-1/L=93\%$，已紧贴上限。净 carry 为：

$$
R_{\text{net}} = L\,y_{\text{coll}} - (L-1)\,R_b
$$

数值例（收益率为假设演练）：$L=12$、抵押生息收益 $y_{\text{coll}}=3.5\%$、借款成本 $R_b=3.0\%$，则 $R_{\text{net}}=12\times3.5\%-11\times3.0\%=9.0\%$；若借款利率抬升 1 个百分点至 $4.0\%$，则 $R_{\text{net}}=42\%-44\%=-2.0\%$，策略瞬间转为负 carry，依赖继续上涨或更低融资维持。注意负 carry 不是立即强平，但会迫使循环贷去杠杆或增补保证金，与利率曲线拐点（如 Morpho $U>90\%$ 指数上调、Aave 陡峭斜率）叠加时形成脆弱点。

考虑抵押相对债务脱锚（或预言机下调抵押价）幅度 $\delta$，债务按抵押币计价近似不变时：

$$
\mathrm{HF}(\delta)=\frac{C(1-\delta)\mathrm{LT}}{D}=\frac{L(1-\delta)\mathrm{LT}}{L-1}
$$

令 $\mathrm{HF}(\delta_{\text{liq}})=1$，得脱锚清算临界：

$$
\delta_{\text{liq}}=1-\frac{L-1}{L\cdot\mathrm{LT}}
$$

数值例（$L=12$、$\mathrm{LT}=95\%$）：初始 $\mathrm{HF}_0=12\times0.95/11=1.036364$，$\delta_{\text{liq}}=1-11/(12\times0.95)=1-0.964912=0.035088\approx3.51\%$。若用满 LTV $=93\%$ 的 $L_{\max}=14.2857\times$，则 $\mathrm{HF}_0=0.95/0.93=1.021505$，$\delta_{\text{liq}}=1-0.93/0.95=2.1053\%$。也就是说，约 2%–3.5% 的抵押脱锚或预言机错估就足以触发强平，而这还未计入清算抛售对抵押本币的二次打压。

事件顺序必须按链上时序理解：

1. 借款需求抬升使 $U$ 越过拐点（Aave $U_{\text{opt}}$ 或 Morpho $90\%$），借款利率非线性上升；
2. $R_{\text{net}}$ 转负，循环贷仓位被迫去杠杆或借新还旧，进一步推高 $U$、接近 100% 时提款锁死；
3. 一旦抵押信用折价、临时脱锚或预言机汇率错配使抵押估值下降 $\delta>\delta_{\text{liq}}$，$\mathrm{HF}<1$ 进入可清算；
4. 清算人在 DEX 卖出扣押抵押，$\mathrm{Impact}_{\text{DEX}}$ 压低现价；若预言机跟随现价，下一批仓位 $\mathrm{HF}$ 继续跌破 1，形成“清算 → 抛售 → 预言机下调 → 再清算”的链条；
5. 若 $\Pi_{\text{liq}}<0$ 或流动性枯竭使清算停滞，抵押清零后剩余债务成为坏账并由孤立市场存款人核销。

---

## 4. 历史事故、实证与预言机口径边界

### 4.1 2020-03 MakerDAO Black Thursday

MakerDAO Liquidations 1.2 的英式拍卖允许近零初始出价，在网络拥堵时被利用，这正是 2020-03-12/13 Black Thursday 暴露的问题（Kirillov & Chung 2022 的 StableSims 分析对象）。Liquidations 2.0 改用荷兰拍、预言机锚定起始价、同区块即时结算支持闪电贷，并允许持续过久或跌幅过大时重启拍卖；`chip`/`tip` 分别按债务比例和固定费用激励 keeper。此处只引用机制与问题定性，不写死精确损失数字。

### 4.2 2022 年 Merge 与 2022-11 Aave v2 CRV 挤兑

Heimbach, Schertenleib & Wattenhofer (2023, AFT) 记录 2022 年以太坊合并前后借贷利率极端波动、跃升两个数量级，借款利用率一度达到 100%；这是分叉/空投等一次性套利事件，不能代表所有 100% 利用率冲击同源。

Heimbach, Schertenleib & Wattenhofer (2023, FC 2023 International Workshops) 复盘 2022-11 Aave v2 CRV 池：参数 r0=0、Uopt=45%、slope1=7%、slope2=300%、利率上限 307%、LT=89%；11-13 存入约 3,900 万 USDC，11-17 至 22 借出超过 6,800 万 CRV；总债务峰值约 1.5 亿 CRV（约 9,000 万美元），可用流动性归零；不可追回债务超过 150 万美元，使协议不可追回债务翻四倍；预言机较贴近 Binance，HF 在数分钟内从 >1 跌破 0.89。该案例发生在 Aave v2 无 Borrow Cap 场景；v3 的 Supply/Borrow Cap 与 v3.7 引入的 isolated E-Mode（旧版 Isolation Mode 已在 v3.7 移除）能缩小但未消除同类挤兑风险。Perez, Werner, Xu & Livshits (2021) 原文从机制层面强调无需信任区块链中的超额抵押是核心安全组件；本卡进一步推论，清算机制与健康因子风险需要系统化压力测试。

### 4.3 E-Mode 循环贷实证与 2026-03-10 Aave CAPO wstETH 事故

Heimbach & Huang (2024-03-13, BIS Working Paper 1171) 用钱包级资产/权益数据考察 DeFi 杠杆：钱包杠杆通常落在 1.4–1.9，最大且最活跃借款人持续更高；更高杠杆提高临近清算债务占比，但不显著提高清算发生率；临近清算时多数借款人不转向更高波动抵押，但转向者的高杠杆调整更激进。该证据为循环贷风险监测提供基准，但不是专门针对 E-Mode LST/PT 循环贷的因果实验，不应补写未在摘要核实的精确均值/分位数。

**2026-03-10 Aave CAPO wstETH 错配事故**说明预言机口径本身也会制造坏账风险：

- **CAPO 机制**：相关资产价格预言机（CAPO）读取合约汇率（如 wstETH/stETH）而非二级市场成交价，使用 `snapshotRatio` 与 `maxYearlyRatioGrowthPercent` 限制年化汇率涨幅；若当前汇率超过上限则按上限计价。其设计初衷是防通胀/捐赠攻击（直接抬升合约汇率借空协议），代价是屏蔽真实信用折价且引入配置与时间戳错配风险。
- **事故事实**：2026-03-10 Aave Ethereum Core/Prime 的 wstETH CAPO 配置错配使有效汇率虚降约 **2.85%**（封顶约 1.1939，市价约 1.228），34 个账户约 **10,938 wstETH** 被误清算。Chaos Labs 在 2026-03-11 的 Post-Mortem 中将其归因于配置/时间戳错配而非 CAPO 设计缺陷，并称无坏账；补偿方案为回收 141.5 ETH BuilderNet 退款（另约 13 ETH 清算费），Chaos Labs 官方 post-mortem 称 DAO 临时补偿不超过 **358 ETH**（The Block 报道口径为最多 345 ETH）。链上约束每 3 天最多上调 3%，导致目标 1.2282 无法一次更新，也是参数错配被放大为真实清算的机制之一。
- **口径差异**：合约汇率预言机（CAPO）与市场价预言机（TWAP/现货聚合）回答不同问题——前者防兑换率被操纵，后者贴近可交易市价；循环贷与抵押清算必须明确用的是哪一种，并分别做参数错配、时间戳陈旧与真实脱锚的压力测试。相关预言机/稳定币脱锚与桥风险见 [链上交易基础设施防坑手册](onchain-wallet-stablecoin-oracle-and-bridge-risks.md)。

---

## 5. 工程风控与监控清单

- **参数与许可审计**：链上读取各储备的 `LTV / LT / U_opt / slope1 / slope2 / reserveFactor / borrowCap / supplyCap` 或 Morpho 市场的 `LLTV / IRM / oracle / loan / collateral`；核对根仓与单文件 SPDX，避免把 MIT 文件许可误当整个 BUSL-1.1 仓库许可。
- **利用率与流动性**：同时监控 `borrowUsageRatio`（剔除 `deficit`，IRM 参数名为 `unbacked`）与 `supplyUsageRatio`（含 `deficit`）；接近拐点时提高预警，$U\to100\%$ 时把提款锁死与再融资失败纳入压力场景。
- **利率与 carry**：用协议实际公式（Aave 分段拐点或 AdaptiveCurveIRM 指数目标）滚动模拟借款成本；对循环贷按 $R_{\text{net}}=Ly_{\text{coll}}-(L-1)R_b$ 做利率 +100/300/1000 bps 冲击，检查负 carry 下的去杠杆路径。
- **清算可行性**：实时估计 $\Pi_{\text{liq}}$（奖励、DEX 冲击、Gas、MEV 贿赂）；在薄盘口或高波动期若 $\Pi_{\text{liq}}\le0$，应视为清算停滞风险而非安全边界。
- **预言机口径**：区分市场价预言机与 CAPO 合约汇率预言机；对 CAPO 同时检查 `snapshotRatio`、`maxYearlyRatioGrowthPercent`、时间戳与链上更新频率上限（如每 3 天最多 3% 的调参约束），不要把防通胀上限当成市价。
- **坏账归属**：Morpho Blue 孤立市场坏账由本市场存款人承担；Aave 的 `deficit`（`ReserveData.unbacked` 字段已弃用，IRM 接口仍以 `unbacked` 参数传入）与各储备隔离决定损失分配。建模时必须区分“协议整体”与“特定储备/市场存款人”。

---

## 失效方式与反面证据

1. **把 LTV 当静态安全线**：$L_{\max}=1/(1-\mathrm{LTV})$ 在 LTV=93% 时达 14.2857 倍，2.11% 脱锚即触发清算；循环贷的真实风险来自杠杆、LT 与预言机的联合几何，而非单个 LTV 数字。
2. **把利用率 100% 视为普通高利率**：Aave 的 $U\to100\%$ 会锁死提款、利率冲顶；Morpho AdaptiveCurveIRM 在 $U>90\%$ 时按指数加速，7 天即可把 $r_{\text{target}}$ 从 4% 推到 10.44%，持续 28.56 天触及 200% 上限；复现时不能把利率当线性外推。
3. **只看 `borrowUsageRatio` 而忽略 `supplyUsageRatio` 与 `deficit`（旧 `unbacked`）**：示例中 $U_{\text{borrow}}=90\%$、$U_{\text{supply}}=75\%$，存款利率被压缩到 28.0125%；忽略 `deficit`（IRM 参数名为 `unbacked`）会高估存款人收益与风险缓冲。
4. **忽视 close factor 与尘埃规则**：Aave 在 $\mathrm{HF}=0.9756$ 时只能最多清算 50% 债务，清算速度慢于 $\mathrm{HF}=0.8889$ 的全额模式；\$2,000 与 \$1,000 门槛影响小额仓位与残值处理，不能按单一比例建模。
5. **高 LLTV 市场的清算激励不足**：Morpho LLTV=86% 时 LIF 仅 1.0438；若 DEX 冲击 3% 加 MEV 贿赂，$\Pi_{\text{liq}}$ 可为负，清算停滞并积累坏账；孤立市场坏账由本市场存款人核销，不能假设协议全局兜底。
6. **把 MakerDAO Black Thursday 或 Merge 100% 利用率外推为所有事故同源**：Black Thursday 源于英式拍卖初始价与网络拥堵，Merge 是高波动/空投套利下的一次性冲击；不同机制需要不同压力参数，不能互相替代解释。
7. **忽略预言机错配与口径差异**：2026-03-10 Aave CAPO wstETH 事件中，合约汇率上限被错误配置使有效汇率低估 2.85%，直接导致 10,938 wstETH 被误清算；防通胀机制本身不能替代对市价脱锚与配置时间戳的校验。
8. **忽视 MEV/闪电贷清算的 Gas 与贿赂**：Lehar & Parlour 的样本中单笔清算向矿工支付 0.85 ETH、净利 0.45 ETH（约 \$878.76），且同一清算人当日另清算 42 笔；把毛奖励当净收益会高估清算激励与延迟。
9. **把钱包杠杆实证当精确分布**：Heimbach & Huang (2024) 的 1.4–1.9 区间是总体观测，未核实精确均值/分位数，且不等于 E-Mode 循环贷样本；不可据此写死精确杠杆阈值。
10. **忽略利率退还/重启与治理参数时变**：Aave 分档利率与 Morpho 目标利率均由治理或市场设置；重置模型参数或历史归档路径（`morpho-blue-irm`）时必须重新核对，不能假设参数永久不变。

---

## 缩写与术语对照

| 缩写 | 全称 | 中文 |
| :--- | :--- | :--- |
| IRM | Interest Rate Model | 利率模型 |
| LTV / LLTV | Loan-to-Value / Liquidation LTV | 抵押率 / 清算抵押率上限 |
| LT | Liquidation Threshold | 清算阈值 |
| HF | Health Factor | 健康因子 |
| LIF | Liquidation Incentive Factor | 清算激励因子 |
| CAPO | Correlated Asset Price Oracle | 相关资产价格预言机 |
| E-Mode | Efficiency Mode | 高效模式（同类相关抵押） |
| DEX | Decentralized Exchange | 去中心化交易所 |

---

## 关联卡片

- [链上交易基础设施防坑手册：授权钓鱼、稳定币脱锚/冻结、预言机、L2 排序器与跨链桥风险](onchain-wallet-stablecoin-oracle-and-bridge-risks.md)
- [MEV、PBS 与链上订单流保护](mev-pbs-and-orderflow-protection.md)
- [集中流动性 AMM、再平衡损失 LVR 与 JIT 流动性博弈](uniswap-v3-lvr-and-jit.md)
- [Gamma Scalping：RV vs IV 套利](../02-strategies/options-volatility/gamma-scalping.md)
