---
id: bt-ashare-pit-slow-variables-industry-and-universe-pitfalls
title: "A 股 PIT 慢变量与股票池状态表：申万 2021 切换、法定披露期限、指数调样与 PE 负值"
domain: 03-backtesting-validation
subdomain: data-hygiene
kind: pitfall
markets: [equities, china-a]
tags: [point-in-time, a-share, shenwan-industry, announcement-date, financial-report, index-membership, st-stock, universe, pe-ratio, lookahead]
evidence: practitioner
sources:
  - "中证网 (2021-12-22)《申万宏源正式发布“碳中和指数”、“专精特新指数”》；东方财富财富号 (2022-02-14)《哪种行业分类标准更好？》（均为财经媒体二手来源）"
  - "《上海证券交易所股票上市规则（2026年4月修订）》（上证发〔2026〕42号，2026-04-24 发布并施行）"
  - "akfamily/akshare（MIT，23,800 stars，pushed 2026-12-19）源码审计：index/index_cons.py（L87–120, L126–157, L160–193）、stock/research/stock_industry_sw.py（L17–43）、index/index_sw.py（L38–93）"
  - "microsoft/qlib（MIT，51,198 stars，pushed 2026-12-09）源码审计：qlib/data/pit.py（L24–60, L62–71）、scripts/data_collector/pit/{README.md,collector.py}（L95–166, L202–203, L227–239, L241–242）、scripts/data_collector/cn_index/collector.py（L20–26, L123–180）、scripts/data_collector/index.py（L204–236）"
  - "Elio｜量化交易实战 (2026-12-19)《A股量化入门实战（二）：因子挖掘，Alpha158、Alpha101 和自动挖因子到底怎么用》（从业者经验法则，非同行评审）"
  - "AlphaPilotHQ/apilot（Apache-2.0，156 stars，pushed 2026-12-21）源码与文档审计：examples/consumer_tech.ipynb、src/apilot/strategies/backtest.py、constant.py、datafeed/universe.py、bars.py、docs/reference.md、DATA_KNOWN_ISSUES.zh-CN.md、README.md（四路数字为作者 notebook 自报，未独立重跑）"
updated: 2026-12-21
summary: "A 股最隐蔽的前视不在算子而在慢变量：用 2021 申万表回填 2014–2020、按报告期取财报、用最新指数成分或当前 ST 名称倒推历史；必须双时态行业映射、ann_date as-of、历史成分与状态表，并正确区分 PE 排序陷阱与 EP 口径。"
---

# A 股 PIT 慢变量与股票池状态表：申万 2021 切换、法定披露期限、指数调样与 PE 负值

> **核心判断**：A 股回测里最隐蔽的前视偏差往往不是算子算错，而是**慢变量没有按当时可见的状态取数**：用 2021 版申万行业表回填 2014–2020 做中性化，按报告期而不是公告日取财报，用今天的指数成分或今天的 ST 名称倒推历史股票池，以及直接对 PE 排序/截断或把负 PE 置空/按 |EPS| 计算。修复顺序是：双时态行业映射与历史状态表 → `ann_date`/`knowledge_ts` 的 as-of join → 可交易性掩码 → 因子变换。

## 1. 申万 2021 行业切换与双时态行业中性化

### 切换事实与来源等级

两处来源均为权威财经媒体二手报道，不是申万官方公告原件；本卡明确标注来源等级，不宣称直读申万官网公告：

- 中证网（2021-12-22）《申万宏源正式发布“碳中和指数”、“专精特新指数”》报道称，为配合 2021 版申万行业分类的更新，新版申万行业指数已于 **2021-12-13** 正式推出，并提及 2014 版申万行业分类及指数发布至今的情况。
- 东方财富财富号（2022-02-14）称，申万研究所于 **2021-07-30** 正式推出新版股票行业分类，并于 **2021-12-13** 起发布 2021 版申万行业指数。该文给出的层级数量变化为：一级行业 28 个增至 31 个，二级行业 104 个增至 134 个，三级行业 227 个增至 346 个。
- 该文列出的主要变更包括：新增一级行业美容护理；石油石化由采掘和化工拆分；采掘更名为煤炭、化工更名为基础化工；环保由公用事业拆分；电气设备更名为电力设备、休闲服务更名为社会服务、纺织服装更名为纺织服饰、商业贸易更名为商贸零售。

