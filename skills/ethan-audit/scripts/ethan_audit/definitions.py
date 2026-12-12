"""Metric definitions, primary-literature metadata, Markdown summary, and HTML embed."""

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


def build_definitions(config: dict[str, Any]) -> dict[str, str]:
    """Return human-readable Chinese definitions for every emitted metric group."""
    t = config["thresholds"]
    return {
        "layer1.compounding_vs_additive": (
            "对比复利终值对数增长与 1x 等名义加性收益，计算复利放大倍数（复利增量 / 1x 加性增量），"
            "并用带噪声死区（noise_deadband=%g）的配对 Wilcoxon 符号秩检验与配对 t 检验识别真实逐笔优势。"
            % config["analysis"]["noise_deadband"]
        ),
        "layer2.discovery_holdout_split": (
            "将时间序列按发现期与留出期（split_period 或 discovery_ratio）切分，对比两阶段超额对数收益、"
            "夏普留存比及是否双阶段跑赢基线。"
        ),
        "layer2.rolling_subperiods": (
            "在每个滚动/分段子周期内逐期比较候选与基线对数收益，统计胜出周期占比（全周期与有变动周期）。"
        ),
        "layer3.ex_top_k": (
            "剔除贡献最大的前 k 笔/期差额（默认 k=1,3,5），检查剩余对数收益与 1x 加性收益是否仍为正。"
        ),
        "layer3.lopo_jackknife": (
            "留一周期法（Leave-One-Period-Out）：逐个剔除每个年份/大周期，检查剩余净增量是否仍为正及最大单周期贡献占比。"
        ),
        "layer4.n_eff": (
            "由试验池收益相关矩阵 C 计算有效独立试验数：谱参与比 N^2/tr(C^2)、谱熵有效秩 exp(-sum p_i ln p_i) 与平均相关性口径。"
        ),
        "layer4.psr_dsr": (
            "Bailey & Lopez de Prado (2012/2014) 非年化 PSR 与 DSR，使用原始皮尔逊峰度 (gamma4-1)/4，"
            "同时报告经验方差 V_emp 与保守下界 max(V_emp, 1/(T-1)) 口径，以及绝对收益与超额信息比双视图。"
        ),
        "layer4.lo2002_sharpe": (
            "Lo (2002) 自相关调整年化夏普比率，用滞后截断自相关修正朴素 sqrt(q) 年化高估。"
        ),
        "layer4.cscv_pbo": (
            "Bailey 等 (2014/2017) S 块组合对称交叉验证（CSCV），支持边界清洗 purge_bars=%d，"
            "报告 PBO、样本外中位相对排名、样本外亏损概率与退化斜率。"
            % config["analysis"]["purge_bars"]
        ),
        "layer4.stationary_bootstrap": (
            "Politis & Romano (1994) 平稳块自助法（几何随机块长），检验配对超额收益、Calmar 与 HAC t 统计量。"
        ),
        "layer4.hansen_spa": (
            "Hansen (2005) 一致重中心化 SPA 检验（精确平稳自助 HAC 核，满足 p_lower <= p_consistent <= p_upper），"
            "并附 White (2000) Reality Check p 值。"
        ),
        "layer5.parameter_plateau": (
            "在 1D/2D 参数网格上计算候选点局部邻域留存比 PRR（参考阈值 %.2f）、邻域达标率 NPR、"
            "最大悬崖跌幅（参考阈值 %.2f）及单轴敏感度，区分平坦高原与孤立尖峰。"
            % (t["plateau_prr_min"], t["cliff_drop_max"])
        ),
        "layer6.friction_stress": (
            "按 1.5x/2.0x/3.0x 等交易摩擦倍率扰动，测算 2x 留存比与线性插值盈亏平衡倍率/额外基点。"
        ),
        "layer6.cross_domain_transfer": (
            "零重调参数跨资产/跨领域迁移（测谎仪）：计算未触碰目标域相对源域的迁移比 TR 与跑赢基线比例。"
        ),
    }


