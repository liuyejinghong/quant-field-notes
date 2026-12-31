"""M0 Accounting & Live Forensics: Hygiene filtering, trade economics breakdown, and reference reconciliation."""

from __future__ import annotations

import bisect
from decimal import Decimal, InvalidOperation
from collections import deque
import math
from typing import Any

from .io_loaders import TradeRecord
from .records import LoaderError, to_bool
from .stats_core import mean
from .time_utils import NS_PER_SEC, sec_to_ns

_BUILTIN_FILTER_FIELDS = {"trade_id", "domain", "rule", "exit_reason", "side"}


def _field_value(t: TradeRecord, field_name: str) -> Any:
    if field_name == "trade_id":
        return t.trade_id
    if field_name == "domain":
        return t.domain
    if field_name == "rule":
        return t.rule
    if field_name == "exit_reason":
        return t.exit_reason
    if field_name == "side":
        return "long" if t.side > 0 else "short"
    return t.metadata.get(field_name)


def _norm_cmp(val: Any) -> Any:
    if isinstance(val, str):
        return val.strip().lower()
    return val


def _scalar_matches(raw_val: Any, target: Any) -> bool:
    if isinstance(target, bool):
        try:
            return to_bool(raw_val) == target
        except LoaderError:
            return False
    if isinstance(target, (int, float)) and not isinstance(target, bool):
        if isinstance(raw_val, bool):
            return False
        try:
            num = float(raw_val)
            return math.isfinite(num) and num == float(target)
        except (TypeError, ValueError):
            return False
    return _norm_cmp(raw_val) == _norm_cmp(target)


def _rule_matches(t: TradeRecord, rule: dict[str, Any], default_missing_policy: str = "keep") -> bool:
    val = _field_value(t, rule["field"])
    op = rule["op"]
    is_missing = val is None or (isinstance(val, str) and val.strip() == "")
    if op == "exists":
        return not is_missing
    if op == "missing":
        return is_missing
    if is_missing:
        eff_policy = str(rule.get("missing_policy", default_missing_policy))
        return eff_policy == "exclude"
    if op == "eq":
        return _scalar_matches(val, rule["value"])
    if op == "neq":
        return not _scalar_matches(val, rule["value"])
    if op == "in":
        return any(_scalar_matches(val, target) for target in rule["values"])
    if op == "not_in":
        return not any(_scalar_matches(val, target) for target in rule["values"])
    raise LoaderError(f"Unsupported hygiene operator: {op!r}")


def _pnl_summary(items: list[TradeRecord]) -> dict[str, Any]:
    out: dict[str, Any] = {
        "count": len(items),
        "sum_ret_pct": round(sum(t.ret for t in items) * 100.0, 2),
        "mean_ret_pct": round(mean([t.ret for t in items]) * 100.0, 3) if items else None,
    }
    amts = [t.pnl_amount for t in items if t.pnl_amount is not None]
    currencies = sorted({t.pnl_currency for t in items if t.pnl_currency})
    if len(currencies) > 1:
        out["mixed_currencies"] = currencies
        out["known_pnl_count"] = len(amts)
        out["missing_pnl_count"] = len(items) - len(amts)
        return out
    if len(amts) == len(items) and items:
        out["sum_pnl_amount"] = round(sum(amts), 2)
        out["pnl_amount_coverage"] = 1.0
        out["known_pnl_count"] = len(amts)
        out["missing_pnl_count"] = 0
    elif amts:
        # P0-04: Partial amount coverage MUST NOT populate full sum_pnl_amount
        out["known_pnl_sum"] = round(sum(amts), 2)
        out["known_pnl_count"] = len(amts)
        out["missing_pnl_count"] = len(items) - len(amts)
        out["pnl_amount_coverage"] = round(len(amts) / len(items), 4)
    return out


def run_hygiene_filter(
    raw_trades: list[TradeRecord],
    hygiene_cfg: dict[str, Any] | None,
) -> tuple[list[TradeRecord], dict[str, Any]]:
    """M0a: Filter non-strategy trades (manual/bug/probe/ops) with full accounting trail."""
    cfg = hygiene_cfg or {}
    rules: list[dict[str, Any]] = list(cfg.get("exclude_if") or [])
    missing_policy = str(cfg.get("missing_policy", "keep"))
    if not rules:
        return list(raw_trades), {
            "status": "clear",
            "applied": False,
            "missing_policy": missing_policy,
            "raw_trade_count": len(raw_trades),
            "included_trade_count": len(raw_trades),
            "excluded_trade_count": 0,
            "excluded_share": 0.0,
            "raw_pnl": _pnl_summary(raw_trades),
            "included_pnl": _pnl_summary(raw_trades),
            "excluded_pnl": _pnl_summary([]),
            "excluded_by_reason": {},
        }

    included: list[TradeRecord] = []
    excluded: list[TradeRecord] = []
    by_reason: dict[str, list[TradeRecord]] = {}

    for t in raw_trades:
        matched_label: str | None = None
        for idx, r in enumerate(rules, start=1):
            if _rule_matches(t, r, default_missing_policy=missing_policy):
                matched_label = r.get("label") or f"rule_{idx}:{r['field']}_{r['op']}"
                break
        if matched_label is not None:
            excluded.append(t)
            by_reason.setdefault(matched_label, []).append(t)
        else:
            included.append(t)

    excl_share = len(excluded) / len(raw_trades) if raw_trades else 0.0
    if not included:
        status = "warning"
    elif excl_share >= 0.25:
        status = "warning"
    elif excluded:
        status = "caution"
    else:
        status = "clear"

    return included, {
        "status": status,
        "applied": True,
        "missing_policy": missing_policy,
        "raw_trade_count": len(raw_trades),
        "included_trade_count": len(included),
        "excluded_trade_count": len(excluded),
        "excluded_share": round(excl_share, 4),
        "raw_pnl": _pnl_summary(raw_trades),
        "included_pnl": _pnl_summary(included),
        "excluded_pnl": _pnl_summary(excluded),
        "excluded_by_reason": {k: _pnl_summary(v) for k, v in sorted(by_reason.items())},
    }