这些变更意味着，2014 版与 2021 版的行业代码和归属并非一一对应。来源未提供逐股生效日期与完整历史映射表，本卡也不声称存在这样的完整映射。

### 双时态中性化公式与工程做法

行业中性化在日期 $t$ 必须使用在该日生效的行业分类版本 $I_i^{\mathrm{PIT}}(t)$，而不是用 2021 版分类回填全部历史：

$$
f_{i,t} = \sum_k \beta_{k,t}\,\mathbf{1}\!\left(I_i^{\mathrm{PIT}}(t)=k\right) + \gamma_t \ln(\mathrm{FloatMCap}_{i,t}) + \varepsilon_{i,t}
$$

- 先按日期把行业归属表切换为当时有效版本，再取回归残差 $\varepsilon_{i,t}$ 作为行业中性化后的因子值；跨切换日不能把同一个行业代码默默解释为同一行业。
- 若无法获得可靠的历史行业映射，应退回粗分类或稳定的行业分组，并记录降级方案；不应假装 2021 版分类在 2014–2020 也成立。
- 行业中性化必须与[因子预处理流水线卡](../09-indicators-factors/factor-preprocessing-neutralization-and-composite-pipeline.md)的“截断 → 标准化 → 中性化”顺序一致。

### 开源接口的覆盖边界

对 `akfamily/akshare`（MIT）的代码阅读显示：

- `stock_industry_clf_hist_sw`（`stock_industry_sw.py` L17–43）文档字符串为“个股行业分类变动历史”，数据源为 `SwClass2021/StockClassifyUse_stock.xls`，返回字段含 `symbol`、`start_date`、`industry_code`、`update_time`（计入日期与更新日期）。它读取的是 2021 版文件，能否覆盖 2014 版历史未经验证（截至 2026-12-19 公开可检索的一手来源中该文件下载返回 0 字节，历史覆盖未验证）。
- `index_sw.py` L38–93 的申万行业概览接口从 legulegu.com 抓取行业代码、名称、成分个数、静态市盈率、TTM、市净率与静态股息率，属于**当前快照**，不能充当历史时点行业表。
- 上述接口未经过实盘历史回放验证；需要完整历史行业归属时应自建双时态映射表并保存版本号。

## 2. A 股法定财报披露期限、业绩预告与快报

### 现行规则条款（2026-04-24 修订版）

《上海证券交易所股票上市规则（2026年4月修订）》（上证发〔2026〕42号，2026-04-24 发布并施行）中与 PIT 直接相关的条款：

- **5.2.1**：上市公司定期报告包括年度报告、半年度报告和季度报告。
- **5.2.2**：年度报告应在每个会计年度结束后 4 个月内披露；半年度报告应在每个会计年度上半年结束后 2 个月内披露；季度报告应在前 3 个月、前 9 个月结束后 1 个月内披露；第一季度季度报告的披露时间不得早于上一年度年度报告的披露时间。
- **5.1.1**：年度业绩预告在会计年度结束后 1 个月内披露，适用于净利润为负、扭亏为盈、净利润同比升降 50% 以上等情形；半年度业绩预告在半年度结束后 15 日内披露，适用于净利润为负、扭亏为盈、净利润同比升降 50% 以上三类情形。
- **5.1.6**：应当披露业绩快报的情形包括定期报告披露前向有关机关报送未公开定期财务数据且预计无法保密、业绩泄露或传闻导致股票交易异常波动、拟披露第一季度业绩但上一年度年度报告尚未披露。
- **5.1.8**：业绩快报与定期报告实际数据差异幅度达到 20% 以上或方向发生变化的，应及时披露更正公告。

**版本边界**：以上只是 2026-04-24 修订版的条款号与期限；更早年份的回测不得直接套用这些条号，因为历史披露期限与条款编号可能不同。更重要的是，**法定期限是最后期限，不是实际公告日**；PIT 回测必须使用实际 `ann_date` / `knowledge_ts`。

### 按公告日逐日更新状态

