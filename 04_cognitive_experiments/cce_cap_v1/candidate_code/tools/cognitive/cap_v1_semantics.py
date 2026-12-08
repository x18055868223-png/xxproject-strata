"""Deterministic Financial Semantic Conversion for CCE-CAP-V1 (`MRE_FHS_HAR_1H_DOW_V1`).

Zero modifications to the frozen mathematical core (`mre_har_fhs_core.py`, config, and N=1,223 pool).
Provides TWO strictly separated, deterministic layers standardized to `0.1 BTC/leg`:

1. Shared Contract Economic Facts (`build_source_economics`):
   - Reference short bid, protection ask, `prot_pct = long/short`, gross credit, known two-leg entry fee
     (never double-deducted), net credit `c0`, quote age/depth, non-executable disclaimer.
   - Conditional expiry delivery fee rules (`day` exempt 0 vs `week`/`month` per-ITM-leg vs `unknown`).
   - Exact analytical expiry breakeven `S_BE` (where gross payout + conditional ITM delivery fee = `c0`),
     plus exact wing net-loss boundary (Put unbounded `1/S_T` vs Call exact cap, including the exact
     `week`/`month` Call peak outflow at `S_T* = K_l / (1 - 0.0012)`).

2. Minimal Sufficient MRE Expiry Financial Semantics (`evaluate_source_mre_outcomes`):
   - Runs verbatim frozen `mre_har_fhs_core.py` (SHA-256 verified) and maps the exact frozen terminal
     scenario grid `s_t_sim` through contract payout + conditional delivery fee vs `c0`:
     * `p_full_pct`: expiry zero-payout (keep 100% of `c0`)
     * `p_buf_pct`: partial payout still retaining net credit (`0 < outflow <= c0`)
     * `p_loss_pct`: expiry net loss (`outflow > c0`), with `p_full + p_buf + p_loss == 100.0%`
     * `p_wing_pct`: terminal price reaches/crosses protection wing `K_l`
     * `cond_net_loss_ubtc` & `cond_net_loss_x_c0`: E[outflow - c0 | outflow > c0] (`null` if `n_loss==0`)
     * `tail5_net_loss_ubtc`: worst 5% scenario mean net loss (never presented as worst-case cap!)
     * `quality_status` (`VALID` / `LIMITED` / `UNAVAILABLE`, `blocks_player_decision: False`)
   - Intentionally drops raw `(P, D, R)` mental arithmetic, static `c0 - R` EV, and `HAR - ATM IV`
     mispricing prompts (all empirically linked to cognitive crowding / sign-flips / VRP blind spots
     in CCE-MRE-V2).
"""
from __future__ import annotations

import datetime as dt
from decimal import Decimal, ROUND_HALF_UP
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
import threading
from typing import Any, Mapping

from .mre_index_1h_v1 import validate_index_1h_payload

STANDARD_LOT_BTC = 0.1
TAKER_FEE_CAP_BTC_PER_BTC = 0.0003
FEE_CAP_RATIO = 0.125
DELIVERY_FEE_CAP_BTC_PER_BTC = 0.00015
# Unit payoff at which Deribit's 0.125 * unit_payoff hits the 0.00015 BTC/BTC delivery fee cap.
DELIVERY_FEE_CAP_UNIT_PAYOFF = DELIVERY_FEE_CAP_BTC_PER_BTC / FEE_CAP_RATIO  # 0.0012

EXPECTED_CORE_SHA256 = "F446E2FF0CC6F2BB7082DA86DC3F3A01F5A925B8C2D50D8CA88C7846BB40FEE7"
EXPECTED_POOL_BINARY_SHA256 = "34AF34376A00E9D83EF6D98BF848C1FEE8E1FBA101B02969E087564DD0A0FE7B"
EXPECTED_POOL_FILE_SHA256_SET = frozenset({
    "F637E46652FAF1C8CDDE2E71DBA85B2D08A1EA464A0940AB376172E5F1C6FE6E",
    "6949D6B5A9BBAE76ABC45B98A272C3D850DECD870C4E6646558F1898766653B4",
})
EXPECTED_POOL_N = 1223
EXPECTED_CONFIG_SHA256_SET = frozenset({
    "981F1099BD745505BA59DC06660F1D92E4101DDFF7334189D283FD2E4083448B",
    "676E715FB46650C97A8C827494CA0756227DACD08F6B01EB6F58FEBCF105F23B",
})

_DEFAULT_MRE_ASSET_DIR = Path(__file__).resolve().parents[2] / "deploy" / "cognitive" / "cap_v1" / "mre_frozen"

BOARD_INSERT_ANCHOR = "\n\n路径窗为读取前24小时，指数按一分钟采样；"
CLOSING_INSERT_ANCHOR = "\n\n## 若已经持有"

_DOW_ZH = {
    "Mon": "周一", "Tue": "周二", "Wed": "周三", "Thu": "周四",
    "Fri": "周五", "Sat": "周六", "Sun": "周日",
}

_CORE_CACHE: dict[str, Any] = {}
_CORE_CACHE_LOCK = threading.Lock()


def _sha256_upper(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest().upper()


def _ms_to_utc_iso(ms: int) -> str:
    d = dt.datetime.fromtimestamp(ms / 1000.0, tz=dt.timezone.utc)
    if ms % 1000 == 0:
        return d.strftime("%Y-%m-%dT%H:%M:%SZ")
    return d.strftime("%Y-%m-%dT%H:%M:%S.") + f"{ms % 1000:03d}Z"


def _pos_num(v: Any) -> float | None:
    if isinstance(v, (bool, str)) or v is None:
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if (math.isfinite(f) and f > 0.0) else None


def _nonneg_num(v: Any) -> float | None:
    if isinstance(v, (bool, str)) or v is None:
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if (math.isfinite(f) and f >= 0.0) else None


def _case_entry(case: Mapping[str, Any], ref: str) -> Mapping[str, Any]:
    layers = case.get("layers")
    if isinstance(layers, Mapping):
        for bucket in layers.values():
            if isinstance(bucket, list):
                for row in bucket:
                    if isinstance(row, Mapping) and row.get("ref") == ref:
                        return row
    return {}


def _is_future_ts(val: Any, read_ms: int) -> bool:
    if val is None or isinstance(val, bool):
        return False
    if isinstance(val, (int, float)):
        f = float(val)
        return (not math.isfinite(f)) or f > float(read_ms)
    return False


def _round_half_up(val: float, q: str) -> Decimal:
    d = Decimal(str(round(val, 10))).quantize(Decimal(q), rounding=ROUND_HALF_UP)
    return Decimal("0") if d == 0 else d


def _fmt_u_num(val_u: float) -> str:
    d = _round_half_up(val_u, "0.001").normalize()
    if d == 0:
        return "0"
    sign = "-" if d < 0 else ""
    ad = abs(d)
    if ad == ad.to_integral_value():
        return f"{sign}{int(ad):,}"
    int_p, frac_p = format(ad, "f").split(".", 1)
    return f"{sign}{int(int_p):,}.{frac_p}"


def _fmt_u(val_u: float) -> str:
    return f"{_fmt_u_num(val_u)} μBTC"


def _fmt_u_int(val_u: float) -> str:
    d = _round_half_up(val_u, "1")
    return f"{int(d):,} μBTC"


def _fmt_pct1(val_pct: float) -> str:
    d = _round_half_up(val_pct, "0.1")
    return f"{format(d, 'f')}%"


def _fmt_ratio2(val: float) -> str:
    d = _round_half_up(val, "0.01")
    return f"{format(d, 'f')}×"


def _fmt_ratio1(val: float) -> str:
    d = _round_half_up(val, "0.1")
    return f"{format(d, 'f')}×"


def _fmt_btc6_from_ubtc(val_u: float) -> str:
    d = (Decimal(str(round(val_u, 6))) / Decimal("1000000")).quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)
    if d == 0:
        return "0.000000 BTC"
    return f"{format(d, 'f')} BTC"


def _fmt_k(val: float | None) -> str:
    if val is None or not math.isfinite(val):
        return "UNKNOWN"
    return f"{int(round(val)):,}" if abs(val - round(val)) < 1e-6 else f"{val:,.1f}"


def _fmt_usd0(val: float | None) -> str:
    if val is None or not math.isfinite(val):
        return "UNKNOWN"
    return f"{int(_round_half_up(val, '1')):,}"


def _round_triad_pct1(
    p1: float, p2: float, p3: float, *, nonzero_flags: tuple[bool, bool, bool] = (False, False, False)
) -> tuple[float, float, float]:
    """Largest-remainder rounding to 0.1% summing strictly to 100.0%, flooring non-zero buckets at 0.1%."""
    raw = [max(0.0, x * 1000.0) for x in (p1, p2, p3)]  # units of 0.1%
    floors = [int(math.floor(x)) for x in raw]
    rem = 1000 - sum(floors)
    order = sorted(range(3), key=lambda i: (raw[i] - floors[i], raw[i]), reverse=True)
    for k in range(max(0, rem)):
        floors[order[k % 3]] += 1
    if rem < 0:
        order_rev = sorted(range(3), key=lambda i: (raw[i] - floors[i], -floors[i]))
        for k in range(-rem):
            idx = order_rev[k % 3]
            if floors[idx] > 0:
                floors[idx] -= 1
    for i, nz in enumerate(nonzero_flags):
        if nz and floors[i] == 0:
            donor = max(range(3), key=lambda j: (floors[j] if j != i else -1))
            if floors[donor] > 1:
                floors[i] += 1
                floors[donor] -= 1
    return tuple(f / 10.0 for f in floors)  # type: ignore[return-value]


