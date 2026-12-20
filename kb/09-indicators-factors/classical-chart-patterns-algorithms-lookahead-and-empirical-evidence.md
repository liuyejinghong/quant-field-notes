---
id: ind-classical-chart-patterns-algorithms-and-evidence
title: "经典几何图表形态：核回归算法、前视泄露与跨时代实证"
domain: 09-indicators-factors
subdomain: price-action
kind: indicator
markets: [equities, futures, fx, crypto-perp]
tags: [chart-patterns, kernel-regression, nadaraya-watson, lookahead-bias, pip, cup-with-handle, data-snooping, source-code-audit]
evidence: peer-reviewed
sources:
  - "Lo, A. W., Mamaysky, H., & Wang, J. (2000), Foundations of Technical Analysis: Computational Algorithms, Statistical Inference, and Empirical Implementation, The Journal of Finance 55(4), 1705–1765; NBER WP 7613"
  - "Savin, G., Weller, P., & Zvingelis, J. (2007), The Predictive Power of Head-and-Shoulders Price Patterns in the U.S. Stock Market, Journal of Financial Econometrics 5(2), 243–265, DOI 10.1093/jjfinec/nbl012"
  - "Park, C.-H., & Irwin, S. H. (2007), What Do We Know About The Profitability Of Technical Analysis?, Journal of Economic Surveys 21(4), 786–826, DOI 10.1111/j.1467-6419.2007.00519.x"
  - "Sullivan, R., Timmermann, A., & White, H. (1999), Data-Snooping, Technical Trading Rule Performance, and the Bootstrap, The Journal of Finance 54(5), 1647–1691, DOI 10.1111/0022-1082.00163"
  - "Bajgrowicz, P., & Scaillet, O. (2012), Technical trading revisited: False discoveries, persistence tests, and transaction costs, Journal of Financial Economics 106(3), 473–491, DOI 10.1016/j.jfineco.2012.06.001"
  - "Hsu, P.-H., Taylor, M. P., & Wang, Z. (2016), Technical trading: Is it still beating the foreign exchange market?, Journal of International Economics 102, 188–208, DOI 10.1016/j.jinteco.2016.03.012"
  - "Jiang, J., Kelly, B., & Xiu, D. (2023), (Re-)Imag(in)ing Price Trends, The Journal of Finance 78(6), 3193–3249, DOI 10.1111/jofi.13268"
  - "Fu, T.-C., Chung, F.-L., Luk, R., & Ng, C.-M. (2004), IEEE ICDM 2004（PIP 首次提出）"
  - "Fu, T.-C., Chung, F.-L., Luk, R., & Ng, C.-M. (2007), Stock time series pattern matching: Template-based vs. rule-based approaches, Engineering Applications of Artificial Intelligence 20(3), 347–364, DOI 10.1016/j.engappai.2006.07.003"
  - "SciPy v1.18.0 Manual, scipy.signal.find_peaks, https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.find_peaks.html"
  - "neurotrader888/TechnicalAnalysisAutomation（MIT）源码审计：rolling_window.py L6-54、head_shoulders.py check_hs_pattern（约 L80–199）、perceptually_important.py L6-51"
  - "GregoryMorse/trendln v0.1.18（MIT）源码审计：trendln/__init__.py L517-571、L606"
  - "erdogant/findpeaks v2.7.5（LICENSE 为 MIT，Copyright 2020）源码审计：findpeaks/peakdetect.py L123、L181-195、L213；findpeaks/findpeaks.py L138、L426"
  - "keithorange/PatternPy 许可证审计：GitHub API license=NOASSERTION，LICENSE.md 为 CC BY-NC-SA 4.0（非商业）"
updated: 2026-12-20
summary: "形式化 LMW 核回归十类几何形态与 PIP/斜率包络算法，证明双边核权重存在未来前视，并汇总 1962–2023 跨时代顶刊实证与 5 个开源库源码审计。"
---

# 经典几何图表形态：核回归算法、前视泄露与跨时代实证

> **核心判断**：经典几何形态的客观化路线有两条：以 LMW 为代表的核回归平滑曲线极值规则，以及 PIP、斜率包络线等几何压缩算法。前者用全样本居中核平滑会把未来权重混入历史标签，且其检验只证明部分形态的条件收益分布与无条件分布存在 KS 差异，**绝不是扣除交易成本后可盈利策略**；后者必须限制在因果尾窗并显式给出确认滞后。跨时代实证也不是一句“技术分析无效”，而是随样本、规则族、数据窥探校正与交易成本高度异质。

