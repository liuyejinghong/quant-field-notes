---
name: kb-scan
description: Sweep a quantitative trading domain or audit GitHub quant repositories, papers, and indicators, triage findings (New Card / Merge / Reject), author SCHEMA-compliant cards into quant-field-notes, and run strict verification and editorial audit. Use when scanning a quant domain into the knowledge base, auditing a GitHub quant repo or paper for KB archiving, or bulk-curating cards.
---

# kb-scan — 量化知识库领域扫描、源码审计与入库协议

面向任意 AI Agent 的三阶段扩库协议：**先盘点与读源码出三分流提案 → 确认后高密度撰卡并过机械门禁 → 独立复核事实与边界再收尾**。零平台绑定，不依赖特定第三方编排框架。

---

## 0. 定位知识库根目录与检索工具

优先复用全局 `quant-kb` 命令；否则从本 `SKILL.md` 路径或当前工作目录解析 `KB_ROOT`（即包含 `scripts/kb.py` 与 `kb/` 的仓库根目录）：

```bash
KB_ROOT="$(python3 -c 'import pathlib, sys; print(pathlib.Path(sys.argv[1]).resolve().parents[2])' "<path-to-this-SKILL.md>")"
KB_CLI="$(command -v quant-kb || echo "python3 $KB_ROOT/scripts/kb.py")"
```

- **源码审计工具**：优先使用 `gh api` 直接读取 GitHub 目录树与核心源码；若未安装或未登录 `gh`，可回退到网页抓取原始文件或临时浅克隆（`git clone --depth 1` 到临时目录，审计后删除）。
- **本地语义索引（可选）**：若本机已安装 `qmd` 且已配置 `quant-field-notes` 集合，可在 Stage 3 同步刷新。

---

## 模式选择

- **领域全景扫描 / 多仓库审计（默认）**：完整执行 Stage 1 → Stage 2 → Stage 3；Stage 1 完成后暂停，等用户确认或调整分流提案再动笔（除非用户已明确授权直接入库）。
- **单仓库定向审计 / 已敲定卡片清单**：目标文件范围已固定时，可合并 Stage 1 与 Stage 2 一次推进，再执行 Stage 3 独立复核。

---

## Stage 1：存量盘点、一手源审计与三分流提案

### 1. 先盘点存量覆盖

在提出任何新卡前，先检查 `kb/` 已有覆盖，避免重复立卡：

```bash
$KB_CLI map
$KB_CLI query "<2-6 个中英文核心词>" --top 5
```

同时查看对应 `kb/<domain>/` 目录下已有文件名。若核心主题已有一张主卡，优先规划为增量补强而非另起新卡。

### 2. 一手源采集与反幻觉标准

1. **学术论文与实证数据**：通过联网检索或一手文献核实作者、发表年份、期刊/来源与核心实证数字。**所有数据必须直接来自本会话工具输出**；无法核实的年份、数字或出处直接省略，或集中列在提案的 `Unverified` 小节，绝不猜测补全。
2. **GitHub 仓库必须实读源码**：禁止仅凭 README 或介绍文章写结论。审计仓库时必须检查目录树与核心算法/撮合/风控源码（例如 `gh api 'repos/<owner>/<repo>/git/trees/HEAD?recursive=1'` 与 `gh api 'repos/<owner>/<repo>/contents/<path>'`），记录：
   - 真实源码路径与关键函数/类；
   - 核心数学公式、启发式假设或硬编码参数；
   - 明显工程缺陷、回测失真假设或失效边界；
   - **开源协议核查**：确认 `LICENSE` 允许学习、总结或合规引用；遇到明确禁止改编/入库/RAG 的专有协议，直接拒收且零摘录。
3. **控制阅读预算**：用搜索或切片定向读取核心文件，不整篇通读数千行无关代码。

### 3. 三分流标尺（Three-Way Triage）

将扫描到的每个概念、策略、论文或开源仓库归入三类之一：

| 决策 | 适用标准 |
| :--- | :--- |
| **New Card** | 尚未收录的策略家族、核心方法论或独立微结构/风控机制，具备 **80–220 行** 经核实的公式、实证边界与失效方式深度。 |
| **Merge into Existing** | 有价值的细节补充、实操陷阱或轻量/小众开源工具，适合合入已有主卡（如 `sys-open-source-quant-projects-landscape` 或对应策略/指标卡）。 |
| **Reject** | 重绘/噱头指标、仅包壳 README 无可验证核心的仓库、无出处博客观点、许可不合规或单薄重复内容。 |

### 4. Stage 1 完成标准与人工确认门

