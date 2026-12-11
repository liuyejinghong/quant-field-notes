---
name: ask-ethan
description: Ask Ethan's quantitative trading knowledge base (quant-field-notes) and suite router. Use for conceptual quant Q&A, strategy/indicator/backtest/risk/OMS/postmortem lookups (when no exported data tables or trade ledgers need CLI execution), single-article/paper ingestion, or routing to ethan-scan / ethan-audit / ethan-diagnose. Trigger on "ask Ethan", "问 Ethan", "问一下 Ethan", "查经验库", or "查量化知识库".
---

# Ask Ethan — 量化实战经验库入口与套件总路由

> **AI 时代的一人量化公共基础设施：一手溯源、挤干水分、先看清失效边界，永久开源。**
> **铁律：严禁遍历或批量读取 `kb/` 全部文档。** 永远走“1 次极薄检索 → 只读 1–3 张命中卡片”的三层渐进式披露路径，用事实、公式与失效边界作答。

---

## 1. 工作流 A：低开销按需查经验（1 次检索 + 1–3 次读卡）

每次独立 shell 调用不共享环境变量：先解析一次仓库根目录 `KB_ROOT`（将 `<path-to-this-SKILL.md>` 替换为本文件实际路径），确认存在 `scripts/kb.py` 后，把字面路径双引号代入后续命令：

```bash
KB_ROOT="${QUANT_KB_ROOT:-$(python3 -c 'import pathlib, sys; print(pathlib.Path(sys.argv[1]).resolve().parents[2])' "<path-to-this-SKILL.md>")}"
test -f "$KB_ROOT/scripts/kb.py" || { echo "ERROR: set QUANT_KB_ROOT to your quant-field-notes repo root" >&2; exit 1; }
```

1. **一次检索拿 Top-5 摘要**：
   - 先检测本地 `tobi/qmd` 是否已注册 `quant-field-notes` 集合：
     ```bash
     command -v qmd >/dev/null 2>&1 && qmd collection list 2>/dev/null | grep -q 'quant-field-notes'
     ```
     若命中，优先运行混合语义检索（加 `--full-path` 直接返回可读磁盘路径）：
     ```bash
     qmd query "<自然语言或中英混合问题>" -c quant-field-notes -n 5 --full-path
     # 快速关键词检索：qmd search "<关键词>" -c quant-field-notes -n 5 --full-path
     ```
   - 否则回退零依赖 `quant-kb`（`python3 "$KB_ROOT/scripts/kb.py"`）：
     ```bash
     python3 "$KB_ROOT/scripts/kb.py" query "<2-6 个中英文关键词>" --top 5
     # 按域缩小范围：python3 "$KB_ROOT/scripts/kb.py" query "滑点 挂单" --domain 04-execution-microstructure --top 5
     # 全库 9 大领域分布：python3 "$KB_ROOT/scripts/kb.py" map
     ```
2. **只打开最相关的 1–3 张卡片**：
   - 优先用 `python3 "$KB_ROOT/scripts/kb.py" show <card-id> --section "<章节名>"` 仅抽取目标小节，或用宿主文件读取工具打开命中卡片路径；
   - **高频架构快捷路由**：若用户要求“从零搭建交易系统 / 技术选型不重造轮子 / 设计实盘 OMS、对账与崩溃恢复”，优先读取 `sys-zero-to-one-trading-system-blueprint`、`sys-live-oms-reconciliation-and-recovery` 与 `wf-agent-trading-safety-guardrails`。
3. **按经验库口径作答并守住诚实边界**：
   - 结论先行，明确引用命中卡片标题、证据等级与**失效方式 / 反面证据**，不替策略粉饰回测；
   - **未命中护栏**：若 Top-5 均未命中相关机制，**明确告知用户经验库当前未覆盖该主题**，区分哪些属于你的通用推断，绝不假借经验库名义编造结论；
   - 若用户问题进入扫库扩充、亏损归因或回测验真阶段，按下方套件路由表交接。

---

## 2. Ethan 量化套件路由（按输入物与阶段分流）

路由到其他 Skill 时，把已确认的**交接载荷**一并带入，避免让用户重复提供路径或口径：

| 场景与输入物 | 路由目标 | 交接载荷（避免重复提问） |
| :--- | :--- | :--- |
| 概念提问、策略/指标排雷、架构/风控咨询（无待跑数据表） | **留在 `ask-ethan`**（工作流 A） | — |
| 单篇文章、论文或脱敏复盘笔记入库（**不含** GitHub 仓库） | **留在 `ask-ethan`**（工作流 B） | — |
| 扫描整个量化子领域，或实读**任意** GitHub 仓库源码后入库 | **[`ethan-scan`](../ethan-scan/SKILL.md)** | `{目标领域或仓库列表, 是否已授权直接入库}` |
| 已有闭环成交流水（回测或实盘 CSV/JSON），改策略前先查亏损死因 | **[`ethan-diagnose`](../ethan-diagnose/SKILL.md)** | `{流水路径, 收益/费用符号约定, K 线时间戳约定}` |
| 已有导出回测试验表 / 参数网格 / 跨资产表，调参后做 6 层防过拟合验真 | **[`ethan-audit`](../ethan-audit/SKILL.md)** | `{数据表路径, 收益单位, 累计历史试验数}` |

---

## 3. 工作流 B：单篇文章 / 论文 / 复盘笔记入库

> 凡涉及 **GitHub 开源仓库**（即使只有 1 个）或整个子领域扫描，一律改走 [ethan-scan](../ethan-scan/SKILL.md) 执行强制源码实读与开源协议核查。

当用户提供单篇文章、学术论文或脱敏实战复盘要求入库时：

1. **先查重**：运行 `python3 "$KB_ROOT/scripts/kb.py" query "<主题>" --top 5`，决定**增补已有主卡**还是**新建原子卡**。
2. **按单一规范编写**：严格遵循仓库根 [SCHEMA.md](../../SCHEMA.md)（含 Frontmatter、必填 `sources`、CommonMark/KaTeX 卫生、引文锚点纪律与脱敏红线）及 [templates/](../../templates/) 对应模板；无法核实的年份、数字或出处直接省略或明确标注待核，绝不凭记忆补全。
3. **登记元数据、做独立/数学核验并跑统一门禁**（与 `ethan-scan` 保持同一套严格标准）：
   - 更新 `sources/README.md` 与 `LOG.md`；若新增了卡片，同步更新 `README.md` 篇数，并按需在 `scripts/synonyms.json` 补充高频双语别名；
   - 在 `"$KB_ROOT"` 下运行统一门禁与审稿断言抽取：
     ```bash
     cd "$KB_ROOT" && \
       python3 scripts/kb.py gate --changed && \
       python3 scripts/kb.py claims --changed
     ```
   - 涉及非平凡公式、微结构机制或外部实证数字时，必须按 `ethan-scan` Stage 3 的 **Check 0（数学符号/量纲/缩放不变性 + 机制时序）** 与独立只读视角复核（优先派发全新只读上下文），确认无误后再同步本地 `qmd`（如已配置）：
     ```bash
     command -v qmd >/dev/null 2>&1 && qmd collection list 2>/dev/null | grep -q 'quant-field-notes' && (cd "$KB_ROOT" && qmd update && qmd embed)
     ```
   - 确认 0 error / 0 warning 且全部单测通过后再汇报；仅在用户明确要求时使用显式路径提交或推送。
