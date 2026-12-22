# AGENTS.md — quant-field-notes

本文件为仓库薄入口，规范以单一事实源为准。

## 单一事实源（SSOT）
- 卡片规范、证据分级、排版与引文：[SCHEMA.md](SCHEMA.md)
- 扫库扩充、锚点账本与入库流程：[skills/ethan-scan/SKILL.md](skills/ethan-scan/SKILL.md)
- 查库入口与路由：[skills/ask-ethan/SKILL.md](skills/ask-ethan/SKILL.md)
- 亏损诊断 / 验真：[ethan-diagnose](skills/ethan-diagnose/SKILL.md) · [ethan-audit](skills/ethan-audit/SKILL.md)

## 渐进检索（严禁整库盲读）
1. 先看 [llms.txt](llms.txt) 顶部路由，或跑 `python3 scripts/kb.py map` 定位领域；
2. 用 `python3 scripts/kb.py query "<关键词>" --top 5` 召回候选；
3. 仅精读 1–3 张卡片：`python3 scripts/kb.py show <id>`（可加 `--section`）。

## 门禁与验收命令
- 统一门禁：`python3 scripts/kb.py gate --changed`
- 健康检查：`python3 scripts/kb.py doctor`
- 复核工作单：`python3 scripts/kb.py claims --changed --anchors .ethan-scan-proposal.md`
- 完结补跑 `git diff --check`；写审分离上下文，门禁与 `doctor` 均退出 `0`。

## 红线与提交纪律
- **脱敏可移植**：禁硬编码个人/本机绝对路径、密钥、私有项目名或私有模型渠道与 ID。
- **元数据**：改卡同步 `sources/README.md`、`LOG.md`、`README.md` 篇数（按需 `scripts/synonyms.json`）；勿手改生成索引。
- **显式提交**：仅 `git add <显式路径>`，禁用 `git add -A` 与 `git add .`。
- **操作边界**：未经要求不执行 `git commit` / `git push` 或改门禁脚本。