---

## 1. Lo, Mamaysky & Wang (2000) 的核回归形态算法

Lo、Mamaysky 与 Wang (2000, *Journal of Finance* 55(4): 1705–1765; NBER WP 7613) 在 38 日滚动窗口（$l=35$ 形态期 + $d=3$ 检测滞后）内拟合局部 Nadaraya-Watson 高斯核回归，把窗口内价格序列平滑为可微曲线 $\hat m_h(\tau)$：

$$
\hat m_h(\tau) = \frac{\sum_{t \in W_\tau} K_h(\tau-t)\,P_t}{\sum_{t \in W_\tau} K_h(\tau-t)}, \qquad K_h(u) \propto \exp\!\left(-\frac{u^2}{2h^2}\right)
$$

其中 $W_\tau$ 为 $\tau$ 时刻的 38 日滚动窗口；收益从窗末之后起算，$d=3$ 用于显式规避前视，LMW 原文从不对全样本做一次性平滑。下文 2.1 的全样本双边核结果是“朴素实现反例（全样本一次性平滑）”，不是 LMW 原算法。研究样本为 1962–1996 年（31 年）NYSE/AMEX 与 Nasdaq 美股；参数为局部窗口 $l=35$、确认滞后 $d=3$（窗口共 38 个交易日）、带宽取交叉验证最优 $h^*$ 的 $0.3$ 倍（$h=0.3h^*$）；形态容差按各定义取值，双顶两个峰至少间隔 22 个交易日。平滑曲线上的局部极值按以下十类几何骨架编码：

| 形态 | 极值序列与几何条件骨架（头肩/双顶底 1.5%；矩形 0.75%；三角形与扩散形仅用严格不等式，无容差） | 实务确认规则（非 LMW Definitions 1–5） |
| :--- | :--- | :--- |
| Head-and-Shoulders Top（头肩顶） | 五个交替极值，中央峰高于左右两肩；两肩高度差在 1.5% 相对容差内，颈线连接两谷 | 收盘跌破颈线确认；颈线斜率不强制水平 |
| Head-and-Shoulders Bottom（倒头肩底） | 头肩顶的镜像，中央谷低于左右两肩，颈线连接两峰 | 收盘升破颈线确认 |
| Broadening Top（扩散顶） | 至少两峰严格递升且两谷严格递降（严格不等式，无容差），振幅向外扩张 | 区间边界凭平滑曲线破位确认 |
| Broadening Bottom（扩散底） | 扩散顶的镜像，峰谷严格向外扩张（严格不等式，无容差） | 同上 |
| Triangle Top（收敛三角顶） | 上轨高点严格递降、下轨低点严格递升（严格不等式，无容差），两轨收敛 | 收敛末端破位确认 |
| Triangle Bottom（收敛三角底） | 三角顶的镜像，高低点严格双向收敛（严格不等式，无容差） | 同上 |
| Rectangle Top（矩形顶） | 多个峰与谷分别在 0.75% 相对容差内水平排列，上阻与下支近似平行 | 区间突破确认 |
| Rectangle Bottom（矩形底） | 矩形顶的镜像，0.75% 相对容差内水平区间震荡 | 同上 |
| Double Top（双顶） | 两个峰高度在 1.5% 相对容差内，间隔至少 22 个交易日，中间至少一个谷 | 跌破中间谷确认 |
| Double Bottom（双底） | 两个谷深度在 1.5% 相对容差内，间隔至少 22 个交易日，中间至少一个峰 | 升破中间峰确认 |

这十类条件只是平滑极值的几何编码。LMW 的统计检验同时使用十分位 $\chi^2$ 拟合优度检验（Q）与 Kolmogorov-Smirnov 检验，比较**条件于形态出现的收益分布与无条件收益分布的差异**，发现部分形态存在增量信息；该结论不包含交易成本、撮合滑点、仓位与多重检验后的策略收益，不能改写为“头肩顶或双顶可稳定盈利”。

---

## 2. 双边核前视泄露 vs 因果右端确认

### 2.1 数学差异：未来权重与历史标签改写

