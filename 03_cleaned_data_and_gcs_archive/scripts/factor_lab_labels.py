"""OHLC partial-identification labels for fixed boundaries (T2-C corrected).

Three representations are reported separately:
- close-only bar state (a discrete sampling definition);
- wick-touch bar evidence (a high/low beyond the boundary proves a touch);
- interval/partial identification: cumulative outside-time bounds, current
  continuous-residence bounds, event existence, first-touch/first-reentry
  intervals, and unbounded recurrence unless a discrete bar-event definition
  is explicitly requested.

A high above an upper boundary proves a touch occurred in that minute, but not
the exact order or duration within the minute.  One OHLC bar can contain any
number of crossings, so no finite upper bound on true recurrence exists without
additional sampling or a minimum-residence assumption.  Missing bars are
UNKNOWN, never "safe".
"""

from __future__ import annotations

import math
from typing import Any

import polars as pl


class LabelContractError(ValueError):
    """Raised when label inputs or semantics are invalid."""


def _check_columns(df: pl.DataFrame, cols: set[str]) -> None:
    missing = cols - set(df.columns)
    if missing:
        raise LabelContractError(f"missing columns: {sorted(missing)}")


def _touch(h: float, low: float, b: float, side: int, eps: float) -> bool:
    return (h >= b + eps) if side > 0 else (low <= b - eps)


def _close_out(c: float, b: float, side: int, eps: float) -> bool:
    return (c >= b + eps) if side > 0 else (c <= b - eps)


def _fully_inside(h: float, low: float, b: float, side: int, eps: float) -> bool:
    return (h < b - eps) if side > 0 else (low > b + eps)


def _reentry(h: float, low: float, b: float, side: int, eps: float) -> bool:
    # At least part of the minute is back inside; order may be ambiguous.
    return (low < b - eps) if side > 0 else (h > b + eps)


def _bar_outside_seconds(
    h: float, low: float, b: float, side: int, eps: float, bar_s: int
) -> tuple[int, int, bool]:
    """Conservative (lower, upper, fully_out) outside seconds for one bar."""
    if side > 0:
        if low >= b + eps:
            return bar_s, bar_s, True
        if h >= b + eps:
            return 0, bar_s, False
        return 0, 0, False
    if h <= b - eps:
        return bar_s, bar_s, True
    if low <= b - eps:
        return 0, bar_s, False
    return 0, 0, False