def _rulebook_entry_fee_per_leg_btc(unit_price_btc: float, qty_btc: float) -> float:
    return min(TAKER_FEE_CAP_BTC_PER_BTC, FEE_CAP_RATIO * unit_price_btc) * qty_btc


def spread_gross_payout_btc_scalar(side: str, ks: float, kl: float, st: float, qty_btc: float = STANDARD_LOT_BTC) -> float:
    if st <= 0.0 or not math.isfinite(st):
        raise ValueError("settlement price must be positive finite")
    if side == "put":
        if not (0.0 < kl < ks):
            raise ValueError("put requires 0 < long_strike < short_strike")
        pay = min(ks - kl, max(0.0, ks - st))
    elif side == "call":
        if not (0.0 < ks < kl):
            raise ValueError("call requires 0 < short_strike < long_strike")
        pay = min(kl - ks, max(0.0, st - ks))
    else:
        raise ValueError(f"invalid side: {side!r}")
    return qty_btc * pay / st


def conditional_delivery_fee_btc_scalar(
    side: str,
    ks: float,
    kl: float,
    st: float,
    settlement_period: str | None,
    qty_btc: float = STANDARD_LOT_BTC,
) -> float:
    """Exact Deribit conditional ITM expiry delivery fee across short + long legs (RULEBOOK §2)."""
    if settlement_period not in ("week", "month"):
        return 0.0
    if side == "put":
        us = max(0.0, ks - st) / st
        ul = max(0.0, kl - st) / st
    elif side == "call":
        us = max(0.0, st - ks) / st
        ul = max(0.0, st - kl) / st
    else:
        raise ValueError(f"invalid side: {side!r}")
    fs = min(DELIVERY_FEE_CAP_BTC_PER_BTC, FEE_CAP_RATIO * us) * qty_btc if us > 0.0 else 0.0
    fl = min(DELIVERY_FEE_CAP_BTC_PER_BTC, FEE_CAP_RATIO * ul) * qty_btc if ul > 0.0 else 0.0
    return fs + fl


def total_expiry_outflow_btc_scalar(
    side: str,
    ks: float,
    kl: float,
    st: float,
    settlement_period: str | None,
    qty_btc: float = STANDARD_LOT_BTC,
) -> float:
    return spread_gross_payout_btc_scalar(side, ks, kl, st, qty_btc) + conditional_delivery_fee_btc_scalar(
        side, ks, kl, st, settlement_period, qty_btc
    )


def call_exact_max_outflow_btc(
    ks: float,
    kl: float,
    settlement_period: str | None,
    qty_btc: float = STANDARD_LOT_BTC,
) -> tuple[float, float]:
    """Return `(max_outflow_btc, peak_settlement_usd)` for a Call vertical credit spread.

    For `day` (or `unknown`), max payout occurs strictly at `S_T = K_l`.
    For `week`/`month`, Deribit's long-leg ITM delivery fee ramps at slope `+0.125/S_T` above `K_l`
    up to `unit_payoff = 0.0012` (`S_T* = K_l / (1 - 0.0012)`), which exceeds inverse payout decay
    `-W / K_l` for standard $2,000 BTC spreads; we take the exact maximum over `{K_l, S_T*}`.
    """
    out_kl = total_expiry_outflow_btc_scalar("call", ks, kl, kl, settlement_period, qty_btc)
    if settlement_period not in ("week", "month"):
        return out_kl, kl
    st_peak = kl / (1.0 - DELIVERY_FEE_CAP_UNIT_PAYOFF)
    out_peak = total_expiry_outflow_btc_scalar("call", ks, kl, st_peak, settlement_period, qty_btc)
    if out_peak > out_kl:
        return out_peak, st_peak
    return out_kl, kl


def solve_expiry_breakeven_usd(
    side: str,
    ks: float,
    kl: float,
    c0_btc: float | None,
    settlement_period: str | None,
    qty_btc: float = STANDARD_LOT_BTC,
) -> float | None:
    """Solve exact expiry delivery price `S_BE` where `total_expiry_outflow(S_BE) == c0_btc`."""
    if c0_btc is None or not math.isfinite(c0_btc) or c0_btc <= 0.0:
        return None
    if side == "put":
        # Outflow is strictly decreasing in S_T on (0, K_s]; grows unbounded as S_T -> 0+.
        lo = max(1e-3, kl * 0.01)
        while total_expiry_outflow_btc_scalar("put", ks, kl, lo, settlement_period, qty_btc) <= c0_btc:
            lo *= 0.5
            if lo < 1e-6:
                return None
        hi = ks
        for _ in range(90):
            mid = 0.5 * (lo + hi)
            if total_expiry_outflow_btc_scalar("put", ks, kl, mid, settlement_period, qty_btc) > c0_btc:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)
    if side == "call":
        # Outflow is strictly increasing on [K_s, K_l] (and peaks at K_l or S_T* for week/month).
        max_out, peak_st = call_exact_max_outflow_btc(ks, kl, settlement_period, qty_btc)
        if max_out < c0_btc:
            return None
        out_kl = total_expiry_outflow_btc_scalar("call", ks, kl, kl, settlement_period, qty_btc)
        lo = ks
        hi = kl if out_kl >= c0_btc else peak_st
        for _ in range(90):
            mid = 0.5 * (lo + hi)
            if total_expiry_outflow_btc_scalar("call", ks, kl, mid, settlement_period, qty_btc) < c0_btc:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)
    raise ValueError(f"invalid side: {side!r}")


