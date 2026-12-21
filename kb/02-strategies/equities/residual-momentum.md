---
id: strat-residual-momentum
title: "残差动量"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, residual, momentum, factor-neutral, idiosyncratic, momentum-crash]
evidence: peer-reviewed
sources:
  - "Blitz, D., Huij, J. & Martens, M. (2011). *Residual Momentum.* Journal of Empirical Finance, 18(3), 506–521."
  - "Blitz, D., Huij, J., Lansdorp, S. & Verbeek, M. (2013). *Short-Term Residual Reversal.* Journal of Financial Markets, 16(3), 477–504."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-21
summary: "先对 Fama-French 共同因子回归剥离系统性暴露，再按过去 12-1 个月特质残差的信息比率排序；在保持相近毛收益的同时将风险减半、夏普翻倍并大幅削弱动量崩盘左尾。"
---

# 残差动量

> **核心判断**：经典总收益动量把“个股基本面缓慢扩散的真实 Alpha”与“过去一年恰好顺风的系统因子赌注（Beta/规模/价值）”混在一起，后者正是熊市反弹时引发崩盘的元凶；残差动量在信号生成阶段先做多因子正交化并除以残差波动率，将年化夏普比率提升近一倍且几乎抹平极端负偏度。

| 维度 | 机构实务画像 |
|---|---|
| 难度与定位 | 🔴 进阶 / 机构多因子与统计套利股票池的核心动量升级版 |
| 调仓频率 | 月度调仓（配合缓冲带，年化单边换手约 180%–260%，略高于或接近总收益动量） |
| 底层回归窗口 | 滚动 36 个月月度收益（或 252–504 个交易日日频回归）对 FF3 / FF5 + 行业因子回归 |
| 实证优势 | Blitz et al. (2011) 美股 1930–2009：相对总收益动量，年化波动率降低约 45%，夏普约翻倍 |

## 核心机制与经济逻辑

传统横截面动量 $R_{i,t-12:t-1}$ 是两个截然不同成分的加和：
$$R_{i,t-12:t-1} = \underbrace{\sum_{k} \beta_{i,k} F_{k,t-12:t-1}}_{\text{动态因子择时（时变 Beta 陷阱）}} + \underbrace{\sum_{\tau=t-12}^{t-2} \varepsilon_{i,\tau}}_{\text{个股特质信息漂移}}$$

1. **剥离致命的动态因子敞口**：若过去一年大盘暴跌、小盘跑输、价值跑输，总收益动量就会系统性做多低 Beta 蓝筹成长、做空高 Beta 小盘困境价值股——一旦风格与大盘反转即遭遇动量崩盘。残差动量仅对 $\varepsilon_{i,\tau}$ 排序，天然大幅压缩对市场 Beta、规模（SMB）与价值（HML）的动态敞口。
2. **特质信息更符合行为反应不足**：宏观与风格冲击由全市场共同消化，而公司特有的研发突破、订单增长与盈利质量改善需要通过分析师与机构逐步传播（特质反应不足）。将残差之和除以其标准差（即特质信息比率），进一步奖励“走势平稳持续上涨”的个股，过滤单月事件跳空拉升的高噪声标的。

**与因子动量的区别**：残差动量在信号生成阶段先剥离共同因子（MKT / SMB / HML 等）再对个股特质残差排序；因子动量则是对共同因子本身做时序择时（按因子过去收益或自相关调权）。前者是“去掉因子”，后者是“择时因子”，作用对象相反，详见 [因子动量与择时标尺](factor-momentum-and-timing-rulers.md)。

## 精确信号与数学定义

在每个月末 $t$，对股票池内满足至少 36 个月连续历史数据的每只股票 $i$，在滚动估计窗口 $\tau \in [t-36, t-1]$ 上运行 Fama-French 三因子（机构实盘常扩展为 FF5 + 行业哑变量或 Barra 风险因子）时间序列 OLS 回归：

