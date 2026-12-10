# Quant Field Notes · 量化实战知识库

**Structured, on-demand quantitative trading knowledge base for humans and AI agents.**  
面向人类与 AI Agent 的结构化量化交易知识库：按需检索、零上下文膨胀、双语 BM25 CLI、带证据分级与反面失效记录。

[在线网页版（Quartz 4 知识图谱）](https://liuyejinghong.github.io/quant-field-notes-web/) · [完整目录 INDEX.md](INDEX.md) · [Agent 路由地图 llms.txt](llms.txt) · [入库规范 SCHEMA.md](SCHEMA.md) · [外挂技能 skill/SKILL.md](skill/SKILL.md) · [来源登记 sources/README.md](sources/README.md)

---

## 为什么建这个库 / Why This Exists

1. **拒绝上下文塞爆（Progressive Disclosure）**：把几百篇资料塞进提示词不仅烧 Token，还会拉低安全与准确率。本库采用 **L1 极薄 Skill 触发 → L2 毫秒级 CLI 检索 → L3 只读 1–3 张原子卡** 的按需拿取架构。
2. **去平台绑定（Agent-Agnostic）**：彻底剔除特定客户端的专有命令、聊天按钮与广告外壳，纯 Markdown + YAML Frontmatter + 零依赖 Python 标准库脚本，任何 Agent（Antigravity / Claude Code / Codex / Cursor）与人类（GitHub / Obsidian）开箱即用。
3. **反自欺与证据导向（Evidence & Failure First）**：每张策略与方法论卡片都显式标注证据等级（`peer-reviewed` / `empirical` / `practitioner` / `heuristic`）以及**失效方式与反面证据**，同时收录硬核实盘尸检与证伪案例。

---

## 9 大量化知识域 / Knowledge Domains

当前收录 **187 张**高密度结构化去重原子知识卡，覆盖量化交易从数理、指标、策略到执行、风控、开源架构与历史尸检的完整链路：

| 域目录 | 领域 | 覆盖内容 |
| :--- | :--- | :--- |
| `kb/01-foundations/` | 数理基础与术语（18） | 概率、统计、时间序列、ML 防泄露、期权数学、90+ 术语表、随机微积分/OU 半衰期/协整/Hurst/卡尔曼/GARCH-HAR/EVT-Copula 与 AFML 核心框架 |
| `kb/02-strategies/` | 策略家族百科（64） | 覆盖股票、多资产、商品、外汇、加密货币、期权波动率与市场微结构（含海龟、Dual Thrust、EWMAC、ORB、Connors RSI2、IBS、卡尔曼/Copula 配对、裂解/压榨价差、网格、期现与跨所资金费、Gamma Scalping、反向期权等） |
| `kb/03-backtesting-validation/` | 回测验证与反过拟合（14） | 12 大回测陷阱、引擎真实度 6 大失真、6 层反过拟合审计、改前亏损病因体检、WFO/CPCV、蒙特卡洛/置换检验、PIT 复权、实盘回测偏差排查、体制断点与风险调整指标 |
| `kb/04-execution-microstructure/` | 执行微结构与链上机制（15） | Maker-First 与逆向选择、零费率个人高频做市（Lead-Lag/GLFT/UFR）、CEX 费率与选币、LOB 队列与延迟仿真、Avellaneda-Stoikov/GLFT 做市、TWAP/VWAP/Almgren-Chriss、市场冲击、VPIN、TCA、永续 ADL、Uniswap v3 LVR/JIT、PBS MEV、PIT 链上数据与预测市场 |
| `kb/05-risk-portfolio/` | 风控与仓位组合（11） | 凯利与仓位管理体系、分层回撤熔断与恢复代价、HRP/NCO、MVO 收缩与 Black-Litterman、Carver 信号缩放与 FDM/IDM、调仓缓冲与限速、VaR/CVaR、危机相关性崩溃、波动率拖累、保证金仓位与止损几何 |
| `kb/06-research-systems/` | 量化系统与模型架构（18） | 研究栈 vs 执行栈、五层加密架构、10 维选型、Qlib/RD-Agent、NautilusTrader、HftBacktest、PySystemTrade、ML4T、Hummingbot vs Freqtrade、时序存储、低延迟工程基础、另类数据与数据源清单 |
| `kb/07-postmortems-cases/` | 外部案例与实证尸检（16） | Nefedov (2026)、外汇 7 月尸检、假设证伪日志、Polymarket 135× Bug 尸检 + 12 篇经典历史灾难与学术争论（Knight Capital、LTCM、2007 量化地震、Volmageddon XIV、2010 闪崩、Amaranth、3/12-5/19、FTX、复杂度之美、2009 动量崩盘、2024 日元套息、LUNA/UST） |
| `kb/08-agent-workflows/` | AI 量化工作流与护栏（10） | 7 步研究流水线、独立挑刺清单、平台无关交易安全护栏、渐进式知识库范式、交易前纪律门禁、数据质量 SOP、信号复盘、实盘变更控制、RAG/LLM 边界与 MLOps 治理 |
| `kb/09-indicators-factors/` | 技术指标与量化因子库（21） | WorldQuant 101 Alphas、Alpha158/KunQuant、Barra/Toraniko 风格因子、OHLC 波动率估计量、VWAP、CVD、Volume Profile/Footprint、Squeeze、RSI/IBS、MACD/AO、ADX/ER、自适应均线、Ehlers DSP 滤波、核回归与 Lorentzian k-NN、SAR/吊灯、Heikin-Ashi/Renko、一目/唐奇安、SMC/FVG/SMT、市场广度、COT 持仓与指标计算 6 大工程坑 |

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

### 升级本地混合语义检索（可选接入 [`tobi/qmd`](https://github.com/tobi/qmd)）

```bash
# 将 kb/ 注册为本地 BM25 + 向量 + 重排混合检索集合（零云端 API、原生支持 MCP）
qmd collection add "$(pwd)/kb" --name quant-field-notes
qmd embed
qmd query "零费率高频做市的逆向选择与容量瓶颈" -c quant-field-notes -n 5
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
- **上游致谢**：本库在严格遵守原始开源协议前提下，去壳改编并综合提炼自 [awesome-claude-trading](https://github.com/RitOnchain/awesome-claude-trading)（CC BY 4.0）、[tradermonty/claude-trading-skills](https://github.com/tradermonty/claude-trading-skills)（MIT）、[stefan-jansen/machine-learning-for-trading](https://github.com/stefan-jansen/machine-learning-for-trading)（MIT）、[nkaz001/hftbacktest](https://github.com/nkaz001/hftbacktest)（MIT）、[je-suis-tm/quant-trading](https://github.com/je-suis-tm/quant-trading)（Apache-2.0）、[rolling-panda-san/notebooks](https://github.com/rolling-panda-san/notebooks)（MIT）、[pst-group/pysystemtrade](https://github.com/pst-group/pysystemtrade)（GPL-3.0）等开源社区资产；完整来源与协议清单见 [sources/README.md](sources/README.md)。