def extract_side_economics(
    case: Mapping[str, Any],
    card: Mapping[str, Any],
    *,
    instruments_by_name: Mapping[str, Mapping[str, Any]],
    lot_btc: float = STANDARD_LOT_BTC,
) -> dict[str, Any]:
    """Extract strict as-of contract economic facts + analytical breakeven & wing boundaries (`0.1 BTC/leg`)."""
    raw_read_ms = card.get("read_at_ms")
    if type(raw_read_ms) is not int or raw_read_ms <= 0:
        raise ValueError("extract_side_economics requires positive int card['read_at_ms']")
    read_ms = raw_read_ms
    side = str(card.get("side") or "").lower()
    l1_vals = _case_entry(case, "L1.contract").get("values") or {}
    l1_econ_row = _case_entry(case, "L1.economics")
    l1_econ = (l1_econ_row.get("values") or {}) if isinstance(l1_econ_row.get("values"), Mapping) else {}
    l2q_row = _case_entry(case, "L2.quote")
    l2f_row = _case_entry(case, "L2.fee")

    short_inst = str(l1_vals.get("short_instrument") or "")
    long_inst = str(l1_vals.get("long_instrument") or "")
    ks = _pos_num(l1_vals.get("short_strike_usd"))
    kl = _pos_num(l1_vals.get("long_strike_usd"))
    q_raw = _pos_num(l1_vals.get("quantity_btc"))
    width = abs(ks - kl) if (ks is not None and kl is not None) else None

    sp_short = (instruments_by_name.get(short_inst) or {}).get("settlement_period")
    sp_long = (instruments_by_name.get(long_inst) or {}).get("settlement_period")
    long_known = long_inst in instruments_by_name
    if sp_short in ("day", "week", "month") and ((not long_known and sp_long is None) or sp_long == sp_short):
        settlement_period: str | None = str(sp_short)
    else:
        settlement_period = None

    if settlement_period == "day":
        delivery_fee_status = "exempt_daily_option"
    elif settlement_period in ("week", "month"):
        delivery_fee_status = "conditional_itm"
    else:
        delivery_fee_status = "unknown"

    kl_gross_u = (lot_btc * width / kl * 1e6) if (width is not None and kl is not None) else None
    call_max_outflow_u: float | None = None
    call_max_outflow_st: float | None = None
    if side == "call" and ks is not None and kl is not None and ks < kl:
        mo_btc, peak_st = call_exact_max_outflow_btc(ks, kl, settlement_period, lot_btc)
        call_max_outflow_u = mo_btc * 1e6
        call_max_outflow_st = peak_st

    out: dict[str, Any] = {
        "side": side,
        "short_instrument": short_inst or None,
        "long_instrument": long_inst or None,
        "short_strike_usd": ks,
        "long_strike_usd": kl,
        "width_usd": width,
        "raw_case_qty_btc": q_raw,
        "lot_btc": lot_btc,
        "settlement_period": settlement_period,
        "delivery_fee_status": delivery_fee_status,
        "kl_gross_payoff_ubtc": kl_gross_u,
        "call_max_outflow_ubtc": call_max_outflow_u,
        "call_max_outflow_st_usd": call_max_outflow_st,
        "put_unbounded_btc": (side == "put"),
        "quote_status": "UNKNOWN",
        "quote_reason": None,
        "short_sale_ubtc": None,
        "long_purchase_ubtc": None,
        "prot_pct": None,
        "gross_credit_ubtc": None,
        "entry_fee_ubtc": None,
        "entry_fee_source": None,
        "net_credit_c0_ubtc": None,
        "breakeven_usd": None,
        "breakeven_offset_from_short_usd": None,
        "call_max_net_loss_ubtc": None,
        "put_kl_net_loss_ubtc": None,
        "quote_age_s": None,
        "quote_kind": None,
        "executable_or_filled": False,
        "depth_short_btc": None,
        "depth_long_btc": None,
        "parity_warning": None,
    }
    if q_raw is None or ks is None or kl is None or width is None:
        out["quote_reason"] = "invalid_l1_contract_fields"
        return out

    l2q_asof = l2q_row.get("asof_ms")
    l2q_vals = l2q_row.get("values") if isinstance(l2q_row.get("values"), Mapping) else {}
    rec_ms = l2q_vals.get("received_ts_ms")
    if _is_future_ts(l2q_asof, read_ms) or _is_future_ts(rec_ms, read_ms):
        out["quote_reason"] = "quote_future_excluded"
        return out

    short_raw = _nonneg_num(l2q_vals.get("short_sale_btc"))
    long_raw = _nonneg_num(l2q_vals.get("long_purchase_btc"))
    credit_raw = _nonneg_num(l2q_vals.get("credit_btc"))
    if short_raw is None or long_raw is None or credit_raw is None:
        out["quote_reason"] = "missing_l2_quote_prices"
        return out
    if abs((short_raw - long_raw) - credit_raw) > 1e-9:
        out["quote_reason"] = "inconsistent_l2_quote_credit"
        return out

    scale = lot_btc / q_raw
    short_btc = short_raw * scale
    long_btc = long_raw * scale
    gross_btc = credit_raw * scale
    prot_pct = (long_raw / short_raw * 100.0) if short_raw > 0.0 else None
    age_s = (
        (float(read_ms) - float(rec_ms)) / 1000.0
        if (isinstance(rec_ms, (int, float)) and not isinstance(rec_ms, bool) and math.isfinite(float(rec_ms)))
        else None
    )
    depth = l2q_vals.get("available_depth_btc") if isinstance(l2q_vals.get("available_depth_btc"), Mapping) else {}

    l2f_asof = l2f_row.get("asof_ms")
    l2f_vals = l2f_row.get("values") if isinstance(l2f_row.get("values"), Mapping) else {}
    l2f_future = _is_future_ts(l2f_asof, read_ms)
    l2f_entry_raw = None if l2f_future else _nonneg_num(l2f_vals.get("entry_fee_btc"))

    if l2f_entry_raw is not None:
        fee_btc = l2f_entry_raw * scale
        fee_source = "L2.fee"
    else:
        sp_unit = short_raw / q_raw
        lp_unit = long_raw / q_raw
        fee_btc = _rulebook_entry_fee_per_leg_btc(sp_unit, lot_btc) + _rulebook_entry_fee_per_leg_btc(lp_unit, lot_btc)
        fee_source = "rulebook_taker_cap_future_excluded" if l2f_future else "rulebook_taker_cap_fallback"

    net_btc = gross_btc - fee_btc
    net_u = net_btc * 1e6

    be_usd = solve_expiry_breakeven_usd(side, ks, kl, net_btc, settlement_period, lot_btc) if net_btc > 0.0 else None
    be_off = abs(ks - be_usd) if be_usd is not None else None

    call_max_net_loss_u = (call_max_outflow_u - net_u) if (call_max_outflow_u is not None) else None
    put_kl_net_loss_u: float | None = None
    if side == "put" and kl is not None:
        put_kl_out_u = total_expiry_outflow_btc_scalar("put", ks, kl, kl, settlement_period, lot_btc) * 1e6
        put_kl_net_loss_u = put_kl_out_u - net_u

    parity_warn: str | None = None
    l1e_asof = l1_econ_row.get("asof_ms")
    if not _is_future_ts(l1e_asof, read_ms):
        l1_net_raw = l1_econ.get("net_credit_after_entry_fee_btc")
        if isinstance(l1_net_raw, (int, float)) and not isinstance(l1_net_raw, bool) and math.isfinite(float(l1_net_raw)):
            if abs(float(l1_net_raw) * scale - net_btc) > 1e-8:
                parity_warn = "l1_economics_net_credit_differs"

    out.update({
        "quote_status": "OK" if l2q_row.get("quality") in (None, "ok") else f"QUALITY_{str(l2q_row.get('quality')).upper()}",
        "short_sale_ubtc": short_btc * 1e6,
        "long_purchase_ubtc": long_btc * 1e6,
        "prot_pct": prot_pct,
        "gross_credit_ubtc": gross_btc * 1e6,
        "entry_fee_ubtc": fee_btc * 1e6,
        "entry_fee_source": fee_source,
        "net_credit_c0_ubtc": net_u,
        "breakeven_usd": be_usd,
        "breakeven_offset_from_short_usd": be_off,
        "call_max_net_loss_ubtc": call_max_net_loss_u,
        "put_kl_net_loss_ubtc": put_kl_net_loss_u,
        "quote_age_s": round(age_s, 1) if age_s is not None else None,
        "quote_kind": str(l2q_vals.get("kind") or "sequential_leg_book_estimate"),
        "executable_or_filled": bool(l2q_vals.get("executable_or_filled", False)),
        "depth_short_btc": _nonneg_num(depth.get("short")),
        "depth_long_btc": _nonneg_num(depth.get("long")),
        "parity_warning": parity_warn,
    })
    return out


def build_source_economics(source: Mapping[str, Any], *, lot_btc: float = STANDARD_LOT_BTC) -> dict[str, dict[str, Any]]:
    inst_map = {
        str(r.get("instrument_name")): r
        for r in (source.get("instruments") or [])
        if isinstance(r, Mapping) and r.get("instrument_name")
    }
    res: dict[str, dict[str, Any]] = {}
    for case, card in zip(source.get("cases") or (), source.get("cards") or ()):
        side = str(card["side"]).lower()
        res[side] = extract_side_economics(case, card, instruments_by_name=inst_map, lot_btc=lot_btc)
    return res


def _load_frozen_core(asset_dir: Path = _DEFAULT_MRE_ASSET_DIR) -> tuple[Any | None, dict[str, Any] | None, dict[str, Any] | None, str | None]:
    key = str(asset_dir.resolve())
    with _CORE_CACHE_LOCK:
        cached = _CORE_CACHE.get(key)
        if cached is not None:
            return cached
        core_path = asset_dir / "mre_har_fhs_core.py"
        cfg_path = asset_dir / "frozen_mre_har1h_config.json"
        pool_path = asset_dir / "frozen_mre_har1h_pool_ext1223.json"
        for p, tag in ((core_path, "core"), (cfg_path, "config"), (pool_path, "pool")):
            if not p.is_file():
                return None, None, None, f"missing_frozen_{tag}_file"
        core_sha = _sha256_upper(core_path.read_bytes())
        if core_sha != EXPECTED_CORE_SHA256:
            return None, None, None, f"frozen_core_sha256_mismatch:{core_sha[:12]}"

        mod_name = f"_frozen_mre_har_fhs_core_capv1_{hashlib.sha256(key.encode('utf-8')).hexdigest()[:12]}"
        try:
            spec = importlib.util.spec_from_file_location(mod_name, str(core_path))
            if spec is None or spec.loader is None:
                return None, None, None, "frozen_core_spec_load_failed"
            mod = importlib.util.module_from_spec(spec)
            sys.modules[mod_name] = mod
            spec.loader.exec_module(mod)
        except ImportError as exc:
            sys.modules.pop(mod_name, None)
            return None, None, None, f"frozen_core_missing_dependency:{exc.name or exc}"
        except Exception as exc:
            sys.modules.pop(mod_name, None)
            return None, None, None, f"frozen_core_import_error:{type(exc).__name__}"

        try:
            cfg_bytes = cfg_path.read_bytes()
            cfg = json.loads(cfg_bytes.decode("utf-8"))
            if cfg.get("contract_version") != "mre_fhs_har_1h_dow@1.0.0":
                return None, None, None, "frozen_config_version_mismatch"
            if _sha256_upper(cfg_bytes) not in EXPECTED_CONFIG_SHA256_SET and _sha256_upper(
                cfg_bytes.replace(b"\r\n", b"\n")
            ) not in EXPECTED_CONFIG_SHA256_SET:
                return None, None, None, "frozen_config_sha256_mismatch"

            pool_bytes = pool_path.read_bytes()
            if _sha256_upper(pool_bytes) not in EXPECTED_POOL_FILE_SHA256_SET and _sha256_upper(
                pool_bytes.replace(b"\r\n", b"\n")
            ) not in EXPECTED_POOL_FILE_SHA256_SET:
                return None, None, None, "frozen_pool_file_sha256_mismatch"
            pool_doc = json.loads(pool_bytes.decode("utf-8"))
            z_list = pool_doc.get("z_residuals")
            if not isinstance(z_list, list) or len(z_list) != EXPECTED_POOL_N:
                return None, None, None, "frozen_pool_size_mismatch"
            if mod.compute_pool_sha256(z_list) != EXPECTED_POOL_BINARY_SHA256:
                return None, None, None, "frozen_pool_binary_sha256_mismatch"
        except Exception as exc:
            return None, None, None, f"frozen_asset_parse_error:{type(exc).__name__}"

        res = (mod, cfg, pool_doc, None)
        _CORE_CACHE[key] = res
        return res


