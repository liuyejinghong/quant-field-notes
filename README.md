# Quant Field Notes · 量化实战知识库（AI Agent 外挂版 & 开源底座）

**不卖课，不吹圣杯，先写清楚怎么会亏钱。**  
收录 **231 篇**经过去水提纯的量化实战知识卡，覆盖数理基础、指标因子、多资产策略、回测验真、盘口微结构、风控仓位与历史暴雷复盘——**一份知识底座，同时服务人类深度阅读与 AI Agent 按需调用。**

> ### 🔀 两种打开方式，按需直达
> - **📖 人类在线阅读（推荐）**：直接打开 **[Quant Field Notes 在线网页版](https://liuyejinghong.github.io/quant-field-notes-web/)** — 无需克隆或安装，浏览器即享交互式知识图谱、正文术语悬停预览、反向链接、数学公式与全站秒搜。
> - **🤖 给 AI Agent 装上外挂经验库（本仓库）**：适配 **Antigravity / Claude Code / Cursor / Codex** 等任意 Agent，30 秒接入，按需检索最相关的 1–3 张卡片，不塞爆上下文窗口。

[在线网页版](https://liuyejinghong.github.io/quant-field-notes-web/) · [完整目录](INDEX.md) · [Agent 路由地图](llms.txt) · [查库 Skill](skill/SKILL.md) · [扫库 Skill](skills/kb-scan/SKILL.md) · [入库规范](SCHEMA.md) · [来源与协议](sources/README.md)

---

## 为什么值得给你的 AI Agent 装上这座知识库？

1. **反自欺优先，强制写清失效边界**：AI 写策略最容易顺着你的提示词“编出漂亮回测”。本库每张策略、指标与风控卡片都标明证据等级（学术同行评审 / 实证复盘 / 从业者共识），并强制单列**「失效方式与反面证据」**，帮 Agent 第一时间识别重绘指标、未来函数、幸存者偏差与过拟合幻觉。
2. **按需精准拿取，绝不塞爆上下文**：不把几十万字硬塞进系统提示词。Agent 收到量化问题时，先用极薄的技能路由触发检索，只加载最匹配的 **1–3 张卡片**（甚至只读指定章节），既省 Token 又显著降低长上下文注意力衰减。
3. **零平台绑定，双引擎本地检索**：纯 Markdown + 零第三方依赖 Python 标准库，任何支持 Skill 或命令行的 Agent 开箱即用；如果需要更强的中文口语语义召回或原生 MCP，可一键叠加开源本地检索引擎 [`tobi/qmd`](https://github.com/tobi/qmd)。

---

## 30 秒接入你的 AI Agent

### 1. 克隆仓库并挂接为 Agent Skill（通用推荐）

```bash
git clone https://github.com/liuyejinghong/quant-field-notes.git
cd quant-field-notes

# 注册零依赖命令行检索工具（仅需 Python 3.10+）
mkdir -p ~/.local/bin
ln -sfn "$(pwd)/scripts/kb.py" ~/.local/bin/quant-kb

# 按你使用的 AI 工具挂接查库 Skill（任选其一或多个）
ln -sfn "$(pwd)/skill" ~/.gemini/config/skills/quant-field-notes   # Antigravity / Gemini
ln -sfn "$(pwd)/skill" ~/.claude/skills/quant-field-notes          # Claude Code
ln -sfn "$(pwd)/skill" ~/.agents/skills/quant-field-notes          # Codex / 通用 .agents 生态

# （可选）挂接批量扫库与开源源码审计入库 Skill（kb-scan）
ln -sfn "$(pwd)/skills/kb-scan" ~/.gemini/config/skills/kb-scan    # Antigravity / Gemini
ln -sfn "$(pwd)/skills/kb-scan" ~/.claude/skills/kb-scan           # Claude Code
ln -sfn "$(pwd)/skills/kb-scan" ~/.agents/skills/kb-scan           # Codex / 通用 .agents 生态
```

挂接完成后，在任意项目里直接对 Agent 说：
- *“先查一下量化知识库，看看这个指标有没有重绘或过拟合先例”*
- *“对照知识库里的回测引擎失真和反过拟合清单，帮我审一遍这套策略代码”*
- *“检索知识库里关于零费率做市、挂单队列和逆向选择的实战经验”*
- *“用 kb-scan 扫描一下可转债双低策略领域，先出三分流提案再入库”*（挂接 `kb-scan` 后可用）
- *“用 kb-scan 审计这个 GitHub 量化仓库的源码，把核心机制和失效边界沉淀进知识库”*（挂接 `kb-scan` 后可用）

Agent 会自动调用检索工具精准定位并读取对应卡片，或在执行 `kb-scan` 时按“存量盘点与源码审计 → 三分流提案确认 → 按规范入库过门禁 → 独立编辑复核”三阶段沉淀新知识。

### 2. 升级本地混合语义检索 + MCP（可选，推荐重度用户）

如果你希望支持更自然的中文口语提问（BM25 + 本地向量 + 重排，零云端 API、原生支持 MCP），接入开源项目 [`tobi/qmd`](https://github.com/tobi/qmd)：

```bash
qmd collection add "$(pwd)/kb" --name quant-field-notes
qmd embed
qmd query "做市时一直被大单扫穿怎么降低逆向选择" -c quant-field-notes -n 5
```

`skill/SKILL.md` 已内置自动检测：本地装了 `qmd` 时优先走语义混合检索，未安装时自动平滑回退到零依赖 `quant-kb`。

### 3. 命令行直接检索（零依赖）

```bash
# 查看 9 大主题总览（极薄输出）
python3 scripts/kb.py map

# 中英双语检索（内置量化同义词 + 字段加权 BM25）
python3 scripts/kb.py query "止损 跳空 滑点" --top 5
python3 scripts/kb.py query "overfitting DSR PBO" --top 5
python3 scripts/kb.py query "资金费率 基差" --domain 02-strategies --top 5

# 精准读取单张卡片或指定章节
python3 scripts/kb.py show bt-engine-realism-pitfalls
python3 scripts/kb.py show strat-funding-rate-basis --section "失效方式"

# 新增或修改卡片后重建索引并跑全量质量门禁
python3 scripts/kb.py build
python3 scripts/kb.py lint --strict
```

---

## 九大知识主题（231 篇）

> 想在浏览器里直接翻阅、看交互式知识图谱和悬停概念卡片？点右侧链接直达在线网页版对应版块。

| 主题版块 | 核心内容 | 篇数 | 在线阅读 |
| :--- | :--- | ---: | :--- |
| **数理基础与术语** | 概率统计、时间序列、协整/OU/Hurst/卡尔曼/GARCH、期权定价与 Heston/SABR/QuantLib、ML 防泄露与 90+ 术语表 | 19 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/01-foundations/) |
| **策略家族百科** | 股票（含信息扩散/动量溢出与 Lazy Prices、中国量化策略图谱与微盘/DMA 危机）、多资产（含 CTA 架构与股债跨资产传导）、商品、外汇、加密、期权（含备兑/车轮与期权→现货传导）、盘口微结构与预测市场 79 篇策略拆解 | 79 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/02-strategies/) |
| **回测验证与反过拟合** | 12 大回测陷阱、事件研究（CAR/BHAR/聚簇检验）、VectorBT 模拟假设、撮合失真、A 股回测撮合真实度（T+1/分板涨跌停/费率）、六层反过拟合审计与亏损病因体检 | 17 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/03-backtesting-validation/) |
| **执行微结构与盘口** | Maker-First 降费、Markout 审计、CFM 母单传播子与衰减、NASDAQ 收盘竞价、美股 T+1/PDT/LULD 与期权 OCC 清算、有效价差/Rule 605 与 PFOF 路由、Polymarket 套利、零费率做市、A-S/GLFT 与链上安全/LVR/MEV、A 股程序化交易报告与高频认定 | 24 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/04-execution-microstructure/) |
| **风控与仓位组合** | 凯利公式、波动率拖累与再平衡溢价、马丁格尔 / DCA / 反马丁、回撤熔断、止损几何、HRP/NCO、MVO 收缩与 CFM 随机矩阵 RMT/RIE 协方差去噪 | 13 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/05-risk-portfolio/) |
| **量化系统与架构** | 零到一系统蓝图、实盘 OMS 对账恢复、Pod Shop vs Single Book 机构架构、GitHub 开源全景、国内期货 CTA 与 QMT/miniQMT 券商终端、Passivbot/Nautilus/HftBacktest/LEAN 与一人对冲基金 | 27 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/06-research-systems/) |
| **真实暴雷与实证复盘** | Knight Capital、LTCM、Volmageddon XIV、2010 闪崩、2014 一篮子期权监管尸检、加密 3·12/FTX、2024 日元套息、公开实盘尸检与 A 股异象复现审计 | 18 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/07-postmortems-cases/) |
| **AI 辅助研究工作流** | 7 步量化研究流水线、独立挑刺审查清单、实盘安全护栏、数据质量 SOP 与变更控制规范 | 10 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/08-agent-workflows/) |
| **技术指标与因子库** | WQ101/Alpha158、因子预处理/再标准化/中性化流水线、公式化因子自动挖掘（GP/RL/LLM）、多档 OFI/Hawkes/Queue-Reactive、Ehlers 滤波、足迹图与网红指标排雷 | 24 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/09-indicators-factors/) |