def label_variants(
    df: pl.DataFrame,
    boundary: float,
    side: int,
    epsilon: float = 0.0,
    ts_col: str = "available_ts_utc",
    bar_seconds: int = 60,
    mask_zero_volume: bool = True,
) -> dict[str, Any]:
    """Return close/wick/interval labels and explicit identifiability bounds."""
    _check_columns(df, {"open", "high", "low", "close"})
    if side not in (-1, 1):
        raise LabelContractError("side must be +1 or -1.")
    if epsilon < 0:
        raise LabelContractError("epsilon must be non-negative.")
    if bar_seconds <= 0:
        raise LabelContractError("bar_seconds must be positive.")
    n = df.height
    ts = df[ts_col].to_list() if ts_col in df.columns else [None] * n
    highs = df["high"].to_list()
    lows = df["low"].to_list()
    closes = df["close"].to_list()
    vols = df["volume"].to_list() if (mask_zero_volume and "volume" in df.columns) else None
    gap_count = 0
    if ts_col in df.columns and n > 1 and any(x is not None for x in ts):
        for i in range(1, n):
            prev_t, cur_t = ts[i - 1], ts[i]
            if prev_t is None or cur_t is None:
                gap_count += 1
            elif hasattr(prev_t, "timestamp") and hasattr(cur_t, "timestamp"):
                if abs((cur_t - prev_t).total_seconds() - bar_seconds) > 1e-6:
                    gap_count += 1
    touch: list[bool] = []
    close_out: list[bool] = []
    inside: list[bool] = []
    reentry: list[bool] = []
    fully_out_bar: list[bool] = []
    lower_s: list[int] = []
    upper_s: list[int] = []
    zero_volume_bars = 0
    unknown = n == 0 or gap_count > 0
    for idx, (h, low, c) in enumerate(zip(highs, lows, closes)):
        vol_bad = False
        if vols is not None:
            v = vols[idx]
            if v is None or math.isnan(float(v)) or float(v) <= 0.0:
                vol_bad = True
                zero_volume_bars += 1
        if (
            vol_bad
            or h is None
            or low is None
            or c is None
            or any(math.isnan(float(x)) for x in (h, low, c))
        ):
            unknown = True
            touch.append(False)
            close_out.append(False)
            inside.append(False)
            reentry.append(False)
            fully_out_bar.append(False)
            lower_s.append(0)
            upper_s.append(0)
            continue
        h, low, c = float(h), float(low), float(c)
        touch.append(_touch(h, low, boundary, side, epsilon))
        close_out.append(_close_out(c, boundary, side, epsilon))
        inside.append(_fully_inside(h, low, boundary, side, epsilon))
        reentry.append(_reentry(h, low, boundary, side, epsilon))
        lo_s, up_s, full = _bar_outside_seconds(h, low, boundary, side, epsilon, bar_seconds)
        lower_s.append(lo_s)
        upper_s.append(up_s)
        fully_out_bar.append(full)

    first_touch = next((i for i, v in enumerate(touch) if v), None)
    first_close = next((i for i, v in enumerate(close_out) if v), None)
    first_reentry_earliest = None
    if first_touch is not None:
        first_reentry_earliest = next((i for i in range(first_touch, n) if reentry[i]), None)
    first_reentry_latest = None
    if first_touch is not None:
        first_reentry_latest = next((i for i in range(first_touch, n) if inside[i]), None)
    any_reentry = bool(first_reentry_earliest is not None)

    def _groups(flags: list[bool]) -> int:
        return sum(1 for i, v in enumerate(flags) if v and (i == 0 or not flags[i - 1]))

    touch_groups = _groups(touch)
    close_groups = _groups(close_out)
    order_ambiguous = any(touch[i] and reentry[i] for i in range(n)) or (
        first_touch is not None and first_reentry_earliest == first_touch
    )

    if unknown:
        cumulative_lower = None
        cumulative_upper = None
        current_lower = None
        current_upper = None
        close_run = None
        episodes_lower = None
        episodes_upper = None
        episode_bar_groups = None
    else:
        cumulative_lower = int(sum(lower_s))
        cumulative_upper = int(sum(upper_s))
        current_lower = 0
        current_upper = 0
        close_run = 0
        full_after = 0
        crossing_seen = False
        for i in range(n - 1, -1, -1):
            if not close_out[i]:
                break
            close_run += 1
            if fully_out_bar[i]:
                full_after += 1
                current_upper += bar_seconds
            else:
                crossing_seen = True
                current_upper += bar_seconds
                break
        if crossing_seen:
            current_lower = full_after * bar_seconds
            current_upper = (full_after + 1) * bar_seconds
        else:
            current_lower = max(0, full_after - 1) * bar_seconds
            current_upper = full_after * bar_seconds
        episodes_lower = int(touch_groups)  # at least one episode per touch group
        episodes_upper = None  # unbounded without intra-bar sampling / min-residence
        episode_bar_groups = int(touch_groups)

    return {
        "n": n,
        "side": side,
        "boundary": float(boundary),
        "epsilon": float(epsilon),
        "bar_seconds": int(bar_seconds),
        "first_touch_idx": first_touch,
        "first_touch_ts": None if first_touch is None else ts[first_touch],
        "first_close_breach_idx": first_close,
        "first_reentry_earliest_idx": first_reentry_earliest,
        "first_reentry_latest_idx": first_reentry_latest,
        "first_reentry_known": first_reentry_latest is not None,
        "any_reentry": any_reentry,
        "event_exists": first_touch is not None,
        "touch_bar_count": int(sum(touch)),
        "close_out_bar_count": int(sum(close_out)),
        "fully_out_bar_count": int(sum(fully_out_bar)),
        "cumulative_outside_time_lower_s": cumulative_lower,
        "cumulative_outside_time_upper_s": cumulative_upper,
        "current_residence_lower_s": current_lower,
        "current_residence_upper_s": current_upper,
        "close_run_bars": close_run,
        "close_out_episodes": int(close_groups),
        "episodes_lower": episodes_lower,
        "episodes_upper": episodes_upper,
        "episode_bar_groups": episode_bar_groups,
        "recurrence_bounded": False,
        "recurrence_note": (
            "UNBOUNDED: one OHLC bar may contain multiple crossings; "
            "episode_bar_groups is a discrete-bar event count."
        ),
        "order_ambiguous": bool(order_ambiguous),
        "touch_and_reentry_same_minute": bool(
            first_touch is not None and first_reentry_earliest == first_touch
        ),
        "unknown": bool(unknown),
        "gap_count": int(gap_count),
        "zero_volume_bars": int(zero_volume_bars),
        "end_state": "UNKNOWN" if unknown else ("out" if close_out[-1] else "inside"),
        "time_assumption": (
            f"OHLC bars assumed {bar_seconds}s, no intra-bar order, "
            "no minimum-residence assumption"
        ),
    }


def two_sided_ambiguity(
    df: pl.DataFrame, upper: float, lower: float, epsilon: float = 0.0
) -> dict[str, Any]:
    """Detect minutes where both sides are touched; O-H-L-C order is unknown."""
    _check_columns(df, {"high", "low"})
    both: list[int] = []
    for i, (h, low) in enumerate(zip(df["high"].to_list(), df["low"].to_list())):
        if h is None or low is None:
            continue
        if float(h) >= upper + epsilon and float(low) <= lower - epsilon:
            both.append(i)
    return {"both_side_minutes": both, "order_ambiguous": bool(both), "count": len(both)}


def terminal_and_settlement_labels(
    df: pl.DataFrame,
    delivery_price: float | None,
    boundary: float,
    side: int,
    epsilon: float = 0.0,
    terminal_col: str = "close",
) -> dict[str, Any]:
    """Separate terminal close safety from official settlement safety."""
    _check_columns(df, {terminal_col})
    if df.height == 0:
        raise LabelContractError("empty frame")
    term = df[terminal_col].to_list()[-1]
    if term is None or math.isnan(float(term)):
        terminal_safe = None
    else:
        terminal_safe = int(_close_out(float(term), boundary, side, epsilon) is False)
    if delivery_price is None or math.isnan(float(delivery_price)):
        settlement_safe = None
    else:
        settlement_safe = int(_close_out(float(delivery_price), boundary, side, epsilon) is False)
    return {
        "terminal_safe": terminal_safe,
        "settlement_safe": settlement_safe,
        "terminal_price": term,
        "delivery_price": delivery_price,
    }
