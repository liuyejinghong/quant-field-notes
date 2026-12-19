---
id: exec-multi-leg-legging-risk-triangular-and-cfmm-routing-arbitrage
title: "多腿非原子套利断腿风险、三角闭环与 CFMM 凸优化路由"
domain: 04-execution-microstructure
subdomain: arbitrage-execution
kind: concept
markets: [crypto-spot, crypto-perp, fx, defi]
tags: [legging-risk, triangular-arbitrage, cfmm, convex-optimization, gas-fees, mev, execution-risk]
evidence: peer-reviewed
sources:
  - "Kozhan, R. & Tham, W. W. (2012), Execution Risk in High-Frequency Arbitrage, Management Science, 58(11), 2131-2149"
  - "Makarov, I. & Schoar, A. (2020), Trading and arbitrage in cryptocurrency markets, Journal of Financial Economics, 135(2), 293-319"
  - "Angeris, G., Evans, A., Chitra, T. & Boyd, S. (2022), Optimal Routing for Constant Function Market Makers, arXiv:2204.05238"
  - "Diamandis, T., Resnick, M., Chitra, T. & Angeris, G. (2023), An Efficient Algorithm for Optimal Routing Through Constant Function Market Makers, Financial Cryptography 2023, arXiv:2302.04938"
  - "Escudero, C., Lara, F. & Sama, M. (2026), Optimal Routing across Constant Function Market Makers with Gas Fees, arXiv:2603.02844"
updated: 2026-12-19
summary: "非原子多腿套利的生死是先打薄腿控断腿、按买卖方向与费率闭环判三角、并用凸优化处理 CFMM 滑点与固定 Gas；忽视拥挤竞赛与链上 MEV 分润会吞掉毛利。"
---

# 多腿非原子套利断腿风险、三角闭环与 CFMM 凸优化路由

> **核心判断**：多腿套利的名义毛利从不是无风险收益。**非原子执行**暴露断腿风险，**三角闭环**必须按买腿付费、卖腿扣费的真实方向判不等式，**链上 CFMM 多跳**必须从 Bellman-Ford 常数汇率升级为含滑点与固定 Gas 的凸优化；拥挤竞赛、手续费与 MEV 分润决定净期望是否为负。

## 1. 两腿断腿风险与打腿顺序

设名义利差（扣显性费率前）为 $G_0>0$，先发腿成交概率为 $p_A$，确认后对冲腿成交概率为 $p_B$，两腿确认之间的暴露窗口为 $\tau$，失手后的追单或反向平仓损失为
$$L_{\text{unhedged},B}(\tau)\approx s_B+\kappa\sigma\sqrt{\tau}+\text{Impact}_{\text{chase}}$$
其中 $s_B$ 为对冲腿盘口点差成本，中间项为窗口 $\tau$ 内价格波动导致的期望逆向漂移损失，末项为追单冲击；该 $L_{\text{unhedged},B}(\tau)$ 已包含先发腿沉没手续费 $f_A$（等价于在失败分支显式写为 $-(f_A+L_{\text{unhedged},B}^{\text{ex-fee}}(\tau))$）。先打 A 后对冲 B 的期望净收益为
$$\mathbb{E}[\Pi_{A\to B}]=p_A\Big[p_B(G_0-f_A-f_B)-(1-p_B)L_{\text{unhedged},B}(\tau)\Big]$$
数值校验：取 $G_0=10$、$f_A=f_B=1$、$p_A=0.9$、$p_B=0.95$、$L_{\text{unhedged},B}=20$，得
$$\mathbb{E}[\Pi_{A\to B}]=0.9\big[0.95\times8-0.05\times20\big]=0.9(7.6-1)=5.94$$
反向先打厚腿、再追薄腿时，厚腿成交概率高，但薄腿失手概率与追单损失都更大：取先发腿概率 $0.95$、薄腿成交概率 $p_A=0.9$、追单损失 $L_{\text{unhedged},A}=30$，得 $0.95[0.9\times8-0.1\times30]=3.99$；一旦薄腿失手损失升到 $80$，期望变为 $0.95[7.2-8]=-0.76$ 转负。其盈亏平衡条件为 $L_{\text{unhedged},A}\le p_A(G_0-f_A-f_B)/(1-p_A)=72$。因此黄金法则是**先打薄腿**（用 IOC/FOK 试探，未成交则零敞口退出），确认成交后再打厚腿；并发双发只在两腿成交确定性都高且跨场所延迟极长时使用，并配硬超时强平裸露腿。Kozhan & Tham (2012) 对高频外汇三角套利的研究表明，多个套利者同时争抢同一短暂偏离会带来先到者赢家通吃与部分腿成交的显著执行风险；同链单笔原子交易内部不存在非原子断腿，但跨链与 CEX-DEX 跨腿仍受同一规律支配。

## 2. 三角套利闭环与费率方向纠偏

