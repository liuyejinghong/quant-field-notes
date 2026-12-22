---
id: risk-occ-stans-discount-curve-and-option-margin
title: "OCC STANS 折现曲线修正：SPX 盒式利率、深度实值期权定价与清算保证金"
domain: 05-risk-portfolio
subdomain: clearing-margin
kind: concept
markets: [options]
tags: [occ, stans, discount-curve, box-spread, options-clearing, margin, sofr, deep-itm, put-call-parity]
evidence: practitioner
sources:
  - "SEC Release No. 34-106030; File No. SR-OCC-2026-005 (2026-08-03): Order Approving Proposed Rule Change by The Options Clearing Corporation to Amend its System for Theoretical Analysis and Numerical Simulation Methodology Description to Incorporate Options Implied Interest Rates as an Additional Source of Interest Rates Inputs for Constructing the Interest Rate Discount Curve Used in Options Pricing, https://www.sec.gov/files/rules/sro/occ/2026/34-106030.pdf（2026-12-22 读全文核验）"
  - "SEC Release No. 34-105712 (2026-06-17), 91 FR 37461 (2026-06-23), File No. SR-OCC-2026-005（Notice of Filing；经 34-106030 引用核验元数据）"
  - "OCC Rule Filing SR-OCC-2026-005, https://www.theocc.com/getContentAsset/ab9c91ca-f031-47e2-8422-c719c030906d/dfc3d011-8f63-43f6-9ed8-4b444333a1d0/sr_occ_2026_005.pdf（2026-12-22 直接访问被 Cloudflare 403，关键内容经 SEC 批准令 34-106030 核验）"
updated: 2026-12-22
summary: "OCC 2026-08-03 获批在 STANS 折现曲线中增补 SPX 盒式利率（实施待 CFTC 40.6 认证与 OCC 公告）：盒式利率通常高于 SOFR 约 20–40 bp，典型日总清算保证金约降 1.41 亿美元（0.27%）。"
---

# OCC STANS 折现曲线修正：SPX 盒式利率、深度实值期权定价与清算保证金

> **核心判断**：期权清算保证金的定价误差不一定来自波动率模型，而可能来自折现曲线。OCC 的 STANS 长期只用 SOFR 折现曲线；2026-08-03 SEC 批准 SR-OCC-2026-005，将 SPX 盒式利率（box rates）纳入折现曲线输入（实施须待该变更按 CFTC Regulation 40.6 被视为已认证，实施日由 OCC Information Memorandum 提前至少 2 周公告；至 2026-12-22 未核到实施公告），预计使深度实值、长久期期权标记价更贴近市场并小幅下调全市场总清算保证金。

## 1. STANS 与折现曲线的角色

- OCC 是全美上市期权的中央对手方（CCP），用自有风险系统 **STANS**（System for Theoretical Analysis and Numerical Simulation）通过大规模蒙特卡洛模拟计算每个清算会员的保证金要求。
- 在 STANS 定价模型中，折现曲线与股息、隐含波动率一起决定标的远期价格与期权估值，并进入隐含波动率平滑算法（服务于所有上市期权与 FLEX 期权）。
- **旧口径**：折现曲线只由 SOFR 基准利率构建（OCC 自 LIBOR 过渡后于 2021-10 转为 SOFR）。OCC 与其清算会员观察到，SOFR 折现曲线系统性低于期权市场隐含利率，深度实值（deep ITM）、长久期 SPX 期权的 OCC 日终标记价与市场价因此出现偏差；平值（ATM）与虚值（OTM）期权受影响较小，因为其中隐含借券成本的校准会吸收部分利率差异。
- **方法描述保密**：STANS 方法描述受保密约束；影响测算明细（Exhibit 3C）以保密方式提交 SEC、不公开，外部能核验的是 SEC 批准令与 OCC 公开申报。

## 2. 盒式价差与隐含利率

盒式价差（box spread）由同到期日、同两档执行价 $K_1 < K_2$ 的牛市看涨价差与熊市看跌价差组合而成，等价于一笔合成零息贷款：无论到期标的价格如何，到期价值恒为 $K_2 - K_1$。由看涨-看跌平价：

$$C(K_1) - P(K_1) - \big[C(K_2) - P(K_2)\big] = (K_2 - K_1)e^{-rT}$$

给定盒式中间价报价 $B_{K_1,K_2}(T)$，隐含利率为：

$$r = -\frac{1}{T}\ln\!\left(\frac{B_{K_1,K_2}(T)}{K_2 - K_1}\right)$$

- OCC 用 SPX 欧式期权的买卖中间价，再用专有回归从多执行价、多到期日提取盒式利率；取中间价而非直接使用买卖报价，理由是中间价更稳定、减少价差变动带来的噪音。
- 标准 SPX 期权最长约 5 年；对更长久期，OCC 以最长可用盒式利率到期处的「盒式利率 − SOFR」价差作为基准调整项，加到 SOFR 互换利率上，把曲线外推到约 50 年。
- OCC 在申报中披露：历史数据中盒式利率在各期限通常比 SOFR 高约 **20–40 bp**（短端离散度更大）。

