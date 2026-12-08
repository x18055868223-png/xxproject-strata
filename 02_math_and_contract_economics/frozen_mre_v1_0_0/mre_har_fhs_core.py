"""MRE-V1 Frozen Mathematical Risk Evidence Core (`mre_fhs_har_1h_dow@1.0.0`).

Minimal, deterministic, fail-closed engine fusing:
  1. Single-source Deribit `btc_usd` 1h `log-HAR-RV(1d, 7d, 28d) + DOW(Fri, Sat, Sun)` causal 16h volatility scale
     (with Duan 1983 nonparametric smearing factor).
  2. Compatible, strictly forward-causal (14d-purged out-of-sample), zero-mean-centered empirical 16h residual pool
     mapped through the exact Deribit inverse BTC vertical spread terminal payoff formula (0.1 BTC/leg).

Scope boundary:
  - Covers Layer 1 ONLY: terminal 16h distribution & exact inverse expiry payoff liability (P, D, R).
  - Does NOT predict direction, issue underwriting verdicts, assign subjective weights, or compute M1/TP85 exit costs.
  - Preserves original frozen `fhs_prior_core.py` untouched; this module is strictly standalone and independent.
  - Note: Inverse Put credit spread BTC liability has NO finite upper bound as S_T -> 0; finite historical pool
    maxima are NEVER true worst-case caps.
"""
from __future__ import annotations

import hashlib
import json
import math
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any, Literal, Sequence

import numpy as np

CONTRACT_VERSION = "mre_fhs_har_1h_dow@1.0.0"
DISTRIBUTION_METHOD = "FHS_HAR_RV_DOW_1H_CENTERED_DERIBIT_INDEX_R16"

STANDARD_QTY_BTC = 0.1
ANN_16H = math.sqrt(365.0 * 24.0 / 16.0)
VERIFIED_HORIZON_VALID_MIN_H = 15.70
VERIFIED_HORIZON_VALID_MAX_H = 16.05
VERIFIED_HORIZON_LIMITED_MIN_H = 15.00

MIN_POOL_SIZE_HARD = 240
MIN_PAYOUT_COUNT_VALID = 20
MAX_TOP1_SHARE_VALID = 0.35
MAX_TOP3_SHARE_VALID = 0.65

SCALE_ANN_HARD_MIN = 0.05
SCALE_ANN_HARD_MAX = 3.00
SCALE_ANN_SUPPORT_LO = 0.15
SCALE_ANN_SUPPORT_HI = 1.25
RV_RATIO_POST_SPIKE_LIMITED = 2.00   # rv_1d / rv_14d > 2.0 -> mild post-spike overshoot observed (n=26)
HAR_RATIO_REGIME_SHIFT_LIMITED = 1.50  # rv_1d / har_fc > 1.5 -> acute intra-day regime shift

EPISTEMIC_STATEMENT_ZH = (
    "基于纯 Deribit btc_usd 1小时 log-HAR-RV-DOW 时变波动率尺度与相容因果去均值历史残差池的"
    "精确逆向期权到期赔付数学参考。仅描述历史一般性下的到期赔付责任（P、D、R=P×D 非三项独立证据），"
    "不含方向预测、盘中 M1/TP85 动态退出成本、市场保费补偿或承保建议。"
    "对零预警平静跳变事件必然滞后，且反向 Put 币本位责任无固定有限上界。"
)


def compute_pool_sha256(values: Sequence[float] | np.ndarray) -> str:
    arr = np.ascontiguousarray(np.asarray(values, dtype="<f8"))
    if arr.ndim != 1 or arr.size == 0 or np.any(~np.isfinite(arr)):
        raise ValueError("Residual pool must be a non-empty 1D finite float array")
    return hashlib.sha256(arr.tobytes()).hexdigest().upper()


def _parse_utc(ts: Any) -> datetime | None:
    if not isinstance(ts, str) or not ts.strip():
        return None
    s = ts.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        return None
    return dt.astimezone(timezone.utc) if dt.tzinfo is not None else None


def _is_pos_finite(v: Any) -> bool:
    if v is None or isinstance(v, (bool, np.bool_, str)):
        return False
    try:
        f = float(v)
    except (TypeError, ValueError):
        return False
    return math.isfinite(f) and f > 0.0