def _execution_components(trades):
    """Descriptive, not additional debits. Units of different instruments never mix."""
    roles = {}
    rounded = below = missing = 0
    fractions = []
    for t in trades:
        role = str(t.metadata.get("liquidity", "")).strip().lower()
        if role in {"maker", "taker"}:
            bucket = roles.setdefault(role, {"n": 0, "fee_n": 0, "fee_bps_sum": 0.0})
            bucket["n"] += 1
            if t.fee_ret is not None and t.return_basis == "notional_net":
                bucket["fee_n"] += 1
                bucket["fee_bps_sum"] += t.fee_ret * 10000
        target, step = t.metadata.get("target_qty"), t.metadata.get("qty_step")
        if target is None or step is None:
            missing += 1
            continue
        try:
            target, step = Decimal(str(target)), Decimal(str(step))
            if not target.is_finite() or not step.is_finite() or min(target, step) <= 0:
                raise ValueError
            lost = target % step
        except (InvalidOperation, ValueError) as exc:
            raise LoaderError("target_qty and qty_step must be positive finite quantities") from exc
        below += int(target < step)
        rounded += int(lost > 0)
        fractions.append(float(lost / target))
    for bucket in roles.values():
        total = bucket.pop("fee_bps_sum")
        bucket["mean_signed_fee_bps"] = total / bucket["fee_n"] if bucket["fee_n"] else None
    funding = [t.funding_ret for t in trades if t.funding_ret is not None and t.return_basis == "notional_net"]
    return {"quantity_floor": {"n": len(fractions), "missing": missing, "rounded": rounded, "below_step": below,
                               "mean_unfilled_fraction": mean(fractions) if fractions else None},
            "liquidity": roles, "funding_n": len(funding),
            "mean_signed_funding_bps": mean(funding) * 10000 if funding else None}


def _paired_execution_drift(pairs):
    # Signed live minus reference, within the already reconciled population only.
    funding, transitions = [], {}
    for live, ref in pairs:
        if live.return_basis != "notional_net" or ref.return_basis != "notional_net":
            continue
        if live.funding_ret is not None and ref.funding_ret is not None:
            funding.append(live.funding_ret - ref.funding_ret)
        old, new = (str(t.metadata.get("liquidity", "")).strip().lower() for t in (ref, live))
        if old in {"maker", "taker"} and new in {"maker", "taker"}:
            group = transitions.setdefault(f"{old}_to_{new}", {"n": 0, "fee_n": 0, "total": 0.})
            group["n"] += 1
            if live.fee_ret is not None and ref.fee_ret is not None:
                group["fee_n"] += 1
                group["total"] += live.fee_ret - ref.fee_ret
    for group in transitions.values():
        total = group.pop("total")
        group["fee_delta_bps"] = total * 10000 / group["fee_n"] if group["fee_n"] else None
    return {"funding_n": len(funding), "funding_delta_bps": mean(funding)*10000 if funding else None,
            "liquidity_transitions": transitions}


