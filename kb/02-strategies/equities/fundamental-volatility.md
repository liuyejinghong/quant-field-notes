---
id: strat-fundamental-volatility
title: "财报输入波动率（Fundamental Volatility）：14 项报表输入的波动、盈利渠道与八季度持续性"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, factor, fundamental-volatility, low-volatility, accounting, profitability, cross-section]
evidence: empirical
sources:
  - "Tien, H., Yao, T. & Zhang, X. (2026). *Fundamental Volatility.* Working Paper, SSRN 7753885; FoFI 2026 PDF: https://wp.lancs.ac.uk/fofi2026/files/2026/03/FoFI-2026-150-Hsianghung-Tien.pdf（2026-12-22 读原文核验；样本 1976Q4–2024）"
  - "Noax Capital (@iblanco_finance), 2026-12-16, X post 2133141061115498833（仅作发现线索，practitioner 转述）"
  - "Shumway, T. (1997). *The Delisting Bias in CRSP Data.* Journal of Finance, 52(1), 327–340.（经论文转引）"
updated: 2026-12-22
summary: "以 14 项财务报表输入的滚动波动构造 FVOL，低减高组合月均 0.93%（t=4.09），FF5 与 q-factor alpha 为 0.73%/0.67% 且持续 8 个季度；控制 IVOL 后仍显著，论文未计交易成本。"
---

# 财报输入波动率（Fundamental Volatility）：14 项报表输入的波动、盈利渠道与八季度持续性

> **核心判断**：低波动异象不一定要从股价里找。把 14 项财务报表输入（11 项资产负债表 + 3 项利润表）的四季度差分波动按销售额标准化，得到的基本面波动率 FVOL 负向预测股票收益：低减高价值加权组合月均 0.93%，在 FF5 与 q-factor 下仍有 0.73%/0.67% 月 alpha，且持续至少 8 个季度；控制收益特质波动率（IVOL）后依然显著，但论文未计交易成本，也尚未经同行评审。

## 1. 核心机制：生产函数凹性与边际收益递减

论文用一个生产端资产定价模型解释“高波动、低收益”：

- 企业生产函数取规模报酬不变的 Cobb–Douglas 形式 $F = X K^{1-\alpha} N^{\alpha}$，其中 $K$ 为调整缓慢的投入（如设备），$N$ 为可快速调整的投入（如原材料、劳动、营运资金），$0<\alpha<1$，因此 $F$ 对 $N$ 严格凹；
- 对 $N$ 在均值 $\bar N$ 附近做二阶泰勒展开：

$$E\bigl(F(N_t)\bigr) \approx F(\bar N) + \tfrac{1}{2}\sigma^2 \frac{\partial^2 F(\bar N)}{\partial N^2}, \qquad \frac{\partial^2 F}{\partial N^2} = \alpha(\alpha-1) X K^{1-\alpha} N^{\alpha-2} < 0$$

- 投入波动 $\sigma^2$ 越大，预期产出与预期边际盈利越低；模型进一步证明，均值保持扩散（mean-preserving spread）会同时降低预期盈利与预期股票收益，从而在同一框架下解释 FVOL 与收益 IVOL 两条异象。

## 2. 精确度量：14 项报表输入与 FVOL_A

1. **报表输入**：从季度资产负债表与利润表中筛出 14 项代表运营投入的会计科目（11 项资产负债表科目 + 3 项利润表科目，如 total assets、cost of goods sold 等），排除金融投资、税项、“其他”类科目、销售/利润等产出项，以及观测不足或相关系数高于 0.99 的冗余项。
2. **去持续性与季节性**：对每个科目 $Z_{k,\tau}$ 取四季度差分 $\Delta_{k,\tau} = Z_{k,\tau} - Z_{k,\tau-4}$。
3. **单指标波动率**：

$$\text{FVOL}_{k,t} = \frac{\operatorname{Std}(\Delta_{k,\tau})}{\operatorname{Average}(\text{Sales}_{\tau})}$$

   分子与分母均在截至季度 $t$ 已公开的 8 个滚动财季上计算，且至少 4 个季度有有效差分与销售额；财报按公告日 `rdq` 视为公开，避免前视。
4. **综合指标 FVOL_A**：每季度先对 14 个 FVOL 指标做横截面百分位排名，再取 14 个排名的平均值（至少 10/14 非缺失）。

**样本与组合**：CRSP/Compustat 非金融普通股（剔除 SIC 6000–6999），NYSE/Amex/NASDAQ，1976Q4–2024；每季度至少 500 只股票；组合形成时剔除股价低于 \$5 的股票，按 Shumway (1997) 计入退市收益（缺失的业绩类退市按 −30% 处理）；平均每季度约 1,900 只股票。每季度末按 FVOL 十分位分组，价值加权，持有可能长达 8 个季度并月度再平衡。

## 3. 实证结果：收益、alpha 与八季度持续性

