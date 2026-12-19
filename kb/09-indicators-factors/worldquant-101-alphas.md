---
id: ind-worldquant-101-alphas
title: "WorldQuant Alpha101 公式化因子体系、算子排雷与衰减规律"
domain: 09-indicators-factors
subdomain: alpha-factors
kind: indicator
markets: [equities, crypto-perp, futures]
tags: [alpha101, formulaic-alpha, cross-sectional, operators, turnover, decay, operator-audit, cross-market]
evidence: peer-reviewed
sources:
  - "Kakushadze, Z. (2016), 101 Formulaic Alphas, Wilmott Magazine / arXiv:1601.00991"
  - "STHSF/alpha101 (MIT, ★190, 2019-06 停更) — 两阶段截面与时序 Alpha101 工程拆解（src/factor_util.py 算子审计）"
  - "yli188/WorldQuant_alpha101_code (★887, 2019-03 停更) — 最高星 Python 复现，仅作反面教材读码（101Alpha_code_1.py 算子审计）"
  - "Menooker/KunQuant (Apache-2.0) — 向量化 SIMD/GPU 表达式计算引擎"
  - "国泰君安证券金融工程团队 (2017-06-15)《基于短周期价量特征的多因子选股体系——数量化专题之九十三》与 microsoft/qlib Alpha158 基准（跨基准对照转引，页码与算子口径见 gtja-alpha191-benchmark-and-operator-pitfalls.md 与 alpha158-and-expression-engines.md）"
updated: "2026-12-19"
summary: "WorldQuant Alpha101 公式因子体系：Kakushadze 公开的 101 个短周期量价截面排序与时序算子 Alpha，含开源算子排雷表与跨市场高换手衰减边界。"
---

# WorldQuant Alpha101 公式化因子体系、算子排雷与衰减规律

> **核心判断**：Alpha101 的真正价值不在直接照搬其中某个公式去实盘，而在于它示范了“基础量价原语 + 时序/截面算子 + 行业中性化”的标准化因子语法与低相关性组合工程。

---

## 1. 算子体系与核心结构族

Alpha101 基于 5 类基础量价输入（`open`, `high`, `low`, `close`, `volume`, `vwap`, `returns`, `adv{d}`）与两类算子正交组合而成：

| 算子类别 | 代表算子 | 数学/工程语义 |
|---|---|---|
| **时序算子 (`ts_`)** | `ts_rank(x, d)`, `ts_argmax(x, d)`, `delta(x, d)`, `decay_linear(x, d)` | 刻画单标的在过去 $d$ 日窗口内的相对位置、极值时间差与线性衰减动量 |
| **截面算子** | `rank(x)`, `scale(x)`, `indneutralize(x, g)` | 剥离量纲并压缩极端值；`indneutralize` 对行业组 $g$ 做去均值 |
| **量价耦合** | `correlation(x, y, d)`, `covariance(x, y, d)` | 捕捉量价背离或共振（如 Alpha#6：`(-1 * correlation(open, volume, 10))`） |

从经济学直觉看，101 个因子中超过 70% 属于**短周期均值回归**（如 `close - vwap` 偏离修复）与**量价背离反转**（如高换手放量滞涨做空），平均持仓期仅 **0.6–6.4 天**。

---

## 2. 工程落地与两阶段计算范式

参考 `STHSF/alpha101` 与 `Menooker/KunQuant` 的生产实践，直接按单只标的双重循环计算会导致内存带宽瓶颈，标准工程做法分为两步：

1. **时序中间变量层**：按标的分组预先计算 `returns`、`vwap`、`adv20` 及各 `ts_*` 窗口统计量，利用算子融合（Operator Fusion）消除 `sum`/`avg`/`stddev` 的重复扫描。
2. **截面合成层**：在指定可交易股票池（排除停牌、ST 与涨跌停不可成交样本）上统一执行 `rank()` 与 `indneutralize()`，避免把流动性枯竭标的的极端排序污染组合权重。

```python
# 典型 Alpha101 风格短周期反转公式结构（以 Alpha#6 / Alpha#12 为例）
# Alpha#6: 量价开盘负相关（量升价跌或放量滞涨反转）
alpha_6 = -1.0 * ts_corr(open_px, volume, window=10)

# Alpha#12: 放量下跌做多、缩量下跌做空
alpha_12 = np.sign(delta(volume, 1)) * (-1.0 * delta(close_px, 1))

# 工程合成前必须做截面去极值（Winsorize）与行业中性化
alpha_clean = indneutralize(winsorize(rank(alpha_6) - 0.5, 0.025), sector)
```

