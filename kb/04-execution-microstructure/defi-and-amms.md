---
id: exec-defi-and-amms
title: "面向量化的 DeFi 与 AMM"
domain: 04-execution-microstructure
subdomain: onchain
kind: concept
markets: [crypto-spot, crypto-perp, defi]
tags: [onchain, microstructure, defi-and-amms]
evidence: practitioner
sources:
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "Uniswap v2 式的池子持有两种代币，储备分别为 x 和 y，并保持二者乘积不变。价格为 y / x。买入代币 X 会移出 X、加入 Y，于是价格沿曲线移动：大额交易会大幅推动价格（**价格冲击**）。"
---

# 面向量化的 DeFi 与 AMM

## 恒定乘积 AMM（x · y = k）

Uniswap v2 式的池子持有两种代币，储备分别为 x 和 y，并保持二者乘积不变。价格为 y / x。买入代币 X 会移出 X、加入 Y，于是价格沿曲线移动：大额交易会大幅推动价格（**价格冲击**）。

**例子：**池子里有 100 ETH 和 300,000 USDC（k = 30,000,000，价格 3,000）。买入 10 ETH：新的 x = 90，新的 y = 30,000,000 / 90 ≈ 333,333 → 你支付约 33,333 USDC，平均**每 ETH 3,333**，比起始价格高约 11%（未计池子手续费）。

## 无常损失（LP 是在卖出波动率）

流动性提供者赚取手续费，但价格变动时会相对于单纯持有代币亏损，因为池子会自动卖出涨的、买入跌的。

价格变动倍数为 r 时：**IL = 2√r / (1 + r) − 1**

| 价格变动 | 无常损失 |
|---|---|
| ±25%（r = 1.25） | −0.6% |
| 2 倍（r = 2） | −5.7% |
| 4 倍（r = 4） | −20% |

做 LP 在经济上类似于**卖出期权**：稳定的手续费收入，大幅波动时亏损。集中流动性的 AMM（Uniswap v3 式）会同时放大手续费和这种有效的空头波动率暴露。

## MEV（最大可提取价值）

由于待处理的交易在被打包进区块之前是可见的，区块构建者和机器人可以通过安排交易顺序获利：
- **套利：**让 DEX 价格与 CEX 价格重新对齐（有益，使市场更有效）
- **三明治攻击：**在大额兑换之前买入、之后立即卖出（让受害者付出代价）
- **清算：**抢先清算抵押不足的贷款以获得奖励

保护自己的方法：设置严格的滑点限制、使用私有交易中继、把大额兑换拆分。

## 借贷市场与资金费率

DeFi 中的借贷利率和永续合约资金费率，是加密版的利率套息，也是[资金费率策略](../02-strategies/crypto/funding-rate-basis.md)的基础。