- 业绩预告、业绩快报与正式财报是三条不同事件流，应按实际公告日逐日覆盖；TTM 由单季累计值按公告日时点滚动拼接，不能把后续重述或未公告季度提前带入。
- 滞后处理应保留快报差异与更正公告的历史，不能用最终修订值回填早期日期。

### Qlib PIT 采集器与 `pit.py` 的边界

对 `microsoft/qlib`（MIT）的源码阅读显示：

- `scripts/data_collector/pit/collector.py` L95–166 使用 baostock 的 `pubDate`、`performanceExpPubDate`、`profitForcastExpPubDate` 等字段；L202–203 的 `get_data` 在 `interval != quarterly` 时直接抛 `ValueError`，只接受季度频率。
- `_get_calendar_list`（`collector.py` L241–242）实际转调 `data_collector.utils.get_calendar_list()` 获取交易日历，但 L227–239 的 `PitNormalize.normalize()` 本身未调用日历：缺失公告日时仍按 `pd.DateOffset(days=45/90)` 自然日回退（季度分支 +45、年度分支 +90）；同时 `PitCollector.get_data()` 仅接受 `interval == 'quarterly'`，年度 `+90` 天分支仅在单独调用 `PitNormalize` 时可达。
- 风险示例：季度频率分支下的四季度/年度累计数据若缺失公告日，按 12-31 加 45 自然日得到约 2-14，而法定年报期限为 4 个月（约 4-30），可能提前约 75 天使用年度数据；即便季度报告，45 个自然日也可能晚于或早于不同法定窗口，且未对齐交易日历。Qlib 现行 `main` README 仅保留 L3 的 baostock 数据可能不完美警示。
- `qlib/data/pit.py` L24–60 的 `P` 类按观察时点循环取值并折叠为最后一个值，L33–36 在 `end_ws > 0` 时抛 `ValueError` 拒绝引用未来周期（`Ref(..., -1)` 这类前视引用）；L62–71 的 `PRef` 增加 period 参数。它做的是观察时点折叠，**不能替代真实的公告日数据**；若底层 `pubDate` 缺失，折叠本身无法修复前视。

## 3. PE 负值、TTM 断崖与 EP 替代

按带符号定义，$\mathrm{PE}_t=P_t/\mathrm{EPS}_{TTM,t}$，$\mathrm{EP}_t=\mathrm{Earnings}_{TTM,t}/\mathrm{MCap}_t=\mathrm{EPS}_{TTM,t}/P_t$。在 PE 的定义域（$\mathrm{EPS}_{TTM,t}\ne0$）内：

$$
\frac{1}{\mathrm{PE}_t}\equiv\frac{\mathrm{EPS}_{TTM,t}}{P_t}\equiv\mathrm{EP}_t
$$

因此按带符号定义直接取 `1/PE` 并不会凭空产生排序翻转；真正的三类陷阱是：

1. **直接对 PE 本身排序、去极值或标准化**：$P_t>0$ 时，$\mathrm{EPS}_{TTM,t}\to0^\pm$ 使 PE 发散至 $\pm\infty$，在 0 处无定义，近零 EPS 样本会被推到排序两端并主导截断与标准化；
2. **数据商口径截断**：对亏损股用 `|EPS|` 计算或将负 PE 置空时，$1/\mathrm{PE}$ 不再等于 EPS/P（即不等于 EP），造成可比性断裂；
3. **经济含义分层**：即便改用 $\mathrm{EP}=\mathrm{EPS}/P$（在 EPS 趋近 $0^\pm$ 时连续趋于 0，无 EPS=0 奇点），亏损公司与盈利公司的经济含义仍需分层处理，并对 $\mathrm{MCap}\to0$ 做分母保护。

TTM 盈利必须按公告日滚动拼接，不能用未来季度或重述后的年度值；通用预处理链、标准化与中性化顺序见[因子预处理流水线卡](../09-indicators-factors/factor-preprocessing-neutralization-and-composite-pipeline.md)。

## 4. 股票池 PIT 硬掩码：次新、ST、停牌与指数成分