### 开源 Alpha101 算子语义审计表

最高星的两份 Python 复现在算子语义上都偏离论文，且偏差方向一致：截面算子被实现成时序算子、归一化用全样本求和。复现或二开前必须逐项对照，否则“论文复现 IC 对不上”时根本分不清是因子衰减还是算子写错：

| 算子 | 论文语义 | `yli188/WorldQuant_alpha101_code`（★887） | `STHSF/alpha101`（★190，MIT） | 修复准则 |
| :--- | :--- | :--- | :--- | :--- |
| `rank(x)` | 当日**截面**百分位秩，取值 $[0, 1]$ | `Alphas` 由单只股票 Series 构造，`df.rank(pct=True)` 沿时间轴计算——退化为**时序百分位秩**，注释掉的 `axis=1` 才是面板版 | `df.rank(axis=1, pct=True)`，截面正确 | 永远按日期分组或 `axis=1`，用当日股票数校验分母 |
| `scale(x)` | 截面按绝对值之和归一，使每日 $\sum_i \lvert x_i \rvert = 1$ | `df / np.abs(df).sum()` 对单只股票**全样本**求和——未来数据进入历史归一化，量级随样本长度漂移 | `df.mul(k).div(np.abs(df).sum())`，`sum()` 默认 `axis=0`，按时间轴对每只股票求和——同样是时间轴泄露 | `axis=1` 逐日归一；对拍每日 $\sum_i \lvert x_i \rvert$ |
| `decay_linear(x, d)` | 线性加权 $d, d-1, \ldots, 1$，前 $d-1$ 期应为 NaN | 先 `ffill` 再 `bfill` 再补 0；`na_lwma[:period] = 原值`；`inplace=True`——**以未来值填早期 NaN**，预热段未置 NaN，且污染入参 | 同类 `bfill` 缺陷 | 不做 `bfill`，预热段置 NaN，复制后计算 |
| `ts_rank(x, d)` | 时序分位，取值 $[0, 1]$ | `rankdata(na)[-1]` 返回原始秩 $\in [1, d]$，未除以窗口 | `rankdata(na)[-1]`，同样返回 $[1, d]$ | 除以 $d$；进入加减项时值域失真会改变权重 |
| `indneutralize(x, g)` | 行业内去均值 | 只出现在 Alpha#48 / #100 的注释里，**无定义**，整库零实现 | 零出现 | 必须自行实现并按申万 / GICS 分组对拍 |
| `vwap` | 日成交额 / 成交量 | `amount * 1000 / (volume * 100 + 1)` | — | 单位换算硬编码，换数据源必须重验 |
| 状态污染 | 每个 Alpha 应是纯函数 | `alpha001` 中 `inner = self.close; inner[returns < 0] = stddev(...)` 就地别名修改 `self.close`，`get_alpha` 先算 #1，**#2–#101 全部读到被篡改的收盘价** | 预计算 `alpha001_1` 再 `rank(...) - 0.5`，无此污染 | 每个 Alpha 用局部拷贝，禁止 `inplace` |

`ts_rank` 值域、`scale` 分母这类偏差单独看不致命，但在 `rank(...) - 0.5`、`scale(...)` 嵌套的复合公式里会逐层放大；代码级挖掘器中的同类问题见[公式化因子挖掘陷阱卡](formulaic-alpha-mining-gp-rl-pitfalls.md)。对拍时以 pandas 面板实现为参考基准：

```python
# 输入为 (date, stock) 面板 DataFrame：行 = 日期，列 = 股票

def rank_cs(df):              # 截面百分位秩，取值 [0, 1]，并列取平均，NaN 不参与
    return df.rank(axis=1, pct=True)

def scale_cs(df):             # 截面绝对值之和归一，每日 sum(|x|) = 1
    return df.div(df.abs().sum(axis=1), axis=0)

def ts_rank_01(df, d):        # 时序分位，取值 [0, 1] 而非 [1, d]；窗内 NaN 的处理需显式约定
    return df.rolling(d).apply(lambda a: rankdata(a)[-1] / d, raw=True)

def decay_linear_na(df, d):   # 线性衰减，前 d-1 期保持 NaN，绝不 bfill
    w = np.arange(1, d + 1) / np.arange(1, d + 1).sum()
    return df.rolling(d).apply(lambda a: np.dot(a, w), raw=True)
```

