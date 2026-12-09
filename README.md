# Quant Field Notes · 量化实战知识库

**Structured, on-demand quantitative trading knowledge base for humans and AI agents.**  
面向人类与 AI Agent 的结构化量化交易知识库：按需检索、零上下文膨胀、双语 BM25 CLI、带证据分级与反面失效记录。

[完整目录 INDEX.md](INDEX.md) · [Agent 路由地图 llms.txt](llms.txt) · [入库规范 SCHEMA.md](SCHEMA.md) · [外挂技能 skill/SKILL.md](skill/SKILL.md) · [来源登记 sources/README.md](sources/README.md)

---

## 为什么建这个库 / Why This Exists

1. **拒绝上下文塞爆（Progressive Disclosure）**：把几百篇资料塞进提示词不仅烧 Token，还会拉低安全与准确率。本库采用 **L1 极薄 Skill 触发 → L2 毫秒级 CLI 检索 → L3 只读 1–3 张原子卡** 的按需拿取架构。
2. **去平台绑定（Agent-Agnostic）**：彻底剔除特定客户端的专有命令、聊天按钮与广告外壳，纯 Markdown + YAML Frontmatter + 零依赖 Python 标准库脚本，任何 Agent（Antigravity / Claude Code / Codex / Cursor）与人类（GitHub / Obsidian）开箱即用。
3. **反自欺与证据导向（Evidence & Failure First）**：每张策略与方法论卡片都显式标注证据等级（`peer-reviewed` / `empirical` / `practitioner` / `heuristic`）以及**失效方式与反面证据**，同时收录硬核实盘尸检与证伪案例。

---

## 8 大量化知识域 / Knowledge Domains

| 域目录 | 领域 | 覆盖内容 |
| :--- | :--- | :--- |
| `kb/01-foundations/` | 数理基础与术语 | 概率、统计与多重检验、时间序列、ML 防泄露、期权数学、90+ 量化术语表 |
| `kb/02-strategies/` | 策略家族百科 | 45 个经典策略（股票 20、多资产 8、外汇 4、微结构 4、商品 3、加密 3、期权波动率 3） |
| `kb/03-backtesting-validation/` | 回测验证与反过拟合 | 12 大回测陷阱、引擎真实度 6 大失真、6 层反过拟合审计、改前亏损病因体检 |
| `kb/04-execution-microstructure/` | 执行微结构与链上机制 | Maker-First 与逆向选择、CEX 费率与交易对选择、DeFi/AMM 无常损失、MEV、预测市场 |
| `kb/05-risk-portfolio/` | 风控与仓位组合 | 仓位管理、凯利与分数凯利、回撤与崩盘数学 |
| `kb/06-research-systems/` | 量化系统与模型架构 | 研究栈 vs 执行栈、五层加密架构、10 维技术选型、Qlib/RD-Agent、加密因子层、树模型 vs Transformer、数据源清单 |
| `kb/07-postmortems-cases/` | 外部案例与实证尸检 | Nefedov (2026) 夏普消融与容量、外汇 7 个月尸检、假设证伪日志、Polymarket 135× 测量 Bug 尸检 |
| `kb/08-agent-workflows/` | AI 量化工作流与护栏 | 7 步研究流水线、独立挑刺审查清单、平台无关交易安全护栏、渐进式知识库范式 |

---

## 快速使用 / Quick Start

零第三方依赖（仅需 Python 3.10+ 标准库）：

```bash
git clone https://github.com/liuyejinghong/quant-field-notes.git
cd quant-field-notes

# 1. 查看领域总览（极薄输出）
python3 scripts/kb.py map

# 2. 中英双语按需检索（内置量化同义词 + 字段加权 BM25）
python3 scripts/kb.py query "止损 跳空 滑点" --top 5
python3 scripts/kb.py query "overfitting DSR PBO" --top 5
python3 scripts/kb.py query "资金费率 基差" --domain 02-strategies --top 5

# 3. 精准读取单卡或指定章节
python3 scripts/kb.py show bt-engine-realism-pitfalls
python3 scripts/kb.py show strat-funding-rate-basis --section "失效方式"

# 4. 修改或新增卡片后重建索引并跑严格门禁
python3 scripts/kb.py build
python3 scripts/kb.py lint --strict
```

### 挂载为任意 AI Agent 的外挂经验包

```bash
# 安装全局命令（可选）
mkdir -p ~/.local/bin
ln -sfn "$(pwd)/scripts/kb.py" ~/.local/bin/quant-kb

# 挂接为 Agent Skill（按你使用的工具任选其一或多个）
ln -sfn "$(pwd)/skill" ~/.gemini/config/skills/quant-field-notes
ln -sfn "$(pwd)/skill" ~/.claude/skills/quant-field-notes
ln -sfn "$(pwd)/skill" ~/.agents/skills/quant-field-notes
```

之后在任意项目中直接说“看看量化知识库里关于 XX 有什么经验”，Agent 会自动走 `quant-kb query` 精准定位并仅读取最相关的 1–3 张卡片。

---

## 配套实战工具 / Companion Field Lab Tools

本知识库负责**沉淀原理、反面证据与复盘经验**，与 [Field Lab](https://github.com/liuyejinghong/field-lab) 中的可执行审计工具形成闭环：

- [overfit-guard](https://github.com/liuyejinghong/overfit-guard)：6 层回测与试验池过拟合检测器（PSR/DSR、CSCV-PBO、Hansen SPA、参数高原、跨标的零重调测谎）。
- [trade-autopsy](https://github.com/liuyejinghong/trade-autopsy)：策略改前亏损病因体检（Implementation Shortfall、MAE/MFE 分型、Edge Ratio、插针扫损、游程检验、Purged K-Fold 元标签）。

---

## 协议与致谢 / License & Attribution

- **代码（`scripts/`、`tests/`、`.github/`）**：[MIT License](LICENSE)。
- **文档与知识卡（`kb/`、`templates/`、`sources/`、`skill/`）**：[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。
- **上游致谢**：部分基础策略、数理、回测、风控、链上与工作流卡片改编自 [@RitOnchain](https://github.com/RitOnchain) 的 [awesome-claude-trading](https://github.com/RitOnchain/awesome-claude-trading)（CC BY 4.0），已彻底移除 Claude Code 专属绑定、交互提示词按钮与站外引流，并重构为统一 Frontmatter 原子知识卡；详见 [sources/README.md](sources/README.md)。