| 掩码/状态 | 正确做法 | 常见错误 |
| :--- | :--- | :--- |
| 次新股 | 按上市日期与当时交易日计算上市天数；文章给出的“上市满 60 或 120 个交易日才纳入”是从业者经验法则，不是监管规定，应作为可调参数并登记 | 用当前上市状态回填历史，或把阈值当硬性法规 |
| ST/*ST/退市整理 | 维护历史状态表，记录每只股票进入/退出风险警示、退市整理期的生效日与当时名称；按日期 as-of 过滤 | 用今天的股票名称或当前 ST 列表过滤历史样本，造成幸存者偏差 |
| 停牌/涨跌停 | 作为不可成交掩码，在组合构建与撮合层排除；分板阈值与 T+1 规则见[A 股回测撮合真实度卡](ashare-backtest-fill-realism-and-frictions.md) | 停牌期间用填充价成交，或统一用 ±9.5% 判断所有板块涨跌停 |
| 指数成分/权重 | 维护历史 PIT 成分与权重区间表，按公告与生效日切换 | 用最新成分名单回测往年；把当前权重当历史权重 |
| 证券身份 | 代码复用与更名时使用永久主键和生效区间表，见[证券主数据与历史身份映射](../06-research-systems/security-master-and-historical-identifiers.md) | 直接用裸股票代码跨表拼接，把同一代码在不同年份当作同一家公司 |

### 指数成分与行业接口的时点边界

- `akshare` 的 `index_stock_cons`（`index_cons.py` L87–120）文档字符串为“最新股票指数的成份股目录”，抓取新浪的最新技术成分；`index_stock_cons_csindex`（L126–157）文档字符串为“最新指数的成份股”，读取中证指数公司当前的 `cons.xls`；`index_stock_cons_weight_csindex`（L160–193）文档字符串为“最新指数的成份股权重”，读取当前 `closeweight.xls`。三者都是**最新快照**，不能当作历史 PIT 成分区间。
- `qlib` 的 `scripts/data_collector/cn_index/collector.py`（L20–26、L123–180）使用中证指数 `cons.xls` 与公告检索 URL，解析调入/调出变更并生成 `symbol`/`date`/`type` 记录；`scripts/data_collector/index.py` L204–236 的 `parse_instruments` 可写出含 `symbol`、`start_date`、`end_date` 的区间文件。但仓库默认下载的数据包不在代码库中，其历史成分完整性未经验证，不能仅凭代码能力推断数据包已完整覆盖历史 CSI 成分。
- 指数规则与生效日应直接以指数公司公告为准；任何把当前名单回填历史的做法都会产生幸存者偏差，与[时点数据与公司行为卡](point-in-time-and-corporate-actions.md)同源。

### AlphaPilotHQ/apilot 消费科技四路对照反例（作者自报，未独立重跑）

AlphaPilotHQ/apilot（Apache-2.0，156 stars，pushed 2026-12-21）的 `examples/consumer_tech.ipynb` 以 2016-01-01 至 2026-12-16 为回测区间、本金 1,000,000，每周五调仓；筛选条件为 ROE > 0.05 且营收或盈利同比 > 0.05，按 8 个信号加权 `pct_cs` 之和的 score 取前 3 等权。**作者 notebook 自报**的四路对照结果如下（指标顺序为总收益 / 年化 / 最大回撤 / Sharpe，未独立重跑）：

| 组合口径 | 总收益 | 年化 | 最大回撤 | Sharpe |
| :--- | ---: | ---: | ---: | ---: |
| Rules 20 picked | +2498% | +34.6% | -43.5% | 1.10 |
| Hold 20 | +363% | +15.0% | -35.2% | 0.74 |
| Rules CSI300 | +18% | +1.5% | -65.4% | 0.21 |
| Hold CSI300 | +1% | +0.1% | -38.8% | 0.10 |

三条隐藏缺陷解释了为何这组数字不能当作可实盘复制的 Alpha：

1. **缺陷一**（事后选股）：20 只标的（notebook `PICKED`）是 2026 年事后挑选的消费与科技龙头，不是 2016 年时点可识别的股票池；用今天的已知赢家回填过去十年，天然剔除失败与退市公司，属于前视加幸存者偏差。
2. **缺陷二**（全样本挑参）：策略权重是从同一 2016–2026 区间尝试过的 20 多个版本中挑出的最佳版本，未保留未查看的样本外区间，也未对同区间 20 多次版本择优做多重检验/试验数校正，存在明显回测过拟合风险。
3. **缺陷三**（成本与口径缺失）：`constant.py` 的 `FRICTION_RATE=0.0003` 为单边手续费与滑点合计，`backtest.py` 的 `_record_fill` 按 `notional × friction_rate` 扣费，信号 bar 按 close 原子成交、零滑点，且不含 A 股印花税（仓库文档也明示默认值应替换为真实成本）；`bars.py` 的 `_split_adjusted` 按 splits 换算到今天股数口径，价格按送转/配股调整但不含现金分红，`docs/reference.md` 明示 A 股 `splits/cn` 含送股与配股、不含现金分红；CSI300 只是宽基对照，并非同行业消费科技时点池，`universe.py` 的 `_index_members` 读取 `index_members/cn.parquet` 的 `start`/`end` 区间并在 D 日取当时成分、过滤无日线标的，但 `DATA_KNOWN_ISSUES` 注明 `end` 当天已不是成分，且 A 股数据起点为 2015 年；`financials/cn` 按 `announced` 保留版本，但约 308 期报表未读出净利润，撤回重发报告的公告日偏晚，`splits/cn` 也不含破产重整转增，因此不能宣称拥有完整无缺口的 PIT 财务与公司行为数据。

按 2016-01-01 至 2026-12-16 的真实日历天数复算，$26^{1/10.96}-1\approx 0.346$，年化 34.6% 与 10 年 26 倍自洽；同样 10.96 年口径下，4.63 倍对应约 15.0%，1.18 倍对应约 1.5%，四路数字内部彼此自洽（问题在选股与调参，不在复利算术）：

```python
from datetime import date

days = (date(2026, 12, 16) - date(2016, 1, 1)).days
years = days / 365.25
assert round(years, 2) == 10.96
for multiple, expected in [(26, 0.346), (4.63, 0.150), (1.18, 0.015)]:
    cagr = multiple ** (1 / years) - 1
    print(f"{multiple}x over {days} days ({years:.4f} years) -> {cagr:.2%}")
    assert abs(cagr - expected) < 0.002
assert abs(26 ** (1 / 10.96) - 1 - 0.346) < 0.001
assert abs(4.63 ** (1 / 10.96) - 1 - 0.150) < 0.001
assert abs(1.18 ** (1 / 10.96) - 1 - 0.015) < 0.001
```

**来源边界**：本卡不引用、亦未核验同名论文 `arXiv:2610.15488`（与该仓库的隶属关系未核实）；四路结果的通用 PIT、复权与幸存者偏差框架见[时点数据与公司行为卡](point-in-time-and-corporate-actions.md)。

## 5. A 股换手、成本与实盘准入补充边界

通用候选因子六项自查、单边/往返换手成本算式与排名缓冲带机制已分别收口到[因子预处理与中性化流水线卡](../09-indicators-factors/factor-preprocessing-neutralization-and-composite-pipeline.md)与[换手缓冲带与交易限速卡](../05-risk-portfolio/buffering-and-turnover-speed-limit.md)，本卡不重复清单与算式。A 股特有补充如下：

- **涨跌停与停牌会改变实际可执行换手**：策略信号在涨停板无法买入、跌停板无法卖出，停牌期间不可成交；若用未加可交易性掩码的理论换手估算成本，会同时低估可成交组合的真实换手与滑点。必须先在撮合与组合层屏蔽不可成交样本，再按单边/往返统一口径估算年化成本拖累，细则见[A 股回测撮合真实度卡](ashare-backtest-fill-realism-and-frictions.md)与[换手缓冲带卡](../05-risk-portfolio/buffering-and-turnover-speed-limit.md)。
- **实盘准入**：候选因子在通过通用预处理与成本口径后，还需以 A 股历史状态表（ST、退市整理、次新、停牌）验证可交易样本，保留未查看的样本外区间，并把所有失败候选、参数组合与变体计入试验总数，接入[6 层反过拟合审计框架](overfitting-six-layer-audit.md)与[公式化因子挖掘卡](../09-indicators-factors/formulaic-alpha-mining-gp-rl-pitfalls.md)。

## 6. 失效边界与反面证据

- **申万 2021 来源是二手财经媒体**：2021-07-30 发布日、2021-12-13 指数推出日与层级数量来自中证网及东方财富财富号报道，申万官网公告原件未直接核验；不能声称拥有逐股生效日期或完整历史映射。
- **行业接口覆盖未知**：`stock_industry_clf_hist_sw` 读取 `SwClass2021` 文件且历史覆盖未验证；`index_sw.py` 是当前快照。无历史表时，用 2021 版分类回填 2014–2020 会产生时点错配。
- **规则版本与法定截止日**：2026-04-24 修订版的条款号不能直接套到更早年份；法定期限不是实际公告日。任何用期限日代替 `ann_date` 的 PIT 实现都会提前看到财报。
- **Qlib 回退偏移**：`PitNormalize.normalize()` 在公告日缺失时按自然日 +45 天回退且未调用交易日历，`PitCollector.get_data()` 只接受 `quarterly`、年度 +90 分支仅在单独调用 `PitNormalize` 时可达；季度频率下的年度累计数据可能因此明显提前，使用前必须抽样检查缺失比例并用真实公告日替换。
- **指数成分与权重接口是最新快照**：`akshare` 的 `index_stock_cons_csindex` 与 `index_stock_cons_weight_csindex` 明确读取当前 `cons.xls`/`closeweight.xls`；Qlib 的 `cn_index` 采集器能解析调入/调出，但默认数据包完整性未核实。历史成分与权重必须自建或另行验证。
- **股票池状态不能拖后**：次新股 60/120 交易日门槛不是监管规定；ST、退市整理与停牌必须用历史状态表加不可成交掩码，不能依赖当前名称。
- **PE 与 EP 的边界**：在 PE 定义域内 `1/PE ≡ EPS/P ≡ EP`；风险来自直接对 PE 排序/去极值/标准化在 EPS→0± 发散，或数据商截断负 PE/用 |EPS| 使 `1/PE ≠ EP`；改用 `EP=Earnings_TTM/MCap` 在 EPS→0± 时连续趋于 0，但亏损公司仍需单独处理，且 `MCap` 极小或为 0 时同样要保护分母，不能因为改用 EP 就免去数据质量检查。
- **经验量级不是门槛**：RankIC、ICIR 与排名缓冲带阈值等从业者经验数值见前述存量卡，不是同行评审准入标准；准入仍应看样本外、成本后收益与 DSR/PBO。
- **未核验项**：申万官方历史映射与逐股生效日、SSE 历史版本条号、Qlib 默认数据包中 CSI 成分完整性、akshare 历史行业文件覆盖范围均未实证，使用时需自行核验并记录数据版本。

## 关联卡片

- [时点数据 PIT、拆股分红复权与退市偏差](point-in-time-and-corporate-actions.md)
- [PIT 特征存储与 as-of join 调度](../06-research-systems/pit-feature-store-asof-join-and-scheduling-dag.md)
- [A 股回测撮合真实度：T+1、分板涨跌停、集合竞价不可撤、填充 K 线与法定费率](ashare-backtest-fill-realism-and-frictions.md)
- [因子预处理、再标准化与中性化流水线](../09-indicators-factors/factor-preprocessing-neutralization-and-composite-pipeline.md)
- [换手缓冲带与交易限速](../05-risk-portfolio/buffering-and-turnover-speed-limit.md)
- [6 层反过拟合与跨标的零重调审计框架](overfitting-six-layer-audit.md)
- [A 股北向资金与两融因子的 2024 披露断档、做空约束八步收紧与因子退役](../09-indicators-factors/ashare-northbound-margin-factors-and-2024-regime-breaks.md)
- [GTJA Alpha191 短周期因子基准、算子口径陷阱与跨库复现边界](../09-indicators-factors/gtja-alpha191-benchmark-and-operator-pitfalls.md)
- [证券主数据与历史身份映射：PERMNO、FIGI、代码复用与双时态重放](../06-research-systems/security-master-and-historical-identifiers.md)
- [GitHub 量化交易高含金量开源生态全景与选型指南](../06-research-systems/open-source-quant-projects-landscape.md)
- [股息率、总派息率与股东回报率：口径、回购替代与 A 股税后检验](../02-strategies/equities/dividend-payout-and-shareholder-yield.md)
