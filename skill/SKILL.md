---
name: quant-field-notes
description: On-demand quantitative trading knowledge base (strategies, backtesting pitfalls, overfitting audits, execution microstructure, risk/Kelly math, research architectures, postmortem cases). Use whenever the user asks to consult quant experience/knowledge base, look up trading strategies or pitfalls, or compile a new quant article/paper/lesson into the knowledge base.
---

# quant-field-notes — 按需量化知识库接入协议

> **铁律：严禁遍历或批量读取 `kb/` 全部文档。** 永远走“1 次极薄检索 → 只读 1–3 张命中卡片”的三层渐进式披露路径，将上下文消耗压到最低。

---

## 0. 定位检索工具（优先 `qmd` 混合检索，自动回退 `quant-kb`）

1. **优先检测本地 `tobi/qmd`**（BM25 + 本地语义向量 + LLM 重排，适合自然语言与跨术语语义检索）：
   ```bash
   # 快速关键词检索（<100ms）
   qmd search "<关键词>" -c quant-field-notes -n 5
   # 混合检索 + 本地重排（最佳召回，适合跨术语或自然语言提问）
   qmd query "<自然语言或中英混合问题>" -c quant-field-notes -n 5
   ```
2. **零依赖兜底 / 领域地图与入库门禁使用 `quant-kb`**（优先全局软链 `quant-kb`，否则经本 `SKILL.md` 路径解析 `scripts/kb.py`）：
   ```bash
   KB_CLI="$(command -v quant-kb || true)"
   if [ -z "$KB_CLI" ]; then
     KB_ROOT="$(python3 -c 'import pathlib, sys; print(pathlib.Path(sys.argv[1]).resolve().parents[1])' "<path-to-this-SKILL.md>")"
     KB_CLI="python3 $KB_ROOT/scripts/kb.py"
   fi
   ```

---

## 工作流 A：低开销按需查经验（默认只花 1 次检索 + 1–3 次读卡）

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
   - 使用 `read_file` 读取命中结果的 `Path`，或运行 `$KB_CLI show <card-id> --section "<章节名>"` 仅抽取目标小节；
   - **高频架构路由快捷方式**：若用户要求“从零搭建交易系统 / 技术选型不重造轮子 / 设计实盘 OMS、对账与崩溃恢复”，优先读取 `sys-zero-to-one-trading-system-blueprint`、`sys-live-oms-reconciliation-and-recovery` 与 `wf-agent-trading-safety-guardrails`。
3. **基于卡片给出指引并标注出处**：
   - 明确引用命中的卡片标题、核心结论与**失效方式/反面证据**；
   - 若命中卡片关联了可执行工具（如 `overfit-guard`、`trade-autopsy`），提示用户可直接运行对应体检工具。

---

## 工作流 B：把新文章 / 论文 / 复盘编译入库

> 若需系统扫描整个量化子领域或批量审计多个 GitHub 开源仓库源码后入库，请直接使用配套的 [kb-scan Skill](../skills/kb-scan/SKILL.md)。

当用户丢来一篇新文章、GitHub 仓库、论文或脱敏后的实战踩坑要求入库时：

1. **先查重**：运行 `$KB_CLI query "<主题>" --top 5`，判断是**更新已有卡片**还是**新建一张原子卡片**。
2. **按规范编写**：参照仓库内 `SCHEMA.md` 与 `templates/`，控制单卡在 100–300 行内，写清：
   - 必填 YAML Frontmatter（`id`, `title`, `domain`, `kind`, `tags`, `evidence`, `updated`, `summary`）；
   - 正文结论先行，**必须包含“失效方式 / 反面证据”**与外部来源链接；
   - **公开仓库脱敏红线**：绝不写入任何私有项目名、实盘账户/实例名、私有策略参数或密钥。
3. **登记并重建索引 + 门禁校验**：
   - 在 `sources/README.md` 登记新来源，在 `LOG.md` 追加一行记录；
   - 运行：
     ```bash
     $KB_CLI build
     $KB_CLI lint --strict
     # 若本机已安装 qmd，同步刷新本地向量索引：
     command -v qmd >/dev/null 2>&1 && qmd update && qmd embed
     ```
   - 确认 0 error 后再提交或汇报。