---

## 3. 实战用法与参数边界

- **多因子去相关**：论文统计 101 个因子的平均两两相关性低于 `0.16`，单因子 Sharpe 普遍不高，必须通过等权、IC 加权或正交化合成为综合 Alpha。
- **换手惩罚与缓冲带**：直接按每日全截面排序调仓换手过高，实盘常加入目标权重缓冲带（如仅当新旧目标仓位偏离超过 `15%` 时调仓）或对因子做指数平滑（`decay_linear`）。
- **A 股分板涨跌停**：回测的 `limit_threshold` 不能统一取 `0.095` 一类的单一值——对 ±20% 板块的标的会在未触板时误判为不可成交；应按标的所属板块取阈值，并把连板期间 `ts_argmax` / `delta` 类公式的输出标记为不可交易，而不是从样本中直接删除。分板阈值（含北交所 ±30%）、集合竞价不可撤、T+1 与法定费率的完整撮合清单见[A 股回测撮合真实度卡](../03-backtesting-validation/ashare-backtest-fill-realism-and-frictions.md)。

### 跨基准对照：WQ101、Alpha158 与 GTJA191

| 维度 | WorldQuant Alpha101 | Qlib Alpha158 | GTJA Alpha191 |
| :--- | :--- | :--- | :--- |
| 市场与来源 | 全球股票横截面，Kakushadze (2016) 公开 101 公式 | 与市场无关的 Qlib 标准量价特征集 | A 股，国泰君安 2017-06-15 研报 191 公式 |
| 周期与结构 | 短周期均值回归，论文口径平均持仓约 0.6–6.4 天 | K 线形态加 5/10/20/30/60 日滚动特征，标签为 T+1 收盘到 T+2 收盘 | 短周期日频量价，部分因子需指数开收盘或 `MKT/SMB/HML` 输入 |
| 算子命名与口径 | `rank / scale / ts_rank / decay_linear / indneutralize` | `KMID / KLEN / ROC / MA / STD / BETA / RANK` 等特征名 | `SMA / WMA / DECAYLINEAR / SUMAC / RANK / TSRANK`，递归与权重口径自成一套 |
| 换手特征 | 原生换手极高（从业者经验值：日均单边常达 40%–100%+），高度依赖缓冲带与衰减平滑 | 换手取决于模型与调仓频率，特征本身已去量纲 | 短周期价量因子天然高换手，成本口径须单独核算 |

**不可跨库直接映射**：三套基准的算子命名与口径各自独立，连同 GTJA191 的 `SMA`、`WMA`、`DECAYLINEAR`、`SUMAC`、`RANK/TSRANK` 语义差异在内，必须逐算子数值对拍后再比较因子表现，详见[GTJA Alpha191 短周期因子基准与算子口径陷阱卡](gtja-alpha191-benchmark-and-operator-pitfalls.md)与[Qlib Alpha158 表达式引擎卡](alpha158-and-expression-engines.md)。三套基准共用的时点行业/成分与财报对齐问题见[A 股 PIT 慢变量与股票池状态表](../03-backtesting-validation/ashare-pit-slow-variables-industry-and-universe-pitfalls.md)。

### 跨市场边界：A 股与 24/7 加密

论文给出的持仓期与相关性数字来自作者自身的回测口径，迁移时公式语法可以照抄，但交易规则决定了哪些算子还有意义。以下是从业者工程共识，不含实证 IC 数字：