def inverse_spread_liability_btc(
    side: Literal["put", "call"],
    short_strike_usd: float,
    long_strike_usd: float,
    settlement_usd: np.ndarray | float,
    *,
    qty_btc: float = STANDARD_QTY_BTC,
) -> np.ndarray:
    """Exact Deribit inverse BTC vertical spread terminal payoff: q * min(W, max(0, +/-(S_T - K_s))) / S_T."""
    st = np.asarray(settlement_usd, dtype=np.float64)
    if st.size == 0 or np.any(~np.isfinite(st)) or np.any(st <= 0.0):
        raise ValueError("settlement_usd must be strictly positive finite")
    ks, kl, q = float(short_strike_usd), float(long_strike_usd), float(qty_btc)
    if side == "put":
        if not (0.0 < kl < ks):
            raise ValueError("Put requires 0 < long_strike < short_strike")
        pay = np.minimum(ks - kl, np.maximum(0.0, ks - st))
    elif side == "call":
        if not (0.0 < ks < kl):
            raise ValueError("Call requires 0 < short_strike < long_strike")
        pay = np.minimum(kl - ks, np.maximum(0.0, st - ks))
    else:
        raise ValueError(f"Invalid side: {side!r}")
    return q * pay / st


def inverse_spread_liability_decimal(
    side: Literal["put", "call"],
    short_strike_usd: float | Decimal,
    long_strike_usd: float | Decimal,
    settlement_usd: float | Decimal,
    *,
    qty_btc: Decimal = Decimal("0.1"),
) -> Decimal:
    ks = Decimal(str(short_strike_usd))
    kl = Decimal(str(long_strike_usd))
    st = Decimal(str(settlement_usd))
    if st <= 0 or qty_btc <= 0:
        raise ValueError("settlement_usd and qty_btc must be positive")
    if side == "put":
        if not (0 < kl < ks):
            raise ValueError("Put requires 0 < long < short")
        pay = min(ks - kl, max(Decimal("0"), ks - st))
    elif side == "call":
        if not (0 < ks < kl):
            raise ValueError("Call requires 0 < short < long")
        pay = min(kl - ks, max(Decimal("0"), st - ks))
    else:
        raise ValueError(f"Invalid side: {side!r}")
    return qty_btc * pay / st


@dataclass(frozen=True)
class HarDow1hParams:
    """Frozen log-HAR-RV-DOW (1h Deribit btc_usd index) coefficients with Duan (1983) smearing."""
    beta_const: float
    beta_log_rv1d: float
    beta_log_rv7d: float
    beta_log_rv28d: float
    beta_fri: float
    beta_sat: float
    beta_sun: float
    duan_smear_vol: float
    duan_smear_var: float
    rv_floor_ann: float = 0.02


@dataclass(frozen=True)
class CompatibleResidualPool:
    """Strictly forward-causal (14d-purged OOF) standardized 16h log-return residuals z_i = r_i / s_i."""
    pool_id: str
    pool_version: str
    causality_mode: str  # "LIVE_ONLINE_ASOF" | "RESEARCH_14D_PURGE"
    pool_cutoff_utc: str
    pool_max_label_available_utc: str
    pool_sha256: str
    n_samples: int
    z_residuals: tuple[float, ...]
    selection_unconditioned: bool = True


@dataclass(frozen=True)
class SpreadCandidate:
    short_strike_usd: float
    long_strike_usd: float


@dataclass(frozen=True)
class MreInput:
    as_of_utc: str
    expiry_utc: str
    index_price_usd: float
    rv1h_1d_ann: float
    rv1h_7d_ann: float
    rv1h_28d_ann: float
    put_candidate: SpreadCandidate
    call_candidate: SpreadCandidate
    params: HarDow1hParams
    pool: CompatibleResidualPool
    rv1h_14d_ann: float | None = None
    qty_btc: float = STANDARD_QTY_BTC