def build_definition_metadata(config: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Return structured literature provenance, threshold status, and limitations (no composite score)."""
    t = config["thresholds"]
    specs: dict[str, tuple[str, str, str, str, str, str]] = {
        "layer1.compounding_vs_additive": (
            "L1",
            "复利放大与配对逐笔优势（Wilcoxon / Paired t）",
            "research",
            "https://doi.org/10.2307/3001968",
            "tool_default",
            "配对检验假设差额近似独立；高度自相关的跨期持仓应结合 L4 平稳块自助法判读。",
        ),
        "layer2.discovery_holdout_split": (
            "L2",
            "发现期 / 留出期拆分（自适应窥探防护）",
            "research",
            "https://doi.org/10.1126/science.aaa9375",
            "tool_default",
            "留出期一旦被反复查看并据此改规则，即丧失独立泛化保证（Dwork et al. 2015）。",
        ),
        "layer2.rolling_subperiods": (
            "L2",
            "滚动子周期胜出比例",
            "domain_signal",
            "",
            "tool_default",
            "单子周期可能包含低波动平盘期；需同时看全周期与有变动周期胜率。",
        ),
        "layer3.ex_top_k": (
            "L3",
            "极端离群剔除（exTopK）",
            "domain_signal",
            "",
            "tool_default",
            "趋势策略天然呈正偏态，剔除过多右尾会削弱正常凸性；用于排查 1-3 笔孤立暴利。",
        ),
        "layer3.lopo_jackknife": (
            "L3",
            "留一周期刀切法（LOPO）",
            "domain_signal",
            "",
            "local_config" if t["max_single_period_share"] != 0.55 else "tool_default",
            "周期数较少时（如 <4 个周期）单周期占比波动较大，仅作集中度诊断。",
        ),
        "layer4.n_eff": (
            "L4",
            "有效独立试验数（谱参与比 / 谱熵 / 平均相关）",
            "research",
            "https://doi.org/10.1080/14697688.2019.1622311",
            "none",
            "单次试验池相关矩阵不包含历史已放弃试验；长期迭代必须叠加累计研究台账场景。",
        ),
        "layer4.psr_dsr": (
            "L4",
            "概率夏普比率 PSR 与折减夏普比率 DSR",
            "research",
            "https://ssrn.com/abstract=2460551",
            "literature_reference",
            "依赖渐近四阶矩与非年化同频假设；局部窄网格会压低 V_emp，故需并看 V_floor 口径。",
        ),
        "layer4.lo2002_sharpe": (
            "L4",
            "Lo (2002) 自相关调整年化夏普",
            "research",
            "https://doi.org/10.2469/faj.v58.n4.2453",
            "none",
            "有限样本高阶自相关估计有噪声，本工具采用 T^(1/3) 滞后截断。",
        ),
        "layer4.cscv_pbo": (
            "L4",
            "组合对称交叉验证与过拟合概率（CSCV / PBO）",
            "research",
            "https://ssrn.com/abstract=2326253",
            "literature_reference",
            "要求试验池包含全部真实尝试的候选；仅输入精挑细选的少数变体会低估 PBO。有状态策略需设 purge_bars。",
        ),
        "layer4.stationary_bootstrap": (
            "L4",
            "Politis-Romano 平稳块自助法 & HLZ t_HAC",
            "research",
            "https://doi.org/10.1080/01621459.1994.10476870",
            "literature_reference",
            "块长过短会低估持续持仓的自相关；HLZ t>=3.0 为经验多重检验门槛（Harvey-Liu-Zhu 2016）。",
        ),
        "layer4.hansen_spa": (
            "L4",
            "Hansen (2005) SPA 与 White (2000) RC",
            "research",
            "https://doi.org/10.1198/073500105000000063",
            "literature_reference",
            "检验原假设为试验池中最佳模型不优于基线；若试验池缺失历史失败试验仍会偏乐观。",
        ),
        "layer5.parameter_plateau": (
            "L5",
            "参数高原平滑度（PRR / NPR / 悬崖检测）",
            "research",
            "https://www.systematicmoney.org/",
            "tool_default",
            "网格步长过粗可能跳过局部悬崖，步长过细可能显得虚假平坦；建议按经济意义设步长。",
        ),
        "layer6.friction_stress": (
            "L6",
            "交易摩擦倍率压力测试与盈亏平衡点",
            "domain_signal",
            "",
            "tool_default",
            "假设给定摩擦倍率下的指标由外部真实回测生成；本工具不自行模拟撮合微观结构。",
        ),
        "layer6.cross_domain_transfer": (
            "L6",
            "未触碰跨资产/跨领域零重调迁移（测谎仪）",
            "research",
            "https://www.systematicmoney.org/",
            "tool_default",
            "跨资产高度共震期可能掩盖过拟合；经济机制不适用于目标域时需区分机制边界与过拟合。",
        ),
    }
    return {
        key: {
            "layer": layer,
            "display_name": name,
            "source_type": src_type,
            "source_url": url,
            "threshold_status": thresh_status,
            "limitations": lim,
        }
        for key, (layer, name, src_type, url, thresh_status, lim) in specs.items()
    }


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
    """Render a concise one-page Simplified Chinese Markdown summary (no composite score)."""
    meta = report["meta"]
    layers = report["layers"]
    lines = [
        f"# ethan-audit 过拟合审计报告 — {meta['project']}",
        "",
        f"- **候选方案**：`{meta['candidate']}` | **基线**：`{meta['baseline']}` | **生成时间**：{report['generated_at']}",
        "- **口径说明**：本报告按 6 层独立统计与稳健性诊断呈现，**不合成总分、不排单一等级**；参考阈值用于风险提示，具体口径与局限见 JSON `definition_metadata`。",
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
        ("layer4_multiple_testing", "L4 多重检验 (DSR/PBO/SPA)"),
        ("layer5_parameter_plateau", "L5 参数高原与悬崖"),
        ("layer6_friction_and_transfer", "L6 摩擦压力与跨领域迁移"),
    ]
    for key, title in layer_titles:
        sec = layers[key]
        lines.append(
            f"| {title} | `{key}` | {_signal_zh(sec['signal'])} | {sec.get('summary', '—')} |"
        )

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
        lines.append(
            f"- 发现期 Δlog={_fmt(es['discovery']['delta_log_return'], '+.4f')}（胜出={es['discovery']['beats_baseline']}），"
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
    if l4["signal"] != "unavailable":
        lines.extend(["", "## L4 多重检验（N_eff / PSR / DSR / CSCV-PBO / Hansen SPA）", ""])
        ne = l4["n_eff_excess"]
        cm = l4["candidate_moments_abs"]
        dsr_exc = l4["dsr_excess_primary"]
        dsr_abs = l4["dsr_abs_primary"]
        boot = l4["stationary_bootstrap_paired"]
        spa = l4["hansen_spa_excess"]
        lines.append(
            f"- 试验池：{l4['pool_size']} 个候选，超额有效独立试验数 N_eff(PR)={_fmt(ne['n_eff_pr'], '.2f')} / "
            f"熵={_fmt(ne['n_eff_entropy'], '.2f')} / 均相关={_fmt(ne['avg_offdiag_corr'], '.3f')}"
        )
        lines.append(
            f"- 候选年化夏普：朴素 {_fmt(cm.get('sr_ann_naive'), '.2f')} vs Lo(2002) 自相关调整 {_fmt(cm.get('sr_ann_lo2002'), '.2f')}；"
            f"峰度(raw)={_fmt(cm['kurtosis_raw'], '.2f')}，偏度={_fmt(cm['skew'], '.2f')}"
        )
        lines.append(
            f"- DSR（基于 N_eff={_fmt(dsr_exc['n_trials'], '.2f')}）：超额 DSR={_fmt(dsr_exc['dsr'], '.4f')}（V_floor={_fmt(dsr_exc['dsr_vfloor'], '.4f')}）；"
            f"绝对 DSR={_fmt(dsr_abs['dsr'], '.4f')}（V_floor={_fmt(dsr_abs['dsr_vfloor'], '.4f')}）"
        )
        cscv = l4.get("cscv_pbo")
        if cscv and cscv.get("status") == "ok" and "pbo" in cscv:
            lines.append(
                f"- CSCV/PBO（S={cscv['S_blocks']}, purge={cscv['purge_bars_per_side']}）："
                f"PBO={_fmt_pct(cscv['pbo'])}，OOS 中位排名={_fmt(cscv['median_oos_rank'], '.3f')}，"
                f"OOS 亏损率={_fmt_pct(cscv['oos_loss_prob'])}，退化斜率={_fmt(cscv['degradation_slope'], '.3f')}"
            )
        elif cscv and cscv.get("status") in ("unavailable", "skipped", "not_applicable"):
            lines.append(f"- CSCV/PBO：不可用（{cscv.get('reason', '未满足计算条件')}）")
        lines.append(
            f"- 平稳块自助法 & Hansen SPA（B={boot.get('n_boot', 0)}, L={_fmt(boot.get('mean_block_len'), '.1f')}）："
            f"HLZ t_HAC={_fmt(boot.get('t_hac'), '.2f')}，配对 p={_fmt(boot.get('p_excess_onesided'), '.4f')}；"
            f"SPA p_l/p_c/p_u={_fmt(spa.get('p_lower'), '.4f')}/{_fmt(spa.get('p_consistent'), '.4f')}/{_fmt(spa.get('p_upper'), '.4f')}，"
            f"White RC p={_fmt(spa.get('p_white_rc'), '.4f')}"
        )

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

    lines.extend(["", "---", "_由 ethan-audit 生成；完整统计量、文献出处与局限见同批次 JSON 输出。_", ""])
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