def run_economics_breakdown(
    trades: list[TradeRecord],
    analysis: dict[str, Any],
) -> dict[str, Any]:
    """M0b: Separate substantive wins, breakeven micro-wins, losses, friction bleed, conservation, and sizing drag."""
    if not trades:
        return {"status": "unavailable", "reason": "no included trades available"}

    deadband = float(analysis["loss_deadband"])
    be_cap = float(analysis["breakeven_win_cap_pct"])

    cls_buckets: dict[str, list[TradeRecord]] = {
        "substantive_win": [],
        "breakeven_micro_win": [],
        "flat": [],
        "loss": [],
    }
    for t in trades:
        if t.ret > be_cap:
            cls_buckets["substantive_win"].append(t)
        elif t.ret > deadband:
            cls_buckets["breakeven_micro_win"].append(t)
        elif t.ret < -deadband:
            cls_buckets["loss"].append(t)
        else:
            cls_buckets["flat"].append(t)

    n = len(trades)
    raw_wins = len(cls_buckets["substantive_win"]) + len(cls_buckets["breakeven_micro_win"])
    sub_wins = len(cls_buckets["substantive_win"])
    be_wins = len(cls_buckets["breakeven_micro_win"])

    # Price-only Alpha return when exit_price is supplied
    price_rets = [
        t.side * (t.exit_price - t.entry_price) / t.entry_price
        for t in trades
        if t.exit_price is not None
    ]

    # Friction & gross/net decomposition (only from explicitly provided fields; never fabricated)
    gross_rets = [t.gross_ret for t in trades if t.gross_ret is not None]
    fee_rets = [t.fee_ret for t in trades if t.fee_ret is not None]
    fund_rets = [t.funding_ret for t in trades if t.funding_ret is not None]
    pnl_amts = [t.pnl_amount for t in trades if t.pnl_amount is not None]
    gross_amts = [t.gross_amount for t in trades if t.gross_amount is not None]
    fee_amts = [t.fee_amount for t in trades if t.fee_amount is not None]
    fund_amts = [t.funding_amount for t in trades if t.funding_amount is not None]
    notionals = [t.notional for t in trades if t.notional is not None]

    # P0-05: Currency & return_basis checks
    currencies = sorted({t.pnl_currency for t in trades if t.pnl_currency})
    mixed_currencies = len(currencies) > 1
    return_bases = sorted({t.return_basis for t in trades})

    # P0-03: Per-trade accounting conservation checks (amount & return & notional-vs-return)
    amt_checked = 0
    amt_mismatch = 0
    max_amt_res = 0.0
    mismatch_ids: list[str] = []

    ret_checked = 0
    ret_mismatch = 0
    max_ret_res = 0.0

    nr_checked = 0
    nr_mismatch = 0
    max_nr_diff = 0.0

    for t in trades:
        # 1. Amount conservation: P_net = P_gross + F_signed + U_signed
        if (
            t.gross_amount is not None
            and t.pnl_amount is not None
            and (not t.fee_col_provided or t.fee_amount is not None)
            and (not t.funding_col_provided or t.funding_amount is not None)
        ):
            fee_a = t.fee_amount if t.fee_amount is not None else 0.0
            fund_a = t.funding_amount if t.funding_amount is not None else 0.0
            expected_net = t.gross_amount + fee_a + fund_a
            res = abs(t.pnl_amount - expected_net)
            amt_checked += 1
            if res > max_amt_res:
                max_amt_res = res
            tol = max(1e-3, 1e-4 * max(abs(t.gross_amount), abs(t.pnl_amount), abs(fee_a), abs(fund_a)))
            if res > tol:
                amt_mismatch += 1
                if len(mismatch_ids) < 20:
                    mismatch_ids.append(f"{t.domain}:{t.trade_id}")

        # 2. Return conservation: r_net = r_gross + f_signed + u_signed
        if (
            t.gross_ret is not None
            and (t.fee_ret is not None or t.funding_ret is not None)
            and (not t.fee_col_provided or t.fee_ret is not None)
            and (not t.funding_col_provided or t.funding_ret is not None)
        ):
            fee_r = t.fee_ret if t.fee_ret is not None else 0.0
            fund_r = t.funding_ret if t.funding_ret is not None else 0.0
            expected_r = t.gross_ret + fee_r + fund_r
            res_r = abs(t.ret - expected_r)
            ret_checked += 1
            if res_r > max_ret_res:
                max_ret_res = res_r
            tol_r = max(1e-4, 1e-3 * max(abs(t.ret), abs(t.gross_ret), abs(fee_r), abs(fund_r)))
            if res_r > tol_r:
                ret_mismatch += 1
                tid_key = f"{t.domain}:{t.trade_id}"
                if len(mismatch_ids) < 20 and tid_key not in mismatch_ids:
                    mismatch_ids.append(tid_key)

        # 3. Notional return consistency: r_net ≈ P_net / N (when return_basis == 'notional_net')
        if t.pnl_amount is not None and t.notional is not None and t.return_basis == "notional_net":
            implied_ret = t.pnl_amount / t.notional
            diff = abs(t.ret - implied_ret)
            nr_checked += 1
            if diff > max_nr_diff:
                max_nr_diff = diff
            tol_nr = max(5e-4, 0.05 * max(abs(t.ret), abs(implied_ret)))
            if diff > tol_nr:
                nr_mismatch += 1

    conservation_has_mismatch = (amt_mismatch > 0) or (ret_mismatch > 0)
    accounting_conservation: dict[str, Any] = {
        "status": (
            "warning"
            if conservation_has_mismatch
            else ("clear" if (amt_checked > 0 or ret_checked > 0) else "unverified")
        ),
        "checked_count": amt_checked,
        "mismatch_count": amt_mismatch,
        "max_abs_residual": round(max_amt_res, 6) if amt_checked > 0 else None,
        "mismatch_trade_ids": mismatch_ids,
        "return_checked_count": ret_checked,
        "return_mismatch_count": ret_mismatch,
        "max_abs_return_residual": round(max_ret_res, 6) if ret_checked > 0 else None,
        "notional_return_checked_count": nr_checked,
        "notional_return_mismatch_count": nr_mismatch,
        "max_abs_notional_return_diff": round(max_nr_diff, 6) if nr_checked > 0 else None,
    }

    # Count trades that were gross-positive (price or gross_ret > deadband) yet flipped net-negative by costs
    friction_flipped = 0
    friction_checked = 0
    for t in trades:
        g_ref = t.gross_ret
        if g_ref is None and t.return_basis == "notional_net" and t.gross_amount is not None and t.notional:
            g_ref = t.gross_amount / t.notional
        elif g_ref is None and t.exit_price is not None:
            g_ref = t.side * (t.exit_price - t.entry_price) / t.entry_price
        if g_ref is not None:
            friction_checked += 1
            if g_ref > deadband and t.ret < -deadband:
                friction_flipped += 1

    # P0-05: Notional-weighted vs equal-weighted return comparison (only when same currency, notional_net basis, and verified)
    notional_weighted: dict[str, Any] = {"available": False}
    if len(pnl_amts) == n and len(notionals) == n:
        if mixed_currencies:
            notional_weighted = {
                "available": False,
                "reason": "mixed_pnl_currencies",
                "currencies": currencies,
            }
        elif any(b != "notional_net" for b in return_bases):
            notional_weighted = {
                "available": False,
                "reason": "incompatible_return_basis",
                "return_bases": return_bases,
            }
        elif nr_mismatch > 0:
            notional_weighted = {
                "available": False,
                "reason": "return_basis_mismatch_with_pnl_over_notional",
                "mismatch_count": nr_mismatch,
                "checked_count": nr_checked,
                "max_abs_return_diff": round(max_nr_diff, 6),
            }
        else:
            tot_notl = sum(notionals)
            tot_pnl = sum(pnl_amts)
            nw_mean = (tot_pnl / tot_notl) if tot_notl > 1e-12 else 0.0
            ew_mean = mean([t.ret for t in trades])
            notional_weighted = {
                "available": True,
                "return_basis": "notional_net",
                "pnl_currency": currencies[0] if len(currencies) == 1 else None,
                "total_notional": round(tot_notl, 2),
                "total_net_pnl_amount": round(tot_pnl, 2),
                "notional_weighted_mean_ret_pct": round(nw_mean * 100.0, 4),
                "equal_weighted_mean_ret_pct": round(ew_mean * 100.0, 4),
                "sizing_drag_bps_per_trade": round((nw_mean - ew_mean) * 10000.0, 2),
            }

    # P0-04: Strict 100% coverage for full net_sum; separate known_net_sum for partial coverage; group by currency if mixed
    full_amt_cov = (len(pnl_amts) == n) and (not mixed_currencies)
    partial_amt_cov = bool(pnl_amts) and (len(pnl_amts) < n) and (not mixed_currencies)
    amt_comp_out: dict[str, Any] = {
        "available": full_amt_cov,
        "partial_available": partial_amt_cov,
        "coverage": round(len(pnl_amts) / n, 4),
        "known_count": len(pnl_amts),
        "missing_count": n - len(pnl_amts),
        "net_sum": round(sum(pnl_amts), 2) if full_amt_cov else None,
        "known_net_sum": round(sum(pnl_amts), 2) if (pnl_amts and not mixed_currencies) else None,
        "gross_sum": round(sum(gross_amts), 2) if (len(gross_amts) == n and not mixed_currencies) else None,
        "fee_sum": round(sum(fee_amts), 2) if (len(fee_amts) == n and not mixed_currencies) else None,
        "funding_sum": round(sum(fund_amts), 2) if (len(fund_amts) == n and not mixed_currencies) else None,
        "currencies": currencies,
        "mixed_currencies": mixed_currencies,
    }
    if mixed_currencies:
        by_curr: dict[str, dict[str, Any]] = {}
        for curr in currencies:
            ct = [t for t in trades if t.pnl_currency == curr]
            by_curr[curr] = _pnl_summary(ct)
        amt_comp_out["by_currency"] = by_curr

    # Concentration check: ex-top-1 and ex-top-2 winner net sum
    sorted_rets = sorted([t.ret for t in trades], reverse=True)
    concentration: dict[str, Any] = {
        "sum_ret_pct": round(sum(sorted_rets) * 100.0, 2),
        "ex_top1_ret_pct": round(sum(sorted_rets[1:]) * 100.0, 2) if n > 1 else 0.0,
        "ex_top2_ret_pct": round(sum(sorted_rets[2:]) * 100.0, 2) if n > 2 else 0.0,
    }
    if full_amt_cov:
        sorted_amts = sorted(pnl_amts, reverse=True)
        concentration["sum_pnl_amount"] = round(sum(sorted_amts), 2)
        concentration["ex_top1_pnl_amount"] = round(sum(sorted_amts[1:]), 2) if n > 1 else 0.0
        concentration["ex_top2_pnl_amount"] = round(sum(sorted_amts[2:]), 2) if n > 2 else 0.0

    # Status flags notable economic distortion, accounting conservation failures, or basis mismatches
    be_share_of_wins = (be_wins / raw_wins) if raw_wins > 0 else 0.0
    sizing_drag = notional_weighted.get("sizing_drag_bps_per_trade", 0.0) if notional_weighted["available"] else 0.0
    if (
        conservation_has_mismatch
        or nr_mismatch > 0
        or (friction_checked >= 5 and friction_flipped / friction_checked >= 0.10)
        or sizing_drag <= -30.0
    ):
        status = "warning"
    elif be_share_of_wins >= 0.40 or (friction_flipped >= 2) or partial_amt_cov or mixed_currencies:
        status = "caution"
    else:
        status = "clear"

    return {
        "status": status,
        "total_trades": n,
        "breakeven_win_cap_pct": round(be_cap * 100.0, 3),
        "execution_components": _execution_components(trades),
        "headline_win_rate": round(raw_wins / n, 4),
        "substantive_win_rate": round(sub_wins / n, 4),
        "breakeven_share_of_wins": round(be_share_of_wins, 4),
        "return_bases": return_bases,
        "outcome_classes": {k: _pnl_summary(v) for k, v in cls_buckets.items()},
        "return_components_pct": {
            "net_sum_pct": round(sum(t.ret for t in trades) * 100.0, 2),
            "price_only_sum_pct": round(sum(price_rets) * 100.0, 2) if len(price_rets) == n else None,
            "gross_sum_pct": round(sum(gross_rets) * 100.0, 2) if len(gross_rets) == n else None,
            "fee_sum_pct": round(sum(fee_rets) * 100.0, 2) if len(fee_rets) == n else None,
            "funding_sum_pct": round(sum(fund_rets) * 100.0, 2) if len(fund_rets) == n else None,
        },
        "amount_components": amt_comp_out,
        "accounting_conservation": accounting_conservation,
        "friction_flipped_to_loss": {
            "checked_trades": friction_checked,
            "count": friction_flipped,
            "rate": round(friction_flipped / friction_checked, 4) if friction_checked > 0 else None,
        },
        "notional_vs_equal_weight": notional_weighted,
        "winner_concentration": concentration,
    }