全样本双边 NW 在 $\tau$ 处对所有 $t\in[0,N-1]$ 加权，未来点 $t>\tau$ 会直接进入 $\hat m_h(\tau)$；当 $\tau$ 位于窗口中间时，未来权重接近一半。合成峰序列（$t=50$ 为峰，$P_{50}=118.772329$，$h=2$，61 个点，两侧线性斜坡 $s_{\text{up}}=0.81824704$、$s_{\text{down}}=1.31310922$）的直接验算为：

- 全样本双边 NW 在 $t=50$：$117.107639$；
- 仅用 $t\le 50$ 的右端因果 NW：$117.706709$；
- 两者差：$-0.599071$；
- 双边核在 $t=50$ 有 $40.03\%$ 的权重落在未来点 $t>50$。

若把 $t>50$ 的未来价格整体抬高 1000，因果估计仍为 $117.706709$，双边估计则被改写成 $517.372035$。这说明居中/全样本核平滑会在新数据到来时改写历史标签，属于确定性前视，不是精度误差。

### 2.2 因果构造与可运行验算代码

正确做法：滚动窗只取 $[t-l+1,t]$，形态在最后极值后至少 $d=3$ 根 K 线才确认，收益从完成日之后的 $d+1$ 起计；任何形态标签在 `confirmed_bar` 前不可得。以下代码验证上述数字并给出未来扰动检测器：

```python
import math

def nw_estimate(prices, tau, h, causal=False):
    idx = range(0, tau + 1) if causal else range(len(prices))
    ws = [math.exp(-((t - tau) ** 2) / (2.0 * h * h)) for t in idx]
    total = math.fsum(ws)
    val = math.fsum(w * prices[t] for w, t in zip(ws, idx)) / total
    future_w = math.fsum(w for w, t in zip(ws, idx) if t > tau)
    return val, future_w / total

def assert_causal_prefix(fn, prices, cutoff, tol=1e-12):
    base = fn(prices, cutoff)
    shocked = prices[: cutoff + 1] + [p + 10_000.0 for p in prices[cutoff + 1:]]
    assert abs(fn(shocked, cutoff) - base) <= tol, "future data changed historical output"

P50, h = 118.772329, 2.0
s_up, s_down = 0.81824704, 1.31310922
prices = [P50 - s_up * (50 - t) if t <= 50 else P50 - s_down * (t - 50) for t in range(61)]
assert prices[50] == P50
bilateral, fw_bilat = nw_estimate(prices, 50, h, causal=False)
right_end, fw_causal = nw_estimate(prices, 50, h, causal=True)
assert f"{bilateral:.6f}" == "117.107639"
assert f"{right_end:.6f}" == "117.706709"
assert f"{bilateral - right_end:.6f}" == "-0.599071"
assert f"{fw_bilat * 100:.2f}%" == "40.03%"
assert fw_causal == 0.0
shocked = prices[:51] + [p + 1000.0 for p in prices[51:]]
bilat_shock, _ = nw_estimate(shocked, 50, h, causal=False)
right_shock, _ = nw_estimate(shocked, 50, h, causal=True)
assert abs(right_shock - right_end) < 1e-12 and abs(bilat_shock - bilateral) > 1.0
assert_causal_prefix(lambda xs, t: nw_estimate(xs, t, h, causal=True)[0], prices, 50)
try:
    assert_causal_prefix(lambda xs, t: nw_estimate(xs, t, h, causal=False)[0], prices, 50)
    raise AssertionError("bilateral estimator should fail future-shock test")
except AssertionError as exc:
    if "bilateral estimator should fail" in str(exc):
        raise
print(f"P50={P50:.6f}")
print(f"bilateral={bilateral:.6f} right_end={right_end:.6f} diff={bilateral - right_end:.6f}")
print(f"future_weight={fw_bilat * 100:.2f}%")
print(f"future_shock: bilateral={bilat_shock:.6f} right_end={right_shock:.6f}")
print("LMW NW ASSERTIONS PASSED")
```

实测输出：`P50=118.772329`、`bilateral=117.107639`、`right_end=117.706709`、`diff=-0.599071`、`future_weight=40.03%`、`future_shock: bilateral=517.372035 right_end=117.706709`，断言全部通过。

---

## 3. 其他客观算法骨架

### 3.1 PIP：感知重要点与三种距离度量

