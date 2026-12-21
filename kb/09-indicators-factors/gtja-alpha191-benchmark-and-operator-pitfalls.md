---
id: ind-gtja-alpha191-benchmark-and-operator-pitfalls
title: "GTJA Alpha191 短周期因子基准、算子口径陷阱与跨库复现边界"
domain: 09-indicators-factors
subdomain: alpha-factors
kind: indicator
markets: [equities, china-a]
tags: [gtja191, alpha191, formulaic-alpha, short-period, operators, sma, wma, decay-linear, sumac, operator-audit, cross-library]
evidence: practitioner
sources:
  - "国泰君安证券金融工程团队 (2017-06-15), 《基于短周期价量特征的多因子选股体系——数量化专题之九十三》, PDF 来源 guorn.com（SHA-256 863f62c2e23bd87ddb42b8338c8fe2b0276d94260ac985e1a0edfff318693c6c；不重分发原文 PDF）"
  - "nori735/qweave（MIT，17 stars，pushed 2026-10-13）源码与文档审计：docs/gtja_alpha191_sources.md、docs/gtja_alpha191.md、crates/qweave-core/src/alpha_eval.rs（L404–425, L1321–1323, L1465–1475, L1553–1570）、crates/qweave-factors/src/gtja_alpha191.rs（L2029–2038, L2269–2278）"
  - "DolphinDB 文档中心《国泰君安 191 Alpha 因子库》(2.00.16)"
updated: "2026-12-19"
summary: "GTJA Alpha191 是 2017-06-15 发布的 A 股短周期价量因子基准；复现失真首先来自 SMA、WMA、DECAYLINEAR 与 SUMAC 的算子口径差异而非因子衰减，跨库必须逐项数值对拍并重做成本口径。"
---

# GTJA Alpha191 短周期因子基准、算子口径陷阱与跨库复现边界

> **核心判断**：GTJA Alpha191 的可用性取决于先固定**算子语义与数据口径**，再谈因子衰减。`SMA` 递归平滑、`WMA` 的 $0.9^i$、`DECAYLINEAR` 权重方向与归一化、`SUMAC` 的歧义、停牌/复权/指数补日五处任何一处没对拍，回测差异都无法区分是算子写错还是因子失效。

## 1. 基准结构与研报定位

- **来源与规模**：原始研报为国泰君安证券金融工程团队 2017-06-15 发布的《基于短周期价量特征的多因子选股体系——数量化专题之九十三》。PDF 首页摘要称构建并运用将近 200 个短周期阿尔法因子，因子数据来自个股日频价格与成交量。
- **公式定位**：表 6（PDF 第 11–17 页）逐项列出 Alpha1–Alpha191，附录（第 31 页）定义 `RANK`、`TSRANK`、`SMA`、`WMA`、`REGBETA` 等算子。按页码分布为：第 11 页 Alpha1–35、第 12 页 Alpha36–58、第 13 页 Alpha59–91、第 14 页 Alpha92–124、第 15 页 Alpha125–151、第 16 页 Alpha152–180、第 17 页 Alpha181–191。
- **输入字段**：基础字段为个股日频 `open`、`close`、`high`、`low`、`volume`、`vwap`；原研报把 `AMOUNT` 列为输入字段，文档同时给出派生字段 `returns = close / delay(close, 1) - 1` 与 `amount = volume * vwap`（`volume × vwap` 是实现约定，DolphinDB 对 Alpha70、Alpha95、Alpha132、Alpha144 采用此换算；股与手单位相差 100 倍，跨源须核对成交量单位）。部分因子额外依赖：
  - `index_open`、`index_close`：用于 Alpha75、Alpha149、Alpha181、Alpha182；
  - `MKT`、`SMB`、`HML`：用于 Alpha30 的三因子残差回归；DolphinDB 文档把 Alpha30 的输入列作 `index_close`，而 `qweave` 实现使用 `mkt/smb/hml` 三因子；
  - `SELF`：只在 Alpha143 出现，表示该因子前一日的递归结果。
- **代表项**（用于理解复杂度跨度）：

```text
Alpha1   = -CORR(RANK(DELTA(LOG(VOLUME), 1)),
                 RANK((CLOSE - OPEN) / OPEN), 6)
Alpha30  = WMA(REGRESI(CLOSE / DELAY(CLOSE, 1) - 1,
                       MKT, SMB, HML, 60)^2, 20)
Alpha143 = CLOSE >= DELAY(CLOSE, 1)
           ? (CLOSE - DELAY(CLOSE, 1)) / DELAY(CLOSE, 1) * SELF
           : SELF
Alpha191 = CORR(MEAN(VOLUME, 20), LOW, 5) + (HIGH + LOW) / 2 - CLOSE
```

