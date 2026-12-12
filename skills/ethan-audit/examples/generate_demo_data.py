"""Deterministic synthetic dataset generator for ethan-audit (overfit-guard) examples (seed=42).

Generates all 5 input tables referenced by `examples/overfit-guard.toml`:
- `data/period_returns.csv`: 600 daily periods across `baseline` + 20 candidate trials (`trial_01`..`trial_20`, candidate `trial_07`)
- `data/paired_trades.csv`: 120 paired trade cycles (`baseline_ret`, `candidate_ret`)
- `data/param_grid.csv`: 5x5 2D parameter grid (`lookback` x `stop_mult` -> `sharpe`) with a smooth plateau around `(40, 2.5)`
- `data/friction_stress.csv`: 1.0x / 1.5x / 2.0x / 3.0x cost stress curve
- `data/transfer.csv`: source domain (`asset_primary`) + 3 untouched cross-asset domains
"""

from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def generate(out_dir: Path, seed: int = 42) -> None:
    rng = random.Random(seed)

    # 1. Period returns (600 trading days, baseline + 20 trials; trial_07 has moderate genuine edge)
    n_periods = 600
    cur = date(2023, 1, 2)
    trial_names = [f"trial_{k:02d}" for k in range(1, 21)]
    period_rows: list[dict[str, object]] = []
    for _ in range(n_periods):
        while cur.weekday() >= 5:
            cur += timedelta(days=1)
        base_r = rng.gauss(0.00035, 0.0095)
        row: dict[str, object] = {
            "period": cur.isoformat(),
            "baseline": f"{base_r:.6f}",
        }
        for k, name in enumerate(trial_names, start=1):
            if name == "trial_07":
                # Moderate, steady excess edge with realistic noise (triggers nuanced L4 caution under 200 cumulative trials)
                r = base_r + rng.gauss(0.00095, 0.0048)
            else:
                drift = rng.uniform(-0.00025, 0.00025) - 0.00001 * k
                r = base_r + rng.gauss(drift, 0.0065)
            row[name] = f"{r:.6f}"
        period_rows.append(row)
        cur += timedelta(days=1)

    _write_csv(out_dir / "period_returns.csv", ["period", "baseline", *trial_names], period_rows)

    # 2. Paired trade cycles (120 trades)
    trade_rows: list[dict[str, object]] = []
    for idx in range(1, 121):
        b = rng.gauss(0.0025, 0.014)
        c = b + rng.gauss(0.0042, 0.0075)
        trade_rows.append(
            {
                "trade_id": f"T{idx:03d}",
                "baseline_ret": f"{b:.6f}",
                "candidate_ret": f"{c:.6f}",
            }
        )
    _write_csv(out_dir / "paired_trades.csv", ["trade_id", "baseline_ret", "candidate_ret"], trade_rows)

    # 3. 2D parameter grid (smooth plateau around lookback=40.0, stop_mult=2.5)
    grid_rows: list[dict[str, object]] = []
    for lb in (20.0, 30.0, 40.0, 50.0, 60.0):
        for sm in (1.5, 2.0, 2.5, 3.0, 3.5):
            sharpe = 1.48 - 0.0055 * abs(lb - 40.0) - 0.09 * abs(sm - 2.5) + rng.gauss(0.0, 0.02)
            grid_rows.append({"lookback": lb, "stop_mult": sm, "sharpe": f"{sharpe:.4f}"})
    _write_csv(out_dir / "param_grid.csv", ["lookback", "stop_mult", "sharpe"], grid_rows)

    # 4. Friction stress curve
    friction_rows = [
        {"multiplier": 1.0, "sharpe": "1.4800", "extra_bps": 0},
        {"multiplier": 1.5, "sharpe": "1.3100", "extra_bps": 4},
        {"multiplier": 2.0, "sharpe": "1.1400", "extra_bps": 8},
        {"multiplier": 3.0, "sharpe": "0.7800", "extra_bps": 16},
    ]
    _write_csv(out_dir / "friction_stress.csv", ["multiplier", "sharpe", "extra_bps"], friction_rows)

    # 5. Cross-domain zero-retune transfer table
    transfer_rows = [
        {"domain": "asset_primary", "candidate_sharpe": "1.4800", "baseline_sharpe": "0.8500", "untouched": "false"},
        {"domain": "asset_beta", "candidate_sharpe": "1.1200", "baseline_sharpe": "0.7800", "untouched": "true"},
        {"domain": "asset_gamma", "candidate_sharpe": "1.0600", "baseline_sharpe": "0.7200", "untouched": "true"},
        {"domain": "asset_delta", "candidate_sharpe": "0.9400", "baseline_sharpe": "0.7000", "untouched": "true"},
    ]
    _write_csv(
        out_dir / "transfer.csv",
        ["domain", "candidate_sharpe", "baseline_sharpe", "untouched"],
        transfer_rows,
    )


if __name__ == "__main__":
    target = Path(__file__).resolve().parent / "data"
    generate(target)
    print(f"Generated ethan-audit demo datasets in {target}")