感知重要点（PIP）最早由 Fu 等 (2004, IEEE ICDM) 提出；Fu 等 (2007, *Engineering Applications of Artificial Intelligence* 20(3): 347–364) 进一步比较模板法与规则法。PIP 使用欧氏距离（ED）、垂直距离（VD）与垂距（PD）三类度量。对参考弦两端 $A=(t_a,y_a)$、$B=(t_b,y_b)$、候选点 $k$ 与弦上同刻插值 $\hat y_k = y_a + \frac{y_b-y_a}{t_b-t_a}(t_k-t_a)$：

$$
d_{\text{VD}}(k) = \lvert y_k - \hat y_k \rvert, \qquad d_{\text{PD}}(k) = \frac{\lvert (y_b-y_a)t_k - (t_b-t_a)y_k + t_b y_a - y_b t_a \rvert}{\sqrt{(t_b-t_a)^2+(y_b-y_a)^2}}
$$

欧氏距离（ED）与垂直距离（VD）、垂距（PD）是三种不同度量。对相邻两个 PIP 端点 $P_{\text{left}}$、$P_{\text{right}}$ 与候选点 $P_k$，PIP-ED 定义为到相邻两端点的欧氏距离之和：

$$
d_{\text{ED}}(k) = \lVert P_k - P_{\text{left}}\rVert_2 + \lVert P_k - P_{\text{right}}\rVert_2
$$

它与到参考弦的 PD / VD（以上弦公式计算）不是同一度量，不可混用。PIP 迭代选择偏差最大的候选点插入端点集合，本质是形态检索与降维方法，不证明匹配形态有扣费 Alpha；若在全序列上先寻找 PIP 再回头标注历史时点，确认时点只能落在区间右端，必须把候选点限制在因果尾窗内（如固定长度 $W$ 的滚动窗口）并记录确认时间。

### 3.2 三角形/楔形的斜率包络线约束

在因果尾窗内取已确认的摆动高点与低点，分别做线性回归得到上轨 $y=a_u+b_u t$ 与下轨 $y=a_d+b_d t$，要求上轨位于高点簇上方、下轨位于低点簇下方，并用斜率符号区分形态：

两轨间距 $g(t) = (a_u - a_d) + (b_u - b_d)t$，收敛要求 $b_u < b_d$，且窗首 $g(t_{\text{start}}) > 0$、窗末 $g(t_{\text{end}}) \le \varepsilon$。由此：

$$
\text{收敛三角}: b_u < 0 < b_d,\qquad \text{上升楔形}: 0 < b_u < b_d,\qquad \text{下降楔形}: b_u < b_d < 0
$$

数值例：$b_u=1, b_d=2$（下轨更陡）为上升楔形；$b_u=-2, b_d=-1$（上轨更陡）为下降楔形。回归必须只用确认后的摆动点，窗口右端视为确认时刻；把未来尚未确认的拐点纳入回归线拟合会同时改变斜率和交点。

### 3.3 杯柄形态与图像学习范式

杯柄（Cup-with-Handle）的通用结构定义只能是：一段圆弧形底部（杯）后出现浅幅回撤（柄），随后放量突破杯沿。杯柄的胜率、平均涨幅或量化阈值统计表缺少可核实的文献来源，故不列入结论；同时也未检索到/未核实到顶刊扣除成本并控制因子后的独立 Alpha 实证。Jiang、Kelly 与 Xiu (2023, *Journal of Finance* 78(6): 3193–3249) 用股票级价格图表图像训练 CNN，发现短周期学到的形态表示在更长尺度仍有效且在国际市场可迁移；该范式学的是端到端非线性表示，不是验证教科书头肩/杯柄规则，也不证明散户扣费后可复制。

---

## 4. 跨时代同行评审实证矩阵