Alpha143 带逐日递归状态，不能按普通截面表达式一遍算完；其初值需在实现里显式约定并写测试。Alpha30 依赖 Fama–French 三因子输入，Alpha75/149/181/182 依赖指数序列，缺字段时不得静默用个股价格代替指数。

## 2. 算子审计表与冲突口径

| 算子 | 原研报/文档口径 | 开源实现观测 | 冲突点与对拍准则 |
| :--- | :--- | :--- | :--- |
| `SMA(A, n, m)` | 附录印为 $Y_{i+1}=(A\cdot m+Y_i\cdot(n-m))/n$（$A$ 未标下标），转写为 $Y_t=(mA_t+(n-m)Y_{t-1})/n$ 且 $t/t-1$ 为 `qweave` 与 DolphinDB 约定，等价于 $\alpha=m/n$ | qweave `alpha_eval.rs` L404–425 用 `alpha = weight / days`；`days==0` 或 `weight > days` 返回全 NaN；首个有限值直接作为初始状态，非有限值将状态重置为 NaN | DolphinDB 文档原文写“平滑系数参数 alpha=n/m”，而 qweave 的对照文档称 DolphinDB 平滑参数取 `m/n`。两处文档表述相反，不能假定哪一处是笔误，必须代入同一组数对拍；同时注意简单均线与递归平滑在预热期后就已不同 |
| `WMA(A, n)` | 原研报以 $0.9^i$ 加权，$i$ 为样本距当前时点的间隔 | qweave 将 GTJA 口径单独命名为 `gtja_wma`；公开 `wma` 是标准线性权重 | 不能把 `WMA` 当标准线性加权移动平均；对拍项包括是否除以 $\sum_{i=0}^{n-1}0.9^i$ 归一化（`qweave` 的 `gtja_wma` 做了归一化）；调用公开 `wma` 前先确认权重是 $0.9^i$ 还是线性序列 |
| `DECAYLINEAR(A, d)` | 过去 $d$ 日按 $d, d-1, \ldots, 1$ 线性加权并归一化 | qweave `alpha_eval.rs` L1465–1475 对窗口内最旧到最新依次赋权 `(idx+1)` 并除以 $n(n+1)/2$ | 权重必须按时间方向递增（最新权重最大）且归一化到和为 1；方向反了会把反转因子变趋势因子，不归一化会让不同窗口长度不可比 |
| `SUMAC(A, n)` | 原研报定义含糊；DolphinDB 文档说明原定义为前 $n$ 项累计和，实际实现等价于 `SUM(A, n)` | qweave 的 `gtja_alpha191.rs` 在 Alpha165（L2029–2038）与 Alpha183（L2269–2278）使用 `ts_sum`，全文件无 `sumac` 标识符 | 必须确认是滚动固定窗口和还是扩展累计和，以及窗口内 NaN 是否要求全满；按因子逐个对拍，不可凭算子名统一替换 |
| `RANK / TSRANK` | `RANK` 为当日横截面升序排名；`TSRANK(A, n)` 为当前值在过去 $n$ 日的排名；DolphinDB 文档称返回百分比排名 | qweave `alpha_eval.rs` L1553–1570 的 `rank_pairs` 对并列值取平均秩，百分比为 `((start+1+end)/2)/count`，NaN 跳过；注释说明时序秩映射到 `(0, 1]` | 原研报把 `RANK` 定义为升序序数，DolphinDB 与 `qweave` 返回百分比秩，在 `+ 1` 等带常数表达式（如 Alpha47/50）中会直接显形；并列秩、分母取当日有效样本数还是窗口长度、NaN 是否剔除也必须一致，不能仅凭算子同名判断结果相同 |
| `ts_sum` 窗口 | 标准滚动求和 | qweave `alpha_eval.rs` L1321–1323 走 `ts_rolling_value`，采用满窗口非 NaN 规则（测试 L2032） | 窗内任一 NaN 时是跳过、前值填充还是输出 NaN，会直接改变停牌与次新股样本的因子值；跨库必须用含 NaN 的合成面板对拍 |

### `SMA` 递归与简单均线的数值差异

递推定义为：

$$
Y_t=\frac{m A_t+(n-m)Y_{t-1}}{n}=\alpha A_t+(1-\alpha)Y_{t-1},\qquad \alpha=\frac{m}{n}
$$

