---
name: ethan-scan
description: Sweep a quantitative trading domain or inspect and review any GitHub quant repository (single or multi-repo), paper batch, or indicator set, triage findings (New Card / Merge / Reject), author SCHEMA-compliant cards into quant-field-notes, and run full verification and editorial review (not backtest overfitting checks -> use ethan-audit). Trigger on "ethan-scan", "kb-scan", "扫库", ingesting a GitHub quant repo into the KB, or bulk-curating cards.
---

# Ethan Scan — 量化知识库领域扫描、源码实读与入库协议

> **AI 时代的一人量化公共基础设施：一手溯源、挤干水分、先看清失效边界，永久开源。**
> 面向任意 AI Agent 的三阶段扩库协议：**Stage 1 盘点与源码实读出三分流提案（暂停确认）→ Stage 2 高密度撰卡并过全量门禁 → Stage 3 独立复核事实与边界**。

---

## 0. 定位知识库根目录

每次独立 shell 调用不共享环境变量：先解析一次仓库根目录 `KB_ROOT`（将 `<path-to-this-SKILL.md>` 替换为本文件实际路径），确认存在 `scripts/kb.py` 后把字面路径双引号代入后续命令：

```bash
KB_ROOT="${QUANT_KB_ROOT:-$(python3 -c 'import pathlib, sys; print(pathlib.Path(sys.argv[1]).resolve().parents[2])' "<path-to-this-SKILL.md>")}"
test -f "$KB_ROOT/scripts/kb.py" || { echo "ERROR: set QUANT_KB_ROOT to your quant-field-notes repo root" >&2; exit 1; }
```

- **源码实读工具**：优先用 `gh api` 拉取原始源码；未安装或未登录 `gh` 时，可回退到网页读取 raw 文件或临时浅克隆（`git clone --depth 1` 到临时目录，读完删除）。
- **本地语义索引（可选）**：若本机 `qmd` 已注册 `quant-field-notes` 集合，在 Stage 3 同步刷新。

---

## 模式选择

- **默认模式（先提案、确认后再写）**：执行 Stage 1 输出三分流提案后**立即暂停**，等用户确认或调整后再进入 Stage 2 与 Stage 3。
- **已预授权 / 单仓库定向模式**：仅当用户已明确指定目标卡片范围并授权直接入库时，可连续推进 Stage 1 → Stage 2 → Stage 3。

---

## Stage 1：存量盘点、一手源实读与三分流提案

### 1. 先盘点存量覆盖

提出任何新卡前，先检查 `kb/` 已有覆盖，避免重复立卡：

```bash
python3 "$KB_ROOT/scripts/kb.py" map
python3 "$KB_ROOT/scripts/kb.py" query "<2-6 个中英文核心词>" --top 5
```

同时查看目标 `kb/<domain>/` 目录已有文件名。若核心主题已有主卡，优先规划为增量合入而非另起新卡。

### 2. 一手源采集与反幻觉标准

1. **学术论文与实证数据**：核实作者、发表年份、期刊/来源与核心实证数字。**所有数字必须直接来自本会话工具输出**；无法核实的年份、数字或出处直接省略，或集中列在提案的 `Unverified` 小节，绝不猜测补全。
2. **GitHub 仓库必须实读源码**：禁止仅凭 README 写结论。检查仓库目录树与核心算法/撮合/风控源码：
   ```bash
   # 查看目录树
   gh api 'repos/<owner>/<repo>/git/trees/HEAD?recursive=1' --jq '.tree[].path'
   # 直接拉取原始源码正文（避免默认 JSON Base64 编码）
   gh api -H 'Accept: application/vnd.github.raw+json' 'repos/<owner>/<repo>/contents/<path>'
   ```
   记录真实源码路径、关键函数/类、数学/启发式假设、工程缺陷与失效边界，并核查 `LICENSE`（遇到明确禁止改编/入库/RAG 的专有协议，直接拒收且零摘录）。
3. **控制阅读预算**：用搜索或切片定向读取核心文件，不整篇通读数千行无关代码。

### 3. 三分流标尺（Three-Way Triage）

| 决策 | 适用标准 |
| :--- | :--- |
| **New Card** | 尚未收录的策略家族、核心方法论或独立微结构/风控机制，具备足够经核实的公式、实证边界与失效方式深度（遵循 [SCHEMA.md](../../SCHEMA.md) 篇幅标准）。 |
| **Merge into Existing** | 有价值的细节补充、实操陷阱或轻量/小众开源工具，适合合入已有主卡（如 `sys-open-source-quant-projects-landscape` 或对应策略/指标卡）。 |
| **Reject** | 重绘/噱头指标、仅包壳 README 无可验证核心的仓库、无出处博客观点、许可不合规或单薄重复内容。 |

### 4. Stage 1 完成标准与人工确认门