---

## 生态与配套项目

| 项目 | 定位 |
| :--- | :--- |
| **[quant-field-notes](https://github.com/liuyejinghong/quant-field-notes)**（本仓） | 纯 Markdown 知识底座 + 零依赖 CLI/严格质检门禁 + AI Agent 外挂 Skill |
| **[quant-field-notes-web](https://github.com/liuyejinghong/quant-field-notes-web)** · [在线访问](https://liuyejinghong.github.io/quant-field-notes-web/) | 面向人类阅读的解耦 Quartz 4 静态站：自动内联概念互链、交互式知识图谱与反向链接 |
| **[overfit-guard](https://github.com/liuyejinghong/overfit-guard)**（[Field Lab](https://github.com/liuyejinghong/field-lab)） | 配套可执行 6 层反过拟合统计检测器（PSR/DSR、CSCV-PBO、Hansen SPA、参数高原、跨标的零重调） |
| **[trade-autopsy](https://github.com/liuyejinghong/trade-autopsy)**（[Field Lab](https://github.com/liuyejinghong/field-lab)） | 配套可执行交易亏损病因体检工具（Implementation Shortfall、MAE/MFE、Edge Ratio、插针扫损、Purged K-Fold） |

---

## 协议与致谢 / License & Attribution

- **代码（`scripts/`、`tests/`、`.github/`）**：[MIT License](LICENSE)。
- **文档与知识卡（`kb/`、`templates/`、`sources/`、`skill/`、`skills/`）**：[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。
- **上游致谢**：本库在严格遵守原始开源协议前提下，去壳改编并综合提炼自 [awesome-claude-trading](https://github.com/RitOnchain/awesome-claude-trading)（CC BY 4.0）、[tradermonty/claude-trading-skills](https://github.com/tradermonty/claude-trading-skills)（MIT）、[stefan-jansen/machine-learning-for-trading](https://github.com/stefan-jansen/machine-learning-for-trading)（MIT）、[nkaz001/hftbacktest](https://github.com/nkaz001/hftbacktest)（MIT）、[je-suis-tm/quant-trading](https://github.com/je-suis-tm/quant-trading)（Apache-2.0）、[rolling-panda-san/notebooks](https://github.com/rolling-panda-san/notebooks)（MIT）、[pst-group/pysystemtrade](https://github.com/pst-group/pysystemtrade)（GPL-3.0）等开源社区资产；完整来源与协议清单见 [sources/README.md](sources/README.md)。