取 $n=5, m=2, \alpha=0.4$，序列 $A=[10,12,14,16,18]$，首值初始化为 $Y_0=A_0=10$：递归结果依次为 $10, 10.8, 12.08, 13.648, 15.3888$，第 5 期简单均值为 $(10+12+14+16+18)/5=14$，两者相差 $1.3888$。这个差异不会被“预热期忽略”掉，任何用简单均线替代 `SMA` 的复现都会系统性错位。若把 DolphinDB 文档字面的 $\alpha=n/m=2.5$ 直接代回同一递推式，$1-\alpha=-1.5$，递推不再稳定，反而说明文档字符串必须经数值对拍后才能作为实现依据。

### `DECAYLINEAR` 权重归一化

窗口长度为 $d$ 时，最旧到最新权重为 $1,2,\ldots,d$，归一化分母为：

$$
\sum_{i=1}^{d} i=\frac{d(d+1)}{2}
$$

取 $d=3$、窗口值 $[1,2,3]$，权重 $[1/6,2/6,3/6]$ 之和为 1，因子值为 $(1+4+9)/6=14/6$。若未除以 6，输出变为 14：单一固定窗口 $d$ 下未归一化仅乘以正常数 $d(d+1)/2$，不改变单因子截面秩；但在混合不同窗口或与其他项直接相加减时会改变权重与排序。

## 3. 高风险公式与转录歧义

- **拼写与指代笔误**：原研报将 `COVARIANCE` 拼作 `COVIANCE`；附录把 `LOWDAY` 也写成“最大值”，应按公式语义和参考实现解释为最小值。转录时直接照抄字面含义会得到反向因子。
- **上下文与条件算子**：Alpha143 使用条件表达式和 `SELF` 递归状态；这类因子无法用纯向量化表达式表示，需要逐资产顺序更新状态，并显式定义边界与初值。原研报条件为 `>=`：平盘日（`CLOSE == DELAY(CLOSE, 1)`）进入真分支，收益率增量为 0，递归状态 `SELF` 被乘以 0 清零且不可恢复；`qweave` 使用严格 `gt(...)` 实现，平盘日走假分支保留 `SELF`，两者在连续平盘后会给出不同结果。
- **括号、优先级与换行**：PDF 文本抽取容易丢失括号、全角标点或换行，公式在 `+ - * /` 混合处必须同时对照表 6 原页与 DolphinDB 对应函数，不能只看文本化片段。
- **额外字段与回归**：Alpha30 在 DolphinDB 文档中列 `index_close` 而 `qweave` 使用 `mkt/smb/hml` 三因子做残差回归，Alpha75/149/181/182 依赖指数开收盘价；指数与个股交易日不对齐时补日规则会直接改变窗口结果。
- **动态筛选与递归状态**：涉及条件计数、条件求和、窗口极值时间距离的因子，对停牌 NaN、复牌首日与窗口预热期的处理高度敏感。

## 4. A 股数据口径与复现验证清单

- [ ] **输入口径由调用方统一**：qweave 文档明确不自动决定复权、停牌填充或指数补日；价格是否复权、成交量单位、指数序列与个股交易日对齐规则必须在数据层显式声明并记录版本。
- [ ] **满窗口与 NaN 规则对拍**：用含停牌缺口、次新股上市初期缺口的合成面板验证 `ts_sum` 等算子是否输出 NaN 或跳过缺口。
- [ ] **可交易性掩码**：停牌、分板涨跌停与 T+1 不可成交样本必须在组合层屏蔽，不能靠算子输出 0 或前值填充混过去；分板阈值、集合竞价与法定费率见[A 股回测撮合真实度卡](../03-backtesting-validation/ashare-backtest-fill-realism-and-frictions.md)。
- [ ] **指数成分与行业时点**：基准对齐与行业中性化要使用历史时点表，不能用当前成分或 2021 版申万分类回填更早年份，见[A 股 PIT 慢变量与股票池状态表](../03-backtesting-validation/ashare-pit-slow-variables-industry-and-universe-pitfalls.md)。
- [ ] **许可证与再分发**：qweave 为 MIT；原研报 PDF 受版权约束，只登记来源、页码与校验值，不把 PDF 副本或整段公式库再分发。qweave 文档也声明其与国泰君安证券无关、不构成投资建议。
- [ ] **跨基准只作语法与结构对照**：WorldQuant Alpha101、Qlib Alpha158 与本卡的 GTJA191 是不同研报/不同算子命名的公式库。`SMA`、`WMA`、`DECAYLINEAR`、`rank` 不可跨库直接映射，应各自固定算子实现后再比较，见[WorldQuant Alpha101 卡](worldquant-101-alphas.md)与[Alpha158 表达式引擎卡](alpha158-and-expression-engines.md)。