def _resolve_eligible_anchor_index(
    raw_index_usd: float,
    *,
    index_path: Any,
    expiry_ms: int,
    read_ms: int,
) -> tuple[float, bool, int | None]:
    if index_path is None:
        return raw_index_usd, False, None
    try:
        from .. import astra_player_input_v1 as player_input
    except ImportError:
        import astra_player_input_v1 as player_input
    audit = player_input.chart_points_audit(index_path, expiry_ms, read_ms)
    excluded = audit.get("excluded_boundary") or []
    latest = audit.get("latest_eligible")
    if excluded and latest is not None and any(abs(float(p) - raw_index_usd) <= 1e-6 for _, p in excluded):
        return float(latest[1]), True, int(latest[0])
    return raw_index_usd, False, (int(latest[0]) if latest is not None else None)


def _translate_limited_reason(code: str) -> str:
    if code.startswith("acute_vol_regime_shift_har_ratio:"):
        return f"日内波动急剧切换 rv_1d/har_fc={code.split(':', 1)[1]}"
    if code.startswith("extreme_post_spike_overshoot_zone_rv_ratio:"):
        return f"极端骤升后过冲区 rv_1d/rv_14d={code.split(':', 1)[1]}（赔付可能偏高）"
    if code.startswith("late_deal_grace_horizon_h:"):
        return f"发牌宽限期缩短，剩余 {code.split(':', 1)[1]}h < 15.70h"
    if code.startswith("scale_near_support_edge:"):
        return f"条件尺度接近历史支撑边界 {code.split(':', 1)[1]}"
    if code == "put_not_strictly_otm":
        return "Put 短腿非严格虚值"
    if code == "call_not_strictly_otm":
        return "Call 短腿非严格虚值"
    if code.endswith("_zero_historical_payout_scenarios_nonzero_tail_risk"):
        s = "Put" if code.startswith("put_") else "Call"
        return f"{s} 残差池零赔付样本（≠零尾险）"
    if "_low_payout_support:" in code:
        s = "Put" if code.startswith("put_") else "Call"
        return f"{s} 赔付样本偏少 {code.split(':', 1)[1]}"
    if "_high_top1_share:" in code:
        s = "Put" if code.startswith("put_") else "Call"
        return f"{s} 单一样本占比过高 top1={code.split(':', 1)[1]}"
    if "_high_top3_share:" in code:
        s = "Put" if code.startswith("put_") else "Call"
        return f"{s} 前三样本占比过高 top3={code.split(':', 1)[1]}"
    return code


def _translate_unavail_reason(code: str) -> str:
    if code.startswith("single_side_candidate_only:"):
        return f"单侧发牌仅 {code.split(':', 1)[1].title()} 侧（严禁伪造对侧合约）"
    if code.startswith("unsupported_horizon_h:"):
        return f"剩余期限超出 [15.00, 16.05]h（实测 {code.split(':', 1)[1]}h）"
    if code.startswith("unsupported_expiry_clock:"):
        return f"非 08:00:00Z 官方到期时钟 {code.split(':', 1)[1]}"
    if code == "missing_or_invalid_mre_input_1h":
        return "未提供 28 日纯 Deribit btc_usd 1h 闭合指数序列"
    if code == "causal_future_leak_in_pool":
        return "残差池截止时钟晚于当期读牌时钟，严格因果拒收"
    if code == "research_14d_purge_violated":
        return "历史回放违反 14 日前向 purge 间隔"
    if code == "research_override_disabled_in_production":
        return "生产模式已禁用研究期参数覆盖"
    return code


def _unavail_mre_outcomes(reasons: list[str], *, as_of_utc: str | None = None, expiry_utc: str | None = None) -> dict[str, Any]:
    return {
        "contract_version": "mre_fhs_har_1h_dow@1.0.0",
        "semantic_version": "cce_cap_v1_expiry_outcomes@1.0",
        "quality_status": "UNAVAILABLE",
        "blocks_player_decision": False,
        "as_of_utc": as_of_utc,
        "expiry_utc": expiry_utc,
        "unavailable_reasons": list(reasons),
        "unavailable_reasons_zh": [_translate_unavail_reason(str(r)) for r in reasons],
        "limited_reasons": [],
        "limited_reasons_zh": [],
        "sides": {},
        "audit": {"causality_mode": None, "core_sha256": EXPECTED_CORE_SHA256},
    }


