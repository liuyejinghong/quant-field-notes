---
id: exec-onchain-data
title: "链上数据"
domain: 04-execution-microstructure
subdomain: onchain
kind: concept
markets: [crypto-spot, crypto-perp, defi]
tags: [onchain, microstructure, onchain-data]
evidence: practitioner
sources:
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "区块链是公开的数据库：每一笔转账、兑换和清算都有记录。这是一个独特的数据源，但网上看到的大多数「链上阿尔法」都是未经检验的故事。像对待其他信号一样对待它：假设 → 诚实的回测。"
---

# 链上数据

区块链是公开的数据库：每一笔转账、兑换和清算都有记录。这是一个独特的数据源，但网上看到的大多数「链上阿尔法」都是未经检验的故事。像对待其他信号一样对待它：假设 → 诚实的回测。

## 你能衡量什么

| 类别 | 例子 | 典型用途 |
|---|---|---|
| 资金流 | 交易所流入/流出、稳定币铸造、跨链桥流量 | 供需压力、风险偏好开启/关闭 |
| 持有者 | 巨鲸钱包余额、持有集中度、聪明钱钱包 | 仓位、拥挤度 |
| 衍生品 | 资金费率、持仓量、强平、基差 | 杠杆与拥挤；套息交易 |
| DeFi | TVL、DEX 成交量、借贷利用率、收益率 | 板块轮动、套息 |
| 供应 | 代币解锁、归属计划、排放 | 可预测的抛压 |
| 网络 | 活跃地址、手续费、交易数 | 长周期的估值故事（证据薄弱） |

## 证据检查

- **有一定证据 / 机制清晰：**资金费率与基差（套息）、强平连锁反应（短期）、代币解锁（供应事件）、稳定币流动（流动性）。
- **证据薄弱或不一致：**「活跃地址预测价格」、大多数链上「估值比率」、跟踪单个巨鲸。
- 一定要检查：数据在**当时**是否可得（没有修订）？标签（例如「交易所钱包」）是否是**事后**才加上的？

## 免费数据源

- DEX/池子数据：DexPaprika MCP（无需密钥）
- 市场数据：CoinGecko MCP（无需密钥）
- DeFi 指标：defillama-skills
- 跨链分析：Bitquery MCP
- 永续合约历史：0xArchive MCP
- 原始合约状态：onchain-mcp
- 巨鲸与聪明钱追踪（含加密）：[hft.md/insider](https://hft.md/insider/)

更多见[数据源](../06-research-systems/data-sources-and-brokers.md)。
