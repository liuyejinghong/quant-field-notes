---
name: ethan-scan
description: Sweep a quantitative trading domain or inspect and review any GitHub quant repository (single or multi-repo), paper batch, or indicator set, triage findings (New Card / Merge / Reject), author SCHEMA-compliant cards into quant-field-notes, and run full verification and independent math/citation review (not backtest overfitting checks -> use ethan-audit). Trigger on "ethan-scan", "扫库", ingesting a GitHub quant repo into the KB, or bulk-curating cards.
---

# Ethan Scan — 量化知识库领域扫描、源码实读与入库协议

> **AI 时代的一人量化公共基础设施：一手溯源、挤干水分、先看清失效边界，永久免费开放。**
> 面向任意 AI Agent 的便携三阶段扩库协议：**Stage 1 存量盘点 + 一手锚点账本 → Stage 2 锚点绑定撰卡 + 统一门禁 → Stage 3 独立只读数学/机制/引文复核**。
> 所有 Frontmatter、排版、脱敏与引文红线均以仓库根 [SCHEMA.md](../../SCHEMA.md) 为唯一权威定义。

---

## 0. 定位知识库根目录

每次独立 shell 调用不共享环境变量：先解析一次仓库根目录 `KB_ROOT`（将 `<path-to-this-SKILL.md>` 替换为本文件实际路径），确认存在 `scripts/kb.py` 后把字面路径双引号代入后续命令：

```bash
KB_ROOT="${QUANT_KB_ROOT:-$(python3 -c 'import pathlib, sys; print(pathlib.Path(sys.argv[1]).resolve().parents[2])' "<path-to-this-SKILL.md>")}"
test -f "$KB_ROOT/scripts/kb.py" || { echo "ERROR: set QUANT_KB_ROOT to your quant-field-notes repo root" >&2; exit 1; }
```

### 一手检索与回退阶梯（Web / Repo Fallback Ladder）

1. **学术与监管事实**：优先通过宿主联网搜索工具核验作者、年份、期刊卷期页码与核心实证数字；若外部搜索工具连续失败 2 次，立即停止重试，改将待核条目写入提案的 `Unverified` 小节，绝不凭记忆补全。
2. **GitHub 开源仓库（强制读源码）**：禁止仅凭 README 写结论。优先用 `gh api` 直接拉取目录树与原始源码正文：
   ```bash
   gh api 'repos/<owner>/<repo>/git/trees/HEAD?recursive=1' --jq '.tree[].path'
   gh api -H 'Accept: application/vnd.github.raw+json' 'repos/<owner>/<repo>/contents/<path>'
   ```
   未登录 `gh` 时回退到公开 raw URL 或临时浅克隆（`git clone --depth 1` 到 `/tmp`，读完删除）。必须同步核查 `LICENSE`（遇到明确禁止改编/入库/RAG 的专有协议，直接拒收且零摘录）。
3. **控制阅读预算**：用搜索或切片定向读取核心文件，不整篇通读数千行无关代码。

---

## 模式选择

- **默认模式（全自动端到端闭环）**：自动连续推进 **Stage 1（存量盘点 + 锚点账本）→ Stage 2（撰卡/合入 + 统一门禁）→ Stage 3（独立只读复核 + 清理）**，不在 Stage 1 后停下来索要确认；仅当遇到核心 GitHub 源码与许可文件不可达，或需大幅改写既有核心结构等实质阻塞时才暂停询问（明确禁止改编/入库的专有许可按上文直接拒收；外部联网搜索失败按上文写入 `Unverified` 后继续）。
- **仅提案模式（显式指定）**：仅当用户明确要求“先出提案再写 / 只评估不改文件”时，在 Stage 1 输出 `.ethan-scan-proposal.md` 后暂停等待确认。

---

## Stage 1：存量盘点、一手锚点账本与三分流提案

### 1. 先盘点存量覆盖

```bash
python3 "$KB_ROOT/scripts/kb.py" map
python3 "$KB_ROOT/scripts/kb.py" query "<2-6 个中英文核心词>" --top 5
```

同时检查目标 `kb/<domain>/` 已有文件名。若核心主题已有主卡，优先规划为增量合入而非另起薄卡。

### 2. 三分流标尺（Three-Way Triage）

| 决策 | 适用标准 |
| :--- | :--- |
| **New Card** | 尚未收录的策略家族、核心方法论或独立微结构/风控机制，具备足够经核实的公式、实证边界与失效方式深度（遵循 [SCHEMA.md](../../SCHEMA.md)）。 |
| **Merge into Existing** | 有价值的细节补充、实操陷阱或轻量开源工具，适合合入已有主卡（如 `sys-open-source-quant-projects-landscape` 或对应策略/指标卡）。 |
| **Reject** | 重绘/噱头指标、仅包壳 README 无可验证核心的仓库、无出处博客观点、许可不合规或单薄重复内容。 |

### 3. Stage 1 交付契约（`.ethan-scan-proposal.md`，建议 ≤ 140 行）

提案必须包含以下四部分，且末尾附带**机器可读的 YAML `scope` + `anchors` 账本（Claim Ledger）**供 Stage 2 严格绑定：

