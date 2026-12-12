---
name: ethan-audit
description: Run a 6-layer pure-stdlib backtest overfitting audit when the user has exported trial-pool period returns, paired trade cycles, parameter grids, friction stress, or cross-domain transfer tables (for conceptual questions without data files, use ask-ethan). Trigger on "ethan-audit", "过拟合审计", "回测验真", "检查过拟合", or legacy alias "overfit-guard".
---

# Ethan Audit — 6 层回测防过拟合验真引擎（v0.3）

仅分析导出表，不运行回测器；不合成单一总分，严格 fail-closed。按需参考 `examples/minimal.toml`、`references/input-schema.md` 与 `references/formulas.md`。

## 执行

1. **未知口径先探查**（不猜收益类型、单位、候选/基线、留出状态或历史试错数）：
   ```bash
   python3 "<skill-dir>/scripts/overfit_guard.py" inspect --returns FILE [--trades FILE] --draft out/audit.draft.json
   ```
   只向用户询问 `required_answers`；`unresolved` 非空或文件变更将被拒跑（退出码 3）。
2. **已知口径零 TOML 直跑**（或 `--config CFG` / 已确认 `--draft`）：
   ```bash
   python3 "<skill-dir>/scripts/overfit_guard.py" run \
     --returns FILE --schema wide-returns-v1 --candidate C --baseline B \
     --return-type log --return-unit decimal --periods-per-year 252 \
     --out out/audit-run --brief
   ```
   默认 `--profile core`；需绝对收益灵敏度与 Jacobi 谱熵时加 `--profile extended`；需离线完整定义时加 `--include-definitions`。
3. **免重跑下钻与查公式**：
   - `python3 "<skill-dir>/scripts/overfit_guard.py" show out/audit-run --check L4`
   - `python3 "<skill-dir>/scripts/overfit_guard.py" show out/audit-run --exceptions --limit 10`
   - `python3 "<skill-dir>/scripts/overfit_guard.py" explain L4.maxt_joint`

## 解读与交付

- 优先读 `brief.json`，逐项区分三维正交状态：`signal`（supports/contradicts/inconclusive/null）、`coverage`（full/partial/unavailable）、`evidence`（none/descriptive/exploratory/confirmatory）。
- **诚实边界**：`holdout_status="touched"` 强制将 L2 降为 `descriptive`；缺历史试错账本时标 `observed_pool_only`；高 p 值仅代表 `inconclusive`，不得宣称“无过拟合”。
- 交付三段式结论：(1) 六层与原子 check 状态总览，(2) 最致命 1–2 个风险层及证据/局限，(3) 下一步动作。

## 套件交接

读取 `out/audit-run/handoff.json`：验真检出风险且需查逐笔亏单根因 → 转 [`ethan-diagnose`](../ethan-diagnose/SKILL.md)（携带 `closed_trade_ledger`）；仅概念或方法论疑问 → 咨询 [`ask-ethan`](../ask-ethan/SKILL.md)。