对三货币对 $(A/B,\ B/C,\ A/C)$，执行**买 $A/B$、买 $B/C$、卖 $A/C$**：从 1 单位 $C$ 出发，买 $B$ 时按卖价并支付 $(1+f)$ 倍费用，用 $B$ 买 $A$ 再付一次 $(1+f)$，最后卖 $A$ 换回 $C$ 时按买价并扣除 $(1-f)$ 倍费用。闭环后的 $C$ 倍数为
$$M_{\text{tri}}=\frac{P^{\text{bid}}_{A/C}(1-f)}{P^{\text{ask}}_{A/B}(1+f)\,P^{\text{ask}}_{B/C}(1+f)}$$
无套利条件为 $M_{\text{tri}}\le1$，等价改写为
$$\frac{P^{\text{bid}}_{A/C}(1-f)}{P^{\text{ask}}_{A/B}(1+f)\,P^{\text{ask}}_{B/C}(1+f)}\le1 \quad\Longleftrightarrow\quad P^{\text{ask}}_{A/B}P^{\text{ask}}_{B/C}\frac{1}{P^{\text{bid}}_{A/C}}\frac{(1+f)^2}{1-f}\ge1$$
注意费率结构是两条买入腿各乘 $(1+f)$、一条卖出腿乘 $(1-f)$，不能含糊写成 $(1+f)^3$。数值校验：设 $P^{\text{ask}}_{A/B}P^{\text{ask}}_{B/C}=1.000$、$P^{\text{bid}}_{A/C}=1.002$，毛闭环倍数 $R_{\text{gross}}=1.002$；取 $f=0.001$（单腿 10 bps），净闭环倍数 $M_{\text{tri}}=1.002\times0.999/1.001^2\approx0.998999<1$，判无利可图。盈利条件 $R_{\text{gross}}>(1+f)^2/(1-f)$ 在 20 bps 毛差（$R_{\text{gross}}=1.002$）下要求单腿费率 $f<0.000666$（约 6.66 bps）；三腿各 10 bps（合计约 30 bps）已吞掉 20 bps 毛差。加密跨所价差的现实约束还来自 Makarov & Schoar (2020) 记录的资本管制与跨市场套利资本流动摩擦；其 2017–2018 年跨所巨幅偏离不能外推到 2024–2026 年主流 USDT 永续所之间的基点级价差。

## 3. CFMM 多跳路由：从负环检测到凸优化与 Gas

对第 $i$ 个 CFMM 池，状态储备为 $\mathbf R_i$，交易输入/输出量为 $\Delta_i^{\text{in}},\Delta_i^{\text{out}}$，交易函数 $\varphi_i$、有效输入系数 $\gamma_i\in(0,1]$ 与不变量 $k_i$ 满足
$$\varphi_i\big(\mathbf R_i+\gamma_i\Delta_i^{\text{in}}-\Delta_i^{\text{out}}\big)\ge k_i$$
在恒定乘积池 $xy=k$ 中，单次交易的边际汇率随输入量递减（交易函数凹性）：取 $x=y=1{,}000$，先以 $\Delta x=100$ 换得 $\Delta y=1{,}000-1{,}000{,}000/1{,}100\approx90.91$；紧接再投入 $\Delta x=100$ 只能换得 $909.09-1{,}000{,}000/1{,}200\approx75.76$，边际汇率明显恶化。因此把各池汇率取对数后用 Bellman-Ford 找负环，只能识别**无穷小交易量**下的套利方向，完全忽略曲线滑点与多路径分流的最优配比。Angeris, Evans, Chitra & Boyd (2022) 利用交易函数凹性把多池最优路由写成凸优化问题，并已指出固定单笔成本导致混合整数凸规划、给出凸启发式；Diamandis, Resnick, Chitra & Angeris (2023) 进一步给出高效算法；Escudero, Lara & Sama (2026) 的增量是不要求全局凸性的 KKT 条件、松弛误差界与**无交易条件**，并引入固定链上 Gas 的 0-1 激活变量 $z_i\in\{0,1\}$，形成混合整数规划。数值边界：若某小额套利剩余为 `$0.40` 而该跳固定 Gas 成本为 `$2.00`，则激活变量取 $z_i=0$，该路径不交易。同链单笔原子交易可把多腿打包，但公共内存池仍存在 MEV 抢跑与 PBS Builder 分润，不能用凸优化的毛剩余直接外推净利。

## 4. 失效方式与常见陷阱

- **先打厚腿再追薄腿**：薄腿被竞争者抢光或撤单后，厚腿瞬间变成裸仓，单次断腿亏损可抹平数十次微薄毛利；未对冲敞口必须有硬时间熔断。
- **把三角闭环写成统一 $(1+f)^3$**：忽略两条买入腿加费与一条卖出腿扣费的方向差异，会错判盈亏平衡费率。
- **多跳路由忽略曲线滑点与固定 Gas**：Bellman-Ford 负环在 AMM 上只对无穷小量成立；忽略 Gas 激活变量会把负剩余的小额套利当机会。
- **忽略链上 MEV/PBS 分润与共享内存池暴露**：凸路由模型假设单笔原子交易内池状态静止，不含抢跑、三明治与 Builder 抽成；实际净利须扣减这些外部性。
- **历史样本与市场结构外推**：Kozhan & Tham (2012) 的外汇三角执行风险与现代加密场所结构不同；Makarov & Schoar (2020) 的 2017–2018 大价差不是今天主流 USDT 永续所间可持续套利；Angeris, Evans, Chitra & Boyd (2022)、Diamandis et al. (2023) 与 Escudero et al. (2026) 的路由结论不含交易间池状态被优先打包者改变的博弈。
- **把同链原子当绝对无风险**：同链单笔原子交易无断腿风险，但合约调用失败、滑点上限与 Gas 竞争仍可吞噬预期毛利；跨链与 CEX-DEX 必须按非原子多腿处理。

## 关联卡片

- [跨场所 Lead-Lag 套利：CEX-DEX 延迟、毒流反制与容量边界](../02-strategies/market-microstructure/cross-venue-lead-lag-arbitrage.md)
- [Uniswap v3 LVR、区间做市与 JIT 流动性](uniswap-v3-lvr-and-jit.md)
- [MEV、PBS 与 DEX-CEX 套利机制](mev-pbs-and-orderflow-protection.md)
- [跨场所智能订单路由（SOR）：费率修正合并簿、延迟均衡化与抵押品影子成本路由](multi-venue-sor-latency-equalization-and-collateral-routing.md)
- [延迟套利竞赛与市场设计：CLOB 结构性租金、租金测度与市场设计响应谱](latency-arbitrage-races-and-market-design.md)
