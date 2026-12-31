"""Markdown summary renderer and HTML JSON embed adapter for ethan-audit v0.3."""

from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any

from .records import atomic_write_text, dump_strict_json

_SCRIPT_RE = re.compile(r"<script\b([^>]*)>(.*?)</script\s*>", re.IGNORECASE | re.DOTALL)
_ATTR_RE = re.compile(
    r"""([A-Za-z_:][-A-Za-z0-9_:.]*)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+))"""
)


class EmbedError(ValueError):
    """Raised when the target JSON script block cannot be found or is ambiguous."""


def _fmt(val: Any, fmt: str = ".4f", suffix: str = "") -> str:
    if val is None or isinstance(val, bool):
        return "—"
    if isinstance(val, (int, float)):
        if not math.isfinite(float(val)):
            return "—"
        return f"{val:{fmt}}{suffix}"
    return str(val)


def _fmt_pct(val: Any, digits: int = 1) -> str:
    if val is None or isinstance(val, bool) or not isinstance(val, (int, float)):
        return "—"
    if not math.isfinite(float(val)):
        return "—"
    return f"{val * 100.0:.{digits}f}%"


def _signal_zh(signal: str) -> str:
    return {
        "clear": "正常 (clear)",
        "caution": "关注 (caution)",
        "warning": "预警 (warning)",
        "unavailable": "不可用 (unavailable)",
    }.get(signal, signal)


