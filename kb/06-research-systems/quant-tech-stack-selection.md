---
id: sys-quant-tech-stack-selection
title: "量化系统 10 维度技术选型指南"
domain: 06-research-systems
subdomain: tooling
kind: architecture
markets: [crypto-perp, crypto-spot, equities, multi-asset]
tags: [tech-stack, backtesting, duckdb, parquet, pandas, polars, freqtrade, nautilus, vectorbt]
evidence: practitioner
sources:
  - "Practitioner cross-evaluation of open-source quant frameworks and storage/compute stacks"
updated: 2026-12-10
summary: "用成熟开源组件搭建量化研究栈，不为基础设施重造轮子：Pandas 研究 + Polars ETL + Parquet/DuckDB 存储 + 薄研究引擎配合专业执行仿真框架做交叉验证。"
---

# 量化系统 10 维度技术选型指南

> **核心判断**：单人或小团队做量化，最致命的时间浪费是“花 80% 精力重造通用基础设施”。原则是**核心研究层保持极薄可控，重型执行仿真、资金费建模与前视检测交给成熟开源框架交叉校验**。

---

## 1. 回测与研究引擎横向对比

| 框架 | 加密永续支持 | Funding 建模 | 多资产/组合 | 前视防护 | 推荐定位 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Freqtrade** | ✅ 原生 | ✅ 原生 | 部分 | ✅ 强 | 执行真实度验证 / dry-run / live bridge |
| **Nautilus Trader** | ✅ 原生 | 需扩展 | ✅ 强 | ✅ 强 | 后期高保真事件驱动升级（Rust 核心 + Python API） |
| **QuantConnect LEAN** | ✅ 原生 | ✅ 原生 | ✅ 强 | ✅ 强 | 全栈最完整，但单人维护偏重 |
| **VectorBT (OSS)** | 部分 | ❌ | ✅ 强 | 手动 | 高速向量化初筛与参数高原扫描 |
| **Backtrader / Zipline** | ❌ | ❌ | 股票为主 | 弱/部分 | 偏传统美股/旧生态，不适合加密永续 |

**为什么不要强行用交易 Bot 框架当因子研究核心**：Bot 框架的心智模型是“单交易对回调发单”，而因子研究需要“横截面排序 → IC 诊断 → 组合权重 → 滚动前推”。最佳实践是**薄自研研究层 + 成熟执行框架交叉校验**（同一组信号在两边跑，净值差超阈值即报警查 Bug）。

---

## 2. 其余关键维度推荐组合

| 维度 | 推荐默认方案 | 取舍理由 |
| :--- | :--- | :--- |
| **数据处理** | **Pandas（研究默认）+ Polars（重型 ETL）** | Alphalens / QuantStats / scikit-learn 均原生吃 Pandas，研究层省去反复转换；大文件清洗交 Polars。 |
| **历史数据存储** | **Parquet + DuckDB** | 零运维单文件列存，DuckDB 直接 SQL 聚合数百万根 K 线，初期无需重型时序数据库。 |
| **因子诊断** | **Alphalens / 自建轻量 IC 管线** | 独立交叉核验 IC / Rank IC、分层收益与换手。 |
| **组合优化** | 初期规则化分配（等权/反波动率/风险平价），有稳健 Alpha 后再上 **CVXPY** | 避免在弱信号上做病态协方差矩阵求逆。 |
| **参数与实验管理** | **Optuna + 结构化实验台账（JSONL/YAML）** | 记录全量试验池 $N_{\text{total}}$ 以支撑后续 DSR/PBO 审计。 |
| **交易所接入** | 单所主力先用官方 SDK，多所再引入 **CCXT** | 官方 SDK 对永续合约特殊订单类型（Post-Only/Reduce-Only/条件单）语义更精准。 |
| **监控与部署** | **Docker Compose + 结构化日志 + 轻量指标告警** | 个人 VPS 够稳够简，避免过早引入 Kubernetes / Kafka。 |

---

## 关联卡片

- [加密量化系统五层架构总图](crypto-quant-five-layer-architecture.md)
- [AI Agent 加密量化技术栈与确定性边界](ai-agent-quant-boundaries.md)
- [量化数据源、券商 API 与免费替代清单](data-sources-and-brokers.md)
- [开源量化生态项目横向评析](open-source-quant-projects-landscape.md)
- [零到一交易系统装配蓝图：Reuse / Buy / Own 三分红线、四赛道最小栈与渐进交付门禁](zero-to-one-trading-system-blueprint.md)
