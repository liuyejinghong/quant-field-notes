---
id: found-fractional-differentiation
title: "分数阶差分：在平稳性与历史记忆之间寻找平衡"
domain: 01-foundations
subdomain: afml
kind: concept
markets: [multi-asset]
tags: [afml, fractional-differentiation, stationarity, memory, feature-engineering]
evidence: peer-reviewed
sources:
  - "López de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley (Ch. 5)."
  - "stefan-jansen/machine-learning-for-trading (MIT)"
updated: 2026-12-10
summary: "传统一阶整数差分虽能使价格序列平稳，却彻底抹去了长期支撑阻力与趋势记忆；固定窗口分数阶差分通过寻找最小平稳阶数 d*，同时保留最大历史记忆。"
---

# 分数阶差分：在平稳性与历史记忆之间寻找平衡

> **核心判断**：机器学习模型需要平稳特征（Stationarity）才能泛化，但传统一阶差分（收益率 $\Delta p_t$）是 0 记忆的；分数阶差分（FracDiff）在 $d \in (0, 1)$ 之间寻找刚好通过 ADF 平稳性检验的最小阶数 $d^*$，以最小的内存损失换取平稳性。

## 核心公式与直觉

### 1. 滞后算子展开与分数阶差分权重

定义滞后算子 $B$（$B^k X_t = X_{t-k}$）。对任意实数阶 $d \in [0, 1]$，利用广义二项式定理展开 $(1 - B)^d$：

$$(1 - B)^d = \sum_{k=0}^{\infty} \omega_k B^k, \qquad \omega_k = (-1)^k \binom{d}{k}$$

权重满足简洁的递推关系（$\omega_0 = 1$）：

$$\omega_k = -\omega_{k-1} \frac{d - k + 1}{k}$$

- 当 $d = 0$：$\omega_0 = 1$，其余为 0，即原始非平稳价格序列（100% 记忆，0 平稳）。
- 当 $d = 1$：$\omega_0 = 1, \omega_1 = -1$，其余为 0，即一阶差分/收益率（0 记忆，完全平稳）。
- 当 $0 < d < 1$：权重符号交替且按幂律缓慢衰减，既消除了单位根漂移，又保留了对历史价格水平的长记忆（例如 $d^* \approx 0.3\text{--}0.4$ 时，与原始价格的相关性仍可高达 0.90 以上）。

### 2. 固定宽度窗口法（FFD: Fixed-Width Window FracDiff）

扩展窗口法会随时间 $t$ 增长导致起点权重漂移；López de Prado 在 *AFML* 中推荐 **FFD**：设定权重截断阈值 $\tau$（如 $10^{-5}$），只保留满足 $|\omega_k| \ge \tau$ 的前 $L$ 项并固定窗口长度：

$$\tilde{X}_t^{(d)} = \sum_{k=0}^{L-1} \omega_k X_{t-k}$$

这保证了所有样本点都在完全一致的滤波器下生成，避免引入时变漂移。

## 实战应用

1. **寻找最小平稳阶数 $d^*$**：
   - 在训练集内从 $d = 0.05$ 到 $1.0$ 以步长 $0.05$ 扫描 FFD 序列，对每个 $d$ 运行 ADF 单位根检验。
   - 选取刚好跨越 $p < 0.01$（或 $0.05$）临界值的最小 $d^*$（典型金融对数价格序列 $\ln P_t$ 的 $d^* \in [0.25, 0.45]$）。
2. **多尺度特征输入**：
   - 不要用单一 $d^*$ 替换所有特征；可在同一套特征中同时保留一阶收益率（$d=1$，捕捉短期冲击）与最小平稳分数阶差分（$d=d^*$，捕捉价格所处的相对历史水位）。
3. **先取对数再做 FFD**：
   - 对价格序列应先取 $\ln P_t$ 再做分数阶差分，消除指数级名义价格膨胀导致的异方差影响。
4. **FFD 权重计算参考实现（AFML 标准算法）**：
   ```python
   import numpy as np

   def get_weights_ffd(d: float, thres: float = 1e-5) -> np.ndarray:
       w = [1.0]
       k = 1
       while True:
           w_k = -w[-1] / k * (d - k + 1)
           if abs(w_k) < thres:
               break
           w.append(w_k)
           k += 1
       return np.array(w[::-1]).reshape(-1, 1)
   ```
   将返回的权重向量与对数价格滑动窗口做点积，即可得到严格因果、无未来函数的 FFD 特征序列。

## 失效方式与常见误区

- **使用全样本或测试集来搜索最优 $d^*$**：如果在包含样本外数据的全序列上找 $d^*$，会造成轻微的信息泄露；$d^*$ 必须在样本内（或训练集）确定并固定应用到样本外。
- **使用扩展窗口法（Expanding Window）导致早期样本失真**：序列开头有效记忆长度不足时，统计分布与后期样本不可比，必须丢弃前 $L-1$ 个预热期（Burn-in）样本。
- **以为 FFD 能自动产生 Alpha**：分数阶差分只是「更保真的特征预处理」，它把价格水平信息合法地喂给树模型或线性模型，但若价格本身没有可预测结构，模型依然不会凭空盈利。

## 关联卡片

- [协整检验：Engle-Granger 与 Johansen](cointegration-engle-granger-johansen.md) · [三栏位标签与元标签](triple-barrier-and-meta-labeling.md) · [特征重要性 MDI/MDA/SFI](feature-importance-mdi-mda-sfi.md) · [机器学习基础](machine-learning.md)