| 指标（季度形成后 Q1） | 数值 |
| :--- | :--- |
| FVOL_A 低减高组合月均收益 | 0.93%（低组 1.26%，高组 0.34%；t=4.09/4.08） |
| 五种因子模型下 Low−High 月 alpha 区间 | 0.67%–1.25%（全部 t>3.0） |
| CAPM / FF3 / Carhart 月 alpha | 1.15%–1.25% |
| Fama–French 五因子月 alpha | 0.73% |
| q-factor 月 alpha | 0.67% |
| 持有到第 8 季度（Q8） | 收益与 alpha 仍显著，保留首季 75%–97% 预测力（月收益 75%、各模型 alpha 77%–97%） |
| JT8 非重叠 8 季度平均月收益 | 0.81%（t=4.04）；五模型月 alpha 0.65%–1.11%（t=3.82–6.41） |

**与收益 IVOL 的差异**：

- FVOL 的低组与高组**两侧**都有显著 alpha（低组正、高组负）；经典 IVOL 异象主要是高 IVOL 组负 alpha，低 IVOL 组不显著。
- 市值分布更温和：最低 FVOL_A 十分位占总市值 16.3%，最高十分位占 5.2%；而样本中最低 IVOL 十分位超过 25%、最高 IVOL 十分位不足 2%。
- 预测期限：IVOL 主要预测未来 1–2 个季度，FVOL 至少持续 8 个季度；控制 IVOL 后 FVOL 仍显著，反过来控制 FVOL 会削弱 IVOL。
- 盈利渠道：FVOL 每升高 1 个百分位，下一季度三种盈利指标（毛利润、营业利润、ROE）下降 0.02%–0.04%；加入当期盈利后，FVOL 与收益的关系几乎被完全解释，说明主要传导路径是“基本面波动 → 盈利下降 → 收益下降”。生产函数凹性更强、投资摩擦更重的企业，FVOL 效应更强。

## 4. 数值算例（Check 0）

用论文的 Cobb–Douglas 设定验证二阶项符号与量级，并演示 FVOL_A 的排名平均：

```python
# F(N) = X * K^(1-alpha) * N^alpha; X=1, K=1, alpha=0.3, N_bar=1, sigma=0.2
X, K, alpha, N_bar, sigma = 1.0, 1.0, 0.3, 1.0, 0.2
F_bar = X * K**(1-alpha) * N_bar**alpha
F_second = alpha*(alpha-1) * X * K**(1-alpha) * N_bar**(alpha-2)
delta = 0.5 * sigma**2 * F_second
print(F_bar, F_second, delta)          # 1.0, -0.21, -0.0042
# 精确期望（对数正态 N 的均值保持变换示意）也应低于 F_bar
# FVOL_A：每行 3 只股票、4 个指标的百分位排名均值
import numpy as np
vol = np.array([[0.10, 0.20, 0.30, 0.40],
                [0.40, 0.10, 0.20, 0.30],
                [0.30, 0.40, 0.10, 0.20]])
ranks = np.argsort(np.argsort(vol, axis=0), axis=0) + 1
fv = ranks.mean(axis=1)
print(ranks.tolist(), fv.tolist())      # 平均排名 2.25 / 2.0 / 1.75，均值不同才有区分度
```

二阶项为负：$\tfrac12 \times 0.2^2 \times (-0.21) = -0.0042$，即波动率从 0 升到 0.2 使预期产出从 1.0 降到约 0.9958，与“基本面波动压低预期盈利与收益”的机制一致。

## 5. 失效边界与风险

1. **工作论文，未经同行评审**：SSRN 7753885 为 2026-11 工作论文，FoFI 2026 版署名 2025-12；结论需等待期刊发表与独立复现。
2. **未计交易成本与换手**：0.93%/月与各模型 alpha 均为毛收益；月度再平衡、价值加权十分位组合的实际换手、冲击成本与借券成本未披露，不能直接当作可交易净 alpha。
3. **盈利渠道的解释力**：一旦控制当期盈利，FVOL 的横截面解释力几乎消失——它更像是“盈利质量/盈利波动”的慢变量代理，与现有质量、盈利能力因子存在重叠风险。
4. **样本与数据边界**：仅美股非金融普通股，剔除 \$5 以下股票与金融股；1976Q4–2024 跨多体制；FVOL 构造依赖 `rdq` 公告日，早期样本的公告延迟可能造成轻微前视，论文承认该风险并以长期预测力缓解。
5. **风格暴露未完全拆解**：FVOL 仍与规模、价值、质量等风格相关；论文用双排序与多因子 alpha 缓解，但未给出独立的容量与拥挤度评估。

## 关联卡片

- [低波动异象](low-volatility.md)
- [质量 / 毛利率](quality-profitability.md)
- [横截面因子检验：分层组合排序、Fama-MacBeth 与 Shanken 修正](../../01-foundations/cross-sectional-factor-testing-quantile-sort-and-fama-macbeth.md)
- [Piotroski F 分数](piotroski-f-score.md)
- [特质波动率异象的市值分层与借券成本](ivol-size-decomposition-and-borrow-costs.md)