def render_markdown(report: dict[str, Any]) -> str:
    """Render a concise one-page Simplified Chinese Markdown summary from v2 report."""
    meta = report["meta"]
    layers = report["layers"]
    checks = report.get("checks", {})
    profile = report.get("profile", "core")
    run_id = report.get("run_id", "—")
    tool_ver = report.get("tool_version", meta.get("tool_version", "0.3.0"))

    lines = [
        f"# ethan-audit 过拟合审计报告 — {meta['project']}",
        "",
        f"- **候选方案**：`{meta['candidate']}` | **基线**：`{meta['baseline']}` | **运行 ID**：`{run_id}` | **配置档**：`{profile}` | **版本**：`v{tool_ver}`",
        f"- **生成时间**：{report.get('generated_at', '—')} | **口径说明**：6 层独立统计与稳健性诊断，**不合成总分、不排单一等级**；指标公式与局限可通过 `explain <metric-id>` 查询。",
        "",
        "## 六层总览",
        "",
        "| 层级 | 维度 | 状态 | 核心观测 |",
        "| --- | --- | --- | --- |",
    ]
    layer_titles = [
        ("layer1_compounding_edge", "L1 复利与逐笔优势"),
        ("layer2_temporal_consistency", "L2 发现/留出与子周期"),
        ("layer3_outlier_jackknife", "L3 离群与周期刀切"),
        ("layer4_multiple_testing", "L4 多重检验 (DSR/PBO/SPA/maxT)"),
        ("layer5_parameter_plateau", "L5 参数高原与悬崖"),
        ("layer6_friction_and_transfer", "L6 摩擦压力与跨领域迁移"),
    ]
    for key, title in layer_titles:
        sec = layers[key]
        lines.append(
            f"| {title} | `{key}` | {_signal_zh(sec['signal'])} | {sec.get('summary', '—')} |"
        )

    if checks:
        lines.extend([
            "",
            "## 原子证据节点（v2 三维状态）",
            "",
            "| Check ID | Signal | Coverage | Evidence | 核心发现 |",
            "| --- | --- | --- | --- | --- |",
        ])
        for cid, chk in checks.items():
            st = chk["status"]
            cov = chk["coverage"]["state"]
            sig = st["signal"] if st["signal"] is not None else "null"
            finding = chk.get("finding") or ",".join(chk.get("reason_codes", [])) or "—"
            lines.append(f"| `{cid}` | `{sig}` | `{cov}` | `{st['evidence']}` | {finding} |")

    # L1
    l1 = layers["layer1_compounding_edge"]
    if l1["signal"] != "unavailable":
        lines.extend(["", "## L1 复利放大 vs 逐笔优势", ""])
        if l1.get("ruin_detected"):
            lines.append(
                f"- 权益归零告警：对数复利不可用；1x 加性净增量：{_fmt_pct(l1['delta_sum_1x'], 2)}"
            )
        else:
            lines.append(
                f"- 复利对数净增量：{_fmt(l1['delta_log_wealth'], '+.4f')}（财富倍数比 {_fmt(l1['wealth_multiple_ratio'], '.3f')}x）；"
                f"1x 加性净增量：{_fmt_pct(l1['delta_sum_1x'], 2)}；复利放大倍数：{_fmt(l1['compounding_amplification_ratio'], '.2f')}x"
            )
        if l1.get("source") == "trade_cycles":
            lines.append(
                f"- 交易配对（策略 `{l1.get('pairing_policy', 'strict')}`）：共同样本 {l1.get('inner_shared', 0)}，"
                f"仅候选 {l1.get('cand_only', 0)}，仅基线 {l1.get('base_only', 0)}，"
                f"覆盖率 {_fmt_pct(l1.get('shared_coverage'))}"
            )
        w = l1["wilcoxon_deadband"]
        pt = l1["paired_t_deadband"]
        lines.append(
            f"- 死区配对检验（非零样本 {w['n_nonzero']}，正/负 {w['n_pos']}/{w['n_neg']}）："
            f"Wilcoxon 单侧 p={_fmt(w['p_greater'], '.4f')}（双侧 {_fmt(w['p_two_sided'], '.4f')}）；"
            f"配对 t={_fmt(pt['t_stat'], '.2f')}（单侧 p={_fmt(pt['p_greater'], '.4f')}）"
        )

    # L2
    l2 = layers["layer2_temporal_consistency"]
    if l2["signal"] != "unavailable":
        lines.extend(["", "## L2 发现期 / 留出期与滚动子周期", ""])
        es = l2["era_split"]
        rs = l2["rolling_subperiods"]
        h_status = l2.get("holdout_status", "unknown")
        lines.append(
            f"- 留出状态：`{h_status}`"
            + ("（**已触碰：自动降级为描述性证据**）" if h_status == "touched" else "")
            + f"；发现期 Δlog={_fmt(es['discovery']['delta_log_return'], '+.4f')}（胜出={es['discovery']['beats_baseline']}），"
            f"留出期 Δlog={_fmt(es['holdout']['delta_log_return'], '+.4f')}（胜出={es['holdout']['beats_baseline']}），"
            f"留出夏普留存比={_fmt(es['holdout_sr_retention'], '.2f')}"
        )
        lines.append(
            f"- 子周期胜率：{rs['beat_count']}/{rs['total_subperiods']}（{_fmt_pct(rs['beat_rate_all'])}；"
            f"有变动周期 {_fmt_pct(rs['beat_rate_changed'])}），最差子周期收益 {_fmt_pct(rs['worst_subperiod_return'])} / MDD {_fmt_pct(rs['worst_subperiod_mdd'])}"
        )

    # L3
    l3 = layers["layer3_outlier_jackknife"]
    if l3["signal"] != "unavailable":
        lines.extend(["", "## L3 离群剔除（exTopK）与留一周期（LOPO）", ""])
        ex = l3.get("ex_top_k", {}).get("ex_top_k", {})
        if l3.get("ex_top_k_status") == "unavailable_due_to_ruin":
            lines.append("- 极端剔除：不可用（交易权益归零 ≤ -100%，对数财富 exTopK 不计算）")
        elif ex:
            ex_parts = []
            for k, v in ex.items():
                if v.get("status") != "ok":
                    ex_parts.append(f"{k}: 样本不足")
                else:
                    ex_parts.append(
                        f"{k}: Δlog={_fmt(v['remaining_delta_log'], '+.4f')} ({'正' if v['stays_positive_log'] else '负'})"
                    )
            lines.append("- 极端剔除：" + " | ".join(ex_parts))
        lopo = l3.get("lopo")
        if lopo and lopo.get("periods_count", 0) > 0:
            lines.append(
                f"- LOPO：{lopo['positive_log_count']}/{lopo['periods_count']} 仍为正，"
                f"最弱剔除周期 `{lopo['worst_dropped_period']}`（剩余 Δlog={_fmt(lopo['worst_remaining_delta_log'], '+.4f')}），"
                f"最大单周期占比 {_fmt_pct(lopo['max_single_period_share'])}"
            )

    # L4
    l4 = layers["layer4_multiple_testing"]
    basis = "abs" if l4.get("standalone") else "excess"
    if l4["signal"] != "unavailable":
        lines.extend(["", "## L4 多重检验（DSR / Sharpe HAC / CSCV-PBO / SPA / 联合 maxT）", ""])
        label = "绝对" if basis == "abs" else "超额"
        ne = l4["n_eff_" + basis]
        cm = l4["candidate_moments_abs"]
        primary_key = l4.get("primary_dsr_scenario", "pool_raw_M")
        dsr_primary_exc = l4["dsr_scenarios"][primary_key][basis]
        boot = l4["stationary_bootstrap_paired"]
        spa = l4["hansen_spa_" + basis]
        sr_hac = l4.get("sr_hac_" + basis, {})

        ent_txt = f" / 熵={_fmt(ne.get('n_eff_entropy'), '.2f')}" if ne.get("spectral_computed") else ""
        lines.append(
            f"- 试验池：{l4['pool_size']} 个候选，范围 `{l4.get('claim_scope', 'observed_pool_only')}`；"
            f"{label} PR={_fmt(ne['n_eff_pr'], '.2f')}{ent_txt} / 均相关={_fmt(ne['avg_offdiag_corr'], '.3f')} / 最小相关={_fmt(ne.get('min_offdiag_corr'), '.3f')}"
        )
        lines.append(
            f"- 候选年化夏普：朴素 {_fmt(cm.get('sr_ann_naive'), '.2f')} vs Lo(2002) {_fmt(cm.get('sr_ann_lo2002'), '.2f')}（{cm.get('lo_status', 'ok')}）；"
            f"峰度(raw)={_fmt(cm['kurtosis_raw'], '.2f')}，偏度={_fmt(cm['skew'], '.2f')}"
        )
        lines.append(
            f"- DSR（主场景 `{primary_key}`，N={_fmt(dsr_primary_exc['n_trials'], '.1f')}）："
            f"{label} DSR={_fmt(dsr_primary_exc['dsr'], '.4f')}（V_floor={_fmt(dsr_primary_exc['dsr_vfloor'], '.4f')}）"
        )
        if sr_hac and sr_hac.get("status") == "ok":
            ci = sr_hac.get("sr_ci95_hac", [None, None])
            lines.append(
                f"- Sharpe 影响函数 HAC（{label}）：SR={_fmt(sr_hac.get('sr'), '.4f')}，"
                f"SE_HAC={_fmt(sr_hac.get('sr_se_hac'), '.4f')}（i.i.d. SE={_fmt(sr_hac.get('sr_se_iid'), '.4f')}），"
                f"95% CI=[{_fmt(ci[0], '.4f')}, {_fmt(ci[1], '.4f')}]，单侧 p={_fmt(sr_hac.get('sr_p_hac'), '.4f')}（原 PSR={_fmt(sr_hac.get('psr_original'), '.4f')}）"
            )
        cscv = l4.get("cscv_pbo")
        if cscv and cscv.get("status") == "ok" and "pbo" in cscv:
            lines.append(
                f"- CSCV/PBO（S={cscv['S_blocks']}, purge={cscv['purge_bars_per_side']}, mode={cscv.get('sampling_mode', 'exact')}）："
                f"PBO={_fmt_pct(cscv['pbo'])}，OOS 中位排名={_fmt(cscv['median_oos_rank'], '.3f')}，"
                f"OOS 亏损率={_fmt_pct(cscv['oos_loss_prob'])}，退化斜率={_fmt(cscv['degradation_slope'], '.3f')}"
            )
        elif cscv and cscv.get("status") in ("unavailable", "skipped", "not_applicable"):
            lines.append(f"- CSCV/PBO：不可用（{cscv.get('reason', '未满足计算条件')}）")
        lines.append(
            f"- 平稳块自助法 & Hansen SPA & 联合 maxT（B={boot.get('n_boot', 0)}, L={_fmt(boot.get('mean_block_len'), '.1f')}）："
            f"HLZ t_HAC={_fmt(boot.get('t_hac'), '.2f')}，候选联合校正 p_adj={_fmt(spa.get('p_adj_candidate'), '.4f')}；"
            f"SPA p_l/p_c/p_u={_fmt(spa.get('p_lower'), '.4f')}/{_fmt(spa.get('p_consistent'), '.4f')}/{_fmt(spa.get('p_upper'), '.4f')}，"
            f"White RC p={_fmt(spa.get('p_white_rc'), '.4f')}"
        )

        risk = l4.get("paired_risk")
        if risk:
            memmel = risk["memmel"] or {}
            lw = risk["ledoit_wolf"] or {}
            lines.append(f"- 等波比较 k={_fmt(risk['k_vol'], '.3f')}，Memmel 双侧 p={_fmt(memmel.get('p_two_sided'), '.4f')}，"
                         f"改善单侧 p={_fmt(memmel.get('p_greater'), '.4f')}，"
                         f"Ledoit–Wolf 95% CI={lw.get('ci95') or '缺证'}")
        if l4.get("reason_codes"):
            lines.append("- 注意 " + ", ".join(l4["reason_codes"]))

    # L5
    l5 = layers["layer5_parameter_plateau"]
    if l5["signal"] != "unavailable":
        lines.extend(["", "## L5 参数高原与悬崖检测", ""])
        lines.append(
            f"- 候选指标={_fmt(l5['candidate_metric'], '.4f')}（网格中位 {_fmt(l5['grid_median'], '.4f')}，全局最大 {_fmt(l5['grid_max'], '.4f')}）；"
            f"邻域留存比 PRR={_fmt(l5['prr'], '.3f')}，邻域达标率 NPR={_fmt_pct(l5['npr'])}，"
            f"最大悬崖跌幅={_fmt_pct(l5['max_cliff_drop_pct'])}，悬崖警报={l5['cliff_detected']}"
        )

    # L6
    l6 = layers["layer6_friction_and_transfer"]
    if l6["signal"] != "unavailable":
        lines.extend(["", "## L6 交易摩擦扰动与跨领域零重调迁移", ""])
        fr = l6.get("friction_stress")
        if fr and fr.get("status") in ("ok", "partial"):
            lines.append(
                f"- 摩擦压力：1x 指标={_fmt(fr['base_1x_metric'], '.4f')}，"
                f"2x 留存比={_fmt_pct(fr.get('retention_at_2x'))}，"
                f"盈亏平衡倍率={_fmt(fr.get('breakeven_multiplier'), '.2f')}x"
            )
        elif fr and fr.get("status") == "insufficient_stress":
            lines.append(
                f"- 摩擦压力：压力证据不足（仅 1x 基线={_fmt(fr.get('base_1x_metric'), '.4f')}，缺少高于 1x 的观测）"
            )
        elif fr and fr.get("reason"):
            lines.append(f"- 摩擦压力：不可用（{fr['reason']}）")
        tr = l6.get("cross_domain_transfer")
        if tr and tr.get("status") in ("ok", "partial"):
            miss_note = (
                f"，未知未触碰 {tr['unknown_untouched_count']} 个"
                if tr.get("unknown_untouched_count", 0) > 0
                else ""
            )
            lines.append(
                f"- 跨领域测谎仪（目标域 {tr.get('target_domain_count', tr['untouched_count'])} 个，"
                f"已验证未触碰 {tr['untouched_count']} 个{miss_note}）："
                f"中位迁移比 TR={_fmt(tr['median_transfer_ratio'], '.2f')}，"
                f"正收益比例={_fmt_pct(tr['untouched_positive_rate'])}，"
                f"跑赢基线比例={_fmt_pct(tr.get('untouched_beat_baseline_rate'))}，"
                f"测谎仪警报={tr['lie_detector_alert']}"
            )
        elif tr and tr.get("reason"):
            lines.append(f"- 跨领域测谎仪：不可用（{tr['reason']}）")

    handoff = report.get("handoff")
    if isinstance(handoff, dict):
        lines.extend([
            "",
            "## 套件交接状态",
            "",
            f"- **目标**：`{handoff.get('target') or 'none'}` | **状态**：`{handoff.get('state')}` | **阻断项**：{', '.join(handoff.get('blockers') or []) or '无'}",
        ])

    lines.extend(["", "---", "_由 ethan-audit 生成；详细证据见同批次 report.json 与 details/ 目录。_", ""])
    return "\n".join(lines)