输出简洁的分流提案（直接汇报给用户，或写入临时文件 `.kb-scan-proposal.md`，控制在 **120 行以内**），必须包含：
1. **存量覆盖清单**：该领域已有相关卡片及覆盖盲区；
2. **三分流表**：每项标明 `New Card` / `Merge into Existing` / `Reject`、精确目标路径与一句话理由；
3. **已核验证据表**：论文（作者、年份、实证结论）与 GitHub 仓库（具体审计过的源码文件路径 + 观察到的机制/局限 + 许可证）；
4. **未核实项（如有）**：明确列出因网络/权限未能核实而不写入正文的内容。

**暂停等待用户确认**（削减单薄新卡、将小点压入 `Merge into Existing`），获批后进入 Stage 2。

---

## Stage 2：按规范编撰卡片、更新元数据与机械门禁

动笔前先阅读仓库根目录的 [SCHEMA.md](../../SCHEMA.md) 与 [templates/](../../templates/) 下对应模板。

### 1. 卡片质量与排版规则

1. **高密度结构**：标题下方紧跟 `> **核心判断**：...`，单卡控制在 **80–220 行**（不超过 380 行告警线）；善用公式与对比表；**必须包含实质性的「失效方式与反面证据」**（或「失效方式与常见陷阱」）章节及 `## 关联卡片`（使用纯标准相对 Markdown 链接 `../dir/file.md`）。
2. **诚实标注证据等级**：Frontmatter 的 `evidence` 严格按事实选用 `peer-reviewed`（同行评审经典）、`empirical`（公开大样本/可复现定量实证）、`practitioner`（工程共识与源码审计）或 `heuristic`（经验假设）。
3. **CommonMark 中日韩粗体贴边**：
   - 将 `：` 与 `“...”` 放在粗体符号之外：写 `**术语**：解释`、`“**概念**”`，不要写 `**术语：**解释` 或 `**“概念”**`。
   - 粗体以 `）` 结尾且紧跟中文或字母时，在 `**` 后加空格（`**术语（Abbr）** 用于`）或把括号放粗体外（`**术语**（Abbr）用于`）。
4. **KaTeX 货币符号 `$` 卫生**：
   - 正文里的美元金额一律转义为 `\$`（如 `\$500–\$1,000`）；
   - 行内代码反引号内写裸 `$`（如 `` `$100` ``），不要在反引号或行内 `$ ... $` 数学公式内写 `\$`。
5. **公开库脱敏红线**：严禁写入任何私有项目名、实盘账户/实例 ID、私有策略参数、密钥或本机绝对路径。

### 2. 同步元数据与检索同义词

1. 更新 `LOG.md`（顶部追加本次入库记录）与 `sources/README.md`（登记新引入的开源仓库、论文及协议）；若新增了卡片，同步更新 `README.md` 的总篇数与对应领域篇数。
2. 若引入了新的高频领域术语，在 [scripts/kb.py](../../scripts/kb.py) 的 `SYNONYM_GROUPS` 中补充中英文同义词组。
3. 若新卡改变了 `tests/test_kb.py` 中既有检索用例的 Top-3 排序，优先优化对应主卡的 `tags`/`summary` 或同义词，不要放宽测试用例。

### 3. Stage 2 完成标准（机械门禁）

在仓库根目录执行完整构建、严格检查与单元测试：

```bash
python3 scripts/kb.py build && python3 scripts/kb.py lint --strict && python3 -m unittest discover -s tests
```

要求全部退出码为 `0`（0 lint error、单测全部通过）。

---

## Stage 3：独立编辑复核、清理与可选本地同步

### 1. 四项人工/独立编辑审查（机械 lint 抓不到的风险）

写卡与审查必须分离：若当前 Agent 支持子代理，派发一个**全新只读上下文**审查 `git diff`；否则显式切换为独立审稿人角色逐条复核：

1. **引文与源码保真**：抽查每条实证统计、论文年份与 GitHub 源码描述，确认全部有 Stage 1 工具输出支撑，清除任何臆测数字或 README 复读。
2. **颗粒度与失效边界**：每张新卡都必须配得上独立成篇（80–220 行、高密度公式/表格、写透失效条件）；单薄内容合并回已有卡片。
3. **Markdown 边界细节**：复核行内代码反引号中无 `\$`、CommonMark 中日韩粗体渲染正常、表格列齐、双向关联卡片链接有效。
4. **隐私与改动范围**：确认无私有名称、实盘 ID、密钥、本机绝对路径，且未修改获批范围之外的文件。

若发现问题，逐行修正后重新运行 Stage 2 机械门禁直到全绿。

### 2. 清理与可选本地同步

1. 若 Stage 1 创建了临时 `.kb-scan-proposal.md`，将其删除。
2. 若本机已安装 `qmd` 且已配置 `quant-field-notes` 集合，刷新本地向量索引：
   ```bash
   command -v qmd >/dev/null 2>&1 && qmd update && qmd embed
   ```
3. 向用户汇报：新建/更新的文件清单、执行的三分流决策与完整门禁校验输出。**仅在用户明确要求时**执行 `git commit`、`git push` 或发起 PR。
