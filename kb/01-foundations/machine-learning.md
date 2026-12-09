---
id: found-machine-learning
title: "交易者的机器学习（不自欺版）"
domain: 01-foundations
kind: concept
markets: [multi-asset]
tags: [foundations, math, machine-learning]
evidence: peer-reviewed
sources:
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "机器学习在金融中既强大又危险：市场噪声大，数据有限，未来也不像过去。关键技能不是花哨的模型，而是**验证**。"
---

# 交易者的机器学习（不自欺版）

机器学习在金融中既强大又危险：市场噪声大，数据有限，未来也不像过去。关键技能不是花哨的模型，而是**验证**。

---

## 核心问题：信噪比

在图像识别中信号很强。在收益预测中，可预测的部分非常小（1% 的 R² 都可能很有价值）。灵活的模型会欣然记住噪声。

## 偏差–方差权衡

- **高偏差：**太简单，错过真实结构（欠拟合）。
- **高方差：**太灵活，拟合了噪声（过拟合）。
- 金融通常更惩罚方差，所以偏好简单、带正则化的模型。

## 正则化

Ridge（L2）把系数向零收缩；Lasso（L1）把很多系数直接设为零（特征选择）。二者都用一点偏差换来大幅降低的方差。

## PCA

在许多相关序列中，找出解释大部分变化的少数几个方向（例如数百只股票背后的「市场」「行业」「利率」因子）。用于[统计套利](../02-strategies/equities/pca-statistical-arbitrage.md)、收益率曲线建模和风险模型。

## 正确的验证方式

| ❌ 错误 | ✅ 正确 |
|---|---|
| 在时间序列上用随机 K 折交叉验证 | **滚动前推**或**清除 + 禁运**的交叉验证 |
| 用未来数据计算特征（全样本 z 分数） | 只用扩展/滚动窗口 |
| 在测试集上调参，然后报告测试集结果 | 训练 / 验证 / 从未碰过的测试集分开 |
| 训练和测试的标签重叠 | 清除重叠样本 + 禁运 |
| 报告准确率 | 报告**扣除成本后**的盈亏、夏普、换手率 |

工具：quants.md 上的 ML4T skills 把防泄露的机器学习与验证打包成 Claude 技能；/walkforward 命令 自动执行滚动前推测试。

## 一个靠谱的机器学习研究循环

1. 从一个不用机器学习的**基线**开始（例如简单的动量规则）。
2. 一次加入一类特征；每一类都必须有经济逻辑。
3. 先用带正则化的线性模型。只有线性模型明显有效时才尝试树模型/提升方法。
4. 滚动前推、扣除成本，与基线比较。如果机器学习在样本外跑不赢基线，就保留基线。

## 延伸阅读

- López de Prado，*Advances in Financial Machine Learning*（Wiley，2018）
- Jansen，*Machine Learning for Algorithmic Trading*（Packt，第 2 版，2020）
- 更多见书籍和 [hft.md 量化书架](https://hft.md/quant-books/)

---

**下一页：**[🎢 期权数学 →](options-math.md)
