---
name: ask-ethan
description: Ask Ethan's quantitative trading knowledge base (quant-field-notes) and Field Lab ecosystem. Use whenever the user says "ask Ethan", "问 Ethan", "问一下 Ethan", "查经验库", "查量化知识库", asks to consult quant strategies, backtesting pitfalls, overfitting audits, execution microstructure, risk/Kelly math, live OMS architecture, or postmortem cases, or asks to compile a new quant article/paper/lesson into the knowledge base.
---

# Ask Ethan — 量化实战经验库入口与生态路由

> **不卖课，不吹圣杯，先写清楚怎么会亏钱。**
> **铁律：严禁遍历或批量读取 `kb/` 全部文档。** 永远走“1 次极薄检索 → 只读 1–3 张命中卡片”的三层渐进式披露路径，用事实、公式与失效边界作答。

---

## 0. 定位检索工具（优先 `qmd` 混合检索，自动回退 `quant-kb`）

1. **优先检测本地 `tobi/qmd`**（BM25 + 本地语义向量 + 重排，适合中文口语与跨术语语义检索）：
   ```bash
   # 快速关键词检索（<100ms）
   qmd search "<关键词>" -c quant-field-notes -n 5
   # 混合检索 + 本地重排（最佳召回，适合自然语言与中英混合提问）
   qmd query "<自然语言或中英混合问题>" -c quant-field-notes -n 5
   ```
2. **零依赖兜底 / 领域地图与入库门禁使用 `quant-kb`**（优先全局软链 `quant-kb`，否则经本 `SKILL.md` 路径解析 `scripts/kb.py`）：
   ```bash
   KB_CLI="$(command -v quant-kb || true)"
   if [ -z "$KB_CLI" ]; then
     KB_ROOT="$(python3 -c 'import pathlib, sys; print(pathlib.Path(sys.argv[1]).resolve().parents[2])' "<path-to-this-SKILL.md>")"
     KB_CLI="python3 $KB_ROOT/scripts/kb.py"
   fi
   ```

---

## 1. 工作流 A：低开销按需查经验（默认 1 次检索 + 1–3 次读卡）

1. **一次检索拿 Top-5 摘要**：
   - 若本机已注册 `qmd` 的 `quant-field-notes` 集合，优先运行 `qmd query "<问题>" -c quant-field-notes -n 5`（或快速词搜 `qmd search`）；
   - 否则运行零依赖 `quant-kb`（耗时 `< 20ms`，输出 `< 1.5 KB`）：
     ```bash
     $KB_CLI query "<2-6 个中英文关键词>" --top 5
     # 按需缩小范围：
     # $KB_CLI query "滑点 挂单" --domain 04-execution-microstructure --top 5
     # $KB_CLI map   # 仅在需要看全库 9 大领域分布时运行
     ```
2. **只打开最相关的 1–3 张卡片**：
   - 用 `read_file` 读取命中结果的 `Path`，或运行 `$KB_CLI show <card-id> --section "<章节名>"` 仅抽取目标小节；
   - **高频架构快捷路由**：若用户要求“从零搭建交易系统 / 技术选型不重造轮子 / 设计实盘 OMS、对账与崩溃恢复”，优先读取 `sys-zero-to-one-trading-system-blueprint`、`sys-live-oms-reconciliation-and-recovery` 与 `wf-agent-trading-safety-guardrails`。
3. **按经验库口径作答并标注出处**：
   - 结论先行，明确引用命中的卡片标题、证据等级与**失效方式 / 反面证据**，不替策略粉饰回测；
   - 若问题进入扫库扩充、回测验真或实盘亏损诊断阶段，按下方生态路由表提示或衔接对应工具。

---

## 2. Field Lab 生态路由（按场景分流）

| 用户当前诉求 | 推荐路由 | 说明 |
| :--- | :--- | :--- |
| 查策略、指标排雷、回测陷阱、微结构、风控仓位、系统架构或历史暴雷 | **留在 `ask-ethan`**（工作流 A） | 检索 `quant-field-notes` 精准读 1–3 张卡片作答 |
| 把单篇文章、论文或脱敏复盘编译入库 | **留在 `ask-ethan`**（工作流 B） | 查重 → 按 `SCHEMA.md` 撰卡 → 重建索引与门禁 |
| 系统扫描整个量化子领域，或批量审计多个 GitHub 仓库源码后入库 | **[`kb-scan`](../kb-scan/SKILL.md)** | 三阶段协议：存量盘点 + 源码实读 + 三分流提案 + 独立复核 |
| 回测跑完要验真（过拟合审计、多重检验 DSR / PBO / SPA、参数高原、跨标的零重调） | **`overfit-guard`**（[Field Lab](https://github.com/liuyejinghong/overfit-guard)） | 若本机已安装该 Skill 直接调用，否则指引用户安装运行 6 层反过拟合体检 |
| 策略或实盘亏钱要找病因（IS 滑点归因、MAE/MFE、扫损、Purged K-Fold 过滤线索） | **`trade-autopsy`**（[Field Lab](https://github.com/liuyejinghong/trade-autopsy)） | 若本机已安装该 Skill 直接调用，否则指引用户安装运行亏损病因尸检 |

---

## 3. 工作流 B：把单篇文章 / 论文 / 复盘编译入库

> 若需系统扫描整个量化子领域或批量审计多个 GitHub 开源仓库源码后入库，请直接切换至 [kb-scan Skill](../kb-scan/SKILL.md)。

当用户丢来一篇新文章、GitHub 仓库、论文或脱敏后的实战踩坑要求入库时：

1. **先查重**：运行 `$KB_CLI query "<主题>" --top 5`，判断是**更新已有卡片**还是**新建一张原子卡片**。
2. **按规范编写**：参照仓库内 [SCHEMA.md](../../SCHEMA.md) 与 [templates/](../../templates/)，控制单卡在 80–220 行（上限 380 行），写清：
   - 必填 YAML Frontmatter（`id`, `title`, `domain`, `kind`, `tags`, `evidence`, `updated`, `summary`）；
   - 正文结论先行，**必须包含实质性的「失效方式与反面证据」**与外部来源链接；
   - **公开仓库脱敏红线**：绝不写入任何私有项目名、实盘账户/实例名、私有策略参数、密钥或本机绝对路径。
3. **登记并重建索引 + 门禁校验**：
   - 在 `sources/README.md` 登记新来源，在 `LOG.md` 顶部追加一行记录；
   - 运行：
     ```bash
     $KB_CLI build
     $KB_CLI lint --strict
     # 若本机已安装 qmd，同步刷新本地向量索引：
     command -v qmd >/dev/null 2>&1 && qmd update && qmd embed
     ```
   - 确认 0 error 后再提交或汇报。