def evaluate_source_mre_outcomes(
    source: Mapping[str, Any],
    side_econs: Mapping[str, Mapping[str, Any]],
    context: Mapping[str, Any] | None = None,
    *,
    asset_dir: Path = _DEFAULT_MRE_ASSET_DIR,
    allow_research_override: bool = False,
) -> dict[str, Any]:
    """Evaluate frozen MRE core and map exact terminal scenarios into contract-expiry financial outcomes."""
    as_of_iso: str | None = None
    expiry_iso: str | None = None
    try:
        if not isinstance(source, Mapping):
            return _unavail_mre_outcomes(["invalid_source_mapping"])
        ctx = context if isinstance(context, Mapping) else {}
        cases = source.get("cases") or []
        cards = source.get("cards") or []
        by_side: dict[str, tuple[Mapping[str, Any], Mapping[str, Any]]] = {
            str(cd.get("side") or "").lower(): (cs, cd)
            for cs, cd in zip(cases, cards)
            if isinstance(cs, Mapping) and isinstance(cd, Mapping) and str(cd.get("side") or "").lower() in ("put", "call")
        }
        if len(by_side) == 1:
            only = next(iter(by_side))
            cd = by_side[only][1]
            r_ms, e_ms = cd.get("read_at_ms"), cd.get("expiry_ms")
            return _unavail_mre_outcomes(
                [f"single_side_candidate_only:{only}"],
                as_of_utc=_ms_to_utc_iso(int(r_ms)) if type(r_ms) is int and r_ms > 0 else None,
                expiry_utc=_ms_to_utc_iso(int(e_ms)) if type(e_ms) is int and e_ms > 0 else None,
            )
        if len(by_side) != 2:
            return _unavail_mre_outcomes(["invalid_or_missing_two_side_candidates"])

        put_cs, put_cd = by_side["put"]
        call_cs, call_cd = by_side["call"]
        p_exp, c_exp = put_cd.get("expiry_ms"), call_cd.get("expiry_ms")
        p_read, c_read = put_cd.get("read_at_ms"), call_cd.get("read_at_ms")
        if any(type(v) is not int or v <= 0 for v in (p_exp, c_exp, p_read, c_read)) or p_exp != c_exp:
            return _unavail_mre_outcomes(["invalid_or_mismatched_card_timestamps"])

        if p_read <= c_read:
            cutoff_ms, raw_anchor_px, anchor_side = p_read, float(put_cd["index_usd"]), "put"
        else:
            cutoff_ms, raw_anchor_px, anchor_side = c_read, float(call_cd["index_usd"]), "call"
        if not math.isfinite(raw_anchor_px) or raw_anchor_px <= 0.0:
            return _unavail_mre_outcomes(["invalid_anchor_index_usd"])

        as_of_iso = _ms_to_utc_iso(cutoff_ms)
        expiry_iso = _ms_to_utc_iso(p_exp)
        anchor_px, boundary_replaced, eligible_ts_ms = _resolve_eligible_anchor_index(
            raw_anchor_px, index_path=source.get("index_path"), expiry_ms=p_exp, read_ms=cutoff_ms
        )

        core, cfg, pool_doc, load_err = _load_frozen_core(asset_dir)
        if load_err is not None or core is None or cfg is None or pool_doc is None:
            return _unavail_mre_outcomes([load_err or "frozen_core_load_failed"], as_of_utc=as_of_iso, expiry_utc=expiry_iso)

        override = ctx.get("mre_override_params_pool")
        if override is not None:
            if not allow_research_override:
                return _unavail_mre_outcomes(["research_override_disabled_in_production"], as_of_utc=as_of_iso, expiry_utc=expiry_iso)
            if not isinstance(override, Mapping) or override.get("causality_mode") != "RESEARCH_14D_PURGE":
                return _unavail_mre_outcomes(["override_requires_research_14d_purge"], as_of_utc=as_of_iso, expiry_utc=expiry_iso)
            rv_info = validate_index_1h_payload(source.get("mre_input_1h"), cutoff_ms=cutoff_ms)
            if not rv_info.get("ok"):
                return _unavail_mre_outcomes([str(rv_info.get("reason") or "invalid_1h_rvs")], as_of_utc=as_of_iso, expiry_utc=expiry_iso)
            raw_params = override.get("params")
            pd_ov = override.get("pool")
            if not isinstance(raw_params, Mapping) or not isinstance(pd_ov, Mapping):
                return _unavail_mre_outcomes(["invalid_override_params_or_pool"], as_of_utc=as_of_iso, expiry_utc=expiry_iso)
            params = core.HarDow1hParams(**raw_params)
            z_tuple = tuple(float(x) for x in pd_ov["z_residuals"])
            pool = core.CompatibleResidualPool(
                pool_id=str(pd_ov["pool_id"]),
                pool_version=str(pd_ov["pool_version"]),
                causality_mode="RESEARCH_14D_PURGE",
                pool_cutoff_utc=str(pd_ov["pool_cutoff_utc"]),
                pool_max_label_available_utc=str(pd_ov["pool_max_label_available_utc"]),
                pool_sha256=str(pd_ov["pool_sha256"]),
                n_samples=int(pd_ov["n_samples"]),
                z_residuals=z_tuple,
                selection_unconditioned=bool(pd_ov.get("selection_unconditioned", True)),
            )
            c_mode = "RESEARCH_14D_PURGE"
        else:
            rv_info = validate_index_1h_payload(source.get("mre_input_1h"), cutoff_ms=cutoff_ms)
            if not rv_info.get("ok"):
                return _unavail_mre_outcomes([str(rv_info.get("reason") or "missing_mre_input_1h")], as_of_utc=as_of_iso, expiry_utc=expiry_iso)
            params = core.HarDow1hParams(**cfg["frozen_params_full1478"])
            z_tuple = tuple(pool_doc["z_residuals"])
            pool = core.CompatibleResidualPool(
                pool_id=pool_doc["pool_id"],
                pool_version=pool_doc["pool_version"],
                causality_mode=pool_doc["causality_mode"],
                pool_cutoff_utc=pool_doc["pool_cutoff_utc"],
                pool_max_label_available_utc=pool_doc["pool_max_label_available_utc"],
                pool_sha256=pool_doc["pool_sha256"],
                n_samples=pool_doc["n_samples"],
                z_residuals=z_tuple,
                selection_unconditioned=bool(pool_doc["selection_unconditioned"]),
            )
            c_mode = "LIVE_ONLINE_ASOF"

        p_l1 = _case_entry(put_cs, "L1.contract").get("values") or {}
        c_l1 = _case_entry(call_cs, "L1.contract").get("values") or {}
        inp = core.MreInput(
            as_of_utc=as_of_iso,
            expiry_utc=expiry_iso,
            index_price_usd=anchor_px,
            rv1h_1d_ann=float(rv_info["rv1h_1d_ann"]),
            rv1h_7d_ann=float(rv_info["rv1h_7d_ann"]),
            rv1h_28d_ann=float(rv_info["rv1h_28d_ann"]),
            rv1h_14d_ann=float(rv_info["rv1h_14d_ann"]) if rv_info.get("rv1h_14d_ann") is not None else None,
            put_candidate=core.SpreadCandidate(float(p_l1["short_strike_usd"]), float(p_l1["long_strike_usd"])),
            call_candidate=core.SpreadCandidate(float(c_l1["short_strike_usd"]), float(c_l1["long_strike_usd"])),
            params=params,
            pool=pool,
            qty_btc=STANDARD_LOT_BTC,
        )
        raw_mre = core.evaluate_mre(inp)
        me = raw_mre["minimal_evidence"]
        ad = raw_mre["audit_diagnostics"]
        status = str(me.get("quality_status") or "UNAVAILABLE")
        if status == "UNAVAILABLE":
            return _unavail_mre_outcomes(ad.get("unavailable_reasons") or ["mre_core_unavailable"], as_of_utc=as_of_iso, expiry_utc=expiry_iso)

        # Reconstruct EXACT frozen terminal price grid matching `mre_har_fhs_core.py:318-344`
        # (use unrounded `compute_har_dow_1h_scale_ann / ANN_16H`, NOT 6-dp rounded `me['har_scale_16h_rel']`)
        import numpy as np

        z_arr = np.asarray(z_tuple, dtype=np.float64)
        z_cent = z_arr - float(np.mean(z_arr))
        as_of_dt = dt.datetime.fromtimestamp(cutoff_ms / 1000.0, tz=dt.timezone.utc)
        vol_ann_exact, _ = core.compute_har_dow_1h_scale_ann(
            float(rv_info["rv1h_1d_ann"]),
            float(rv_info["rv1h_7d_ann"]),
            float(rv_info["rv1h_28d_ann"]),
            as_of_dt.weekday(),
            params,
        )
        sig16_rel = vol_ann_exact / core.ANN_16H
        s_t_sim = anchor_px * np.exp(np.clip(sig16_rel * z_cent, -1.5, 1.5))
        n_pool = int(len(s_t_sim))
        k95 = max(1, int(math.floor(0.05 * n_pool)))

        sides_out: dict[str, dict[str, Any]] = {}
        for side in ("put", "call"):
            ec = side_econs.get(side) or {}
            ks = float(me[side]["short_strike_usd"])
            kl = float(me[side]["long_strike_usd"])
            sp = ec.get("settlement_period")
            deliv_status = ec.get("delivery_fee_status", "unknown")
            c0_u = ec.get("net_credit_c0_ubtc")
            c0_btc = (float(c0_u) / 1e6) if (c0_u is not None and ec.get("quote_status") != "UNKNOWN" and float(c0_u) > 0.0) else None

            gross_btc = core.inverse_spread_liability_btc(side, ks, kl, s_t_sim, qty_btc=STANDARD_LOT_BTC)
            # Parity invariant vs verbatim frozen MRE core (machine precision)
            core_r = float(me[side]["expected_liability_btc"])
            if abs(float(gross_btc.mean()) - core_r) > 1e-12:
                return _unavail_mre_outcomes([f"scenario_grid_parity_drift:{side}"], as_of_utc=as_of_iso, expiry_utc=expiry_iso)

            if sp in ("week", "month"):
                if side == "put":
                    us = np.maximum(0.0, ks - s_t_sim) / s_t_sim
                    ul = np.maximum(0.0, kl - s_t_sim) / s_t_sim
                else:
                    us = np.maximum(0.0, s_t_sim - ks) / s_t_sim
                    ul = np.maximum(0.0, s_t_sim - kl) / s_t_sim
                fs = np.where(us > 0.0, np.minimum(DELIVERY_FEE_CAP_BTC_PER_BTC, FEE_CAP_RATIO * us) * STANDARD_LOT_BTC, 0.0)
                fl = np.where(ul > 0.0, np.minimum(DELIVERY_FEE_CAP_BTC_PER_BTC, FEE_CAP_RATIO * ul) * STANDARD_LOT_BTC, 0.0)
                dfee_btc = fs + fl
            else:
                dfee_btc = np.zeros_like(gross_btc)

            outflow_btc = gross_btc + dfee_btc
            p_wing = float((s_t_sim <= kl).mean() if side == "put" else (s_t_sim >= kl).mean())
            p_zero_raw = float((outflow_btc == 0.0).mean())
            outflow_sorted = np.sort(outflow_btc)

            if c0_btc is None:
                sides_out[side] = {
                    "credit_coupled_status": "UNAVAILABLE_MISSING_OR_NONPOSITIVE_C0",
                    "p_full_pct": round(p_zero_raw * 100.0, 1),
                    "p_buf_pct": None,
                    "p_loss_pct": None,
                    "p_wing_pct": round(p_wing * 100.0, 1),
                    "cond_net_loss_ubtc": None,
                    "cond_net_loss_x_c0": None,
                    "tail5_net_loss_ubtc": None,
                    "delivery_fee_included_in_scenarios": (sp in ("week", "month")),
                    "delivery_fee_status": deliv_status,
                    "n_loss_scenarios": None,
                    "n_pool": n_pool,
                    "zero_loss_sample_warning": False,
                }
                continue

            buf_mask = (outflow_btc > 0.0) & (outflow_btc <= c0_btc)
            loss_mask = outflow_btc > c0_btc
            n_zero = int((outflow_btc == 0.0).sum())
            n_buf = int(buf_mask.sum())
            n_loss = int(loss_mask.sum())
            p_buf_raw = float(buf_mask.mean())
            p_loss_raw = float(loss_mask.mean())
            p_full_pct, p_buf_pct, p_loss_pct = _round_triad_pct1(
                p_zero_raw, p_buf_raw, p_loss_raw, nonzero_flags=(n_zero > 0, n_buf > 0, n_loss > 0)
            )
            p_wing_pct = float(_round_half_up(p_wing * 100.0, "0.1"))
            wing_outflow_btc = total_expiry_outflow_btc_scalar(side, ks, kl, kl, sp, STANDARD_LOT_BTC)
            if wing_outflow_btc > c0_btc and p_wing_pct > p_loss_pct:
                p_wing_pct = p_loss_pct

            if n_loss > 0:
                cond_net_loss_u = float((outflow_btc[loss_mask] - c0_btc).mean() * 1e6)
                cond_mult = cond_net_loss_u / float(c0_u)
                # Worst 5% scenarios: clamp non-loss scenarios at 0 net loss so tail5 never prints negative loss
                tail5_excess = np.maximum(0.0, outflow_sorted[-k95:] - c0_btc)
                tail5_net_loss_u: float | None = float(tail5_excess.mean() * 1e6)
                tail5_includes_non_loss = bool(n_loss < k95)
            else:
                cond_net_loss_u = None
                cond_mult = None
                tail5_net_loss_u = None
                tail5_includes_non_loss = False

            avg_dfee_itm_u = float(dfee_btc[outflow_btc > 0.0].mean() * 1e6) if bool((outflow_btc > 0.0).any()) else 0.0
            deliv_mode = (
                "exempt_zero" if sp == "day" else ("conditional_itm_included" if sp in ("week", "month") else "unknown_excluded")
            )

            sides_out[side] = {
                "credit_coupled_status": "OK",
                "p_full_pct": p_full_pct,
                "p_buf_pct": p_buf_pct,
                "p_loss_pct": p_loss_pct,
                "p_wing_pct": p_wing_pct,
                "cond_net_loss_ubtc": int(_round_half_up(cond_net_loss_u, "1")) if cond_net_loss_u is not None else None,
                "cond_net_loss_x_c0": float(_round_half_up(cond_mult, "0.1")) if cond_mult is not None else None,
                "tail5_net_loss_ubtc": int(_round_half_up(tail5_net_loss_u, "1")) if tail5_net_loss_u is not None else None,
                "tail5_includes_non_loss_scenarios": tail5_includes_non_loss,
                "delivery_fee_mode": deliv_mode,
                "delivery_fee_included_in_scenarios": (sp in ("week", "month")),
                "delivery_fee_status": deliv_status,
                "avg_cond_delivery_fee_when_itm_ubtc": float(_round_half_up(avg_dfee_itm_u, "0.1")),
                "n_loss_scenarios": n_loss,
                "n_pool": n_pool,
                "zero_loss_sample_warning": (n_loss == 0),
                "exact_audit": {
                    "p_full_raw": p_zero_raw,
                    "p_buf_raw": p_buf_raw,
                    "p_loss_raw": p_loss_raw,
                    "p_wing_raw": p_wing,
                    "cond_net_loss_ubtc_raw": cond_net_loss_u,
                    "tail5_net_loss_ubtc_raw": tail5_net_loss_u,
                    "tail5_signed_es95_ubtc_raw": float((outflow_sorted[-k95:] - c0_btc).mean() * 1e6),
                    "core_P": float(me[side]["payout_frequency"]),
                    "core_D_btc": me[side]["conditional_mean_liability_btc"],
                    "core_R_btc": core_r,
                },
            }

        lim_reasons = list(ad.get("limited_reasons") or [])
        return {
            "contract_version": "mre_fhs_har_1h_dow@1.0.0",
            "semantic_version": "cce_cap_v1_expiry_outcomes@1.0",
            "quality_status": status,
            "blocks_player_decision": False,
            "as_of_utc": as_of_iso,
            "expiry_utc": expiry_iso,
            "entry_dow_utc": me.get("entry_dow_utc"),
            "har_scale_16h_ann_pct": float(_round_half_up(float(me["har_scale_16h_ann"]) * 100.0, "0.1")),
            "rv_1d_over_rv14_ratio": me.get("rv_1d_over_rv14_ratio"),
            "rv_1d_over_har_ratio": me.get("rv_1d_over_har_ratio"),
            "unavailable_reasons": [],
            "unavailable_reasons_zh": [],
            "limited_reasons": lim_reasons,
            "limited_reasons_zh": [_translate_limited_reason(str(r)) for r in lim_reasons],
            "sides": sides_out,
            "audit": {
                "causality_mode": c_mode,
                "pool_n": n_pool,
                "anchor_index_side": anchor_side,
                "anchor_index_usd": anchor_px,
                "anchor_boundary_replaced": boundary_replaced,
                "anchor_eligible_ts_ms": eligible_ts_ms,
                "core_sha256": EXPECTED_CORE_SHA256,
            },
        }
    except Exception as exc:
        return _unavail_mre_outcomes([f"mre_eval_exception:{type(exc).__name__}"], as_of_utc=as_of_iso, expiry_utc=expiry_iso)