| 研究 | 期刊/样本 | 规则与检验方法 | 核心结论与边界 |
| :--- | :--- | :--- | :--- |
| Lo, Mamaysky & Wang (2000) | *JF* 55(4)；美股 1962–1996 | 核回归十类形态，$l=35,d=3,h=0.3h^*$；头肩/双顶底 1.5%、矩形 0.75%、三角与扩散形无容差；十分位 $\chi^2$ Q 检验 + KS 分布检验 | 部分形态有增量分布信息；只检验条件收益分布，非扣费可盈利策略 |
| Savin, Weller & Zvingelis (2007) | *JFEC* 5(2)；S&P 500 与 Russell 2000，1990–1999 | 改进 LMW 算法并加分析师形态过滤 | 对独立交易策略盈利能力几乎无支持；条件于头肩形态的风险调整超额收益约 5–7%/年，与市场组合结合显著提高单位风险超额收益；样本为 1990 年代美股，不能外推为当代高换手单票套利 |
| Park & Irwin (2007) | *JES* 21(4) 综述 | 汇总 95 项现代研究 | 56 正、20 负、19 混合；称现代研究至少在 1990s 早期前持续报告经济利润；主要缺陷为数据窥探、事后选规则、风险与成本估计困难 |
| Sullivan, Timmermann & White (1999) | *JF* 54(5)；DJIA 1897–1996 日线 | 从 BLL 26 条扩展至 7,846 条规则，White's Reality Check | 校正数据窥探后，1987–1996 样本外表现差；规则族为均线/过滤器/区间突破，非几何形态专项 |
| Bajgrowicz & Scaillet (2012) | *JFE* 106(3)；DJIA 1897–2011 日线 | FDR 处理数据窥探 + 持久性检验 + 交易成本 | 无法事前选出未来最佳规则；即使样本内低交易成本也完全抵消表现；不单独检验全部几何形态参数空间 |
| Hsu, Taylor & Wang (2016) | *JIE* 102；30 个发达与新兴市场货币、45 年日线 | 超 21,000 条规则，stepwise 数据窥探校正 | 两类货币均有可预测性与超额盈利，但存在子期与地理/文化组差异；不是“发达市场无预测力”的证据，外汇样本不可直接推广至股票/加密 |

这组证据要求忠实保留样本与规则族边界：不能简化为“发达市场完全无效”，也不能用美股 1990 年代条件分布差异或外汇规则族结果外推所有几何形态。

---

## 5. 开源库源码审计对照表

| 项目/版本 | 许可 | 源码事实 | 前视/可用性判定 |
| :--- | :--- | :--- | :--- |
| `neurotrader888/TechnicalAnalysisAutomation` | MIT | `rolling_window.py` L6-54：`rw_top/rw_bottom` 对 `k=curr_index-order` 检查 `[k-order,k+order]` 且右端不超过 `curr_index`，事件记录 `[confirm=i, pivot=i-order]`；`head_shoulders.py` 的 `check_hs_pattern`（约 L80–199）用 `data[r_armpit+1:i]` 与颈线 `data[i]` 确认，`break_i=i`，其中 `early_find=True` 分支改用肩部中点宽松确认；`perceptually_important.py` L6-51 PIP 以固定区间首尾为端点迭代插入，未返回 confirm 时间 | 滚动窗口与头肩确认整体因果（滞后 `order`）；`early_find` 仍不含未来数据但更早；PIP 只有区间右端可交易，示例切片 `i-40:i` 属滚动尾窗用法 |
| `GregoryMorse/trendln` v0.1.18 | MIT | `trendln/__init__.py` `get_extrema` L517-571：默认 `METHOD_NUMDIFF` 用中心差分且 L566-569 读取 `mom[x+1]`；L534 `METHOD_NAIVE` 用 `rolling(window=3, center=True)`；L544 `METHOD_NAIVECONSEC` 用 `hist.shift(-1)` 加 `center=True`；`calc_support_resistance` L606 默认 `extmethod=METHOD_NUMDIFF` | 默认路径对极值点索引均有 1 阶未来依赖，属居中滤波前视；用于特征前必须改为右端确认或整体平移滞后 |
| `erdogant/findpeaks` v2.7.5 | GitHub API `NOASSERTION`，`LICENSE` 文件为 MIT 全文（Copyright 2020） | `peakdetect.py` L123 默认 `lookahead=200`；L181-195/L213 只在 `y_axis[index:index+lookahead]` 的未来窗确认非抖动峰；`findpeaks.py` L138/L426 明确 peakdetect 带 lookahead 参数 | 每峰需滞后最多 `lookahead` 根才可确认，不能把峰索引当实时可用；其 topology 持久同调内部实现不在本卡核实范围内 |
| `keithorange/PatternPy` | GitHub API `NOASSERTION`；`LICENSE.md` 实为 CC BY-NC-SA 4.0 | 非商业许可；源码前视情况未核实 | 仅作许可证反例记录，不对其内部算法下前视结论 |
| `scipy.signal.find_peaks` v1.18.0 | 官方文档 | 局部峰定义为相邻两侧样本更小的点；`prominence`/`width` 经 `wlen` 在峰两侧求 bases；警告 NaN 可能产生意外结果 | 默认依赖右邻居及全局/窗口 prominence，非右端因果确认；必须截断输入或显式加确认滞后 |