### 跨库复现边界对照

| 维度 | GTJA Alpha191 | 跨库迁移准则 |
| :--- | :--- | :--- |
| 发布与数据 | 2017-06-15 研报，个股日频量价、`vwap`，部分因子需指数与三因子输入 | 先确认输入字段齐全，尤其是 `index_open/index_close` 与 `MKT/SMB/HML` |
| 算子口径 | `SMA` 递归、GTJA 专属 $0.9^i$ 的 `WMA`、`DECAYLINEAR` 归一化、`SUMAC` 含糊 | 每个算子建立独立单元测试与参考数值，不做同名映射 |
| 数据清洗 | 复权、停牌、指数补日由调用方决定 | 固定一套数据口径并保存快照，回测与实盘同口径 |
| 换手与成本 | 短周期价量因子天然高换手 | 成本口径必须含印花税、分板涨跌停与冲击，不能只看 IC |

## 5. 失效边界与 2017 年作者回测口径

- **2017 年作者回测不是实盘预期**：作者自述为扣除所有交易成本后的历史回测口径，策略区间为 2012 年 1 月至 2017 年 4 月，相对中证 500 指数年化超额收益率 50.2%、最大回撤 5.9%、信息比率 4.67；原摘要未区分 5.9% 系净值或超额最大回撤，本卡按原摘要口径转述；成本敏感性分析称可容纳极限交易成本接近双边 1%。这些是历史作者口径，早于后续拥挤与交易制度变化，不得当作今天可直接复制的实盘净超额。
- **来源未提供同行评审的全样本衰减表**：截至 2026-12-19 公开可检索的一手来源未包含 2017–2026 全样本、统一口径的跨库 IC 衰减曲线或跨库相关性数值，本卡不引用任何跨库相关性阈值或衰减率数字。
- **算子漂移被误读为因子衰减**：两套实现只有 `SMA` 或 `DECAYLINEAR` 不同，就足以让同一因子的 IC 明显偏离；未完成算子对拍前不得得出“GTJA191 已失效”的结论。
- **样本与规则漂移**：停牌制度、涨跌停分板阈值、退市与指数调样规则在 2017 年后有变化；回测必须按历史时点状态表构建股票池，见[时点数据与公司行为卡](../03-backtesting-validation/point-in-time-and-corporate-actions.md)。
- **2024 年资金与做空制度断档**：涉及北向资金、两融与融券因子的历史拼接问题见[A 股北向与两融因子制度断档卡](ashare-northbound-margin-factors-and-2024-regime-breaks.md)；这些制度变化不会因为公式语法未变而不影响因子表现。
- **未核验项**：qweave README 中的性能加速数字与合成数据测试不能替代真实行情精度验证；DolphinDB 与 qweave 的实际运行差异未做全量 191 因子逐项实测，迁移前必须自行对拍。

## 关联卡片

- [WorldQuant Alpha101 公式化因子体系、算子排雷与衰减规律](worldquant-101-alphas.md)
- [Qlib Alpha158/360 与 KunQuant 表达式因子体系](alpha158-and-expression-engines.md)
- [公式化因子自动挖掘（GP / RL / LLM）：搜索空间、奖励设计与多重检验陷阱](formulaic-alpha-mining-gp-rl-pitfalls.md)
- [2023–2025 协同式 RL、动态组合与人机交互 Alpha 挖掘谱系](synergistic-rl-alpha-mining-alphagen-alphaqcm-alphagpt.md)
- [A 股北向资金与两融因子的 2024 披露断档、做空约束八步收紧与因子退役](ashare-northbound-margin-factors-and-2024-regime-breaks.md)
- [A 股 PIT 慢变量与股票池状态表：申万 2021 切换、法定披露期限、指数调样与 PE 负值](../03-backtesting-validation/ashare-pit-slow-variables-industry-and-universe-pitfalls.md)
- [A 股回测撮合真实度：T+1、分板涨跌停、集合竞价不可撤、填充 K 线与法定费率](../03-backtesting-validation/ashare-backtest-fill-realism-and-frictions.md)
- [因子预处理、再标准化与中性化流水线：Qlib / AlphaLens 实现对照与顺序陷阱](factor-preprocessing-neutralization-and-composite-pipeline.md)
- [GitHub 量化交易高含金量开源生态全景与选型指南](../06-research-systems/open-source-quant-projects-landscape.md)
