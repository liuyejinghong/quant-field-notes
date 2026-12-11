# Quant Field Notes · 量化实战知识库（AI Agent 外挂版 & 开源底座）

**不卖课，不吹圣杯，先写清楚怎么会亏钱。**  
收录 **245 篇**经过去水提纯的量化实战知识卡，覆盖数理基础、指标因子、多资产策略、回测验真、盘口微结构、风控仓位与历史暴雷复盘——**一份知识底座，同时服务人类深度阅读与 AI Agent 按需调用。**

> ### 🔀 两种打开方式，按需直达
> - **📖 人类在线阅读（推荐）**：直接打开 **[Quant Field Notes 在线网页版](https://liuyejinghong.github.io/quant-field-notes-web/)** — 无需克隆或安装，浏览器即享交互式知识图谱、正文术语悬停预览、反向链接、数学公式与全站秒搜。
> - **🤖 给 AI Agent 装上外挂经验库（本仓库）**：适配 **Antigravity / Claude Code / Cursor / Codex** 等任意 Agent，30 秒接入，按需检索最相关的 1–3 张卡片，不塞爆上下文窗口。

[在线网页版](https://liuyejinghong.github.io/quant-field-notes-web/) · [完整目录](INDEX.md) · [Agent 路由地图](llms.txt) · [Ask Ethan](skills/ask-ethan/SKILL.md) · [Ethan Scan](skills/ethan-scan/SKILL.md) · [Ethan Audit](skills/ethan-audit/SKILL.md) · [Ethan Diagnose](skills/ethan-diagnose/SKILL.md) · [入库规范](SCHEMA.md) · [来源与协议](sources/README.md)

---

## 为什么值得给你的 AI Agent 装上这座知识库？

1. **反自欺优先，强制写清失效边界**：AI 写策略最容易顺着你的提示词“编出漂亮回测”。本库每张策略、指标与风控卡片都标明证据等级（学术同行评审 / 实证复盘 / 从业者共识），并强制单列**「失效方式与反面证据」**，帮 Agent 第一时间识别重绘指标、未来函数、幸存者偏差与过拟合幻觉。
2. **按需精准拿取，绝不塞爆上下文**：不把几十万字硬塞进系统提示词。Agent 收到量化问题时，先用极薄的技能路由触发检索，只加载最匹配的 **1–3 张卡片**（甚至只读指定章节），既省 Token 又显著降低长上下文注意力衰减。
3. **零平台绑定，双引擎本地检索**：纯 Markdown + 零第三方依赖 Python 标准库，任何支持 Skill 或命令行的 Agent 开箱即用；如果需要更强的中文口语语义召回或原生 MCP，可一键叠加开源本地检索引擎 [`tobi/qmd`](https://github.com/tobi/qmd)。

---

## 30 秒接入你的 AI Agent

> **最省事方式（让 Agent 自己装）**：如果你不想手敲命令，直接把下面这句话发给你的 Claude Code / Cursor / Antigravity / Codex：
> *“请帮我把 `https://github.com/liuyejinghong/quant-field-notes.git` 克隆到本地，按它的 README 为当前 AI 工具创建目录并软链 `skills/` 下的全部 4 个 Ethan 量化 Skill（`ask-ethan`、`ethan-scan`、`ethan-audit`、`ethan-diagnose`），然后跑一次 `python3 scripts/kb.py map` 验证安装成功。”*

仓库内置 **4 个成套量化 Skill**（统一收口在 `skills/`，一次克隆全套可用，覆盖“查经验 → 扫库扩充 → 亏损诊断 → 回测验真”完整闭环）：

| Skill | 路径 | 定位 |
| :--- | :--- | :--- |
| **`ask-ethan`**（必装总入口） | `skills/ask-ethan/` | 查经验库 + 生态总路由：说 `ask Ethan` / `查经验库` 或敲 `/ask-ethan` 即可按需读 1–3 张卡、单篇入库，并按场景自动衔接其余 3 个工具 |
| **`ethan-audit`**（回测防过拟合） | `skills/ethan-audit/` | 6 层纯 Python 标准库反过拟合体检（原 `overfit-guard`）：复利偏差、留出/滚动、离群刀切、PSR/DSR/PBO/SPA、参数高原、摩擦压力与跨标的零重调 |
| **`ethan-diagnose`**（亏损病因诊断） | `skills/ethan-diagnose/` | 回测与实盘交易亏损尸检（原 `trade-autopsy`）：IS 滑点对账、MAE/MFE 死因分型、Edge Ratio、插针扫损、连亏聚簇与因果 Purged K-Fold 线索 |
| **`ethan-scan`**（扫库与源码审计） | `skills/ethan-scan/` | 三阶段扩库协议：领域全景扫描、GitHub 源码实读审计、三分流提案、机械门禁与 4 项独立编辑复核 |

### 1. 克隆仓库并一键挂接全套 Skill（macOS / Linux）

```bash
git clone https://github.com/liuyejinghong/quant-field-notes.git
cd quant-field-notes

# ① 注册零依赖命令行检索工具（仅需 Python 3.11+）
mkdir -p ~/.local/bin
ln -sfn "$(pwd)/scripts/kb.py" ~/.local/bin/quant-kb

# ② 按你使用的 AI 工具一键挂接全部 4 个 Skill（任选对应工具那一行即可）
# Antigravity / Gemini
mkdir -p ~/.gemini/config/skills && for s in ask-ethan ethan-scan ethan-audit ethan-diagnose; do ln -sfn "$(pwd)/skills/$s" ~/.gemini/config/skills/$s; done
# Claude Code
mkdir -p ~/.claude/skills && for s in ask-ethan ethan-scan ethan-audit ethan-diagnose; do ln -sfn "$(pwd)/skills/$s" ~/.claude/skills/$s; done
# Cursor
mkdir -p ~/.cursor/skills && for s in ask-ethan ethan-scan ethan-audit ethan-diagnose; do ln -sfn "$(pwd)/skills/$s" ~/.cursor/skills/$s; done
# Codex / 通用 .agents 生态
mkdir -p ~/.agents/skills && for s in ask-ethan ethan-scan ethan-audit ethan-diagnose; do ln -sfn "$(pwd)/skills/$s" ~/.agents/skills/$s; done
```

> **macOS 提示**：如果终端里直接运行 `quant-kb` 报 `command not found`，可将 `export PATH="$HOME/.local/bin:$PATH"` 写入 `~/.zshrc`；即使不配也没关系，`ask-ethan` 会自动回退为 `python3 <仓库路径>/scripts/kb.py`。只想先装查库入口？把循环里的 4 个名字缩成 `ask-ethan` 即可。

<details>
<summary>Windows（PowerShell）或不支持 Skill 的 AI 工具怎么接入？</summary>

- **Windows（PowerShell）**：必须保留完整克隆后的仓库根目录（**不要**只复制 `skills/ask-ethan/` 子目录，否则无法找到同仓的 `scripts/kb.py` 与 `kb/`）。在仓库根目录用目录联接（Junction，无需管理员权限）挂接即可：
  ```powershell
  mkdir "$HOME\.claude\skills" -Force
  foreach ($s in "ask-ethan","ethan-scan","ethan-audit","ethan-diagnose") {
    New-Item -ItemType Junction -Path "$HOME\.claude\skills\$s" -Target "$PWD\skills\$s" -Force
  }
  ```
  如把 Skill 复制到了其他位置，请同时设置环境变量 `$env:QUANT_KB_ROOT = "<你的 quant-field-notes 仓库绝对路径>"`；命令行用 `python scripts\kb.py` 替代 `python3 scripts/kb.py`。
- **不支持 Skill 的工具**：仅将 [skills/ask-ethan/SKILL.md](skills/ask-ethan/SKILL.md)（或 [llms.txt](llms.txt) 顶部 Entry Points 前 16 行，**不要**整篇粘贴 270 行目录）加入项目规则 / System Prompt，让 Agent 按需调用 `scripts/kb.py`。

</details>

**10 秒验证是否生效 & 日常用法**：
1. 终端运行 `python3 scripts/kb.py map`，能看到 9 大领域与卡片统计即说明底座就绪；
2. **新开一个 Agent 对话**（让工具重新加载 Skill 目录），在任意项目里直接用自然语言触发（支持斜杠 Skill 的工具也可直接敲 `/ask-ethan`）：
   - *“ask Ethan，止损跳空和滑点回测有哪些常见坑？”* → 触发 `ask-ethan`
   - *“问一下 Ethan，帮我把这批实盘亏单做一下亏损病因诊断”* → 路由至 `ethan-diagnose`
   - *“用 ethan-audit 对这组参数网格和样本外收益跑一遍 6 层过拟合验真”* → 触发 `ethan-audit`
   - *“用 ethan-scan 扫描一下可转债双低策略领域，先出三分流提案再入库”* → 触发 `ethan-scan`
   若看到 Agent 实际调用了 `quant-kb` / `kb.py`（或对应体检脚本）并引用具体卡片与失效边界，就说明挂接成功。
3. **让量化项目默认自动触发（推荐）**：在你的量化项目 `AGENTS.md` 或 `CLAUDE.md` 中加一行规则，之后连 `ask Ethan` 都不用每次手动说：
   > 涉及策略设计、指标排查、回测审计或实盘风控前，先调用 `ask-ethan` 检索经验卡；当已导出成交流水时改规则前先跑 `ethan-diagnose`，已导出回测试验表时调参后必跑 `ethan-audit`。
4. **后续同步更新**：因为是软链，日后只需在仓库目录执行 `git pull`（若装了 `qmd` 再补跑 `qmd update && qmd embed`），所有 Agent 自动同步最新卡片与工具脚本。

### 2. 升级本地混合语义检索 + 中文 0.6B 嵌入模型（可选，推荐重度用户）

零依赖的 `quant-kb`（双语同义词 + BM25）已覆盖绝大多数检索场景。如果你希望支持更自然的**中文口语语义提问**（BM25 + 本地向量 + 本地重排，零云端 API、原生支持 MCP），可叠加开源引擎 [`tobi/qmd`](https://github.com/tobi/qmd)（需 Node.js >= 22 或 Bun）：

```bash
# ① 安装 qmd（二选一）
npm install -g @tobilu/qmd
# bun install -g @tobilu/qmd

# ② 推荐切换中文表现更好的 Qwen3-Embedding-0.6B（qmd 默认 embeddinggemma-300M 偏英文）
# 持久化写入 ~/.config/qmd/index.yml（若文件已含 models: 段，请手动合并 embed 行；也可改用环境变量 QMD_EMBED_MODEL）
mkdir -p ~/.config/qmd
if ! grep -q '^models:' ~/.config/qmd/index.yml 2>/dev/null; then
  cat >> ~/.config/qmd/index.yml <<'EOF'
models:
  embed: "hf:Qwen/Qwen3-Embedding-0.6B-GGUF/Qwen3-Embedding-0.6B-Q8_0.gguf"
EOF
fi

# ③ 注册本知识库集合并构建本地向量（首次或切换模型后加 -f 强制重建）
qmd collection add "$(pwd)/kb" --name quant-field-notes
qmd embed -f

# ④ 验证中文口语语义检索
qmd query "做市时一直被大单扫穿怎么降低逆向选择" -c quant-field-notes -n 5
```

- **模型体积与速度预期**：首次执行 `qmd embed` / `qmd query` 会从 Hugging Face 自动缓存本地 GGUF 模型到 `~/.cache/qmd/models/`（`Qwen3-Embedding-0.6B-Q8_0` 约 610 MB、`qwen3-reranker-0.6b-q8_0` 约 640 MB、`qmd-query-expansion-1.7B-q4_k_m` 约 1.1 GB，合计约 2.4 GB，全程离线零 API 费）。纯 CPU / 低配机器可用 `qmd query --no-rerank` 跳过重排，或用 `qmd search` 走毫秒级纯 BM25。
- **自动检测与 MCP**：`skills/ask-ethan/SKILL.md` 已内置自动检测，本地装了 `qmd` 时优先走混合检索，未安装时无缝回退到 `quant-kb`；如需以 MCP 方式接入 IDE/Agent，直接配置启动命令 `qmd mcp`（stdio）即可。
- **换模型注意**：如先前已用默认 `embeddinggemma-300M` 建过索引，切换到 `Qwen3-Embedding-0.6B` 后**必须执行 `qmd embed -f`**（不同模型家族的向量不兼容）。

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

## 九大知识主题（245 篇）

> 想在浏览器里直接翻阅、看交互式知识图谱和悬停概念卡片？点右侧链接直达在线网页版对应版块。

| 主题版块 | 核心内容 | 篇数 | 在线阅读 |
| :--- | :--- | ---: | :--- |
| **数理基础与术语** | 概率统计、时间序列、VAR/BVAR 与 Granger 因果、分位数回归与 CAViaR、协整/OU/Hurst/卡尔曼/GARCH、期权定价与 Heston/SABR/QuantLib、ML 防泄露与 90+ 术语表 | 21 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/01-foundations/) |
| **策略家族百科** | 股票（含信息扩散/动量溢出、Lazy Prices、DAT 币股与 A 股量化图谱）、多资产（含 CTA 架构与股债跨资产传导）、商品、外汇、加密（含新闻延迟交易、美股/RWA 永续套利与 Perp DEX 积分磨损）、期权（含备兑/车轮与期权→现货传导）、盘口微结构与预测市场 83 篇策略拆解 | 83 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/02-strategies/) |
| **回测验证与反过拟合** | 12 大回测陷阱、事件研究（CAR/BHAR/聚簇检验）、VectorBT / TradingView Pine Script 撮合与重绘陷阱、A 股回测撮合真实度（T+1/分板涨跌停/费率）、六层反过拟合审计与亏损病因体检、回测路径函数型回归（FoSR / SoFR） | 19 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/03-backtesting-validation/) |
| **执行微结构与盘口** | Maker-First 降费、Markout 审计、永续资金费/标记价/ADL 引擎、做市商借币期权条款、Vol/OI-PoR 与对手方冻结审计、CFM 母单传播子与衰减、NASDAQ 收盘竞价、美股 T+1/PDT/LULD/Rule 605/PFOF、Polymarket 套利、零费率做市、A-S/GLFT 与链上安全/LVR/MEV、A 股程序化交易报告 | 27 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/04-execution-microstructure/) |
| **风控与仓位组合** | 凯利公式、波动率拖累与再平衡溢价、马丁格尔 / DCA / 反马丁与浮盈滚仓、盈利提现与场外隔离、资金体量杠杆阶梯与跟单逆向选择、回撤熔断、止损几何、HRP/NCO、MVO 收缩与 CFM 随机矩阵 RMT/RIE 协方差去噪 | 15 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/05-risk-portfolio/) |
| **量化系统与架构** | 零到一系统蓝图、实盘 OMS 对账恢复、Pod Shop vs Single Book 机构架构、GitHub 开源全景、国内期货 CTA 与 QMT/miniQMT 券商终端、Passivbot/Nautilus/HftBacktest/LEAN 与一人对冲基金 | 27 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/06-research-systems/) |
| **真实暴雷与实证复盘** | Knight Capital、LTCM、Volmageddon XIV、2010 闪崩、2014 一篮子期权监管尸检、加密 3·12/FTX、2024 日元套息、2025 JELLY 预言机与 10·11 USDe 级联、公开实盘尸检与 A 股异象复现审计 | 19 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/07-postmortems-cases/) |
| **AI 辅助研究工作流** | 7 步量化研究流水线、独立挑刺审查清单、实盘安全护栏、数据质量 SOP 与变更控制规范 | 10 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/08-agent-workflows/) |
| **技术指标与因子库** | WQ101/Alpha158、因子预处理/再标准化/中性化流水线、公式化因子自动挖掘（GP/RL/LLM）、多档 OFI/Hawkes/Queue-Reactive、Ehlers 滤波、足迹图与网红指标排雷 | 24 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/09-indicators-factors/) |

