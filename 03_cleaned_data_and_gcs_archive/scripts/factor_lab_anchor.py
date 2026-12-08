"""Causal 08:00 anchors, sigma, and fixed boundaries for T2.

The module never backfills 08:00 with 08:01. The 08:01 close is retained only
as an explicitly-labelled sensitivity field. An index row is used only if its
available_ts is exactly the decision timestamp; publication lag is not assumed.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

import polars as pl


class AnchorContractError(ValueError):
    """Raised when an anchor cannot be constructed causally."""


def _utc(ts: datetime) -> datetime:
    if not isinstance(ts, datetime) or ts.tzinfo is None:
        raise AnchorContractError("timestamp must be timezone-aware.")
    return ts.astimezone(timezone.utc)


def _one_exact(df: pl.DataFrame, ts_col: str, ts: datetime) -> dict[str, Any] | None:
    sub = df.filter(pl.col(ts_col) == ts)
    if sub.height == 0:
        return None
    if sub.height > 1:
        raise AnchorContractError(f"duplicate rows at {ts.isoformat()} in {ts_col}")
    return sub.row(0, named=True)


def compute_sigma_14d(
    spot_1m: pl.DataFrame,
    decision_ts: datetime,
    lookback_hours: int = 336,
    min_samples: int = 168,
    ts_col: str = "available_ts_utc",
    close_col: str = "close",
    mask_zero_volume: bool = True,
    valid_col: str | None = None,
) -> tuple[float | None, dict[str, Any]]:
    """Causal daily sigma from contiguous 1h bars ending at or before decision_ts."""
    decision_ts = _utc(decision_ts)
    if ts_col not in spot_1m.columns or close_col not in spot_1m.columns:
        raise AnchorContractError("spot frame missing timestamp/close.")
    start = decision_ts - timedelta(hours=lookback_hours)
    sub = spot_1m.filter((pl.col(ts_col) > start) & (pl.col(ts_col) <= decision_ts)).sort(ts_col)
    masked_invalid_rows = 0
    if valid_col is not None and valid_col in sub.columns:
        before = sub.height
        sub = sub.filter(pl.col(valid_col).fill_null(False))
        masked_invalid_rows = before - sub.height
    masked_zero_vol_rows = 0
    if mask_zero_volume and "volume" in sub.columns:
        before = sub.height
        sub = sub.filter(pl.col("volume").fill_null(0.0) > 0.0)
        masked_zero_vol_rows = before - sub.height
    if sub.height < min_samples:
        return None, {
            "reason": "insufficient_1m_rows",
            "rows": sub.height,
            "masked_invalid_rows": masked_invalid_rows,
            "masked_zero_vol_rows": masked_zero_vol_rows,
        }
    bars = (
        sub.with_columns(
            ((pl.col(ts_col) - timedelta(seconds=1)).dt.truncate("1h") + timedelta(hours=1)).alias(
                "bar_ts"
            )
        )
        .group_by("bar_ts", maintain_order=True)
        .agg(pl.col(close_col).last().alias("close"))
        .sort("bar_ts")
        .filter(pl.col("bar_ts") <= decision_ts)
        .with_columns(
            pl.col("bar_ts").diff().dt.total_seconds().alias("_bar_dt_s"),
        )
        .with_columns(
            pl.when(pl.col("_bar_dt_s") == 3600)
            .then((pl.col("close") / pl.col("close").shift(1)).log())
            .otherwise(None)
            .alias("ret")
        )
    )
    masked_gap_1h_returns = int(
        bars.filter(pl.col("_bar_dt_s").is_not_null() & (pl.col("_bar_dt_s") != 3600)).height
    )
    rets = bars["ret"].drop_nulls()
    if rets.len() < min_samples:
        return None, {
            "reason": "insufficient_1h_returns",
            "rows": int(rets.len()),
            "masked_invalid_rows": masked_invalid_rows,
            "masked_zero_vol_rows": masked_zero_vol_rows,
            "masked_gap_1h_returns": masked_gap_1h_returns,
        }
    sigma = float(rets.std(ddof=1)) * (24.0**0.5)
    return max(sigma, 1e-8), {
        "bars": bars.height,
        "returns": int(rets.len()),
        "masked_invalid_rows": masked_invalid_rows,
        "masked_zero_vol_rows": masked_zero_vol_rows,
        "masked_gap_1h_returns": masked_gap_1h_returns,
    }


def build_anchor_frame(
    spot_1m: pl.DataFrame,
    index_1h: pl.DataFrame | None,
    delivery: pl.DataFrame,
    lookback_hours: int = 336,
    min_samples: int = 168,
    ts_col: str = "available_ts_utc",
    open_col: str = "open_time_utc",
    close_col: str = "close",
    index_price_col: str = "index_price",
    delivery_ts_col: str = "delivery_ts_utc",
    delivery_price_col: str = "delivery_price",
) -> pl.DataFrame:
    """Build one causal anchor row per delivery cycle (T_d 08:00)."""
    required_spot = {ts_col, close_col}
    if not required_spot.issubset(set(spot_1m.columns)):
        raise AnchorContractError("spot frame missing required columns.")
    if delivery_ts_col not in delivery.columns:
        raise AnchorContractError("delivery frame missing delivery timestamp.")
    spot = spot_1m.sort(ts_col)
    rows: list[dict[str, Any]] = []
    for d in delivery.sort(delivery_ts_col).iter_rows(named=True):
        td = _utc(d[delivery_ts_col])
        t0 = td - timedelta(hours=24)
        cycle_id = td.date().isoformat()
        idx_row = None
        if (
            index_1h is not None
            and ts_col in index_1h.columns
            and index_price_col in index_1h.columns
        ):
            idx_row = _one_exact(index_1h, ts_col, t0)
        spot_0800 = _one_exact(spot, ts_col, t0)
        if spot_0800 is not None and open_col in spot.columns:
            if spot_0800[open_col] != t0 - timedelta(seconds=60):
                spot_0800 = None
        spot_0801 = _one_exact(spot, ts_col, t0 + timedelta(seconds=60))
        if spot_0801 is not None and open_col in spot.columns:
            if spot_0801[open_col] != t0:
                spot_0801 = None
        s0 = None
        source = "UNKNOWN"
        available_ts = None
        is_proxy = None
        quality = "UNKNOWN"
        if idx_row is not None:
            s0 = float(idx_row[index_price_col])
            source = "deribit_index_0800"
            available_ts = idx_row[ts_col]
            is_proxy = False
            quality = "official_index_exact"
        elif spot_0800 is not None:
            s0 = float(spot_0800[close_col])
            source = "spot_0800_close_proxy"
            available_ts = spot_0800[ts_col]
            is_proxy = True
            quality = "spot_0800_proxy"
        sigma, sigma_meta = compute_sigma_14d(
            spot,
            t0,
            lookback_hours=lookback_hours,
            min_samples=min_samples,
            ts_col=ts_col,
            close_col=close_col,
        )
        if s0 is None or sigma is None:
            quality = "UNKNOWN"
        if idx_row is not None:
            availability_assumption = (
                "index_timestamp_assumed_available_at_t0_publish_lag_UNVERIFIED"
            )
            publication_lag_status = "UNVERIFIED"
        elif spot_0800 is not None:
            availability_assumption = "bar_close_assumed_available_at_t0_publish_lag_UNVERIFIED"
            publication_lag_status = "UNVERIFIED"
        else:
            availability_assumption = "UNKNOWN"
            publication_lag_status = "UNKNOWN"
        primary_anchor = bool(s0 is not None and sigma is not None)
        rows.append(
            {
                "cycle_id": cycle_id,
                "delivery_ts_utc": td,
                "decision_ts_utc": t0,
                "event_ts_utc": t0,
                "available_ts_utc": available_ts,
                "S0": s0,
                "anchor_source": source,
                "is_proxy": is_proxy,
                "quality": quality,
                "availability_assumption": availability_assumption,
                "publication_lag_status": publication_lag_status,
                "primary_anchor": primary_anchor,
                "sensitivity_policy": "08:01_excluded_from_primary_matrix",
                "sigma_14d": sigma,
                "vol_window_id": f"rv14d_{lookback_hours}h_min{min_samples}",
                "spot_0800_close": None if spot_0800 is None else float(spot_0800[close_col]),
                "spot_0801_close": None if spot_0801 is None else float(spot_0801[close_col]),
                "deribit_index_0800": None if idx_row is None else float(idx_row[index_price_col]),
                "delivery_price": None if delivery_price_col not in d else d[delivery_price_col],
                "sigma_meta": str(sigma_meta),
            }
        )
    if not rows:
        raise AnchorContractError("no delivery rows")
    return pl.DataFrame(rows)


def build_boundaries(
    anchors: pl.DataFrame,
    k_values: tuple[float, ...] = (1.0, 1.5, 2.0),
    directions: tuple[int, ...] = (1, -1),
) -> pl.DataFrame:
    """Expand anchors into fixed boundaries B=S0*exp(s*k*sigma)."""
    required = (
        {"cycle_id", "S0", "sigma_14d", "direction_s"}
        if "direction_s" in anchors.columns
        else {"cycle_id", "S0", "sigma_14d"}
    )
    if not required.issubset(set(anchors.columns)):
        raise AnchorContractError("anchor frame missing S0/sigma/cycle_id.")
    rows: list[dict[str, Any]] = []
    for a in anchors.iter_rows(named=True):
        if a["S0"] is None or a["sigma_14d"] is None:
            continue
        for s in directions:
            for k in k_values:
                b = float(a["S0"]) * pow(2.718281828459045, s * float(k) * float(a["sigma_14d"]))
                rows.append(
                    {
                        "cycle_id": a["cycle_id"],
                        "direction_s": s,
                        "k": float(k),
                        "S0": float(a["S0"]),
                        "sigma_14d": float(a["sigma_14d"]),
                        "boundary": b,
                        "anchor_source": a.get("anchor_source"),
                        "is_proxy": a.get("is_proxy"),
                        "quality": a.get("quality"),
                        "decision_ts_utc": a.get("decision_ts_utc"),
                    }
                )
    if not rows:
        raise AnchorContractError("no valid boundaries")
    return pl.DataFrame(rows)


PRIMARY_ANCHOR_COLUMNS: tuple[str, ...] = (
    "cycle_id",
    "delivery_ts_utc",
    "decision_ts_utc",
    "S0",
    "anchor_source",
    "is_proxy",
    "quality",
    "availability_assumption",
    "publication_lag_status",
    "primary_anchor",
    "sigma_14d",
    "vol_window_id",
)

SENSITIVITY_ANCHOR_COLUMNS: frozenset[str] = frozenset(
    {
        "spot_0801_close",
        "delivery_price",
        "y_deliv_safe",
        "y_term_safe",
        "fwd_ret_1h",
        "fwd_ret_4h",
        "fwd_ret_24h",
    }
)


def assert_primary_anchor_columns(columns: list[str] | tuple[str, ...]) -> None:
    leaked = set(columns) & SENSITIVITY_ANCHOR_COLUMNS
    if leaked:
        raise AnchorContractError(
            f"sensitivity/future columns in primary anchor matrix: {sorted(leaked)}"
        )


def select_primary_anchor_features(anchors: pl.DataFrame) -> pl.DataFrame:
    missing = [c for c in PRIMARY_ANCHOR_COLUMNS if c not in anchors.columns]
    if missing:
        raise AnchorContractError(f"anchor frame missing primary columns: {missing}")
    out = anchors.select(list(PRIMARY_ANCHOR_COLUMNS))
    assert_primary_anchor_columns(out.columns)
    return out