def _solve_component_mcmf(
    comp_l: list[int],
    comp_r: list[int],
    comp_edges: list[tuple[float, int, int]],
) -> list[tuple[int, int]]:
    comp_l_s = sorted(comp_l)
    comp_r_s = sorted(comp_r)
    l_map = {li: i + 1 for i, li in enumerate(comp_l_s)}
    nl = len(comp_l_s)
    r_map = {ri: nl + 1 + j for j, ri in enumerate(comp_r_s)}
    nr = len(comp_r_s)
    src = 0
    sink = nl + nr + 1
    n_nodes = sink + 1

    # Residual graph adjacency: each edge is [to, rev_idx, cap, cost]
    graph: list[list[list[Any]]] = [[] for _ in range(n_nodes)]

    def _add_edge(u: int, v: int, cap: int, cost: float) -> int:
        fwd_idx = len(graph[u])
        rev_idx = len(graph[v])
        graph[u].append([v, rev_idx, cap, cost])
        graph[v].append([u, fwd_idx, 0, -cost])
        return fwd_idx

    for li in comp_l_s:
        _add_edge(src, l_map[li], 1, 0.0)
    for ri in comp_r_s:
        _add_edge(r_map[ri], sink, 1, 0.0)

    lr_records: list[tuple[int, int, int, int]] = []
    for rank, (cost, li, ri) in enumerate(comp_edges):
        u = l_map[li]
        v = r_map[ri]
        fidx = _add_edge(u, v, 1, cost + rank * 1e-11)
        lr_records.append((u, fidx, li, ri))

    inf = float("inf")
    eps = 1e-13
    while True:
        dist = [inf] * n_nodes
        parent_v = [-1] * n_nodes
        parent_e = [-1] * n_nodes
        in_q = [False] * n_nodes
        dist[src] = 0.0
        spfa: deque[int] = deque([src])
        in_q[src] = True
        while spfa:
            u = spfa.popleft()
            in_q[u] = False
            du = dist[u]
            for ei, e in enumerate(graph[u]):
                if e[2] > 0:
                    nd = du + e[3]
                    v = e[0]
                    if nd + eps < dist[v]:
                        dist[v] = nd
                        parent_v[v] = u
                        parent_e[v] = ei
                        if not in_q[v]:
                            spfa.append(v)
                            in_q[v] = True
        if parent_v[sink] == -1:
            break
        cur = sink
        while cur != src:
            pu = parent_v[cur]
            pe = parent_e[cur]
            rev = graph[pu][pe][1]
            graph[pu][pe][2] -= 1
            graph[cur][rev][2] += 1
            cur = pu

    return [(li, ri) for u, fidx, li, ri in lr_records if graph[u][fidx][2] == 0]