输出简洁的分流提案（直接汇报给用户，或写入临时文件 `.ethan-scan-proposal.md`，控制在 **120 行以内**），必须包含：
1. **存量覆盖清单**：该领域已有相关卡片及覆盖盲区；
2. **三分流表**：每项标明 `New Card` / `Merge into Existing` / `Reject`、精确目标路径与一句话理由；
3. **已核验证据表**：论文（作者、年份、实证结论）与 GitHub 仓库（具体实读过的源码路径 + 机制/局限 + 许可证）；
4. **未核实项（如有）**：明确列出未能核实而不写入正文的内容。

**完成标准**：若非预授权模式，展示提案并**暂停等待用户确认**后再进入 Stage 2。

---

## Stage 2：按规范编撰卡片、更新元数据与全量门禁

动笔前阅读 [SCHEMA.md](../../SCHEMA.md)（篇幅、Frontmatter、证据分级与脱敏红线的唯一权威定义）及 [templates/](../../templates/) 对应模板。

### 1. 卡片高频排版与质量核对

1. **结构与密度**：标题下方紧跟 `> **核心判断**：...`，按 `SCHEMA.md` 篇幅标准保持高密度（推荐 80–220 行精炼表达，不超过 380 行告警线），**必须包含实质性的「失效方式与反面证据」**与 `## 关联卡片`（纯相对 Markdown 链接 `../dir/file.md`）。
2. **诚实标注 `evidence`**：严格按事实选用 `peer-reviewed` / `empirical` / `practitioner` / `heuristic`。
3. **CommonMark 中日韩粗体贴边**：将 `：` 与 `“...”` 放在粗体符号之外（`**术语**：解释`、`“**概念**”`）；粗体以 `）` 结尾且紧跟中文或字母时，在 `**` 后加空格（`**术语（Abbr）** 用于`）或把括号放粗体外。
4. **KaTeX 货币符号 `$` 卫生**：正文美元金额转义为 `\$`（如 `\$500–\$1,000`）；行内代码反引号内写裸 `$`（如 `` `$100` ``），不在反引号或行内 `$ ... $` 数学公式内混入 `\$`。
5. **公开库脱敏红线**：零私有项目名、实盘账户/实例 ID、私有策略参数、密钥或本机绝对路径。

### 2. 同步元数据与检索同义词

1. 更新 `LOG.md`（顶部追加本次入库记录）与 `sources/README.md`（登记新仓库、论文及协议）；若新增卡片，同步更新 `README.md` 总篇数与对应领域篇数。
2. 若引入新领域高频术语，在 [scripts/kb.py](../../scripts/kb.py) 的 `SYNONYM_GROUPS` 补充中英同义词。
3. 若新卡改变了 `tests/test_kb.py` 中既有检索用例的 Top-3 排序，优先优化对应主卡的 `tags`/`summary` 或同义词，不削弱测试。

### 3. Stage 2 完成标准（全量机械门禁）

始终切回 `"$KB_ROOT"` 运行构建、严格检查与全仓测试：

```bash
cd "$KB_ROOT" && \
  python3 scripts/kb.py build && \
  python3 scripts/kb.py lint --strict && \
  python3 -m unittest discover -s tests && \
  python3 -m unittest discover -s skills/ethan-audit/tests && \
  python3 -m unittest discover -s skills/ethan-diagnose/tests
```

要求全部退出码为 `0`（0 lint error、全部单测通过）。

---

## Stage 3：独立编辑复核、清理与可选本地同步

### 1. 四项独立编辑审查（机械 lint 抓不到的风险）

写卡与审查必须分离：若宿主支持子代理，派发一个**全新只读上下文**审查 `git diff`；若不支持，建议用户新开干净对话粘贴 `git diff` 复审，或由当前 Agent 显式切换独立审稿视角逐条核查：

1. **引文与源码保真**：抽查实证统计、论文年份与 GitHub 源码断言，全部对照 Stage 1 工具输出，清除臆测数字与 README 复读。
2. **颗粒度与失效边界**：确认每张新卡配得上独立成篇且写透失效条件；单薄内容退回合并。
3. **Markdown 边界细节**：复核反引号中无 `\$`、CommonMark 粗体空格无错、表格列齐、双向相对链接有效。
4. **隐私与改动范围**：确认零私有信息与本机绝对路径，且未触碰获批范围外的文件。

发现问题则修正后重跑 Stage 2 全量门禁。

### 2. 清理与可选同步（最终完成标准）

1. 删除临时 `.ethan-scan-proposal.md`（若已创建）。
2. 若本机 `qmd` 已注册 `quant-field-notes` 集合，刷新本地向量索引：
   ```bash
   command -v qmd >/dev/null 2>&1 && qmd collection list 2>/dev/null | grep -q 'quant-field-notes' && (cd "$KB_ROOT" && qmd update && qmd embed)
   ```
3. 汇报新建/更新文件清单、三分流决策与完整门禁输出；**仅在用户明确要求时**执行 `git commit` / `git push`。