1. **存量覆盖与结构性盲区**：已检现有卡片及真实覆盖缺口；
2. **三分流表**：每项标明 `New Card` / `Merge into Existing` / `Reject`、精确目标路径与一句话理由；
3. **锚点账本（YAML `scope` + `anchors`）**：
   ```yaml
   scope:
     new: ["kb/<domain>/<slug>.md"]
     merge: ["kb/<domain>/<existing>.md"]
     xlink: ["kb/<domain>/<related>.md"]
   anchors:
     - id: C1
       cite: "Author (Year), Title, Journal Vol(Issue), pp."
       source: "search_web | gh api <owner>/<repo>/<path> | LICENSE"
       verified_facts: ["具体已核验机制或实证数字"]
       do_not_extrapolate: ["明确禁止凭记忆外推的口径或市场归属"]
   ```
4. **未核实项（`Unverified`）**：集中列出未能核实、Stage 2 严禁写入正文的内容。

**完成标准**：写入含完整 YAML `scope` + `anchors` 账本的 `.ethan-scan-proposal.md` 后直接进入 Stage 2；仅在用户显式指定“仅提案模式”或遇到实质阻塞时暂停等待确认。

---

## Stage 2：锚点绑定撰卡、元数据同步与统一门禁

1. **严格遵守 [SCHEMA.md](../../SCHEMA.md)** 与 [templates/](../../templates/) 对应模板。
2. **锚点锁定红线（Anchor-Only Citation Lock）**：
   - 正文中引用的每一位作者、年份、期刊卷期、实证数字、市场归属与源码行为，**只能来自 Stage 1 的 `anchors` 账本或本阶段工具实测输出**；
   - **严禁凭记忆顺手补充任何未在账本内的论文、跨市场归属或源码默认值**；拿不准就省略或写入 `Unverified`。
3. **同步元数据与同义词**：
   - 更新 `sources/README.md`、`LOG.md`（按卡片 ID + 一行索引记录，不复抄公式）与 `README.md` 篇数；
   - 如需新增检索同义词，仅编辑 `scripts/synonyms.json`（不修改 `scripts/kb.py` 门禁代码）。
4. **运行唯一统一门禁（Stage 2 完成标准）**：
   ```bash
   cd "$KB_ROOT" && python3 scripts/kb.py gate --changed
   ```
   该命令依次执行 `build` → `lint --strict --changed`（0 errors、0 warnings、改动卡强制检 `sources` 与核心章节）→ 全仓 3 套单元测试（`tests`、`ethan-audit/tests`、`ethan-diagnose/tests`）。全部退出码 `0` 才算通过。

---

## Stage 3：独立只读五项复核（含 Check 0 数学与机制）、清理与验收

### 1. 生成审稿工作单并强制角色分离

写卡与审稿必须严格分离（禁止作者上下文自我审批）：先用零依赖工具生成确定性断言工作单，再派发**全新只读上下文**逐项审查 `git diff` + 工作单：

```bash
cd "$KB_ROOT" && python3 scripts/kb.py claims --changed --anchors .ethan-scan-proposal.md
```

### 2. 五项独立只读审查（机械 lint 抓不到的核心风险）

0. **Check 0 — 数学、符号与微结构机制核验（最高优先级）**：
   - 对每一条含 `±` / `∓` / 不等式 / 推导恒等式的公式，**代入一组具体数值或正负号特例**核对是否与紧邻正文方向一致，并核查量纲与极限边界；
   - 对每一项比率指标（Sharpe、IR、CAGR、ROC、滑点 bps）核查**缩放不变性与分母/成本口径**；
   - 对微结构与市场设计机制（撮合、减速带、排队、重定价）显式写出**事件发生先后顺序**，戳穿“表面对称实则无效”的伪解释。
1. **引文与源码保真（对照 Claim Ledger）**：逐条核对 `[CHECK-ANCHOR]` 标记，清除任何脱离 Stage 1 锚点凭记忆补写的论文、市场归属或源码外推。
2. **颗粒度与失效边界**：确认每张新卡配得上独立成篇且写透实质性失效条件；单薄内容退回合并。
3. **Markdown 与链接细节**：复核反引号无 `\$`、数学无裸 Unicode 希腊字母、表格列齐、双向相对链接有效。
4. **隐私与改动范围**：执行 `git status --short`，核对改动文件集合与 Stage 1 `scope` 精确一致，确认零私有信息与本机绝对路径。

独立审查须明确给出三项子结论（**Math & Mechanism / Evidence & Citations / Scope & Privacy**）：任一项非 `PASS` 则修正后重跑 `python3 scripts/kb.py gate --changed`。

### 3. 清理、验收与可选本地同步

1. **区分两级验收状态**：
   - **`Content accepted`**：独立五项审查全 `PASS` + `python3 scripts/kb.py gate --changed` 退出码 `0`；
   - **`Published`（可选）**：用户明确要求提交推送或同步外部站点/索引后再执行。
2. 删除临时 `.ethan-scan-proposal.md`（若已创建）。
3. 若本机 `qmd` 已注册 `quant-field-notes` 集合，可刷新本地语义索引：
   ```bash
   command -v qmd >/dev/null 2>&1 && qmd collection list 2>/dev/null | grep -q 'quant-field-notes' && (cd "$KB_ROOT" && qmd update && qmd embed)
   ```
4. 汇报新建/更新文件清单、三分流决策、独立复核修正摘要与完整门禁输出；**仅在用户明确要求时**执行显式路径 `git add <files>`、`git commit` 与 `git push`。