def build_capability_payload(
    source: Mapping[str, Any],
    context: Mapping[str, Any] | None = None,
    *,
    include_mre: bool,
    asset_dir: Path = _DEFAULT_MRE_ASSET_DIR,
    allow_research_override: bool = False,
) -> dict[str, Any]:
    """Single canonical fact builder ensuring 100% numeric parity between Static (A/B) and Tool (C/D)."""
    econs = build_source_economics(source, lot_btc=STANDARD_LOT_BTC)
    payload: dict[str, Any] = {
        "schema": "cce_cap_v1_capability_payload@1.0",
        "capability_mode": "econ_plus_mre" if include_mre else "econ_only",
        "lot_btc": STANDARD_LOT_BTC,
        "unit": "uBTC (1 uBTC = 1e-6 BTC)",
        "non_executable_reference_quotes": not (bool(econs) and all(bool(e.get("executable_or_filled")) for e in econs.values())),
        "economics": econs,
        "mre_outcomes": None,
    }
    if include_mre:
        payload["mre_outcomes"] = evaluate_source_mre_outcomes(
            source, econs, context, asset_dir=asset_dir, allow_research_override=allow_research_override
        )
    return payload


def _format_econ_lines(econs: Mapping[str, Mapping[str, Any]], *, lot_btc: float = STANDARD_LOT_BTC) -> list[str]:
    raw_qtys = sorted({round(float(e["raw_case_qty_btc"]), 6) for e in econs.values() if e.get("raw_case_qty_btc") is not None})
    qty_note = f"；原 {'/'.join(f'{q:g}' for q in raw_qtys)} BTC 已折算" if (raw_qtys and any(abs(q - lot_btc) > 1e-9 for q in raw_qtys)) else ""
    kinds = sorted({str(e["quote_kind"]) for e in econs.values() if e.get("quote_kind")})
    kind_str = "/".join(kinds) if kinds else "sequential_leg_book_estimate"
    exec_flags = [bool(e.get("executable_or_filled")) for e in econs.values()]
    if exec_flags and all(exec_flags):
        exec_note = "`executable_or_filled=true`（c₀ 已扣保护腿与入场费"
    elif any(exec_flags):
        exec_note = "`executable_or_filled=mixed`（含非成交盘口参考；c₀ 已扣保护腿与入场费"
    else:
        exec_note = "`executable_or_filled=false`（非成交价；c₀ 已扣保护腿与入场费"

    lines = [
        f"6. **合同责任、参考补偿与到期盈亏线（{lot_btc:g} BTC/腿；默认 μBTC，1 μBTC=1e-6 BTC）。**"
        f"`{kind_str}`，{exec_note}{qty_note}）。"
    ]
    for side in ("put", "call"):
        if side not in econs:
            continue
        e = econs[side]
        label = "Put" if side == "put" else "Call"
        pair_id = (
            f"{e['short_instrument']}/{e['long_instrument']}"
            if e.get("short_instrument")
            else f"K={_fmt_k(e['short_strike_usd'])}/{_fmt_k(e['long_strike_usd'])}"
        )
        sp = e.get("settlement_period") or "unknown"
        if e["delivery_fee_status"] == "exempt_daily_option":
            deliv_txt = "交割费豁免(0)"
        elif e["delivery_fee_status"] == "conditional_itm":
            deliv_txt = f"交割费({sp})每实值腿条件收 min(0.00015 BTC,0.125×单位赔付)×{lot_btc:g} BTC（未扣入 c₀，已计入盈亏线）"
        else:
            deliv_txt = "交割费口径 UNKNOWN（未计入盈亏线）"

        if e["quote_status"] == "UNKNOWN" or e.get("net_credit_c0_ubtc") is None:
            kl_txt = (
                f"；@{_fmt_k(e['long_strike_usd'])} 赔 {_fmt_u(e['kl_gross_payoff_ubtc'])}，跌破按 1/S_T 无有限上界"
                if (side == "put" and e.get("kl_gross_payoff_ubtc") is not None)
                else (
                    f"；@{_fmt_k(e['long_strike_usd'])} 封顶赔 {_fmt_u(e['call_max_outflow_ubtc'])}"
                    if (side == "call" and e.get("call_max_outflow_ubtc") is not None)
                    else ""
                )
            )
            lines.append(
                f"   - **{label}**（{pair_id}，宽 {_fmt_k(e['width_usd'])} USD，`{sp}`）："
                f"报价 UNKNOWN（{e.get('quote_reason') or 'missing'}）；{deliv_txt}{kl_txt}。"
            )
            continue

        fee_tag = (
            "L2.fee"
            if e["entry_fee_source"] == "L2.fee"
            else ("L2.fee晚于读牌已排除，按RULEBOOK上限" if e["entry_fee_source"] == "rulebook_taker_cap_future_excluded" else "RULEBOOK上限，旧案卷L2.fee空")
        )
        warns = []
        if e["quote_status"] != "OK":
            warns.append(f"报价质量降级:{e['quote_status']}")
        if e.get("parity_warning"):
            warns.append(f"口径提示:{e['parity_warning']}")
        warn_txt = f"【{'；'.join(warns)}】" if warns else ""
        prot_txt = _fmt_pct1(float(e["prot_pct"])) if e.get("prot_pct") is not None else "UNKNOWN"
        age_txt = f"读牌前{e['quote_age_s']:.1f}s" if e.get("quote_age_s") is not None else "时效UNKNOWN"
        d_s, d_l = e.get("depth_short_btc"), e.get("depth_long_btc")
        depth_txt = f"，深{d_s:g}/{d_l:g} BTC" if (d_s is not None and d_l is not None) else ""
        be_txt = (
            f"到期盈亏平衡线 **{_fmt_usd0(e['breakeven_usd'])} USD**（短腿内侧 {_fmt_usd0(e['breakeven_offset_from_short_usd'])} USD）"
            if e.get("breakeven_usd") is not None
            else "到期盈亏平衡线 UNKNOWN"
        )
        if side == "put" and e.get("put_kl_net_loss_ubtc") is not None:
            wing_txt = f"@{_fmt_k(e['long_strike_usd'])} 净亏 {_fmt_u_int(e['put_kl_net_loss_ubtc'])}，跌破按 1/S_T **无有限上界**"
        elif side == "call" and e.get("call_max_net_loss_ubtc") is not None:
            cap_lbl = "保护腿处**精确封顶净亏**" if e["delivery_fee_status"] != "unknown" else "保护腿处封顶净亏（不含未知交割费）"
            wing_txt = f"{cap_lbl} {_fmt_u_int(e['call_max_net_loss_ubtc'])}"
        else:
            wing_txt = "保护腿尾端 UNKNOWN"
        lines.append(
            f"   - **{label}**（{pair_id}，宽 {_fmt_k(e['width_usd'])} USD，`{sp}`）：{warn_txt}"
            f"短腿 {_fmt_u_num(e['short_sale_ubtc'])}−保护腿 {_fmt_u_num(e['long_purchase_ubtc'])}（保护费占比 {prot_txt}）"
            f"=税前 {_fmt_u_num(e['gross_credit_ubtc'])}−入场费 {_fmt_u_num(e['entry_fee_ubtc'])}({fee_tag})"
            f"=**c₀ {_fmt_u(e['net_credit_c0_ubtc'])}（{_fmt_btc6_from_ubtc(e['net_credit_c0_ubtc'])}）**；"
            f"{be_txt}；{wing_txt}；{deliv_txt}；{age_txt}{depth_txt}。"
        )

    ep, ec = econs.get("put"), econs.get("call")
    if (
        isinstance(ep, Mapping)
        and isinstance(ec, Mapping)
        and ep.get("quote_status") != "UNKNOWN"
        and ec.get("quote_status") != "UNKNOWN"
        and ep.get("net_credit_c0_ubtc") is not None
        and ec.get("net_credit_c0_ubtc") is not None
    ):
        p_net, c_net = float(ep["net_credit_c0_ubtc"]), float(ec["net_credit_c0_ubtc"])
        p_prot = _fmt_pct1(float(ep["prot_pct"])) if ep.get("prot_pct") is not None else "UNKNOWN"
        c_prot = _fmt_pct1(float(ec["prot_pct"])) if ec.get("prot_pct") is not None else "UNKNOWN"
        diff = c_net - p_net
        if abs(diff) < 1e-6:
            cmp_txt = f"Put 与 Call c₀ 相等（{_fmt_u(p_net)}）"
        elif diff > 0:
            ratio_txt = f"（{_fmt_ratio2(c_net / p_net)}）" if p_net > 0 else ""
            cmp_txt = f"Call 较 Put 高 {_fmt_u(diff)}{ratio_txt}"
        else:
            ratio_txt = f"（{_fmt_ratio2(p_net / c_net)}）" if c_net > 0 else ""
            cmp_txt = f"Put 较 Call 高 {_fmt_u(-diff)}{ratio_txt}"
        lines.append(f"   - **双侧补偿对照（纯报价算术，非排序）**：{cmp_txt}；保护费占比 Put {p_prot} vs Call {c_prot}。")
    return lines