def compute_har_dow_1h_scale_ann(
    rv1d_ann: float,
    rv7d_ann: float,
    rv28d_ann: float,
    entry_dow: int,
    params: HarDow1hParams,
) -> tuple[float, float]:
    """Compute causal annualized 16h volatility & variance forecast (entry_dow: 0=Mon..6=Sun UTC)."""
    fl = params.rv_floor_ann
    lp = (
        params.beta_const
        + params.beta_log_rv1d * math.log(max(rv1d_ann, fl))
        + params.beta_log_rv7d * math.log(max(rv7d_ann, fl))
        + params.beta_log_rv28d * math.log(max(rv28d_ann, fl))
        + params.beta_fri * (1.0 if entry_dow == 4 else 0.0)
        + params.beta_sat * (1.0 if entry_dow == 5 else 0.0)
        + params.beta_sun * (1.0 if entry_dow == 6 else 0.0)
    )
    vol_ann = float(np.clip(math.exp(lp) * params.duan_smear_vol, SCALE_ANN_HARD_MIN, SCALE_ANN_HARD_MAX))
    var_ann = float(np.clip(math.exp(2.0 * lp) * params.duan_smear_var, SCALE_ANN_HARD_MIN ** 2, SCALE_ANN_HARD_MAX ** 2))
    return vol_ann, var_ann


def _round_ubtc(val_btc: float) -> int:
    u = val_btc * 1e6
    return int(round(u / 10.0) * 10) if u >= 100.0 else int(round(u))


def _unavail(as_of: str, expiry: str, reasons: list[str], t0: float) -> dict[str, Any]:
    return {
        "contract_version": CONTRACT_VERSION,
        "distribution_method": DISTRIBUTION_METHOD,
        "minimal_evidence": {
            "quality_status": "UNAVAILABLE",
            "blocks_player_decision": False,
            "as_of_utc": as_of,
            "expiry_utc": expiry,
            "horizon_hours": None,
            "har_scale_16h_ann": None,
            "har_scale_16h_rel": None,
            "put": None,
            "call": None,
            "epistemic_statement": EPISTEMIC_STATEMENT_ZH,
        },
        "audit_diagnostics": {
            "quality_status": "UNAVAILABLE",
            "unavailable_reasons": reasons,
            "limited_reasons": [],
            "compute_latency_us": round((time.perf_counter() - t0) * 1e6, 2),
        },
    }


