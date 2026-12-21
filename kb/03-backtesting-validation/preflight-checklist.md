---
id: bt-preflight-checklist
title: "回测上线前检查清单"
domain: 03-backtesting-validation
subdomain: validation
kind: checklist
markets: [multi-asset]
tags: [backtesting, validation, preflight-checklist, execution-realism, overfitting, risk-control]
evidence: practitioner
sources:
  - "López de Prado, M. (2018). Advances in Financial Machine Learning. Wiley."
  - "Bailey, D. H., Borwein, J. M., López de Prado, M., & Zhu, Q. J. (2014). Pseudo-Mathematics and Financial Charlatanism. Notices of the AMS."
  - "Carver, R. (2015). Systematic Trading. Harriman House."
updated: 2026-12-11
summary: "从经济假设、时点数据、撮合仿真、反过拟合审计到模拟盘护栏的五道硬门禁清单；凡未给出定量阈值与反证结果的策略，一律不得进入真金实盘。"
---

# 回测上线前检查清单

> **核心判断**：上线前检查清单不是走过场的打勾列表，而是一套**可证伪的定量否决闸门**；任何一项红线（前视泄露、成本失真、样本外重复偷看、无熔断护栏）不通过，都应直接拦在实盘之前。

## 五阶段硬门禁量化标准

在进入实盘或加大资金前，必须用可审计的定量指标而非主观感受核验以下门禁：

| 门禁阶段 | 核心检查维度 | 最低放行阈值（参考基线） | 一票否决红线 |
|---|---|---|---|
| **1. 假设与先验** | 经济机制与对手盘 | 书面记录盈利来源、对手盘是谁、失效体制 | 「纯靠网格搜索跑出来但说不清为什么赚」 |
| **2. 数据与 PIT** | 时点一致性与对齐 | 100% 复权、含退市/下架标的、事件按公布时间戳 | 用事后成分股、未对齐时区、盘后修订财报 |
| **3. 撮合与摩擦** | 费用、滑点、借贷 | 拆开 Maker/Taker 费率、含资金费/融券费与冲击成本 | 收盘价信号收盘价成交、零滑点、触价即成交限价单 |
| **4. 统计与稳健** | 显著性与参数高原 | 扣费净夏普达标、多重检验后 $t \ge 3$ 或 $\text{DSR} > 0.95$ | 成本翻倍转负、仅单点参数有效、Top-3 交易占利润 $>60\%$ |
| **5. 实盘护栏** | 仓位、熔断与对账 | 预设日损/最大回撤停机线、单笔名义上限、自动对账 | 无硬止损/无断网保护、模拟盘与回测偏差未查明 |

核心成本敏感度与样本年限校验公式：

$$\text{SR}_{\text{net}}(k) = \frac{\mu_{\text{gross}} - k \cdot \text{Turnover} \cdot c_{\text{rt}}}{\sigma_{\text{ann}}}, \qquad Y_{\min} \approx \left(\frac{t_{\text{req}}}{\text{SR}_{\text{net}}(1)}\right)^2$$

强制要求在摩擦倍数 $k = 2.0$（手续费 + 滑点翻倍）下 $\text{SR}_{\text{net}}(2)$ 仍显著为正（如 $\ge 0.5$），且回测样本年数 $Y$ 满足多重检验所需的有效统计检验力。

## 逐项实操检查清单

### 一、经济假设与研究预注册（Pre-registration）
- [ ] **事前研究预注册（Pre-registration）**：在运行第一行回测代码、看到任何曲线**之前**，已书面冻结交易假设、标的池、成本口径与硬性淘汰标准（Pass/Fail 阈值），杜绝事后不断移动球门柱
- [ ] 能清晰说明交易对手是谁，以及对方为何愿意长期支付这份风险溢价或流动性补贴
- [ ] 所有超参数取整数/物理意义默认值，或仅在隔离训练折内选出并记录完整试错次数 $N$

### 二、数据质量与时点一致性（PIT）
- [ ] 股票已做前/后复权（拆股、分红），期货已采用无跳空连续合约拼接并校验换月成本
- [ ] 选标池为历史时点集合（包含已退市股票或已下架合约），若缺失则明确量化幸存者偏差上界
- [ ] 财报、宏观、链上标签与新闻数据严格按**首次公开可得时间戳**对齐，无事后回填修订
- [ ] 已抽检原始 K 线与 Tick 数据：无负价、异常刺针、停盘缺口及跨交易所时区错位