**数值示意**：$K_1=4000$、$K_2=4100$、$T=1$ 年，盒式中间价 $B=97.5$，则 $r=-\ln(97.5/100)=2.531\%$；若假设同期 SOFR 为 2.13%，盒式利率高出约 40 bp（SOFR 2.13% 为示意假设值，非当日实际）。复算代码见 §4。

## 3. 规则修订内容与时间线

| 日期 | 事件 |
| :--- | :--- |
| 2026-06-05 | OCC 向 SEC 提交 SR-OCC-2026-005 |
| 2026-06-17 / 06-23 | SEC 发布 Notice（Release No. 34-105712；91 FR 37461）并公开征求意见，未收到公众意见 |
| 2026-08-03 | SEC 发布批准令（Release No. 34-106030） |
| 待定（全部必要监管批准后 ≤180 天） | 实施时间线：OCC 取得全部必要监管批准后不晚于 180 天内实施；须先待该变更按 CFTC Regulation 40.6 被视为已认证（自我认证，非 CFTC 批准令）；实施日由 OCC Information Memorandum 提前至少 2 周公告（2026-12-22 未定位到实施公告） |

- 在 STANS Methodology Description §3.2 原有三类折现曲线输入（现金利率如 SOFR、连续利率期货、利率互换）之外，**新增第四类输入**：由期权及其他衍生品市场报价隐含的短中期利率；按可用性使用标准 SPX 期权盒式利率。
- 修订同时清理 §3.2 的遗留表述（如把 "yield curve" 统一为 "discount curve"、删除 LIBOR 时代现金工具细节、期限写法一般化）。
- 批准令认定修订符合 Exchange Act §17A(b)(3)(F) 与 Rule 17ad-22(e)(6)(i) 关于风险导向保证金须与风险相称的要求。

## 4. 影响测算与边界

- **全市场影响**：OCC 给出的 2025-11 典型营业日单日影响测算为总清算保证金下降约 **1.41 亿美元**，相对约 **0.27%**（见批准令脚注引用；Exhibit 3C 为向 SEC 保密提交的明细）。
- **组合异质性**：OCC 明确说明，深度实值期权集中度更高的组合影响更显著；平值与虚值期权受影响较小。
- **只改折现曲线，不改全部保证金模型**：STANS 的蒙特卡洛情景、波动率平滑、风险因子与会员级保证金仍按原框架运行；不宜把 1.41 亿美元当作券商客户保证金（Reg T / 组合保证金 / House Margin）的变化。
- **不是策略信号**：盒式利率与 SOFR 的价差是市场融资成本与期权供需的反映，本身不提供可交易 Alpha；更实用的用途是校准合成远期、盒式套利与深度实值 LEAPS 的定价与融资成本。

```python
import math

K1, K2, T, B = 4000.0, 4100.0, 1.0, 97.5
r_box = -math.log(B / (K2 - K1)) / T
sofr = 0.0213
print(round(r_box * 100, 2), round((r_box - sofr) * 10000, 1))  # 2.53 40.2：盒式利率与 SOFR 价差约 40 bp
# 量级核对（反推，非官方披露）：1.41 亿美元 / 0.27% ≈ 522 亿美元
print(round(141 / 0.0027 / 100, 1))  # 522.2（亿美元）
```

## 5. 失效方式与反面证据

1. **把 OCC 清算保证金与客户保证金混为一谈**：STANS 面向清算会员；零售客户看到的是券商 Reg T、组合保证金或 House Margin，折现曲线修正不直接传导为散户购买力变化。
2. **假精确反推**：0.27% 是全市场汇总的相对变化，用它反推总保证金基数（约 522 亿美元）只是量级核对；批准令未披露分母，不应把反推值当官方数字。
3. **长期限盒式利率缺失或失真**：标准 SPX 期权仅约 5 年；更长端依赖 SOFR 互换利率加固定价差调整，若盒式利率与 SOFR 的价差期限结构变化，外推会偏离真实期权隐含利率。
4. **透明度与调参风险**：STANS 方法描述与盒式利率回归均属专有/保密信息，外部只能以公开 SPX 盒式报价近似，无法完全复现 OCC 折现曲线。
5. **把规则批准当交易机会**：批准令只是保证金定价对齐市场；影响随组合构成、到期结构与实值程度差异极大，不存在统一的「保证金套利」。

## 关联卡片

- [主经纪商（PB）融资与组合保证金架构：Reg T / OCC TIMS / CME SPAN 2、140% 再抵押红线与 Equity TRS](prime-brokerage-portfolio-margin-tims-span-rehypothecation-and-trs.md)
- [期权数学基础](../01-foundations/options-math.md)
- [SPX 0DTE 微结构：VIX1D 时钟、到期奇异性与做市商对冲流](../02-strategies/options-volatility/spx-0dte-microstructure-and-dealer-hedging-flows.md)
- [美股账户、结算、保证金与熔断制度实务：T+1、PDT 改革、LULD 与洗售陷阱](../04-execution-microstructure/us-equities-account-margin-settlement-and-luld-rules.md)
- [期权实盘清算与爆仓防坑：OCC 自动行权、除息提前指派、Pin Risk 与 AM/PM 结算](../04-execution-microstructure/options-exercise-assignment-pin-risk-and-settlement.md)