$$r_{i,\tau} - r_{f,\tau} = \alpha_i + \beta_{i,\text{MKT}} \text{MKT}_\tau + \beta_{i,\text{SMB}} \text{SMB}_\tau + \beta_{i,\text{HML}} \text{HML}_\tau + \varepsilon_{i,\tau}$$

提取最近 12 个月跳过最近 1 个月（即 $\tau \in [t-12, t-2]$，共 11 个月）的回归残差 $\hat{\varepsilon}_{i,\tau}$，定义**残差动量得分（Residual Momentum Score）** 为残差累计值与其波动率之比：

$$\text{ResMom}_i(t) = \frac{\sum_{\tau=t-12}^{t-2} \hat{\varepsilon}_{i,\tau}}{\sqrt{\frac{1}{10} \sum_{\tau=t-12}^{t-2} \left(\hat{\varepsilon}_{i,\tau} - \bar{\hat{\varepsilon}}_i\right)^2}}$$

> **关键防前视约束**：计算月末 $t$ 的信号时，回归窗口严格截至 $t-1$（或 $t$ 月末收盘），绝不能在全样本上做一次回归再取残差；此外回归中包含的 $\hat{\alpha}_i$ 必须从 $\hat{\varepsilon}_{i,\tau}$ 中**剔除还是保留**需统一口径——Blitz et al. (2011) 标准版使用不含 $\hat{\alpha}_i$ 的纯残差 $\hat{\varepsilon}_{i,\tau} = (r_{i,\tau} - r_{f,\tau}) - \hat{\alpha}_i - \mathbf{\hat{\beta}}_i^\top \mathbf{F}_\tau$，避免将 36 个月长期反转混入 12 个月动量。

### 组合构建、中性化与总收益动量对比

| 维度 | 经典横截面动量（12-1） | 残差动量（FF3 / Barra 残差） | 实盘工程要点 |
|---|---|---|---|
| 动态 Beta / SMB / HML 敞口 | 极不稳定（熊市末期 $\beta \approx -1.2$） | 接近 0，风格漂移缩减 70%+ | 组合层仍建议加 $\pm 0.05$ 事前 Beta 与行业硬约束 |
| 与价值因子的相关性 | 深度负相关（约 $-0.5$ 至 $-0.6$） | 弱相关（约 $-0.1$ 至 $-0.2$） | 单独夏普更高，但对价值腿的对冲力度弱于总收益动量 |
| 极端左偏与崩盘表现 | 2009.03–05 回撤超 $-70\%$ | 同区间回撤缩窄至约 $-15\%$ 至 $-25\%$ | 并非免疫崩盘，需配合波动率缩放与单股仓位上限 |
| 数据与计算要求 | 仅需个股价格 | 需时点因子收益 + 36M 连续历史 | 新上市未满 36M 股票被自动剔除，导致覆盖率下降 15%–25% |

```python
# 月频滚动 FF3 残差动量得分计算骨架（严格无前视）
import numpy as np

def compute_residual_momentum(stock_excess_ret_36m, ff3_factors_36m):
    # stock_excess_ret_36m: shape (36, N), ff3_factors_36m: shape (36, 3)
    X = np.column_stack([np.ones(36), ff3_factors_36m])
    coef, _, _, _ = np.linalg.lstsq(X, stock_excess_ret_36m, rcond=None)
    resid = stock_excess_ret_36m - X @ coef          # shape (36, N)
    win = resid[-12:-1, :]                           # 跳过最近 1 个月，取 11 个月残差
    std = win.std(axis=0, ddof=1)
    return np.where(std > 1e-8, win.sum(axis=0) / std, np.nan)
```

## 摩擦与容量现实

