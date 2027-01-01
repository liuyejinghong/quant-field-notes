# SCHEMA — 知识卡格式、证据分级与排版权威规范

本文件是 `quant-field-notes` 的**唯一权威规范（Single Source of Truth）**，定义卡片结构、证据分级、排版卫生、引文溯源与机械门禁，所有 Skill（`ask-ethan`、`ethan-scan` 及本地编排脚本）均直接引用本文件，不再各自维护副本。

---

## 1. YAML Frontmatter 规范（所有 `kb/**/*.md` 强制要求）

```yaml
---
id: domain-short-slug             # 全局唯一全小写 kebab-case ID
title: "卡片中文标题"               # 简明清晰，不加无意义前缀
domain: 03-backtesting-validation # 必须与 kb/ 下的一级目录名完全一致
subdomain: engine-realism         # 可选，二级主题标签
kind: pitfall                     # strategy | concept | pitfall | case-study | architecture | checklist | glossary | tooling | indicator
markets: [crypto-perp, equities]  # 可选，适用市场列表
tags: [backtesting, slippage]     # 3–12 个全小写 kebab-case 英文检索词
evidence: empirical               # peer-reviewed | empirical | practitioner | heuristic
sources:                          # 新增/修改卡片强制非空，逐条列明一手来源
  - "Author (Year), Title, Journal/URL"
updated: 2026-12-11               # YYYY-MM-DD
summary: "一句话核心判断（直接渲染进 INDEX.md 与 llms.txt，推荐 ≤120 字，上限 150 字）。"
---
```

### 1.1 知识库胶囊 `kb_capsules.json`（`kb_capsules/v1`）

供外部 Agent 0-Token 触发路由的极简反证胶囊表，由纯标准库离线脚本 `python3 scripts/build_kb_capsules.py`（或 `python3 scripts/kb.py build`）从已发布卡片 frontmatter 的 `id` / `title` / `summary` / `sources` / `tags` / `updated` 确定性编译：

- 顶层：`schema_version: "kb_capsules/v1"`、`generated_at`（取最新卡片更新日，保证重建字节一致）、`base_url`、`count`、`tag_vocabulary`（22 项受控标签，含中英文说明）、`capsules`。
- 每条：`id`、`url`（相对 `base_url` 的文档直达路径）、`title`（≤24 字）、`trigger_tags`（1–3 个，⊆ `scripts/capsule_taxonomy.json` 22 项封闭词表）、`one_line_rule`（≤40 字）、`evidence_ref`（≤60 字）、`lang`、`updated_at`。
- 硬约束（脚本 `--check` 与 `kb.py gate` 强制）：无空/重复 `id`、无空 `url`、标签全部命中词表、总文件 ≤250 KB（目标 ≤200 KB）；`kb_capsules.json` 为生成物，**禁止手改**。

---

## 2. 证据等级定义

| 等级 | 含义 | 典型来源 |
| :--- | :--- | :--- |
| `peer-reviewed` | 经同行评审学术期刊或广泛复现的经典数理/金融定理 | RFS / JFE / JF / QJE / JPM / QF 论文、经典数理定理 |
| `empirical` | 基于公开真实数据、实盘账本或可复现消融实验的定量发现 | 公开实盘尸检、定量消融研究、带真实数据的开源复盘 |
| `practitioner` | 从业者工程共识、架构最佳实践与系统检查清单 | 成熟开源框架源码审计、风控与执行护栏规范 |
| `heuristic` | 经验法则或初步假设，尚未经过严格样本外检验 | 早期市场观察、待证伪思路 |

---

## 3. 正文结构、排版卫生与溯源纪律

1. **判断先行**：标题下方紧跟 `> **核心判断**：...` 给出最关键结论。
2. **篇幅与信息密度**：以**字符密度与完整性**为先，非术语卡正文不少于 `750` 字符；推荐控制在 **80–300 行**，超过 **380 行**触发 `lint --strict` 告警（应拆分为多张原子卡）；不要为凑短行数删减关键反例或失效边界。
3. **强制失效边界**：除 `glossary`（术语表）与 `case-study`（通篇即暴雷/尸检复盘）外，必须包含实质性的 H2 章节（标题含 `失效` / `陷阱` / `局限` / `边界` / `反面` / `风险`），严禁只吹收益不谈死因。
4. **纯标准相对链接**：站内互链放在 `## 关联卡片` 并统一使用相对 Markdown 路径 `[标题](../dir/file.md)`，禁用 Obsidian `[[wikilink]]`。
5. **脱敏与隐私红线**：抽象为通用机制与规律；严禁写入私钥、Token、本机绝对路径（含 macOS/Linux/Windows 用户目录路径）、私有项目/实例名、私有策略参数或会话过程残留语（如“本会话”“本次审计”）。
6. **CommonMark 粗体与 KaTeX `$` 卫生（机械门禁强制检查）**：
   - 将 `：` 与 `“...”` 放在粗体之外：写 `**术语**：解释`、`“**概念**”`，不写 `**术语：**解释` 或 `**“概念”**`；
   - 粗体以 `）` 结尾且紧跟中文或字母时，在 `**` 后加空格（`**术语（Abbr）** 用于`）或把括号放在粗体外（`**术语**（Abbr）用于`）；
   - 正文美元金额转义为 `\$`（如 `\$75M`、`\$500–\$1,000`）；行内代码反引号内写裸 `$`（`` `$100` ``）；严禁在行内 `$ ... $` 数学公式或反引号内混入 `\$`；
   - 数学公式一律使用标准 LaTeX 命令（如 `$\nu$`），禁止混入裸 Unicode 希腊字母。
7. **引文锚点纪律（防记忆外推）**：正文中出现的每一位作者、年份、期刊卷期页码、实证数字与开源源码断言，**必须有对应的 `sources` 登记与本轮一手工具输出支撑**；无法核实的数字、市场归属或闭式系数一律省略或留给待核清单，宁可少写也绝不凭记忆顺手补全。

---

## 4. 入库与统一门禁流程

1. 选用 `templates/` 中对应模板在 `kb/<domain>/` 新建或更新卡片；
2. 同步更新 [sources/README.md](sources/README.md)、[LOG.md](LOG.md)（按卡片 ID + 一行索引精炼记录，避免复抄正文公式造成双处维护）与 [README.md](README.md) 篇数，并按需在 [scripts/synonyms.json](scripts/synonyms.json) 增补高信号双语别名；
3. 运行全仓统一门禁（构建 + 严格检查 + 改动卡结构校验 + 全部 3 套单元测试）：
   ```bash
   python3 scripts/kb.py gate --changed
   ```
4. 全部退出码 `0`（0 errors、0 warnings、全部测试通过）并通过独立只读审查后，才允许提交推送。
5. **默认授权协议**：后续全部新增与修改的代码、原创文档、知识卡及汇编默认适用 `MITNC-1.0`（见 [LICENSE](LICENSE)）；若某篇卡片确需改编自第三方 `CC BY` 等协议资产，须在 `sources` 中明确标注上游来源与原协议，并在 `LICENSE` 上游例外段登记。