def _max_cardinality_min_cost_matching(
    edges: list[tuple[float, int, int]],
    *,
    max_candidates_per_node: int = 16,
    max_component_edges: int = 20000,
) -> tuple[list[tuple[int, int]], str, dict[str, int]]:
    """Exact maximum-cardinality minimum-cost 1-to-1 bipartite matching on the FULL candidate graph (P0-06).

    Decomposes the unpruned candidate graph into connected components and solves every component
    with `len(comp_edges) <= max_component_edges` exactly via SPFA MCMF. Only oversized dense
    components are pruned/approximated, in which case `solver_mode` explicitly reports
    `approximate_pruned` or `greedy_dense_fallback` alongside original and retained edge counts.
    """
    original_edges = len(edges)
    if not edges:
        return [], "exact_mcmf", {"original_edges": 0, "retained_edges": 0}

    adj_l: dict[int, list[int]] = {}
    adj_r: dict[int, list[int]] = {}
    for idx, (_, li, ri) in enumerate(edges):
        adj_l.setdefault(li, []).append(idx)
        adj_r.setdefault(ri, []).append(idx)

    seen_l: set[int] = set()
    seen_r: set[int] = set()
    matched: list[tuple[int, int]] = []
    solver_mode = "exact_mcmf"
    retained_edges = 0

    for start_l in sorted(adj_l):
        if start_l in seen_l:
            continue
        comp_l: list[int] = []
        comp_r: list[int] = []
        comp_edge_idxs: set[int] = set()
        q: deque[tuple[str, int]] = deque([("l", start_l)])
        seen_l.add(start_l)
        while q:
            side, node = q.popleft()
            if side == "l":
                comp_l.append(node)
                for eidx in adj_l[node]:
                    comp_edge_idxs.add(eidx)
                    ri = edges[eidx][2]
                    if ri not in seen_r:
                        seen_r.add(ri)
                        q.append(("r", ri))
            else:
                comp_r.append(node)
                for eidx in adj_r[node]:
                    comp_edge_idxs.add(eidx)
                    li = edges[eidx][1]
                    if li not in seen_l:
                        seen_l.add(li)
                        q.append(("l", li))

        sorted_eidxs = sorted(comp_edge_idxs)
        if len(sorted_eidxs) <= max_component_edges:
            comp_edges = [edges[eidx] for eidx in sorted_eidxs]
            retained_edges += len(comp_edges)
            matched.extend(_solve_component_mcmf(comp_l, comp_r, comp_edges))
            continue

        # Oversized dense component: explicitly prune top-k per node or fall back to greedy
        l_cnt: dict[int, int] = {}
        r_cnt: dict[int, int] = {}
        pruned_comp: list[tuple[float, int, int]] = []
        for eidx in sorted_eidxs:
            edge = edges[eidx]
            _, li, ri = edge
            lc = l_cnt.get(li, 0)
            rc = r_cnt.get(ri, 0)
            if lc < max_candidates_per_node or rc < max_candidates_per_node:
                pruned_comp.append(edge)
                l_cnt[li] = lc + 1
                r_cnt[ri] = rc + 1
        retained_edges += len(pruned_comp)

        if len(pruned_comp) <= max_component_edges:
            if solver_mode == "exact_mcmf":
                solver_mode = "approximate_pruned"
            matched.extend(_solve_component_mcmf(comp_l, comp_r, pruned_comp))
        else:
            solver_mode = "greedy_dense_fallback"
            used_l_c: set[int] = set()
            used_r_c: set[int] = set()
            for _, li, ri in pruned_comp:
                if li not in used_l_c and ri not in used_r_c:
                    used_l_c.add(li)
                    used_r_c.add(ri)
                    matched.append((li, ri))

    return matched, solver_mode, {"original_edges": original_edges, "retained_edges": retained_edges}


