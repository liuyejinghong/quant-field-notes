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
   默认 `core`，`--profile extended` 加绝对收益与谱熵，`--include-definitions` 附定义。无基线用 `--standalone` 替换 `--baseline B`，仅作绝对检验，L1–3 缺证。
   可加 `--trial-ledger trial_ledger.jsonl`。每行含同窗字符串数组 `periods`、`return_type`、`return_unit`、等长 `returns`，允许逐行混用 simple/log 和 percent/decimal，转成对数小数收益后按指纹跨池去重，声明次数更高时从高。
3. **免重跑下钻与查公式**：
   - `python3 "<skill-dir>/scripts/overfit_guard.py" show out/audit-run --check L4`
   - `python3 "<skill-dir>/scripts/overfit_guard.py" show out/audit-run --exceptions --limit 10`
   - `python3 "<skill-dir>/scripts/overfit_guard.py" explain L4.maxt_joint`

## 解读与交付

- 优先读 `brief.json`，逐项区分三维正交状态：`signal`（supports/contradicts/inconclusive/null）、`coverage`（full/partial/unavailable）、`evidence`（none/descriptive/exploratory/confirmatory）。
- **诚实边界**：`holdout_status="touched"` 强制将 L2 降为 `descriptive`；缺历史试错账本时标 `observed_pool_only`；高 p 值仅代表 `inconclusive`，不得宣称“无过拟合”。
- 先看 L4 的 `paired_risk` 等波 HAC、Memmel 改善单侧 p 与 Ledoit–Wolf 区间。纯放大直接拦截。波动增逾 5%（相关≥0.98 时逾 2%）且单侧 p≥0.05 也拦截。剔除陪跑后不足两列或 PBO 上升至少 0.10 时告警，保留原 PBO。
- 交付六层状态、最严重的 1–2 项风险与证据限制、下一步动作。

## 套件交接

读取 `out/audit-run/handoff.json`：验真检出风险且需查逐笔亏单根因 → 转 [`ethan-diagnose`](../ethan-diagnose/SKILL.md)（携带 `closed_trade_ledger`）；仅概念或方法论疑问 → 咨询 [`ask-ethan`](../ask-ethan/SKILL.md)。
