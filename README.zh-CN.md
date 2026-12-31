[English](README.md) · **简体中文**

# Quant Field Notes · 量化实战知识库（AI Agent 外挂版 & 免费开放底座）

**AI 时代的一人量化公共基础设施：一手溯源、挤干水分、先看清失效边界，永久免费开放。**  
由实战派量化开发者 **Ethan** 维护的 **[QuantPort](https://quantport.cloud)** 免费开放量化研究资料库（配套跨资产 AI 看盘与图表研究工具 **[ChartLoom](https://chart.quantport.cloud)** · [在线体验](https://chart.quantport.cloud/demo)）：收录 **505 篇**结构化量化经验卡 + **4 个成套零依赖量化 Agent Skill**，覆盖数理基础、策略因子、回测验真、盘口微结构、风控仓位与历史暴雷复盘——**一份知识底座，同时服务人类深度阅读与 AI Agent 按需调用。**

> ### 🔀 两种打开方式，按需直达
> - **📖 人类在线阅读（推荐）**：直接打开 **[Quant Field Notes 在线网页版](https://liuyejinghong.github.io/quant-field-notes-web/)** — 无需克隆或安装，浏览器即享交互式知识图谱、正文术语悬停预览、反向链接、数学公式与全站秒搜。
> - **🤖 给 AI Agent 装上外挂经验库（本仓库）**：适配 **Antigravity / Cursor / Codex / Pi** 等任意通用 Agent，30 秒接入，按需检索最相关的 1–3 张卡片，不塞爆上下文窗口。

[在线网页版](https://liuyejinghong.github.io/quant-field-notes-web/) · [更新日志](CHANGELOG.md) · [完整目录](INDEX.md) · [流派地图](STYLES.md) · [Agent 路由地图](llms.txt) · [Ask Ethan](skills/ask-ethan/SKILL.md) · [Ethan Scan](skills/ethan-scan/SKILL.md) · [Ethan Audit](skills/ethan-audit/SKILL.md) · [Ethan Diagnose](skills/ethan-diagnose/SKILL.md) · [入库规范](SCHEMA.md) · [来源与协议](sources/README.md)

---

## 为什么做 Quant Field Notes？（一人量化永久免费开放宣言）

AI 正在把量化的门槛压低到前所未有的程度——**一个人，真的可以系统化地做「一人量化」了。**

但真正走进深水区就会发现，最卡人的早已不是写代码，而是三道更隐蔽的墙：

1. **经验极度碎片化，且全网充斥二手噪音**：真正有用的工具、论文、微结构规则与实盘踩坑散落在顶刊、上百个 GitHub 仓库和零星复盘里；把网上的重绘指标和 README 复读直接喂给 AI，它只会顺着你的提示词“编出一条漂亮的假回测”。
   **所以这从来不是普通的链接合集（Awesome List）。** 每一张卡片都经过**一手溯源**（追到原始论文、监管文件或逐行实读开源源码）→ **多模型交叉核验、去伪存真、挤干水分** → **强制单列失效方式与反面证据**，压成人类易扫读、AI 低开销精准调用的结构化知识底座；再搭配我在实战研究与复盘中持续打磨的 **4 个成套量化 Skills**，补齐“查经验 → 读源码 → 亏损诊断 → 防过拟合验真”的完整闭环。
2. **用不上最新海外旗舰模型，一样能打**：很多交易员受限于网络与成本，没有条件使用海外闭源旗舰模型。本库坚持**纯 Markdown + 零依赖 Python 标准库**，零海外 API 绑定——**哪怕只用 DeepSeek、Qwen、GLM 等国内主流模型，挂上这座高密度外挂经验库与纯标准库体检引擎，也能显著突破模型自身参数与记忆的限制**。对个人量化研究与轻量系统维护来说，决定下限的从来不是巨型工程框架，而是少踩未来函数、撮合失真和过拟合的暗坑。
3. **每个交易员都值得亲手试一次「一人量化」——这甚至先与赚不赚钱无关**：尤其是习惯盘感、容易受情绪牵动的主观交易员。当你第一次把脑海里模糊的判断写成明确规则、拿真实账本跑完亏损归因、直面样本外和多重检验的冷酷数字时，你再也没法用事后记忆欺骗自己——**单是走完这一遍闭环，你对市场、风控和自身交易行为的理解就会出现指数级增长。**

**本项目承诺永久免费开放（默认 `MITNC-1.0 · Source-Available`，仅 46 篇改编卡中的上游基础内容保留 `CC BY 4.0` 例外）**——不设付费墙、不藏私货，愿成为 AI 时代独立交易者的公共基础设施。

### 一人量化 4-Skill 研究闭环

```mermaid
flowchart LR
    A["新想法 / 策略排雷<br/>ask-ethan"] --> B["领域深挖 / 源码实读<br/>ethan-scan"]
    A --> C["回测或实盘亏损诊断<br/>ethan-diagnose"]
    C -->|"可证伪假设 (d)"| D["改规则调参后 6 层验真<br/>ethan-audit"]
    D -->|"未通过：退回查逐笔"| C
    D -->|"新踩坑沉淀回库"| A
```

> **不知道从哪看起？推荐先读这 3 张核心卡片**：
> - [一人对冲基金的商业经济学与小资金甜蜜区](kb/06-research-systems/one-person-hedge-fund-economics-and-architecture.md)（对行业热词祛魅，看清独立量化的真实容量与胜率区间）
> - [从零到一搭建量化交易系统蓝图](kb/06-research-systems/zero-to-one-trading-system-blueprint.md)（什么该直接复用、什么绝不能重造轮子）
> - [6 层反过拟合统计审计框架](kb/03-backtesting-validation/overfitting-six-layer-audit.md)（学会用统计纪律而不是直觉审视自己的回测）

---

## 30 秒接入你的 AI Agent

> **最省事方式（让 Agent 自己装）**：如果你不想手敲命令，直接把下面这句话发给你的 Antigravity / Cursor / Codex / Pi：
> *“请帮我把 `https://github.com/liuyejinghong/quant-field-notes.git` 克隆到本地，按它的 README 为当前 AI 工具创建目录并软链 `skills/` 下的全部 4 个 Ethan 量化 Skill（`ask-ethan`、`ethan-scan`、`ethan-audit`、`ethan-diagnose`），然后跑一次 `python3 scripts/kb.py map` 验证安装成功。”*

仓库内置 **4 个成套量化 Skill**（统一收口在 `skills/`，一次克隆全套可用，覆盖“查经验 → 扫库扩充 → 亏损诊断 → 回测验真”完整闭环）：

| Skill | 路径 | 帮你挡住哪类亏损 / 做什么 |
| :--- | :--- | :--- |
| **`ask-ethan`**（必装总入口） | `skills/ask-ethan/` | **挡住“凭感觉拍策略”**：说 `ask Ethan` / `查经验库` 即按需精读 1–3 张卡片、强制列明失效边界，并自动路由其余 3 个工具 |
| **`ethan-diagnose`**（改前先查死因） | `skills/ethan-diagnose/` | **挡住“盲目调参”**：输入回测或实盘成交流水，先剥离脏单、滑点摩擦、插针误杀与连亏幻觉，分清“可修漏点”还是“风格税” |
| **`ethan-audit`**（改后防过拟合） | `skills/ethan-audit/` | **挡住“美化出来的夏普”**：你的 DSR 是在第几百次试错后算的？跑 6 层统计验真（DSR/PBO/SPA/参数高原/跨标的零重调） |
| **`ethan-scan`**（扫库与源码实读） | `skills/ethan-scan/` | **挡住“看 README 吹票”**：三阶段扩库协议——领域盘点、实读 GitHub 源码与协议、三分流提案与独立编辑复核 |

### 1. 克隆仓库并一键挂接全套 Skill（macOS / Linux）

```bash
git clone https://github.com/liuyejinghong/quant-field-notes.git
cd quant-field-notes

# ① 检查 Python 3.11+（macOS 系统自带 3.9，若报错请用 brew install python 或虚拟环境）
python3 -c 'import tomllib' && echo "Python 3.11+ OK"

# ② 注册零依赖命令行检索工具
mkdir -p ~/.local/bin
ln -sfn "$(pwd)/scripts/kb.py" ~/.local/bin/quant-kb

# ③ 按你使用的 AI 工具一键挂接全部 4 个 Skill（任选对应工具那一行即可）
# Antigravity / Gemini
mkdir -p ~/.gemini/config/skills && for s in ask-ethan ethan-scan ethan-audit ethan-diagnose; do ln -sfn "$(pwd)/skills/$s" ~/.gemini/config/skills/$s; done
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
  mkdir "$HOME\.agents\skills" -Force
  foreach ($s in "ask-ethan","ethan-scan","ethan-audit","ethan-diagnose") {
    New-Item -ItemType Junction -Path "$HOME\.agents\skills\$s" -Target "$PWD\skills\$s" -Force
  }
  ```
  如把 Skill 复制到了其他位置，请同时设置环境变量 `$env:QUANT_KB_ROOT = "<你的 quant-field-notes 仓库绝对路径>"`；命令行用 `python scripts\kb.py` 替代 `python3 scripts/kb.py`。
- **不支持 Skill 的工具**：仅将 [skills/ask-ethan/SKILL.md](skills/ask-ethan/SKILL.md)（或 [llms.txt](llms.txt) 顶部 Entry Points 前 16 行，**不要**整篇粘贴约 300 行目录）加入项目规则 / System Prompt，让 Agent 按需调用 `scripts/kb.py`。

</details>

**60 秒看真本事（内置演示数据一键复现，零外部文件）**：

```bash
# ① 查库引擎：1 秒看全库 9 大领域地图
python3 scripts/kb.py map

# ② 过拟合 6 层验真引擎（内置 20 变体 × 600 交易日合成试验池）
(cd skills/ethan-audit && python3 scripts/overfit_guard.py --config examples/overfit-guard.toml --markdown /tmp/demo-audit.md) && head -n 18 /tmp/demo-audit.md

# ③ 亏损诊断引擎（内置 240 笔合成成交 + 15m/1h K 线 + 特征表）
(cd skills/ethan-diagnose && python3 scripts/trade_autopsy.py --config examples/trade-autopsy.toml --markdown /tmp/demo-autopsy.md) && head -n 18 /tmp/demo-autopsy.md
```

<details>
<summary>点击预览上面第 ② 条命令的真实 6 层体检输出（seed=42，100% 可逐字复现）</summary>

| 层级 | 维度 | 状态 | 核心观测 |
| --- | --- | --- | --- |
| L1 复利与逐笔优势 | `layer1_compounding_edge` | 正常 (clear) | Δlog=+0.5067, 1xΔ=+51.23%, 放大=1.82x, Wilcoxon p=0.0000 |
| L2 发现/留出与子周期 | `layer2_temporal_consistency` | 正常 (clear) | 发现/留出 Δlog=+0.531/+0.147，子周期胜出 8/8 (100.0%) |
| L3 离群与周期刀切 | `layer3_outlier_jackknife` | 正常 (clear) | exTop3=正，exTop5=正；LOPO 3/3 正（最大单期 44.5%） |
| L4 多重检验 (DSR/PBO/SPA) | `layer4_multiple_testing` | 正常 (clear) | DSR(exc,V_fl)=0.982，PBO=0.0%，SPA p_c=0.0005，t_HAC=6.20 |
| L5 参数高原与悬崖 | `layer5_parameter_plateau` | 正常 (clear) | PRR=0.96，NPR=100%，最大跌幅=4.5%，悬崖=False |
| L6 摩擦压力与跨领域迁移 | `layer6_friction_and_transfer` | 正常 (clear) | 2x摩擦留存=77.0%；跨领域中位TR=0.72（测谎警报=False） |

</details>

**验证 Agent 触发 & 日常用法**：
1. **新开一个 Agent 对话**（让工具重新加载 Skill 目录），在任意项目里直接用自然语言触发（支持斜杠 Skill 的工具也可直接敲 `/ask-ethan`）：
   - *“ask Ethan，止损跳空和滑点回测有哪些常见坑？”* → 触发 `ask-ethan`
   - *“用 ethan-diagnose 跑一下 `skills/ethan-diagnose/examples/trade-autopsy.toml` 演示账本，告诉我主要亏在哪里”* → 直达 `ethan-diagnose`
   - *“用 ethan-audit 跑一下 `skills/ethan-audit/examples/overfit-guard.toml`，逐层解读 6 层结果”* → 直达 `ethan-audit`
   - *“用 ethan-scan 扫描一下可转债双低策略领域，先出三分流提案再入库”* → 触发 `ethan-scan`
   若看到 Agent 实际调用了 `quant-kb` / `kb.py` 或对应体检脚本，并引用具体卡片与失效边界，即挂接成功。
2. **让量化项目默认自动触发（推荐）**：在你的量化项目 `AGENTS.md` 中加一行规则，之后连 `ask Ethan` 都不用每次手动说：
   > 涉及策略设计、指标排查、回测审计或实盘风控前，先调用 `ask-ethan` 检索经验卡；当已导出成交流水时改规则前先跑 `ethan-diagnose`，已导出回测试验表时调参后必跑 `ethan-audit`。
3. **后续同步更新**：因为是软链，日后只需在仓库目录执行 `git pull`（若装了 `qmd` 再补跑 `qmd update && qmd embed`），所有 Agent 自动同步最新卡片与工具脚本。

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

## 九大知识主题（505 篇）

> **双视图导航**：下表按**研发职能层**正交分类（适合按阶段查漏与 AI 精准检索）；若想按**量化流派**（系统工程 / 多因子 EMN / 指标工具箱 / 统套事件 / CTA 宏观 / 做市执行 / 期权波动率 / 加密与预测市场 / 固收利率）端到端精读，请直达 **[量化流派与实战路线图（STYLES.md）](STYLES.md)**。想在浏览器里直接翻阅、看交互式知识图谱和悬停概念卡片？点右侧链接直达在线网页版对应版块。

| 主题版块 | 核心内容 | 篇数 | 在线阅读 |
| :--- | :--- | ---: | :--- |
| **数理基础与术语** | 概率统计、时间序列、VAR/BVAR 与 Granger 因果、分位数回归与 CAViaR、重叠标签 IC 自相关与 HAC/Hansen-Hodrick 检验、横截面因子检验（分层组合排序/Fama-MacBeth/Shanken）、面板标准误（Petersen/双向聚类/Driscoll-Kraay）、协整/OU/Hurst/卡尔曼/GARCH、期权定价与 Heston/SABR/QuantLib、Dupire 局部波动率/粗糙波动率与 LSV 曲面动态、ML 防泄露、在线学习/概念漂移与专家聚合（RLS/FTRL/Hedge/ADWIN）、因果因子投资（DAG/DML/ICP）与 90+ 术语表 | 28 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/01-foundations/) |
| **策略家族百科** | 股票（含横截面 ML 资产定价/零基准 $R^2$/IPCA/深度 SDF、EMN 因子中性化与特质定仓、并购分段 Beta 与断点回归指数重构、信息扩散/动量溢出、Lazy Prices、DAT 币股与 A 股量化图谱）、固定收益（含国债曲线 NS/NSS 与 PCA 蝶式/Repo Specialness、IRS 多曲线/负互换利差/TIPS/Swaption 立方体、公司债 DTS/IPCA 因子/CDS 负基差/TRACE 危机反转、Agency MBS 负凸性/OAS/UMBS TBA 与 Dollar Roll）、多资产（含国债现券-期货基差与 CIP/TIPS 固收结构套利、欧美可转债套利与 A 股可转债条款博弈/双低/信用排雷、中金所股指期货贴水分解与滚贴水指增、跨资产套息与全球套息因子、系统宏观与宏观动量、风险平价股债相关性、CTA 架构/趋势凸性与短周期 STTI/反趋势谱系）、商品（含仓储理论/显性仓单/EIA 与 WASDE PIT 预期差、硬商品物理季节性/Full Carry 跨期蝶式与美股商品传导边界）、外汇（含 CIP 交叉货币基差、东京 Gotobi / ECB / 伦敦 WMR 定盘微结构）、加密（含永续无套利定价与 RMA、新闻延迟交易、美股/RWA 永续套利与 Perp DEX 积分磨损）、期权（含 SPX 0DTE 微结构/VIX1D/做市商 Stale vs New 净 Gamma、卖波摩擦尸检与买方限价执行/凸性叠加、动态对冲影子希腊字母/Vanna-Volga/RV 估计器、波动率曲面远期方差/VVIX/做市商 Gamma 流、Autocallable/雪球交易商对冲流与跨市场踩踏、备兑/车轮与期权→现货传导）、盘口微结构（含欧美 ETF 申赎与 A 股 ETF PCF 现金替代/LOF-QDII 限购套利）、跨资产日内季节性/宏观公告盘口抽离与周末跳空边界、首尾半小时日内动量谱系、指数期现/ADR-DLC 与高频 StatArb Epps 效应、期权无套利平价/Jelly Roll/除息提前行权/Box 融资与预测市场策略拆解（含美股零股要约收购 Rule 13e-4、Boros 资金费率互换、加密期权四维选品、零空间矩阵统套、24h Roll-Out 窗口效应、APFF 永续因子工厂、期权方向性定仓/Rewind 尾部对冲、波动率期限结构事件清洗/Shadow Theta/期货期权 h² Gamma、LPPLS 泡沫奇点做空、Fallen Angels 强制卖出、三角化 Stat Arb、油金/横截面期权波动率溢价、加密永续 Stat Arb 特征合成、CTA 机构图谱/基准/COT 与数据库偏差治理、CTA 名义资金/抵押品收益与复制 ETF、以及趋势策略非价格正交条件化与多空非对称风控、外汇报价钉住防御与 SNB 2015 断裂、美债一级拍卖 Concession/Tail 与 2024 Buyback 项目、Upbit KRW 上币公告后首阴做空、股息率/总派息率与股东回报率） | 160 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/02-strategies/) |
| **回测验证与反过拟合** | 12 大回测陷阱、True Backtesting 与组合参数估计（对称/只写/输入收缩/池化/成本与左尾目标）、事件研究（CAR/BHAR/聚簇检验）、VectorBT / TradingView Pine Script 撮合与重绘陷阱、A 股回测撮合真实度（T+1/分板涨跌停/费率）与 A 股 PIT 慢变量（申万 2021 切换/SSE 披露期限/指数调样/PE 负值）、LLM 回测参数记忆时间污染与双时态知识图谱 PIT 评估、六层反过拟合审计与亏损病因体检、前缀截断防前视/性质测试与 TOST 纸盘-实盘统计等价验收、回测路径函数型回归（FoSR / SoFR）与单笔极值主导收益的右尾审计、低频估值 NAV 平滑/去平滑与夏普虚高、LLM Alpha 挖掘过程审计与单次 Holdout 纪律（QBX / Hard to Fool）、PEG-Bench 预测排名与扣费后行动绩效审计、独立 LLM 相关陪审团偏误与打分口径撕裂、加密回测捷径消融与 5 项破坏性自检、CME MBO 幽灵成交与撮合假设失真（触价成交/L3 FIFO/L2 队列近似） | 30 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/03-backtesting-validation/) |
| **执行微结构与链上机制** | 交易者三分法与零和对手方经济学（Harris）、Maker-First 降费、Markout 审计、延迟套利竞赛（CLOB 租金、批次拍卖 / Speed Bump / D-Limit）与 HFT 公司收入三分法、执行引擎 EMS 母子单状态机/原生与合成冰山单/崩溃断点续传、跨场所智能订单路由 SOR（费率修正合并簿/延迟均衡化/Reg NMS ISO 与加密抵押品影子成本）、永续资金费/标记价/ADL 引擎与 HIP-3 第三方部署永续 DEX 质押罚没/Backstop 风险、做市商借币期权条款、Vol/OI-PoR 与对手方冻结审计、CFM 母单传播子与衰减、Obizhaeva–Wang 瞬时冲击弹性与 Gatheral 无动态套利条件（NDA）、NASDAQ 收盘竞价与杠杆/单股杠杆 ETF 尾盘机械再平衡流及非弹性市场乘数、港股微结构（CBBC 强制收回与残值/CAS 两阶段价限/POS/VCM/印花税矩阵/价位表改革）、美股 T+1/PDT/LULD/Rule 605/PFOF 与融券做空微结构（Reg SHO T+1 强平日历/Short Rebate/Recall/PIL 税差）、自成交预防（STP/SMP）与洗售合规跨场所规格、税务批次与券商年结对账（1099-B/8949/W-8BEN/1256）、Polymarket 与组合预测市场套利（边际多面体/Bregman 投影与链上实证纠偏）、零费率做市、A-S/GLFT、多资产协同做市/交叉偏斜与期权自动做市 OMM（SSVI/Mass Quote/MMP）、Pro-Rata 超额挂单博弈与 CME 隐含订单/美股期权 COB/加密组合簿、倒挂费率场所/美股复杂单（Price Sliding/IEX D-Peg+QII）与暗池 ATS/加密 Block RFQ、高频操纵（Spoofing/Layering/Quote Stuffing/加密刷量）检测与合规红线、链上安全/LVR/MEV 与 DeFi 借贷微结构（Aave v3/Morpho Blue 拐点与自适应利率/清算激励/E-Mode 循环贷与坏账螺旋）、A 股涨停磁吸/封板排队逆向选择/龙虎榜实证与程序化交易报告、OTC 外汇微结构（Last Look 期权/聚合器泄漏/做市商内部化）、中国商品期货制度微结构（平今锁仓/单边大保证金/夜盘盲区/三板强减）、CTA 拥挤调仓足迹与换月冲击、做市在线参数校准/队列价值滞后与内部化、做市商侧 MD2C RFQ 定价引擎与晋升门控、多腿断腿风险/三角套利与 CFMM 凸路由、L3/MBO 原生与合成冰山检测及被动吸收、链上 Backrun 竞争与 1inch 限价单被动接流、美股 23/5 隔夜微结构、链上 MEV 供应链/OFA/扩容边界与 FCFS/FHE/TEE 排序隐私极限、以及整数关口聚类与真假突破四维订单流辨别、被动追价执行与 Maker-to-Taker 最优切换、整点 K 线边界毒性与错峰执行调度、信号所与执行所分离（IS/CS 与基差跳脱）及永续标记价止损滞后权衡、Uniswap TokenJar / Firepit 与 X Layer 衰减阈值拍卖 | 80 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/04-execution-microstructure/) |
| **风控与仓位组合** | 凯利公式与概率凯利/定期提款/偏度左尾风险定价、波动率拖累与再平衡溢价、多策略资金池复利分叉与非复利回撤口径、单仓位零路径偏移条件缩仓与最小占位单、资金流与份额化净值会计（TWR/MWR/Modified Dietz）、实时 PnL 状态机与多币种 FX 归因（WAC/FIFO/穿零翻仓/日切 MTM/外币融资自然对冲）、主动管理基本定律（IC/TC/有效宽度）与事后业绩/因子归因（Brinson/Ibbotson–Kaplan/TC 平方/Barra）、多期凸优化与交易净额化（Gârleanu–Pedersen / Boyd MPC / cvxportfolio）、离散整手组合取整与最低佣金约束、固收风险单位（DV01/KRD/凸性残差）、主经纪商融资与组合保证金架构（Reg T / OCC TIMS / CME SPAN 2 / 140% 再抵押红线 / Lock-up / Equity TRS）、马丁格尔 / DCA / 反马丁与浮盈滚仓、盈利提现与场外隔离、资金体量杠杆阶梯与跟单逆向选择、回撤熔断、组合保险 CPPI/OBPI/TIPP（Gap Risk 穿底与 Cash-Lock 现金锁定）、止损几何、HRP/NCO、MVO 收缩、CFM 随机矩阵 RMT/RIE 协方差去噪、CTA 组合动态相关性/有效独立押注数 ENB 与趋势速度配置、资本效率叠加（Return Stacking）与再平衡择时运气（RTL）、Prop 交易台日内风控（DLL/追踪回撤/Flat Overnight 经济学与 U 型时段门控）、拓扑数据分析 TDA Mapper 聚类组合构建、分批止盈最优停时/跳跃扩散过冲与单槽仲裁偏误、以及杠杆 ETF 路径非对称/跨资产聚类风险平价与联合保证金并发缓冲、自适应保本/级联时间衰减与多模式单仓状态机协同 | 42 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/05-risk-portfolio/) |
| **量化系统与架构** | 零到一系统蓝图、夹缝市场理论（机构规模递减与 10k–500k 美元小资金甜蜜区）、国内外量化研究与策略平台情报图谱、公开量化信息源、交流社区与 2025–2026 热门流派地图、轻量级六边形回测-实盘同构与 IBKR/CCXT 实盘陷阱、证券主数据与历史身份映射（PERMNO/FIGI/代码复用）、HFT 市场数据过滤链 L0–L3 与 SIP/直连/Non-Display 经济学、7×24 Raw-First 行情录盘与 6 大开源采集器源码审计、采集侧微突发/Linux 四层 RX 丢包/NVMe 耐久与 PTP 时钟同步、kdb+tick 到热温冷分级存储与 S3/R2/B2 对象存储 TCO、实时行情接入/L2 订单簿重建/交易日历与特征同源、跨标的实时截面冻结与 Watermark、实盘 OMS 对账恢复、内联事前风控网关（15c3-5/在途预扣/四级 Kill Switch）、多策略虚拟子账本与内部净额化/反逆向选择转移定价、交易所网关限频治理与 P0 预留撤单优先队列、多交易所统一抽象层语义泄露与显式能力矩阵、事件溯源不可变复式交易总账（双时态/红字冲正/TigerBeetle vs PostgreSQL）、定点数值精度与确定性取整（float64 失效/int64-int128 升宽溢出/方向性舍入/RoundingVariance）、确定性事件回放与影子镜像（五类非确定性根因/四支柱/意图差分）、Mock 交易所混沌测试与不变量断言（十二类毒药注入/DST/安全与活性对偶）、FIX/SBE/ITCH-OUCH 线协议恢复与四级低延迟网络调优 ROI、整机级灾备演练与单一执行实例防脑裂（RTO/RPO/Fencing Token）、策略四阶段孵化/序贯衰减检验（SPRT/CUSUM）与人工干预双账本、实盘可观测性/防疲劳告警与交易所死人开关（CoD）、交易基础设施安全（OpSec/机密隔离/供应链防盗）、PMS 组合再平衡与求解器降级、双时态 Feature Store/DAG 与多周期重采样因果契约/全球交易日历/DST 防线、盘后 T+1 四方清算对账、盘中实时风险与 Greeks 流式引擎、强化学习拆单/做市/深度对冲与离线 RL 边界、时间序列基础模型（Chronos/TimesFM）收益与波动率实证边界、Jane Street 工程范式与 Incremental DAG/高性能剖析与消息总线索引、自回归扩散订单簿事件生成、宏观时点状态变量（JPMaQS）、Alpha 工厂因子池全生命周期治理与动态合成边界、WorldQuant/多经理因子中台与全球复现开源基准全景、Pod Shop vs Single Book 机构架构、GitHub 开源全景、国内期货 CTA 与 QMT/miniQMT 券商终端、Passivbot/Nautilus/HftBacktest/LEAN/AlephTX、撮合引擎三代演进与 Raft 高可用复制/订单簿内存结构、一人对冲基金与中低频策略容量上限（平方根冲击与最薄腿瓶颈）、多 Agent LLM 交易框架（TradingAgents / FinRobot）与确定性执行边界、Polymarket 实盘对账（6 位小数 Overfill / 结算状态机 / Protocol V2 权限）、K 线绘图渲染栈与 OHLC-Safe 降采样/视觉防前视契约、Pine Script v6 计算语义与无重绘绘图上限规范、Polymarket 历史订单簿归档数据层与 9 大统计陷阱 | 78 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/06-research-systems/) |
| **真实暴雷与实证复盘** | Knight Capital、LTCM、Volmageddon XIV、2010 闪崩、2014 一篮子期权监管复盘、Archegos 2021（TRS 隐匿杠杆与多 PB 火售）、2020 WTI 负油价与 2022 LME 镍逼空撤单、加密 3·12/FTX、2024 日元套息、2025 JELLY 预言机与 10·11 USDe 级联、公开实盘亏损复盘、A 股异象复现审计、网络维护六重缺陷/超时不取消惊群重连尸检、2022 英国 LDI 与金边债危机、链上聪明钱跟单 OOS 审计、Drift V1 废弃退款金库 | 27 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/07-postmortems-cases/) |
| **AI 辅助研究工作流** | 7 步量化研究流水线、独立挑刺审查清单、实盘安全护栏、数据质量 SOP、变更控制规范、策略搜索目标函数套利与标的池变更账本 | 11 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/08-agent-workflows/) |
| **技术指标与因子库** | WQ101/Alpha158/GTJA Alpha191、因子预处理/再标准化/中性化流水线、Alpha 因子合成加权/多期限衰减/GBDT 截面排序与实盘归因、公式化因子自动挖掘（GP/RL/LLM）、协同式 RL 与人机交互 Alpha 谱系（AlphaGen/AlphaQCM/AlphaForge/Alpha-GPT）、A 股北向资金与两融 2024 断档及做空约束收紧、强类型遗传规划 STGP 与 NSGA-II 多目标演化、LLM 演化因子挖掘 AST 去重与序贯在线 FDR（AlphaAgent/R&D-Agent-Quant/LORD/SAFFRON）、高维金融特征提取（高频降频聚合/路径签名/因果小波/跨资产图溢出）、截面排序损失/共形预测/因子拥挤对称正交、技术指标连续化/去共线性/平滑状态门控与 Kritzman 吸收率、五大指标库批流一致性源码审计（TA-Lib/talipp/ta-rs/Polars）、ZigZag/TD 九转/谐波/零延迟均线网红指标避雷、量价确认与缩量减仓、多档 OFI/Hawkes/Queue-Reactive、Ehlers 滤波、江恩摆动图、缠论六级递归状态机与重绘审计、威科夫三大定律与无前视事件重构、艾略特波浪与斐波那契不可证伪性证伪、日本蜡烛图形态跨市场实证与 TA-Lib 源码排雷、足迹图与网红指标排雷、CoCo-Alpha 与 QuantaAlpha v4 的 Agent 演化 Alpha 挖掘及版本修订、流式指标 O(1) 数值稳定性与无重绘市场结构原语、非时间价格图表族（P&F/Kagi/TLB/Range Bars/Equivolume）、经典几何图表形态核回归算法与跨时代实证、交易方向分类（Tick Rule/Lee-Ready/BVC）、加密合约多空比与主动买盘定位因子 | 49 | [网页版直达](https://liuyejinghong.github.io/quant-field-notes-web/09-indicators-factors/) |

---

## 生态与配套项目

| 项目 | 定位 |
| :--- | :--- |
| **[quant-field-notes](https://github.com/liuyejinghong/quant-field-notes)**（本仓） | 纯 Markdown 知识底座 + 零依赖 CLI/严格质检门禁 + 4 个成套 `ethan-*` 量化 Skill（`ask-ethan` / `ethan-scan` / `ethan-audit` / `ethan-diagnose`） |
| **[quant-field-notes-web](https://github.com/liuyejinghong/quant-field-notes-web)** · [在线访问](https://liuyejinghong.github.io/quant-field-notes-web/) | 面向人类阅读的解耦 Quartz 4 静态站：自动内联概念互链、交互式知识图谱与反向链接 |
| **[QuantPort 官网](https://quantport.cloud)** | QuantPort 量化研究资料与公开产品入口 |
| **[ChartLoom](https://chart.quantport.cloud)** · [在线体验](https://chart.quantport.cloud/demo) | 跨资产 AI 看盘与图表研究工具 |
| **[ethan-audit](skills/ethan-audit/README.md)**（内置组件） | 本仓内置的 6 层反过拟合统计验真引擎（原独立仓 `overfit-guard` 已收口合并至本仓维护） |
| **[ethan-diagnose](skills/ethan-diagnose/README.md)**（内置组件） | 本仓内置的交易亏损病因诊断引擎（原独立仓 `trade-autopsy` 已收口合并至本仓维护） |

---

## 协议与致谢 / License & Attribution

- **默认协议（代码、原创文档、知识卡、汇编及后续全部新增/修改）**：[MIT + NO CLAUDE License (MITNC-1.0)](./LICENSE) — 覆盖全部源码、`skills/`（含代码与 Markdown 文档）、索引与门面文档（`README*`、`INDEX.md`、`STYLES.md`、`llms.txt`、`index.json`）、约 439 篇原创卡片、改编卡中的全部原创增量与全库汇编本身。
- **上游例外（46 篇改编卡基础内容）**：仅明确标注改编自 [awesome-claude-trading](https://github.com/RitOnchain/awesome-claude-trading)（`@RitOnchain`）的 46 篇卡片中源自上游的既有基础内容保留 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)；其中的本仓原创增改、重排与核验边界仍适用 `MITNC-1.0`。
- **上游致谢**：本库在严格遵守原始开源协议前提下，去壳改编并综合提炼自 [awesome-claude-trading](https://github.com/RitOnchain/awesome-claude-trading)（CC BY 4.0）、[tradermonty/claude-trading-skills](https://github.com/tradermonty/claude-trading-skills)（MIT）、[stefan-jansen/machine-learning-for-trading](https://github.com/stefan-jansen/machine-learning-for-trading)（MIT）、[nkaz001/hftbacktest](https://github.com/nkaz001/hftbacktest)（MIT）、[je-suis-tm/quant-trading](https://github.com/je-suis-tm/quant-trading)（Apache-2.0）、[rolling-panda-san/notebooks](https://github.com/rolling-panda-san/notebooks)（MIT）、[pst-group/pysystemtrade](https://github.com/pst-group/pysystemtrade)（GPL-3.0）等开源社区资产；完整来源与协议清单见 [sources/README.md](sources/README.md)。