def _format_mre_outcome_lines(mre_out: Mapping[str, Any], econs: Mapping[str, Mapping[str, Any]]) -> list[str]:
    status = str(mre_out.get("quality_status") or "UNAVAILABLE")
    if status == "UNAVAILABLE":
        zh = "；".join(mre_out.get("unavailable_reasons_zh") or ["不可用"])
        return [
            f"   - **MRE 到期经济结果参考（持有至到期反事实；`mre_fhs_har_1h_dow@1.0.0`）**："
            f"状态 `UNAVAILABLE`（{zh}；`blocks_player_decision=false`）。请依据客观牌面与 c₀ 正常判断，勿因缺失而 Reject。"
        ]

    dow_zh = _DOW_ZH.get(str(mre_out.get("entry_dow_utc") or ""), "")
    ad = mre_out.get("audit") or {}
    har_pct = mre_out.get("har_scale_16h_ann_pct")
    rvr, hrr = mre_out.get("rv_1d_over_rv14_ratio"), mre_out.get("rv_1d_over_har_ratio")
    ratio_parts = []
    if rvr is not None:
        ratio_parts.append(f"`rv_1d/rv_14d`={float(rvr):.2f}")
    if hrr is not None:
        ratio_parts.append(f"`rv_1d/har_fc`={float(hrr):.2f}")
    ratio_txt = f"；{'，'.join(ratio_parts)}" if ratio_parts else ""
    status_txt = (
        f"状态 **`LIMITED`**（{'；'.join(mre_out.get('limited_reasons_zh') or [])}；须审慎降权参考）"
        if status == "LIMITED"
        else "状态 `VALID`（模型适用≠市场安全）"
    )
    lines = [
        (
            f"   - **MRE 到期经济结果参考（持有至 08:00Z 反事实，非实盘胜率/触腿率；`mre_fhs_har_1h_dow@1.0.0`）**：{status_txt}。"
            f"条件 16h 波动尺度（UTC {dow_zh}）年化 {har_pct:.1f}%{ratio_txt}（`N={ad.get('pool_n')}`，`{ad.get('causality_mode')}`）。"
        ),
        "   | 候选(0.1 BTC/腿) | 到期全留补偿 | 部分赔付仍留净补偿 | 到期净亏损(击穿保护腿) | 净亏时均值净亏(倍数) | 最差5%情景均值净亏 |",
        "   |:---|---:|---:|---:|---:|---:|",
    ]
    sides_data = mre_out.get("sides") or {}
    for side in ("put", "call"):
        sd = sides_data.get(side)
        ec = econs.get(side) or {}
        if not sd:
            continue
        label = "Put" if side == "put" else "Call"
        ks_s = _fmt_k(ec.get("short_strike_usd"))
        kl_s = _fmt_k(ec.get("long_strike_usd"))
        tag = " [LIMITED]" if status == "LIMITED" else ""
        if sd.get("credit_coupled_status") != "OK":
            lines.append(
                f"   | {label} {ks_s}/{kl_s}{tag} | ≈{sd['p_full_pct']:.1f}% | 缺有效c₀ | 缺有效c₀（击穿≈{sd['p_wing_pct']:.1f}%） | UNKNOWN | UNKNOWN |"
            )
            continue
        if sd.get("cond_net_loss_ubtc") is None:
            loss_cell = "零样本(≠零尾险)"
            tail_cell = "零样本(≠零尾险)"
        else:
            loss_cell = f"≈{sd['cond_net_loss_ubtc']:,} μBTC（{_fmt_ratio1(sd['cond_net_loss_x_c0'])} c₀）"
            tail_suffix = "（无有限上界）" if side == "put" else "（保护腿封顶）"
            if sd.get("tail5_includes_non_loss_scenarios"):
                tail_suffix = "（含p_loss<5%非亏情景）" + tail_suffix
            tail_cell = f"≈{sd['tail5_net_loss_ubtc']:,} μBTC{tail_suffix}"
        lines.append(
            f"   | {label} {ks_s}/{kl_s}{tag} | ≈{sd['p_full_pct']:.1f}% | ≈{sd['p_buf_pct']:.1f}% | "
            f"≈{sd['p_loss_pct']:.1f}%（≈{sd['p_wing_pct']:.1f}%） | {loss_cell} | {tail_cell} |"
        )
    lines.append(
        "   - **边界**：以上三态合计 100%，均基于冻结历史残差池持有至到期反事实（周/月条件交割费已按实值腿计入；"
        "不含方向预测、不含盘中 M1/TP85 动态退出，对零预警平静跳变滞后，有限样本最差 5% 不代表现实最大亏损；不作 Reject/退出触发，禁写入条件 C）。"
    )
    return lines


def format_static_section_6(payload: Mapping[str, Any]) -> str:
    """Format static section `6.` for Arm A (`econ_only`) or Arm B (`econ_plus_mre`)."""
    econs = payload["economics"]
    lines = _format_econ_lines(econs, lot_btc=float(payload.get("lot_btc") or STANDARD_LOT_BTC))
    if payload.get("capability_mode") == "econ_plus_mre" and payload.get("mre_outcomes") is not None:
        lines.extend(_format_mre_outcome_lines(payload["mre_outcomes"], econs))
    return "\n".join(lines)