def run_reference_reconciliation(
    live_trades: list[TradeRecord],
    ref_trades: list[TradeRecord] | None,
    recon_cfg: dict[str, Any] | None,
) -> tuple[dict[str, Any], set[str]]:
    """M0c: Deterministic 1-to-1 live vs reference backtest reconciliation (Perold Implementation Shortfall)."""
    if ref_trades is None:
        return {"status": "unavailable", "reason": "inputs.reference_trades not provided"}, set()
    if not live_trades and not ref_trades:
        return {"status": "unavailable", "reason": "both live and reference trade sets are empty"}, set()

    cfg = recon_cfg or {}
    entry_win = float(cfg.get("entry_window_seconds", 3600.0))
    entry_win_ns = sec_to_ns(entry_win)
    exit_win = cfg.get("exit_window_seconds")
    exit_win_f = float(exit_win) if exit_win is not None else None
    exit_win_ns = sec_to_ns(exit_win_f) if exit_win_f is not None else None
    price_tol = cfg.get("price_tolerance_pct")
    price_tol_f = float(price_tol) if price_tol is not None else None
    req_dom = bool(cfg.get("require_same_domain", True))
    req_side = bool(cfg.get("require_same_side", True))
    ambig_mode = str(cfg.get("ambiguous_match", "best_cost"))
    has_version_label = bool(cfg.get("version_divergence_labeled", False))
    max_comp_edges = int(cfg.get("max_component_edges", 20000))

    # P2-01: Index reference trades by (domain, side) sorted by entry_ns for O(L log R + E) bisect lookup
    ref_buckets_raw: dict[tuple[str, int], list[tuple[int, int]]] = {}
    for ri, rt in enumerate(ref_trades):
        bkey = (rt.domain if req_dom else "*", rt.side if req_side else 0)
        ref_buckets_raw.setdefault(bkey, []).append((rt.entry_ns, ri))

    ref_buckets: dict[tuple[str, int], tuple[list[int], list[int]]] = {}
    for bkey, pairs in ref_buckets_raw.items():
        pairs.sort(key=lambda x: (x[0], x[1]))
        ref_buckets[bkey] = ([p[0] for p in pairs], [p[1] for p in pairs])

    live_deg: dict[int, int] = {}
    ref_deg: dict[int, int] = {}
    all_edges: list[tuple[float, int, int]] = []

    norm_e_denom = max(1.0, entry_win)
    norm_x_denom = max(1.0, exit_win_f if exit_win_f is not None else max(3600.0, entry_win))
    norm_p_denom = max(1e-4, price_tol_f if price_tol_f is not None else 0.01)

    for li, lt in enumerate(live_trades):
        bkey = (lt.domain if req_dom else "*", lt.side if req_side else 0)
        bucket = ref_buckets.get(bkey)
        if bucket is None:
            continue
        ts_list, ri_list = bucket
        lt_entry_ns = lt.entry_ns
        lt_exit_ns = lt.exit_ns
        lo = bisect.bisect_left(ts_list, lt_entry_ns - entry_win_ns)
        hi = bisect.bisect_right(ts_list, lt_entry_ns + entry_win_ns)
        for pos in range(lo, hi):
            ri = ri_list[pos]
            rt = ref_trades[ri]
            e_gap_ns = abs(lt_entry_ns - rt.entry_ns)
            if e_gap_ns > entry_win_ns:
                continue
            x_gap_ns = abs(lt_exit_ns - rt.exit_ns)
            if exit_win_ns is not None and x_gap_ns > exit_win_ns:
                continue
            p_gap = abs(lt.entry_price - rt.entry_price) / rt.entry_price
            if price_tol_f is not None and p_gap > price_tol_f + 1e-9:
                continue
            norm_e = (e_gap_ns / NS_PER_SEC) / norm_e_denom
            norm_x = (x_gap_ns / NS_PER_SEC) / norm_x_denom
            norm_p = p_gap / norm_p_denom
            cost = norm_e + 0.15 * norm_x + 0.25 * norm_p
            live_deg[li] = live_deg.get(li, 0) + 1
            ref_deg[ri] = ref_deg.get(ri, 0) + 1
            all_edges.append((cost, li, ri))

    ambiguous_live = sum(1 for deg in live_deg.values() if deg > 1)
    ambiguous_ref = sum(1 for deg in ref_deg.values() if deg > 1)
    if ambig_mode == "fail" and (ambiguous_live > 0 or ambiguous_ref > 0):
        raise LoaderError(
            f"Ambiguous live-vs-reference matches detected (live={ambiguous_live}, ref={ambiguous_ref}) "
            "while reconciliation.ambiguous_match='fail'"
        )

    # Deterministic 1-to-1 maximum-cardinality minimum-cost bipartite matching (full graph by default)
    all_edges.sort(
        key=lambda e: (e[0], live_trades[e[1]].entry_ns, live_trades[e[1]].trade_id, ref_trades[e[2]].trade_id)
    )
    matched_idx_pairs, matching_solver, edge_stats = _max_cardinality_min_cost_matching(
        all_edges,
        max_component_edges=max_comp_edges,
    )
    matched_idx_pairs.sort(
        key=lambda pair: (live_trades[pair[0]].entry_ns, live_trades[pair[0]].trade_id, ref_trades[pair[1]].trade_id)
    )
    used_live: set[int] = {li for li, _ in matched_idx_pairs}
    used_ref: set[int] = {ri for _, ri in matched_idx_pairs}
    matched_pairs: list[tuple[TradeRecord, TradeRecord]] = [
        (live_trades[li], ref_trades[ri]) for li, ri in matched_idx_pairs
    ]

    matched_live = [lt for lt, _ in matched_pairs]
    matched_ref = [rt for _, rt in matched_pairs]
    live_only = [live_trades[i] for i in range(len(live_trades)) if i not in used_live]
    ref_only = [ref_trades[i] for i in range(len(ref_trades)) if i not in used_ref]
    matched_ids = {t.trade_id for t in matched_live}

    # Execution shortfall on matched trades (live - ref) + additive net-return gap decomposition
    def _explicit_cost_ret(t: TradeRecord) -> float | None:
        if t.fee_ret is not None or t.funding_ret is not None:
            if (t.fee_col_provided and t.fee_ret is None) or (t.funding_col_provided and t.funding_ret is None):
                return None
            return (t.fee_ret or 0.0) + (t.funding_ret or 0.0)
        if t.gross_ret is not None:
            return t.ret - t.gross_ret
        return None

    ret_gaps = [lt.ret - rt.ret for lt, rt in matched_pairs]
    entry_slips = [
        -lt.side * (lt.entry_price - rt.entry_price) / rt.entry_price
        for lt, rt in matched_pairs
    ]
    exit_slips = [
        lt.side * (lt.exit_price - rt.exit_price) / rt.entry_price
        for lt, rt in matched_pairs
        if lt.exit_price is not None and rt.exit_price is not None
    ]
    cost_gaps: list[float] = []
    resid_gaps: list[float] = []
    for lt, rt in matched_pairs:
        c_l = _explicit_cost_ret(lt)
        c_r = _explicit_cost_ret(rt)
        if c_l is not None and c_r is not None:
            cg = c_l - c_r
            cost_gaps.append(cg)
            if lt.exit_price is not None and rt.exit_price is not None:
                eg = -lt.side * (lt.entry_price - rt.entry_price) / rt.entry_price
                xg = lt.side * (lt.exit_price - rt.exit_price) / rt.entry_price
                resid_gaps.append((lt.ret - rt.ret) - (eg + xg + cg))

    n_m = len(matched_pairs)
    has_full_entry = n_m > 0 and len(entry_slips) == n_m
    has_full_exit = n_m > 0 and len(exit_slips) == n_m
    has_full_cost = n_m > 0 and len(cost_gaps) == n_m
    has_full_resid = n_m > 0 and len(resid_gaps) == n_m
    matched_net_return_gap: dict[str, Any] = {
        "total_sum": round(sum(ret_gaps), 6) if n_m > 0 else None,
        "total_mean_bps": round(mean(ret_gaps) * 10000.0, 2) if n_m > 0 else None,
        "entry_price_gap": round(sum(entry_slips), 6) if has_full_entry else None,
        "exit_price_gap": round(sum(exit_slips), 6) if has_full_exit else None,
        "explicit_cost_gap": round(sum(cost_gaps), 6) if has_full_cost else None,
        "residual_gap": round(sum(resid_gaps), 6) if has_full_resid else None,
        "entry_price_gap_mean_bps": round(mean(entry_slips) * 10000.0, 2) if has_full_entry else None,
        "exit_price_gap_mean_bps": round(mean(exit_slips) * 10000.0, 2) if has_full_exit else None,
        "explicit_cost_gap_mean_bps": round(mean(cost_gaps) * 10000.0, 2) if has_full_cost else None,
        "residual_gap_mean_bps": round(mean(resid_gaps) * 10000.0, 2) if has_full_resid else None,
    }
    matched_currencies = {
        c
        for lt, rt in matched_pairs
        for c in (lt.pnl_currency, rt.pnl_currency)
        if c
    }
    amt_gaps = (
        [
            lt.pnl_amount - rt.pnl_amount
            for lt, rt in matched_pairs
            if lt.pnl_amount is not None and rt.pnl_amount is not None
        ]
        if len(matched_currencies) <= 1
        else []
    )

    unmatched_key = "live_only_diverged" if has_version_label else "live_only_unmatched"
    match_rate = len(matched_pairs) / len(live_trades) if live_trades else 0.0
    ref_cov_rate = len(matched_pairs) / len(ref_trades) if ref_trades else 0.0
    min_cov_rate = min(match_rate, ref_cov_rate)
    if min_cov_rate < 0.50 or (ret_gaps and mean(ret_gaps) < -0.0025):
        status = "warning"
    elif min_cov_rate < 0.80 or (ret_gaps and mean(ret_gaps) < -0.0008):
        status = "caution"
    else:
        status = "clear"

    return {
        "status": status,
        "live_included_count": len(live_trades),
        "reference_count": len(ref_trades),
        "matched_count": len(matched_pairs),
        "live_only_count": len(live_only),
        "reference_only_count": len(ref_only),
        "live_match_rate": round(match_rate, 4),
        "reference_coverage_rate": round(ref_cov_rate, 4),
        "matching_solver": matching_solver,
        "matching_edge_stats": edge_stats,
        "ambiguous_candidates": {"live": ambiguous_live, "reference": ambiguous_ref},
        "matched_live": _pnl_summary(matched_live),
        "matched_reference": _pnl_summary(matched_ref),
        unmatched_key: _pnl_summary(live_only),
        "missed_reference_only_opportunity": _pnl_summary(ref_only),
        "matched_execution_gap": {
            "sum_ret_gap_pct": round(sum(ret_gaps) * 100.0, 2),
            "mean_ret_gap_bps": round(mean(ret_gaps) * 10000.0, 2) if ret_gaps else None,
            "mean_entry_price_edge_bps": round(mean(entry_slips) * 10000.0, 2) if entry_slips else None,
            "mean_exit_price_edge_bps": round(mean(exit_slips) * 10000.0, 2) if exit_slips else None,
            "sum_pnl_amount_gap": (
                round(sum(amt_gaps), 2) if len(amt_gaps) == len(matched_pairs) and matched_pairs else None
            ),
        },
        "matched_net_return_gap": matched_net_return_gap,
        "execution_drift": _paired_execution_drift(matched_pairs),
        "accounting_note": (
            "included_live = matched_live + live_only; matched_execution_gap = matched_live - matched_reference. "
            "missed_reference_only_opportunity is opportunity cost and is NEVER added to realized live PnL."
        ),
    }, matched_ids