### 三、交易仿真与执行真实度
- [ ] 所有特征与标准化参数仅使用历史滚动/扩展窗口（严格零未来统计量）
- [ ] 信号生成与成交之间强制存在至少 1 根 K 线或真实 API/撮合延迟（拒绝同 Bar 收盘价成交）
- [ ] 回测引擎显式拆开 `maker_fee` 与 `taker_fee`，并计入买卖价差、市场冲击与资金费率/融券费
- [ ] 限价单仅在行情**严格穿越**限价且考虑队列成交率时才计成交，绝不按「触及即全额成交」仿真
- [ ] 单笔目标仓位相对标的日均成交量（ADV）与盘口深度可承载（通常单笔吃单 $< 1\%\text{--}2\%$ 瞬时深度）

### 四、统计验证与反过拟合审计
- [ ] 并排报告**毛收益、扣费净收益、年化换手率、平均单笔净盈亏（bps）** 与最大水下时长
- [ ] 保留至少 20%–30% 最新历史作为**只看一次**的未触碰样本外（Holdout），且未在其上微调参数
- [ ] 跨子时段、跨牛熊/高低波动体制与相邻参数邻域均表现稳健（参数高原而非针尖峰）
- [ ] 已剔除单笔/单月极端利润（ex-TopK 检验）并回归基准 Beta，确认不是隐性多头/小盘/高波暴露
- [ ] 已做负对照测试：除随机打乱/合成白噪声数据外，已通过**反向信号测试（Flip Test）**（去漂移口径）与**随机入场对照（Random Entry Test）**，确认利润来自入场信号而非市场漂移或退出结构（见 [蒙特卡洛与置换检验](monte-carlo-and-permutation-tests.md)）

### 五、模拟盘与真金上线护栏
- [ ] 已先跑足模拟盘或极小实盘（Shadow / Canary）并完成**逐笔成交与滑点对账（Implementation Shortfall）**
- [ ] 已配置硬性风控与仓位规则：分数凯利/波动率目标、单日最大亏损停机、最大回撤降仓与策略失效退役条件
- [ ] 若自动化程序/代理可触达交易所或券商接口，已启用只读隔离、单笔/日频限额、白名单与异常急停开关（见 [自动化交易安全护栏](../08-agent-workflows/agent-trading-safety-guardrails.md)）

## 失效方式与反面证据

1. **「形式主义打勾」替代实证核对**：团队在文档里把「已含滑点」打上勾，实际只填了固定 $1\text{ bps}$ 滑点，却交易盘口深度不足 $5{,}000$ 美元的山寨币，实盘平均滑点高达 $18\text{ bps}$，上线两周即穿仓。
2. **用单次通过遮蔽多轮迭代消耗**：虽然最后一次回测看起来满足所有清单项，但前面已针对同一段样本外修改了 40 次特征和止损规则，样本外早已泄密，所有统计 $p$ 值彻底失效。
3. **忽视执行链路与回测引擎的语义漂移**：回测按整点 K 线收盘计算信号、开盘成交，实盘却因数据拉取延迟、WS 断线重连或资金费率结算瞬间盘口抽离，导致每笔成交价格持续劣于回测 $3\text{--}8\text{ bps}$。

## 关联卡片

- [12 大回测经典陷阱](twelve-backtest-pitfalls.md)
- [回测引擎真实度 6 大失真陷阱](backtest-engine-realism-pitfalls.md)
- [6 层反过拟合统计审计框架](overfitting-six-layer-audit.md)
- [时点数据与公司行为处理](point-in-time-and-corporate-actions.md)
- [实盘与回测差异排查方法论](live-backtest-discrepancy-debugging.md)
- [自动化交易安全护栏](../08-agent-workflows/agent-trading-safety-guardrails.md)
- [凯利公式与仓位管理](../05-risk-portfolio/kelly-criterion.md)
- [策略四阶段孵化、序贯衰减检验（SPRT/CUSUM）与人工干预双账本](../06-research-systems/strategy-incubation-sequential-decay-and-override-accounting.md)
