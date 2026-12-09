# SCHEMA — 知识卡格式、证据分级与维护协议

本文件定义 `quant-field-notes` 的卡片结构、证据等级与入库/巡检门禁，确保知识库在长期迭代后依然保持**人类易扫读、Agent 低开销精准命中、零私有信息泄露**。

---

## 1. YAML Frontmatter 规范（所有 `kb/**/*.md` 强制要求）

```yaml
---
id: domain-short-slug           # 全局唯一英文 kebab-case ID
title: "卡片中文标题"             # 简明清晰，不加无意义前缀
domain: 03-backtesting-validation # 必须与 kb/ 下的一级目录名完全一致
subdomain: engine-realism       # 可选，二级主题标签
kind: pitfall                   # strategy | concept | pitfall | case-study | architecture | checklist | glossary | tooling | indicator
markets: [crypto-perp, equities]# 可选，适用市场列表
tags: [backtesting, slippage]   # 英文小写检索关键词（3-8 个）
evidence: empirical             # peer-reviewed | empirical | practitioner | heuristic
sources:
  - "Author (Year), Title / URL"
updated: 2026-12-10             # YYYY-MM-DD
summary: "一句话核心判断（直接渲染进 INDEX.md 与 llms.txt，控制在 120 字内）。"
---
```

---

## 2. 证据等级定义

| 等级 | 含义 | 典型来源 |
| :--- | :--- | :--- |
| `peer-reviewed` | 经同行评审学术期刊或广泛复现的经典数理/金融定理 | RFS / JFE / JPM / QF 论文、经典概率统计定理 |
| `empirical` | 基于公开真实数据、实盘账本或可复现消融实验的定量发现 | 公开实盘尸检、定量消融研究、带真实数据的开源复盘 |
| `practitioner` | 从业者工程共识、架构最佳实践与系统检查清单 | 成熟开源框架架构经验、风控与执行护栏规范 |
| `heuristic` | 经验法则或初步假设，尚未经过严格样本外检验 | 早期市场观察、待证伪思路 |

---

## 3. 正文写作约定

1. **判断先行**：标题下方立即用 `> **核心判断**：...` 给出最关键的结论。
2. **篇幅克制**：单张卡片控制在 **80–300 行**（`glossary.md` 除外）；超过 380 行会触发 `lint` 告警，应拆分为多张原子卡。
3. **必须写清失效方式**：任何策略、因子或工程方案，必须显式列出适用边界与失效条件，杜绝只吹收益不谈死因。
4. **纯标准相对链接**：站内互链统一用相对 Markdown 路径 `[标题](../dir/file.md)`，不使用 Obsidian 专属 `[[wikilink]]`，保证 GitHub、Obsidian 与所有 Agent 均能原生解析。
5. **脱敏与隐私红线**：所有来自实盘或私有研究的经验，必须抽象为通用机制与规律；严禁写入私钥、Token、本机绝对路径、实盘实例名、私有策略参数或账户明细。

---

## 4. 入库与巡检流程

1. 选用 `templates/` 中对应模板在 `kb/<domain>/` 新建或更新卡片；
2. 在 [sources/README.md](sources/README.md) 补充来源登记，在 [LOG.md](LOG.md) 追加一行变更记录；
3. 运行构建与严格门禁：
   ```bash
   python3 scripts/kb.py build
   python3 scripts/kb.py lint --strict
   python3 -m unittest discover -s tests -v
   ```
4. `lint --strict` 必须 0 error 才允许提交推送。