def evaluate_mre(inp: MreInput) -> dict[str, Any]:
    """Deterministic, fail-closed evaluation of `MRE_FHS_HAR_1H_DOW_V1`."""
    t0 = time.perf_counter()
    unavail: list[str] = []
    limited: list[str] = []

    as_of_dt = _parse_utc(inp.as_of_utc)
    exp_dt = _parse_utc(inp.expiry_utc)
    rem_h: float | None = None
    if as_of_dt is None or exp_dt is None:
        unavail.append("invalid_or_missing_utc_timestamps")
    else:
        if not (exp_dt.hour == 8 and exp_dt.minute == 0 and exp_dt.second == 0 and exp_dt.microsecond == 0):
            unavail.append(f"unsupported_expiry_clock:{exp_dt.strftime('%H:%M:%SZ')}")
        rem_h = (exp_dt - as_of_dt).total_seconds() / 3600.0
        if rem_h < VERIFIED_HORIZON_LIMITED_MIN_H or rem_h > VERIFIED_HORIZON_VALID_MAX_H:
            unavail.append(f"unsupported_horizon_h:{rem_h:.4f}")
        elif rem_h < VERIFIED_HORIZON_VALID_MIN_H:
            limited.append(f"late_deal_grace_horizon_h:{rem_h:.4f}")

    for nm, val in (
        ("index_price_usd", inp.index_price_usd),
        ("rv1h_1d_ann", inp.rv1h_1d_ann),
        ("rv1h_7d_ann", inp.rv1h_7d_ann),
        ("rv1h_28d_ann", inp.rv1h_28d_ann),
        ("qty_btc", inp.qty_btc),
    ):
        if not _is_pos_finite(val):
            unavail.append(f"invalid_{nm}")

    if _is_pos_finite(inp.qty_btc) and not math.isclose(float(inp.qty_btc), STANDARD_QTY_BTC, abs_tol=1e-12):
        unavail.append(f"non_standard_qty_btc:{inp.qty_btc}")

    p_c, c_c = inp.put_candidate, inp.call_candidate
    if not (_is_pos_finite(p_c.short_strike_usd) and _is_pos_finite(p_c.long_strike_usd) and p_c.long_strike_usd < p_c.short_strike_usd):
        unavail.append("invalid_put_strikes")
    if not (_is_pos_finite(c_c.short_strike_usd) and _is_pos_finite(c_c.long_strike_usd) and c_c.short_strike_usd < c_c.long_strike_usd):
        unavail.append("invalid_call_strikes")

    z_arr: np.ndarray | None = None
    pool = inp.pool
    if not pool.selection_unconditioned:
        unavail.append("pool_must_be_selection_unconditioned")
    if pool.causality_mode not in ("LIVE_ONLINE_ASOF", "RESEARCH_14D_PURGE"):
        unavail.append(f"unsupported_causality_mode:{pool.causality_mode}")
    try:
        z_raw = np.asarray(pool.z_residuals, dtype=np.float64)
        if z_raw.ndim != 1 or len(z_raw) < MIN_POOL_SIZE_HARD or np.any(~np.isfinite(z_raw)):
            unavail.append("invalid_or_small_residual_pool")
        elif len(z_raw) != pool.n_samples:
            unavail.append("pool_n_samples_mismatch")
        elif compute_pool_sha256(z_raw) != pool.pool_sha256.upper():
            unavail.append("pool_sha256_mismatch")
        else:
            z_arr = z_raw
    except Exception:
        unavail.append("corrupted_residual_pool")

    cut_dt = _parse_utc(pool.pool_cutoff_utc)
    lbl_dt = _parse_utc(pool.pool_max_label_available_utc)
    if cut_dt is None or lbl_dt is None:
        unavail.append("invalid_pool_timestamps")
    elif as_of_dt is not None:
        if lbl_dt > as_of_dt or cut_dt > as_of_dt or lbl_dt > cut_dt:
            unavail.append("causal_future_leak_in_pool")
        if pool.causality_mode == "RESEARCH_14D_PURGE":
            plim = as_of_dt - timedelta(days=14)
            if lbl_dt > plim or cut_dt > plim:
                unavail.append("research_14d_purge_violated")

    if unavail:
        return _unavail(str(inp.as_of_utc), str(inp.expiry_utc), unavail, t0)

    assert z_arr is not None and as_of_dt is not None and exp_dt is not None and rem_h is not None
    dow = as_of_dt.weekday()  # 0=Mon..6=Sun UTC
    s0 = float(inp.index_price_usd)
    qty = float(inp.qty_btc)
    vol_ann, var_ann = compute_har_dow_1h_scale_ann(
        float(inp.rv1h_1d_ann), float(inp.rv1h_7d_ann), float(inp.rv1h_28d_ann), dow, inp.params
    )
    sig16_rel = vol_ann / ANN_16H

    if vol_ann < SCALE_ANN_SUPPORT_LO or vol_ann > SCALE_ANN_SUPPORT_HI:
        limited.append(f"scale_near_support_edge:{vol_ann:.4f}")
    har_ratio = float(inp.rv1h_1d_ann) / vol_ann
    if har_ratio > HAR_RATIO_REGIME_SHIFT_LIMITED:
        limited.append(f"acute_vol_regime_shift_har_ratio:{har_ratio:.3f}>{HAR_RATIO_REGIME_SHIFT_LIMITED}")
    rv_ratio: float | None = None
    if inp.rv1h_14d_ann is not None and _is_pos_finite(inp.rv1h_14d_ann):
        rv_ratio = float(inp.rv1h_1d_ann) / float(inp.rv1h_14d_ann)
        if rv_ratio > RV_RATIO_POST_SPIKE_LIMITED:
            limited.append(f"extreme_post_spike_overshoot_zone_rv_ratio:{rv_ratio:.3f}>{RV_RATIO_POST_SPIKE_LIMITED}")
    if p_c.short_strike_usd >= s0:
        limited.append("put_not_strictly_otm")
    if c_c.short_strike_usd <= s0:
        limited.append("call_not_strictly_otm")

    # Zero-mean causal centering (preserves empirical leptokurtosis & skewness without projecting directional trend)
    z_mean = float(np.mean(z_arr))
    z_cent = z_arr - z_mean
    s_t_sim = s0 * np.exp(np.clip(sig16_rel * z_cent, -1.5, 1.5))
    n_pool = len(z_cent)

    def _side(side: Literal["put", "call"], cand: SpreadCandidate) -> tuple[dict[str, Any], dict[str, Any]]:
        los = inverse_spread_liability_btc(side, cand.short_strike_usd, cand.long_strike_usd, s_t_sim, qty_btc=qty)
        pm = los > 0.0
        n_br = int(pm.sum())
        p_f = n_br / n_pool
        d_s: float | None = float(los[pm].mean()) if n_br > 0 else None
        r_e = float(los.mean())
        sl_lim: list[str] = []
        tot = float(los.sum())
        if n_br == 0:
            sl_lim.append(f"{side}_zero_historical_payout_scenarios_nonzero_tail_risk")
            t1 = t3 = 0.0
        else:
            desc = np.sort(los[pm])[::-1]
            t1 = float(desc[0] / tot)
            t3 = float(desc[:3].sum() / tot)
            if n_br < MIN_PAYOUT_COUNT_VALID:
                sl_lim.append(f"{side}_low_payout_support:{n_br}<{MIN_PAYOUT_COUNT_VALID}")
            if t1 > MAX_TOP1_SHARE_VALID:
                sl_lim.append(f"{side}_high_top1_share:{t1:.3f}")
            if t3 > MAX_TOP3_SHARE_VALID:
                sl_lim.append(f"{side}_high_top3_share:{t3:.3f}")
        limited.extend(sl_lim)
        los_asc = np.sort(los)
        k95 = max(1, int(math.floor(0.05 * n_pool)))
        q95_btc = float(np.quantile(los_asc, 0.95))
        es95_btc = float(los_asc[-k95:].mean())
        z_dist = math.log(s0 / cand.short_strike_usd) / sig16_rel if side == "put" else math.log(cand.short_strike_usd / s0) / sig16_rel
        minimal = {
            "short_strike_usd": float(cand.short_strike_usd),
            "long_strike_usd": float(cand.long_strike_usd),
            "width_usd": abs(float(cand.short_strike_usd) - float(cand.long_strike_usd)),
            "payout_frequency": p_f,
            "conditional_mean_liability_btc": d_s,
            "expected_liability_btc": r_e,
            "tail_es95_liability_btc": es95_btc,
            "display_rounded": {
                "payout_frequency_pct": 0.0 if n_br == 0 else max(0.1, round(p_f * 100.0, 1)),
                "conditional_mean_liability_ubtc": _round_ubtc(d_s) if d_s is not None else None,
                "expected_liability_ubtc": _round_ubtc(r_e),
                "tail_es95_liability_ubtc": _round_ubtc(es95_btc),
            },
        }
        audit = {
            "payout_count": n_br,
            "pool_n": n_pool,
            "top1_liability_share": round(t1, 4),
            "top3_liability_share": round(t3, 4),
            "q95_liability_btc": q95_btc,
            "z_distance_16h_log": round(z_dist, 4),
            "put_unbounded_btc_note": (side == "put"),
            "call_exact_max_liability_btc": round(qty * (cand.long_strike_usd - cand.short_strike_usd) / cand.long_strike_usd, 8) if side == "call" else None,
            "side_limited_reasons": sl_lim,
        }
        return minimal, audit

    put_min, put_aud = _side("put", p_c)
    call_min, call_aud = _side("call", c_c)
    status = "LIMITED" if limited else "VALID"
    return {
        "contract_version": CONTRACT_VERSION,
        "distribution_method": DISTRIBUTION_METHOD,
        "minimal_evidence": {
            "quality_status": status,
            "blocks_player_decision": False,
            "as_of_utc": as_of_dt.isoformat().replace("+00:00", "Z"),
            "expiry_utc": exp_dt.isoformat().replace("+00:00", "Z"),
            "horizon_hours": round(rem_h, 4),
            "entry_dow_utc": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][dow],
            "standard_qty_btc": qty,
            "har_scale_16h_ann": round(vol_ann, 6),
            "har_scale_16h_rel": round(sig16_rel, 6),
            "rv_1d_over_har_ratio": round(har_ratio, 4),
            "rv_1d_over_rv14_ratio": round(rv_ratio, 4) if rv_ratio is not None else None,
            "put": put_min,
            "call": call_min,
            "epistemic_statement": EPISTEMIC_STATEMENT_ZH,
        },
        "audit_diagnostics": {
            "quality_status": status,
            "unavailable_reasons": [],
            "limited_reasons": limited,
            "har_var_16h_ann": round(var_ann, 6),
            "z_pool_mean_removed": round(z_mean, 6),
            "z_pool_std": round(float(np.std(z_cent, ddof=1)), 6),
            "pool_id": pool.pool_id,
            "pool_version": pool.pool_version,
            "pool_sha256": pool.pool_sha256.upper(),
            "pool_n": n_pool,
            "put": put_aud,
            "call": call_aud,
            "compute_latency_us": round((time.perf_counter() - t0) * 1e6, 2),
        },
    }