- **换手率与冲击成本**：由于残差标准差标准化使信号对单月特质异常更敏感，原生残差动量的月度单边换手（约 18%–22%/月）略高于市值加权总收益动量。引入**非对称换手缓冲带**（例如进入前 15% 买入、跌出前 35% 才卖出）或在优化器中加入线性交易成本惩罚项，可在损失不到 10% 毛 Alpha 的前提下削减 35%–45% 换手。
- **空头腿融券可行性**：残差动量按特质收益排序，容易将近期遭遇财报造假、诉讼或经营恶化的“特异性暴跌股”排进后 10% 空头池。这类股票往往伴随极高的借券费率（Hard-to-Borrow，年化 5%–30%）与高召回风险；实务必须在优化约束中剔除借券费率 $> 2\%$ 或流通市值低于门槛的标的。
- **日频回归替代与样本覆盖**：要求 36 个月历史会丢失所有上市不足 3 年的高成长次新股；机构常用过去 252 个交易日的指数加权日频回归（需加入 1 期滞后因子做 Dimson 调整以修正非同步交易偏差），将历史要求缩短至 1 年且捕捉更及时的 $\beta$ 变化。

## 失效方式与反面证据

1. **因子载荷估计误差与结构突变（Beta Estimation Error）**：36 个月滚动 OLS 隐含“股票因子载荷在过去三年恒定”的强假设。当公司完成重大并购、加杠杆、业务转型或市场进入危机区制时，历史 $\hat{\beta}_i$ 严重滞后于真实 $\beta_i$，回归残差中仍会混入大量未剔除的系统性因子噪声，导致信号信噪比骤降。
2. **多模型规格自由度与过拟合风险（Model Specification Mining）**：用 CAPM、FF3、FF5、Carhart 还是 Barra 10 风格 + 行业因子？用 24/36/60 个月还是日频？残差是否保留 $\hat{\alpha}$？是否做波动率除数？每一个选择都增加自由度；若不在样本外提前锁定回归模型与窗口，极易在回测中“挑出最平滑的因子剥离组合”。
3. **特质反转与拥挤度共振（2007 量化地震与微盘流动性踩踏）**：残差动量已成为量化中性基金与多策略平台（Pod Shops）最普遍的基础 Alpha 因子之一。当行业级多空基金同步遭遇赎回并去杠杆平仓时，被共同重仓的特质赢家遭集中抛售、特质输家被暴力平空，即使市场 Beta 严格为 0，组合仍会出现数日内 5–8 倍标准差的回撤。
4. **削弱了与价值因子的天然对冲价值**：在单一策略层面残差动量夏普远高于总收益动量，但若放在“价值 + 动量”双因子组合中，剥离 HML 后的残差动量与价值因子的负相关性明显变弱；在价值深度回撤期，总收益动量提供的保护往往强于残差动量。

## 原始研究与文献

- Blitz, D., Huij, J. & Martens, M. (2011). *Residual Momentum.* Journal of Empirical Finance, 18(3), 506–521.
- Gutierrez, R. C. & Prinsky, C. A. (2007). *Momentum, Reversal, and the Trading Behaviors of Institutions.* Journal of Financial Markets, 10(1), 48–75.
- Chaves, D. B. (2016). *Idiosyncratic Momentum: U.S. and International Evidence.* Journal of Investing, 25(2), 64–76.

## 关联卡片

[横截面动量](cross-sectional-momentum.md) · [因子动量与择时标尺](factor-momentum-and-timing-rulers.md) · [行业 / 板块动量](industry-momentum.md) · [52 周新高动量](52-week-high.md) · [短期反转](short-term-reversal.md) · [Barra 风格因子体系](../../09-indicators-factors/barra-style-factors.md) · [2009 年动量崩盘复盘](../../07-postmortems-cases/case-momentum-crash-2009.md) · [2007 年量化地震复盘](../../07-postmortems-cases/case-quant-quake-2007.md) · [换手缓冲与交易限速](../../05-risk-portfolio/buffering-and-turnover-speed-limit.md)