def format_tool_output_json(
    payload: Mapping[str, Any],
    *,
    hand_id: str,
    packet_hash: str,
) -> str:
    """Build compact, canonical read-only JSON tool output with 100% numeric parity to Static A/B."""
    include_mre = payload.get("capability_mode") == "econ_plus_mre"
    econs = payload["economics"]
    sides_json: dict[str, Any] = {}
    for side in ("put", "call"):
        if side not in econs:
            continue
        e = econs[side]
        s_obj: dict[str, Any] = {
            "contract": f"{e['short_instrument']}/{e['long_instrument']}" if e.get("short_instrument") else None,
            "short_strike_usd": e["short_strike_usd"],
            "long_strike_usd": e["long_strike_usd"],
            "width_usd": e["width_usd"],
            "settlement_period": e["settlement_period"] or "unknown",
            "delivery_fee_status": e["delivery_fee_status"],
            "quote_status": e["quote_status"],
        }
        if e["quote_status"] != "UNKNOWN" and e.get("net_credit_c0_ubtc") is not None:
            cap_prefix = "exact_capped_net_loss" if e["delivery_fee_status"] != "unknown" else "gross_capped_net_loss_excl_unknown_delivery_fee"
            s_obj.update({
                "short_sale_ubtc": float(_round_half_up(e["short_sale_ubtc"], "0.001")),
                "long_purchase_ubtc": float(_round_half_up(e["long_purchase_ubtc"], "0.001")),
                "prot_pct": float(_round_half_up(e["prot_pct"], "0.1")) if e.get("prot_pct") is not None else None,
                "gross_credit_ubtc": float(_round_half_up(e["gross_credit_ubtc"], "0.001")),
                "entry_fee_ubtc": float(_round_half_up(e["entry_fee_ubtc"], "0.001")),
                "entry_fee_source": e["entry_fee_source"],
                "net_credit_c0_ubtc": float(_round_half_up(e["net_credit_c0_ubtc"], "0.001")),
                "net_credit_c0_btc": _fmt_btc6_from_ubtc(e["net_credit_c0_ubtc"]),
                "expiry_breakeven_usd": int(_round_half_up(e["breakeven_usd"], "1")) if e.get("breakeven_usd") is not None else None,
                "breakeven_offset_from_short_usd": (
                    int(_round_half_up(e["breakeven_offset_from_short_usd"], "1"))
                    if e.get("breakeven_offset_from_short_usd") is not None
                    else None
                ),
                "wing_net_loss_boundary": (
                    f"at_{_fmt_k(e['long_strike_usd'])}_net_loss_{int(_round_half_up(e['put_kl_net_loss_ubtc'], '1'))}_ubtc_unbounded_1_over_ST_below"
                    if (side == "put" and e.get("put_kl_net_loss_ubtc") is not None)
                    else (
                        f"{cap_prefix}_{int(_round_half_up(e['call_max_net_loss_ubtc'], '1'))}_ubtc"
                        if (side == "call" and e.get("call_max_net_loss_ubtc") is not None)
                        else "UNKNOWN"
                    )
                ),
                "quote_age_s": e["quote_age_s"],
                "depth_btc": {
                    "short": float(_round_half_up(e["depth_short_btc"], "0.0001")) if e.get("depth_short_btc") is not None else None,
                    "long": float(_round_half_up(e["depth_long_btc"], "0.0001")) if e.get("depth_long_btc") is not None else None,
                },
            })
            if e.get("parity_warning"):
                s_obj["parity_warning"] = e["parity_warning"]
        else:
            s_obj["quote_reason"] = e.get("quote_reason") or "missing"
            if side == "put" and e.get("kl_gross_payoff_ubtc") is not None:
                s_obj["wing_gross_payoff_boundary"] = f"at_{_fmt_k(e['long_strike_usd'])}_gross_payoff_{int(_round_half_up(e['kl_gross_payoff_ubtc'], '1'))}_ubtc_unbounded_1_over_ST_below"
            elif side == "call" and e.get("call_max_outflow_ubtc") is not None:
                s_obj["wing_gross_payoff_boundary"] = f"capped_gross_outflow_{int(_round_half_up(e['call_max_outflow_ubtc'], '1'))}_ubtc"

        if include_mre and isinstance(payload.get("mre_outcomes"), Mapping):
            mre = payload["mre_outcomes"]
            ms = (mre.get("sides") or {}).get(side)
            if mre.get("quality_status") in ("VALID", "LIMITED") and isinstance(ms, Mapping):
                if ms.get("credit_coupled_status") == "OK":
                    s_obj["mre_expiry_outcomes"] = {
                        "quality_status": mre["quality_status"],
                        "p_full_credit_kept_pct": ms["p_full_pct"],
                        "p_partial_payout_still_net_credit_pct": ms["p_buf_pct"],
                        "p_expiry_net_loss_pct": ms["p_loss_pct"],
                        "p_hit_protection_wing_pct": ms["p_wing_pct"],
                        "cond_mean_net_loss_given_loss_ubtc": ms["cond_net_loss_ubtc"],
                        "cond_mean_net_loss_multiple_of_c0": ms["cond_net_loss_x_c0"],
                        "worst_5pct_mean_net_loss_ubtc": ms["tail5_net_loss_ubtc"],
                        "tail5_includes_non_loss_scenarios": ms["tail5_includes_non_loss_scenarios"],
                        "delivery_fee_mode": ms["delivery_fee_mode"],
                        "zero_loss_sample_warning": ms["zero_loss_sample_warning"],
                    }
                else:
                    s_obj["mre_expiry_outcomes"] = {
                        "quality_status": mre["quality_status"],
                        "status": ms["credit_coupled_status"],
                        "p_full_credit_kept_pct": ms["p_full_pct"],
                        "p_hit_protection_wing_pct": ms["p_wing_pct"],
                    }
        sides_json[side] = s_obj

    cross_contrast: dict[str, Any] | None = None
    ep, ec = econs.get("put"), econs.get("call")
    if (
        isinstance(ep, Mapping)
        and isinstance(ec, Mapping)
        and ep.get("quote_status") != "UNKNOWN"
        and ec.get("quote_status") != "UNKNOWN"
        and ep.get("net_credit_c0_ubtc") is not None
        and ec.get("net_credit_c0_ubtc") is not None
    ):
        p_net, c_net = float(ep["net_credit_c0_ubtc"]), float(ec["net_credit_c0_ubtc"])
        cross_contrast = {
            "put_minus_call_c0_ubtc": float(_round_half_up(p_net - c_net, "0.001")),
            "higher_c0_side": "equal" if abs(p_net - c_net) < 1e-6 else ("put" if p_net > c_net else "call"),
            "higher_to_lower_c0_ratio": (
                float(_round_half_up(max(p_net, c_net) / min(p_net, c_net), "0.01"))
                if min(p_net, c_net) > 0
                else None
            ),
            "put_prot_pct": float(_round_half_up(ep["prot_pct"], "0.1")) if ep.get("prot_pct") is not None else None,
            "call_prot_pct": float(_round_half_up(ec["prot_pct"], "0.1")) if ec.get("prot_pct") is not None else None,
        }

    boundaries = [
        "c0 已按 0.1 BTC/腿扣除保护腿买价与已知双腿入场费，严禁重复扣减；属非成交顺序盘口参考。",
        "周/月期权条件交割费仅实值到期发生（未扣入 c0，已精确计入到期盈亏平衡线与到期情景）；日权交割费豁免(0)。",
        "Put 跌破保护腿按 1/S_T 无有限上界；Call 净亏于保护腿处精确封顶。",
        "本工具为只读参考，不具金融授权，不改 Accept/Reject/Unknown 规则，不得作为机械选边或 Reject 依据。",
    ]
    out_doc: dict[str, Any] = {
        "capability": "frozen_contract_and_mre_outcomes@1.0" if include_mre else "frozen_contract_economics@1.0",
        "read_only": True,
        "frozen_binding": {"hand_id": hand_id, "packet_hash": packet_hash},
        "lot_btc": STANDARD_LOT_BTC,
        "unit": "uBTC",
        "executable_or_filled": not payload["non_executable_reference_quotes"],
    }
    if include_mre:
        mre = payload.get("mre_outcomes") or {}
        qs = mre.get("quality_status", "UNAVAILABLE")
        out_doc["mre_meta"] = {
            "asset_version": mre.get("contract_version", "mre_fhs_har_1h_dow@1.0.0"),
            "quality_status": qs,
            "caution_note": "LIMITED 状态须审慎降权参考" if qs == "LIMITED" else ("UNAVAILABLE 不阻断正常判断" if qs == "UNAVAILABLE" else "VALID（模型适用≠市场安全）"),
            "blocks_player_decision": False,
            "har_scale_16h_ann_pct": mre.get("har_scale_16h_ann_pct"),
            "entry_dow_utc": mre.get("entry_dow_utc"),
            "rv_1d_over_rv14_ratio": mre.get("rv_1d_over_rv14_ratio"),
            "rv_1d_over_har_ratio": mre.get("rv_1d_over_har_ratio"),
            "limited_reasons": mre.get("limited_reasons_zh") or [],
            "unavailable_reasons": mre.get("unavailable_reasons_zh") or [],
            "pool_n": (mre.get("audit") or {}).get("pool_n"),
            "causality_mode": (mre.get("audit") or {}).get("causality_mode"),
        }
        boundaries.append(
            "MRE 结果为基于冻结历史残差池的持有至 08:00Z 到期反事实（三态和 100%）：非实盘胜率、非盘中 M1 触腿率、非完整动态 EV（不含 M1/TP85 退出）、对零预警平静跳变滞后、最差 5% 不代表现实最大亏损，严禁写入条件 C。"
        )
    out_doc["sides"] = sides_json
    out_doc["cross_side_contrast_non_ranking"] = cross_contrast
    out_doc["usage_boundaries"] = boundaries
    out_doc["next_action"] = "请结合以上只读结果与第1阶段牌面理解，立即调用 deliver_verdict 工具提交最终结构化金融裁决（勿重复调用只读工具，勿输出纯文本回复）。"
    return json.dumps(out_doc, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def inject_sections(base_md: str, *, extra_board_blocks: list[str], extra_closing_note: str) -> str:
    if base_md.count(BOARD_INSERT_ANCHOR) != 1:
        raise ValueError("cap_v1_semantics: unexpected BOARD_INSERT_ANCHOR count in rendered board markdown")
    if base_md.count(CLOSING_INSERT_ANCHOR) != 1:
        raise ValueError("cap_v1_semantics: unexpected CLOSING_INSERT_ANCHOR count in rendered board markdown")
    md = base_md
    if extra_board_blocks:
        md = md.replace(BOARD_INSERT_ANCHOR, "\n\n" + "\n\n".join(extra_board_blocks) + BOARD_INSERT_ANCHOR, 1)
    if extra_closing_note:
        md = md.replace(CLOSING_INSERT_ANCHOR, extra_closing_note + CLOSING_INSERT_ANCHOR, 1)
    return md