---

## 6. 失效方式、反面证据与审计边界

- **全样本核平滑前视（朴素实现反例）**：全样本 NW 在 $t=50$ 有 $40.03\%$ 权重来自未来，未来扰动把历史值从 117.107639 改写为 517.372035；这是全样本一次性平滑造成的确定性前视，并非 LMW 原算法。工程实现必须区分「滚动窗 + 滞后 $d$ 确认」与「全样本一次性平滑」：任何用全样本核回归生成历史标签、再用于实时特征训练的流程都会造成离线在线分布漂移；也不应要求把 LMW 的滚动窗估计改成右端单边估计——右端单边估计恰是 LMW 自述的 boundary bias 来源。
- **KS 差异不等于可交易 Alpha**：LMW 只证明条件收益分布与无条件分布存在统计差异；未计交易成本、滑点、仓位与多重检验，不能把条件分布差异写成策略收益。Savin 等 (2007) 也只报告条件头肩组合与市场组合结合后的风险调整改进，不是独立无风险套利。
- **数据窥探与规则族边界**：Sullivan 等 (1999) 的 7,846 条规则属于均线/过滤器/区间突破，不是几何形态；Bajgrowicz 与 Scaillet (2012) 显示 FDR 与低交易成本即可抵消样本内表现；Hsu 等 (2016) 表明 30 个货币 45 年仍有可预测性与子期差异。不能把任何单一规则族结论外推为“全部形态有效/无效”。
- **开源库默认前视**：`trendln` 默认 `mom[x+1]` 与 `center=True`、`findpeaks.peakdetect` 默认 `lookahead=200`、`scipy.signal.find_peaks` 的双侧邻域与 prominence 都是非因果默认；直接用默认参数生成历史特征会系统性提前知道拐点。
- **许可证与未核实边界**：`PatternPy` 的 CC BY-NC-SA 4.0 禁止商业使用，GitHub API 许可字段 `NOASSERTION` 不能当作可商用；Bulkowski 胜率/平均涨幅、O'Neil 阈值统计表、通用 VLM 跑赢基准均未经核实，不列入本卡结论；对未审计源码的库不给出内部前视断言。
- **PIP 与杯柄的样本自由度**：PIP 的窗长、端点间距与距离度量是自由参数；杯柄的圆弧深度、柄部回撤与突破量阈值更依赖事后选择。任何参数搜索都应纳入同一 $N_{\text{eff}}$/FDR 账本，并做未触碰标的零重调验证。

---

## 关联卡片

- [日本蜡烛图形态：跨市场同行评审实证、TA-Lib 源码陷阱与连续 OHLC 重构](japanese-candlestick-patterns-empirical-and-engineering.md)
- [散户陷阱指标审计：ZigZag、TD 九转、谐波形态、零延迟均线与枢轴点实证边界](retail-trap-indicators-audit-zigzag-td-harmonics.md)
- [核回归（Nadaraya-Watson）与在线 k-NN（Lorentzian）指标的原理与重绘/过拟合陷阱](kernel-regression-and-knn-indicators.md)
- [流式指标 O(1) 数值稳定性与无重绘市场结构原语](streaming-indicators-numerical-stability-and-structure-primitives.md)
- [非时间价格图表族：P&F、Kagi、三线反转、Range Bars 与 Equivolume](point-and-figure-kagi-tlb-and-range-bars.md)
- [过拟合的六层审计](../03-backtesting-validation/overfitting-six-layer-audit.md)
- [事件驱动爆发枢轴 Episodic Pivot 与 CANSLIM 成长动量选股](../02-strategies/equities/episodic-pivot-and-canslim.md)
- [TradingView Pine Script 回测真实度陷阱：Broker Emulator 4 路径启发式、request.security 重绘矩阵与合成 K 线成交幻觉](../03-backtesting-validation/tradingview-pinescript-backtest-and-repaint-pitfalls.md)