---

## 生态与配套项目

| 项目 | 定位 |
| :--- | :--- |
| **[quant-field-notes](https://github.com/liuyejinghong/quant-field-notes)**（本仓） | 纯 Markdown 知识底座 + 零依赖 CLI/严格质检门禁 + 4 个成套 `ethan-*` 量化 Skill（`ask-ethan` / `ethan-scan` / `ethan-audit` / `ethan-diagnose`） |
| **[quant-field-notes-web](https://github.com/liuyejinghong/quant-field-notes-web)** · [在线访问](https://liuyejinghong.github.io/quant-field-notes-web/) | 面向人类阅读的解耦 Quartz 4 静态站：自动内联概念互链、交互式知识图谱与反向链接 |
| **[ethan-audit](skills/ethan-audit/SKILL.md)**（原 [overfit-guard](https://github.com/liuyejinghong/overfit-guard)） | 已内嵌本仓的 6 层反过拟合统计检测器（PSR/DSR、CSCV-PBO、Hansen SPA、参数高原、跨标的零重调） |
| **[ethan-diagnose](skills/ethan-diagnose/SKILL.md)**（原 [trade-autopsy](https://github.com/liuyejinghong/trade-autopsy)） | 已内嵌本仓的交易亏损病因体检工具（Implementation Shortfall、MAE/MFE、Edge Ratio、插针扫损、Purged K-Fold） |

---

## 协议与致谢 / License & Attribution

- **代码（`scripts/`、`tests/`、`.github/`、`skills/*/scripts/`、`skills/*/tests/`、`skills/*/examples/`）**：[MIT License](LICENSE)。
- **文档与知识卡（`kb/`、`templates/`、`sources/`、`skills/` 内 Markdown 文档）**：[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。
- **上游致谢**：本库在严格遵守原始开源协议前提下，去壳改编并综合提炼自 [awesome-claude-trading](https://github.com/RitOnchain/awesome-claude-trading)（CC BY 4.0）、[tradermonty/claude-trading-skills](https://github.com/tradermonty/claude-trading-skills)（MIT）、[stefan-jansen/machine-learning-for-trading](https://github.com/stefan-jansen/machine-learning-for-trading)（MIT）、[nkaz001/hftbacktest](https://github.com/nkaz001/hftbacktest)（MIT）、[je-suis-tm/quant-trading](https://github.com/je-suis-tm/quant-trading)（Apache-2.0）、[rolling-panda-san/notebooks](https://github.com/rolling-panda-san/notebooks)（MIT）、[pst-group/pysystemtrade](https://github.com/pst-group/pysystemtrade)（GPL-3.0）等开源社区资产；完整来源与协议清单见 [sources/README.md](sources/README.md)。