def prepare_embed_html(html_path: str | Path, script_id: str, payload_obj: dict[str, Any]) -> str:
    """Validate target HTML and return updated text with strict JSON embedded."""
    path = Path(html_path)
    if not path.is_file():
        raise EmbedError(f"HTML file not found: {path}")
    html = path.read_text(encoding="utf-8")
    matches: list[tuple[int, int]] = []
    for match in _SCRIPT_RE.finditer(html):
        attrs: dict[str, str] = {}
        for attr in _ATTR_RE.finditer(match.group(1)):
            val = (
                attr.group(2)
                if attr.group(2) is not None
                else (attr.group(3) if attr.group(3) is not None else attr.group(4))
            )
            attrs[attr.group(1).lower()] = val
        if attrs.get("type", "").lower() == "application/json" and attrs.get("id") == script_id:
            matches.append((match.start(2), match.end(2)))
    if not matches:
        raise EmbedError(f"No <script type='application/json' id={script_id!r}> block found in {path}")
    if len(matches) > 1:
        raise EmbedError(f"Multiple application/json script blocks with id={script_id!r} in {path}")
    start, end = matches[0]
    payload = dump_strict_json(payload_obj, compact=True)
    payload = (
        payload.replace("</", "<\\/")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )
    return html[:start] + "\n" + payload + "\n" + html[end:]


def embed_json(html_path: str | Path, script_id: str, payload_obj: dict[str, Any]) -> None:
    """Atomically replace contents of one <script type='application/json' id=...> block safely."""
    updated = prepare_embed_html(html_path, script_id, payload_obj)
    atomic_write_text(Path(html_path), updated)