| 维度 | A 股 | 24/7 加密（现货 / 永续） |
| :--- | :--- | :--- |
| 涨跌停 | 主板 ±10%、创业板 / 科创板 ±20%（主板 ST ±5%）；`ts_argmax`、`delta` 类公式在连板段被截断，回测须按分板阈值禁止成交 | 无涨跌停，插针可在一根 K 线内完成 ±20% 以上的行程，`high / low` 极值类公式需先做去极值 |
| 交易时序 | T+1：当日买入次日才能卖，`close - vwap` 类日内反转信号最早次日开盘执行，隔夜跳空直接吃掉反转收益 | 无 T+1，信号与执行可在同一根 K 线内完成，但也意味着回测更容易“同 bar 乐观成交” |
| 成交摩擦 | 佣金之外有卖出单边印花税（2023-08 起减半至 0.05%）与冲击，论文高换手公式的毛收益在 A 股更难覆盖摩擦 | Taker 费率与滑点按交易所分层，无印花税；永续合约还有资金费 |
| 行业中性 | `indneutralize` 用申万一级 / 二级或中信行业；A 股行业轮动剧烈，不中性化的 `rank` 因子常退化为行业动量 | 无申万行业，可替换为 Layer1 / DeFi / Meme / 交易所平台币等赛道哑变量，或直接做市值中性 |
| 量价数据质量 | 停牌与新股上市初期导致 `ts_*` 窗口大量 NaN，须对 NaN 策略做显式约定 | 刷量污染 `volume`、`vwap` 与 `adv{d}`：`correlation(open, volume, 10)`（Alpha#6）这类量价背离公式在刷量币上失效，需用已验证成交量的数据源或剔除刷量交易对 |
| 多空机制 | 融券券源有限、成本高，多数公开实现只做多侧排名前段，`rank(x) - 0.5` 的负分位实际不可交易 | 永续合约天然双向，公式多空对称可直接执行，但资金费与借币成本在多空两侧不对称 |
| 日线边界 | 15:00 收盘集合竞价定日线，`vwap` 与 `close` 同根可得，但信号只能在次日开盘兑现 | UTC 00:00 切日线只是惯例，24 小时连续交易下“日”边界的选择会改变 `ts_*` 窗口与反转节奏，需固定并记录 |
| 衰减节奏 | 日频反转的半衰期以交易日计，一年约 240–245 个交易日 | 全年 365 天连续交易，没有隔夜与集合竞价把反转拆成两段，同一公式的日内衰减被压缩，持仓期需按小时重新标定 |

---

## 4. 失效方式与反面证据

- **高换手摩擦击穿**：Alpha101 原生换手率极高（从业者经验值：日均单边换手常达 40%–100%+），在普通 Taker 费率或高冲击成本下，交易费用可直接吞噬全部毛收益。
- **公开拥挤衰减**：自 2016 年论文公开以来，原始公式（如 Alpha#1、Alpha#6、Alpha#12）在主流股票池的样本外 IC 已显著衰减甚至转负，仅作为表达式挖掘的基准对照（Baseline）与算子模板。
- **VWAP 不可交易幻觉**：部分公式直接用当期 `vwap` 与 `close` 差值做信号并在同根 K 线收盘成交，若未区分执行窗口与信号窗口，会引入隐性前视偏差。
- **复现层的隐性偏差**：最高星复现把 `rank` 写成时序秩、`scale` 用全样本和、`decay_linear` 先 `bfill`，三者都会在回测里制造“看起来有效”的前视收益；拿这类实现去评估“Alpha101 是否衰减”得到的结论无效，必须先用 §2 审计表逐算子对拍 pandas 参考实现。

---

## 关联卡片

- [公式化因子自动挖掘（GP / RL / LLM）陷阱](formulaic-alpha-mining-gp-rl-pitfalls.md)
- [Qlib Alpha158/360 与 KunQuant 表达式因子体系](alpha158-and-expression-engines.md)
- [Barra/Toraniko 多因子风险模型](barra-style-factors.md)
- [指标计算的 6 大工程坑](technical-indicator-computation-pitfalls.md)
- [回测十二大陷阱](../03-backtesting-validation/twelve-backtest-pitfalls.md)
- [GitHub 量化开源生态全景](../06-research-systems/open-source-quant-projects-landscape.md)
- [A 股回测撮合真实度：T+1、分板涨跌停、集合竞价不可撤、填充 K 线与法定费率](../03-backtesting-validation/ashare-backtest-fill-realism-and-frictions.md)
- [GTJA Alpha191 短周期因子基准、算子口径陷阱与跨库复现边界](gtja-alpha191-benchmark-and-operator-pitfalls.md)
- [A 股 PIT 慢变量与股票池状态表：申万 2021 切换、法定披露期限、指数调样与 PE 负值](../03-backtesting-validation/ashare-pit-slow-variables-industry-and-universe-pitfalls.md)
