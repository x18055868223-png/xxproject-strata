"""FHS-HARDENING v1.1 — Minimal, Deterministic, Hardened Historical Liability Prior Core.

Single source of truth for Deribit BTC inverse daily_r16 vertical spread historical liability prior:
  - Frequency:          P_a = P_FHS(L_a > 0)
  - Severity:           D_a = E_FHS[L_a | L_a > 0]   (None if no payout scenarios; NEVER 0.0)
  - Expected Liability: R_a = E_FHS[L_a] = P_a * D_a

Strictly separates `player_facing_prior` (minimal neutral historical prior) from `audit_diagnostics`.
Fail-closed to `UNAVAILABLE` on invalid, stale, wrong-session/horizon, degenerate, or causally compromised inputs.
Never emits side recommendations, risk scores, utility weights, or trading actions.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from typing import Any, Literal, Mapping, Sequence

import numpy as np

CONTRACT_VERSION = "fhs_historical_liability_prior@1.1.0"
DISTRIBUTION_METHOD = "FHS_14D_CENTERED_DERIBIT_INDEX_R16"

STANDARD_QTY_BTC = 0.1
EXPECTED_CONTRACT_SIZE_BTC = 1.0
MIN_TRADE_AMOUNT_BTC = 0.1
SQRT_16_24 = math.sqrt(16.0 / 24.0)

# Empirically grounded applicability boundaries (frozen from FH-1 / FH-2 / Review M4):
# - Deribit daily options expire strictly at 08:00:00Z.
# - V2 daily_r16 deal timers run 16:02..16:17Z (remaining horizon 15.72h..15.97h) -> VALID in [15.70h, 16.05h].
# - Late deal / reply grace 16:18..17:00Z (remaining horizon 15.0h..15.70h) -> LIMITED (conservative 16h envelope).
# - Outside [15.0h, 16.05h] or non-08:00:00Z expiry -> UNAVAILABLE.
VERIFIED_HORIZON_VALID_MIN_H = 15.70
VERIFIED_HORIZON_VALID_MAX_H = 16.05
VERIFIED_HORIZON_LIMITED_MIN_H = 15.00

MIN_POOL_SIZE_HARD = 240
MIN_POOL_STD_HARD = 1e-6
MIN_PAYOUT_COUNT_VALID = 20
MAX_TOP1_SHARE_VALID = 0.35
MAX_TOP3_SHARE_VALID = 0.65

SIGMA14_HARD_MIN = 0.005     # Below -> UNAVAILABLE (corrupted/frozen vol)
SIGMA14_HARD_MAX = 0.180     # Above -> UNAVAILABLE (far outside calibrated support)
SIGMA14_SUPPORT_LO = 0.009   # Historical Dev p01 edge -> LIMITED
SIGMA14_SUPPORT_HI = 0.050   # Historical Dev max edge -> LIMITED
RV_RATIO_LIMITED_THRESHOLD = 1.5  # rv_1d_24h / sigma_14d_24h > 1.5 -> LIMITED (vol-spike lag)

DEFAULT_MAX_PRICE_AGE_SEC = 300.0
DEFAULT_MAX_VOL_AGE_SEC = 3900.0  # 1h closed bar + 5m ingest grace

SUPPORTED_CAUSALITY_MODES = ("LIVE_ONLINE_ASOF", "RESEARCH_14D_PURGE")
QUALITY_STATES = ("VALID", "LIMITED", "UNAVAILABLE")

_DERIBIT_OPT_RE = re.compile(r"^BTC-(\d{1,2})([A-Z]{3})(\d{2})-(\d+(?:\.\d+)?)-([PC])$")
_MONTHS = {m: i for i, m in enumerate(
    ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"), 1
)}

EPISTEMIC_STATEMENT_ZH = (
    "基于波动率过滤的历史经验分布及当前候选的精确逆向责任映射。"
    "未经牌手选边筛选，仅描述到期赔付责任，不包含对当期局部结构的独立预测、市场补偿及主动退出效果。"
)


def strict_json_loads(raw_text: str) -> Any:
    """Parse strict RFC-8259 JSON, rejecting non-standard NaN/Infinity/-Infinity tokens."""
    def _reject_constant(token: str) -> Any:
        raise ValueError(f"Non-standard JSON constant rejected: {token}")
    return json.loads(raw_text, parse_constant=_reject_constant)


def compute_pool_sha256(values: Sequence[float] | np.ndarray) -> str:
    """Canonical SHA-256 over contiguous little-endian float64 residual vector."""
    arr = np.ascontiguousarray(np.asarray(values, dtype="<f8"))
    if arr.ndim != 1 or len(arr) == 0 or np.any(~np.isfinite(arr)):
        raise ValueError("Residual pool must be a non-empty 1D finite numeric array")
    return hashlib.sha256(arr.tobytes()).hexdigest().upper()


def _canonical_json_sha256(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest().upper()


def _is_bool_like(v: Any) -> bool:
    return isinstance(v, (bool, np.bool_))


def _is_pos_finite(v: Any) -> bool:
    if v is None or _is_bool_like(v) or isinstance(v, str):
        return False
    try:
        f = float(v)
    except (TypeError, ValueError):
        return False
    return math.isfinite(f) and f > 0.0


def _parse_utc_iso(ts: Any) -> datetime | None:
    if not isinstance(ts, str) or not ts.strip():
        return None
    s = ts.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        return None
    if dt.tzinfo is None:
        return None
    return dt.astimezone(timezone.utc)


def _to_decimal_strict(v: Any, name: str) -> Decimal:
    if v is None or _is_bool_like(v):
        raise ValueError(f"{name} must be a finite numeric value, got {v!r}")
    try:
        if isinstance(v, Decimal):
            d = v
        elif isinstance(v, float):
            if not math.isfinite(v):
                raise ValueError(f"{name} must be finite, got {v!r}")
            d = Decimal(repr(v))
        elif isinstance(v, (int, np.integer)):
            d = Decimal(int(v))
        elif isinstance(v, np.floating):
            fv = float(v)
            if not math.isfinite(fv):
                raise ValueError(f"{name} must be finite, got {v!r}")
            d = Decimal(repr(fv))
        elif isinstance(v, str):
            d = Decimal(v.strip())
        else:
            raise ValueError(f"{name} has unsupported type {type(v).__name__}")
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{name} cannot be converted to finite Decimal: {v!r}") from exc
    if not d.is_finite():
        raise ValueError(f"{name} must be finite, got {v!r}")
    return d


def inverse_spread_liability_decimal(
    side: Literal["put", "call"],
    short_strike_usd: float | Decimal | int,
    long_strike_usd: float | Decimal | int,
    settlement_usd: float | Decimal | int,
    *,
    qty_btc: float | Decimal | int = Decimal("0.1"),
) -> Decimal:
    """Independent exact Decimal scalar formula: q * min(w, max(0, +/- (S_T - K_s))) / S_T."""
    ks = _to_decimal_strict(short_strike_usd, "short_strike_usd")
    kl = _to_decimal_strict(long_strike_usd, "long_strike_usd")
    st = _to_decimal_strict(settlement_usd, "settlement_usd")
    q = _to_decimal_strict(qty_btc, "qty_btc")
    if st <= 0 or q <= 0:
        raise ValueError("settlement_usd and qty_btc must be strictly positive")
    if side == "put":
        if not (0 < kl < ks):
            raise ValueError("Put credit spread requires 0 < long_strike_usd < short_strike_usd")
        pay_usd = min(ks - kl, max(Decimal("0"), ks - st))
    elif side == "call":
        if not (0 < ks < kl):
            raise ValueError("Call credit spread requires 0 < short_strike_usd < long_strike_usd")
        pay_usd = min(kl - ks, max(Decimal("0"), st - ks))
    else:
        raise ValueError(f"Unsupported side: {side!r}")
    return q * pay_usd / st


def inverse_spread_liability_btc(
    side: Literal["put", "call"],
    short_strike_usd: float,
    long_strike_usd: float,
    settlement_usd: np.ndarray | Sequence[float] | float,
    *,
    qty_btc: float = STANDARD_QTY_BTC,
) -> np.ndarray:
    """Vectorized exact Deribit inverse BTC vertical spread terminal liability."""
    if not _is_pos_finite(qty_btc):
        raise ValueError(f"qty_btc must be positive finite, got {qty_btc!r}")
    if not _is_pos_finite(short_strike_usd) or not _is_pos_finite(long_strike_usd):
        raise ValueError("strikes must be positive finite")
    if _is_bool_like(settlement_usd) or isinstance(settlement_usd, str):
        raise ValueError(f"settlement_usd must be numeric, got {settlement_usd!r}")
    if isinstance(settlement_usd, (list, tuple)) and any(_is_bool_like(x) or isinstance(x, str) or x is None for x in settlement_usd):
        raise ValueError("settlement_usd must not contain boolean, string, or null values")
    raw_arr = np.asarray(settlement_usd)
    if raw_arr.dtype == np.bool_ or raw_arr.dtype.kind in ("U", "S", "O"):
        # Check object arrays for booleans or non-numeric entries before casting
        if raw_arr.dtype == np.bool_ or any(_is_bool_like(x) or isinstance(x, str) or x is None for x in raw_arr.ravel()):
            raise ValueError("settlement_usd must not contain boolean, string, or null values")
    try:
        st = np.asarray(raw_arr, dtype=np.float64)
    except (TypeError, ValueError) as exc:
        raise ValueError("settlement_usd must be numeric") from exc
    if st.size == 0 or np.any(~np.isfinite(st)) or np.any(st <= 0.0):
        raise ValueError("settlement_usd must be non-empty, strictly positive, and finite")
    ks = float(short_strike_usd)
    kl = float(long_strike_usd)
    q = float(qty_btc)
    if side == "put":
        if not (0.0 < kl < ks):
            raise ValueError("Put credit spread requires 0 < long_strike_usd < short_strike_usd")
        pay_usd = np.minimum(ks - kl, np.maximum(0.0, ks - st))
    elif side == "call":
        if not (0.0 < ks < kl):
            raise ValueError("Call credit spread requires 0 < short_strike_usd < long_strike_usd")
        pay_usd = np.minimum(kl - ks, np.maximum(0.0, st - ks))
    else:
        raise ValueError(f"Unsupported side: {side!r}")
    with np.errstate(over="ignore", invalid="ignore"):
        res = q * pay_usd / st
    if np.any(~np.isfinite(res)):
        raise ValueError("inverse_spread_liability_btc overflowed to non-finite BTC liability")
    return res


def compute_bartlett_neff(values: np.ndarray, max_lag: int = 14) -> tuple[float, float]:
    """Compute Bartlett-kernel long-run variance ratio & effective sample size N_eff.

    Precondition: `values` must be ordered chronologically (1 observation per daily cycle).
    """
    x = np.asarray(values, dtype=np.float64)
    n = len(x)
    if n < 10:
        return float(n), 1.0
    xc = x - float(np.mean(x))
    var = float(np.dot(xc, xc))
    if var <= 0.0:
        return float(n), 1.0
    lrv_ratio = 1.0
    eff_lag = min(max_lag, n // 4)
    for k in range(1, eff_lag + 1):
        rk = float(np.dot(xc[:-k], xc[k:]) / var)
        w = 1.0 - k / (eff_lag + 1.0)
        lrv_ratio += 2.0 * w * rk
    lrv_ratio = max(lrv_ratio, 1.0)  # Never inflate N_eff above N
    return float(n / lrv_ratio), float(lrv_ratio)


def clopper_pearson_zero_upper_bound(n_eff: float, alpha: float = 0.05) -> float:
    """One-sided (1-alpha) exact upper bound on P when 0 events observed in N_eff trials: 1 - alpha^(1/N_eff)."""
    if n_eff <= 0.0:
        return 1.0
    return float(1.0 - (alpha ** (1.0 / n_eff)))


@dataclass(frozen=True)
class EmpiricalResidualPool:
    """Chronologically ordered historical standardized 16h Deribit residual pool."""
    pool_id: str
    pool_version: str
    source_tag: str
    horizon_tag: str  # Must be "daily_r16_16h"
    causality_mode: str  # "LIVE_ONLINE_ASOF" | "RESEARCH_14D_PURGE"
    pool_cutoff_utc: str
    pool_max_label_available_utc: str
    pool_sha256: str
    n_samples: int
    z_residuals: tuple[float, ...]  # Chronologically ordered by delivery_ts_utc ascending
    selection_unconditioned: bool = True


@dataclass(frozen=True)
class SpreadCandidate:
    short_strike_usd: float
    long_strike_usd: float
    short_instrument: str | None = None
    long_instrument: str | None = None
    contract_size_btc: float = EXPECTED_CONTRACT_SIZE_BTC
    min_trade_amount_btc: float = MIN_TRADE_AMOUNT_BTC


@dataclass(frozen=True)
class FhsPriorInput:
    as_of_utc: str
    expiry_utc: str
    index_price_usd: float
    sigma_14d_24h: float
    put_candidate: SpreadCandidate
    call_candidate: SpreadCandidate
    pool: EmpiricalResidualPool
    qty_btc: float = STANDARD_QTY_BTC
    enforce_standard_qty_01: bool = True
    rv_1d_24h: float | None = None
    price_observed_utc: str | None = None
    vol_observed_utc: str | None = None
    max_price_age_sec: float = DEFAULT_MAX_PRICE_AGE_SEC
    max_vol_age_sec: float = DEFAULT_MAX_VOL_AGE_SEC
    data_source_tag: str = "DERIBIT_BTC_USD_INDEX"


def _unavailable_response(
    *,
    as_of_utc: str,
    expiry_utc: str,
    qty_btc: Any,
    reasons: list[str],
    pool_version: str | None,
    pool_sha256: str | None,
    latency_us: float,
    extra_audit: dict[str, Any] | None = None,
) -> dict[str, Any]:
    clean_qty = float(qty_btc) if _is_pos_finite(qty_btc) else None
    return {
        "contract_version": CONTRACT_VERSION,
        "distribution_method": DISTRIBUTION_METHOD,
        "player_facing_prior": {
            "quality_status": "UNAVAILABLE",
            "blocks_player_decision": False,
            "as_of_utc": as_of_utc,
            "expiry_utc": expiry_utc,
            "horizon_hours": None,
            "standard_qty_btc": clean_qty,
            "distribution_version": pool_version,
            "put": None,
            "call": None,
            "epistemic_statement": EPISTEMIC_STATEMENT_ZH,
        },
        "audit_diagnostics": {
            "quality_status": "UNAVAILABLE",
            "unavailable_reasons": reasons,
            "limited_reasons": [],
            "pool_version": pool_version,
            "pool_sha256": pool_sha256,
            "compute_latency_us": round(latency_us, 2),
            **(extra_audit or {}),
        },
    }


def _validate_instrument_name(
    inst_name: Any,
    *,
    side: Literal["put", "call"],
    expected_strike: float,
    expiry_dt: datetime | None,
    leg_label: str,
) -> list[str]:
    if inst_name is None:
        return []
    if not isinstance(inst_name, str) or not inst_name.strip():
        return [f"invalid_{side}_{leg_label}_instrument_name"]
    m = _DERIBIT_OPT_RE.fullmatch(inst_name.strip())
    if m is None or m.group(2) not in _MONTHS:
        return [f"malformed_{side}_{leg_label}_instrument_name:{inst_name}"]
    day_s, mon_s, yr_s, strike_s, opt_char = m.groups()
    errs: list[str] = []
    expected_char = "P" if side == "put" else "C"
    if opt_char != expected_char:
        errs.append(f"{side}_{leg_label}_instrument_side_mismatch:{inst_name}")
    if not math.isclose(float(strike_s), expected_strike, rel_tol=0.0, abs_tol=1e-9):
        errs.append(f"{side}_{leg_label}_instrument_strike_mismatch:{inst_name}!={expected_strike}")
    try:
        inst_exp = datetime(2000 + int(yr_s), _MONTHS[mon_s], int(day_s), 8, 0, 0, tzinfo=timezone.utc)
    except ValueError:
        errs.append(f"{side}_{leg_label}_instrument_invalid_date:{inst_name}")
    else:
        if expiry_dt is not None and inst_exp != expiry_dt:
            errs.append(f"{side}_{leg_label}_instrument_expiry_mismatch:{inst_name}")
    return errs


def _validate_candidate(
    side: Literal["put", "call"], cand: SpreadCandidate | None, qty_btc: float, expiry_dt: datetime | None
) -> list[str]:
    errs: list[str] = []
    if cand is None or not isinstance(cand, SpreadCandidate):
        return [f"missing_{side}_candidate"]
    if not _is_pos_finite(cand.short_strike_usd):
        errs.append(f"invalid_{side}_short_strike_usd")
    if not _is_pos_finite(cand.long_strike_usd):
        errs.append(f"invalid_{side}_long_strike_usd")
    if not _is_pos_finite(cand.contract_size_btc) or not math.isclose(
        float(cand.contract_size_btc), EXPECTED_CONTRACT_SIZE_BTC, rel_tol=0.0, abs_tol=1e-12
    ):
        errs.append(f"unsupported_{side}_contract_size_btc")
    if not _is_pos_finite(cand.min_trade_amount_btc) or qty_btc + 1e-12 < float(cand.min_trade_amount_btc):
        errs.append(f"qty_below_{side}_min_trade_amount_btc")
    if not errs:
        ks, kl = float(cand.short_strike_usd), float(cand.long_strike_usd)
        if side == "put" and not (0.0 < kl < ks):
            errs.append("invalid_put_strike_ordering_requires_kl_lt_ks")
        if side == "call" and not (0.0 < ks < kl):
            errs.append("invalid_call_strike_ordering_requires_ks_lt_kl")
        errs.extend(_validate_instrument_name(cand.short_instrument, side=side, expected_strike=ks, expiry_dt=expiry_dt, leg_label="short"))
        errs.extend(_validate_instrument_name(cand.long_instrument, side=side, expected_strike=kl, expiry_dt=expiry_dt, leg_label="long"))
    return errs


def _round_ubtc_honest(val_btc: float) -> int:
    """Round uBTC to display precision commensurate with statistical SE (nearest 10 uBTC when >= 100)."""
    ubtc = val_btc * 1e6
    if ubtc >= 100.0:
        return int(round(ubtc / 10.0) * 10)
    return int(round(ubtc))


def evaluate_fhs_prior(inp: FhsPriorInput) -> dict[str, Any]:
    """Deterministically evaluate the hardened historical liability prior (fail-closed)."""
    t0 = time.perf_counter()
    unavail_reasons: list[str] = []
    limited_reasons: list[str] = []

    is_pool_obj = isinstance(inp.pool, EmpiricalResidualPool)
    pool_ver = inp.pool.pool_version if (is_pool_obj and isinstance(inp.pool.pool_version, str)) else None
    pool_sha = inp.pool.pool_sha256.upper() if (is_pool_obj and isinstance(inp.pool.pool_sha256, str)) else None
    causality_mode = inp.pool.causality_mode if (is_pool_obj and isinstance(inp.pool.causality_mode, str)) else None

    # 1. Timestamps, exact 08:00:00Z Deribit expiry clock & verified daily_r16 horizon gate
    as_of_dt = _parse_utc_iso(inp.as_of_utc)
    expiry_dt = _parse_utc_iso(inp.expiry_utc)
    rem_hours: float | None = None
    if as_of_dt is None or expiry_dt is None:
        unavail_reasons.append("invalid_or_missing_utc_timestamps")
    else:
        # C1: Lock exact Deribit daily expiry clock (08:00:00Z) so wrong UTC sessions cannot masquerade as daily_r16
        if not (expiry_dt.hour == 8 and expiry_dt.minute == 0 and expiry_dt.second == 0 and expiry_dt.microsecond == 0):
            unavail_reasons.append(f"unsupported_expiry_clock_requires_0800z:{expiry_dt.strftime('%H:%M:%SZ')}")
        rem_hours = (expiry_dt - as_of_dt).total_seconds() / 3600.0
        if rem_hours <= 0.0:
            unavail_reasons.append("contract_expired_or_non_positive_horizon")
        elif rem_hours < VERIFIED_HORIZON_LIMITED_MIN_H or rem_hours > VERIFIED_HORIZON_VALID_MAX_H:
            unavail_reasons.append(
                f"unsupported_horizon_outside_verified_r16_window:{rem_hours:.4f}h_not_in_[{VERIFIED_HORIZON_LIMITED_MIN_H},{VERIFIED_HORIZON_VALID_MAX_H}]"
            )
        elif rem_hours < VERIFIED_HORIZON_VALID_MIN_H:
            limited_reasons.append(f"horizon_in_late_deal_or_reply_grace_window:{rem_hours:.4f}h")

        # C2: Validate staleness thresholds strictly before comparison, and require observation clocks in LIVE_ONLINE_ASOF
        if not _is_pos_finite(inp.max_price_age_sec):
            unavail_reasons.append("invalid_max_price_age_sec")
        if not _is_pos_finite(inp.max_vol_age_sec):
            unavail_reasons.append("invalid_max_vol_age_sec")

        if inp.price_observed_utc is None:
            if causality_mode == "LIVE_ONLINE_ASOF":
                unavail_reasons.append("missing_price_observed_utc_required_in_live_mode")
        else:
            p_dt = _parse_utc_iso(inp.price_observed_utc)
            if p_dt is None:
                unavail_reasons.append("invalid_price_observed_utc")
            elif _is_pos_finite(inp.max_price_age_sec):
                age_s = (as_of_dt - p_dt).total_seconds()
                if age_s < -5.0:
                    unavail_reasons.append("future_price_observed_timestamp")
                elif age_s > float(inp.max_price_age_sec):
                    unavail_reasons.append(f"stale_index_price:{age_s:.1f}s>{float(inp.max_price_age_sec)}s")

        if inp.vol_observed_utc is None:
            if causality_mode == "LIVE_ONLINE_ASOF":
                unavail_reasons.append("missing_vol_observed_utc_required_in_live_mode")
        else:
            v_dt = _parse_utc_iso(inp.vol_observed_utc)
            if v_dt is None:
                unavail_reasons.append("invalid_vol_observed_utc")
            elif _is_pos_finite(inp.max_vol_age_sec):
                age_s = (as_of_dt - v_dt).total_seconds()
                if age_s < -5.0:
                    unavail_reasons.append("future_vol_observed_timestamp")
                elif age_s > float(inp.max_vol_age_sec):
                    unavail_reasons.append(f"stale_volatility_estimate:{age_s:.1f}s>{float(inp.max_vol_age_sec)}s")

    # 2. Quantity, index price, candidates, and volatility checks
    if not _is_pos_finite(inp.qty_btc):
        unavail_reasons.append("invalid_qty_btc")
        qty = float("nan")
    else:
        qty = float(inp.qty_btc)
        if inp.enforce_standard_qty_01 and not math.isclose(qty, STANDARD_QTY_BTC, rel_tol=0.0, abs_tol=1e-12):
            unavail_reasons.append(f"non_standard_business_qty_btc:{qty}!=0.1")

    if not _is_pos_finite(inp.index_price_usd):
        unavail_reasons.append("invalid_index_price_usd")
    if not _is_pos_finite(inp.sigma_14d_24h):
        unavail_reasons.append("invalid_sigma_14d_24h")
    else:
        sig14 = float(inp.sigma_14d_24h)
        if sig14 < SIGMA14_HARD_MIN or sig14 > SIGMA14_HARD_MAX:
            unavail_reasons.append(f"volatility_outside_calibrated_support:{sig14:.6f}")
        elif sig14 < SIGMA14_SUPPORT_LO or sig14 > SIGMA14_SUPPORT_HI:
            limited_reasons.append(f"volatility_near_historical_support_edge:{sig14:.6f}")

    if inp.rv_1d_24h is not None:
        if not _is_pos_finite(inp.rv_1d_24h):
            unavail_reasons.append("invalid_rv_1d_24h")

    if math.isfinite(qty):
        unavail_reasons.extend(_validate_candidate("put", inp.put_candidate, qty, expiry_dt))
        unavail_reasons.extend(_validate_candidate("call", inp.call_candidate, qty, expiry_dt))

    # 3. Historical residual pool integrity, non-degeneracy & causality checks
    z_arr: np.ndarray | None = None
    pool_age_days: float | None = None
    if inp.pool is None or not isinstance(inp.pool, EmpiricalResidualPool):
        unavail_reasons.append("missing_empirical_residual_pool")
    else:
        p = inp.pool
        if p.horizon_tag != "daily_r16_16h":
            unavail_reasons.append(f"unsupported_pool_horizon_tag:{p.horizon_tag}")
        if p.selection_unconditioned is not True:
            unavail_reasons.append("pool_conditioned_on_selection_or_exit_prohibited")
        if p.causality_mode not in SUPPORTED_CAUSALITY_MODES:
            unavail_reasons.append(f"unsupported_causality_mode:{p.causality_mode}")
        if not isinstance(p.pool_sha256, str) or not p.pool_sha256.strip():
            unavail_reasons.append("missing_or_invalid_pool_sha256")

        z_raw: np.ndarray | None = None
        if isinstance(p.z_residuals, (tuple, list)):
            if not any(_is_bool_like(x) or isinstance(x, str) or x is None for x in p.z_residuals):
                try:
                    z_raw = np.asarray(p.z_residuals, dtype=np.float64)
                except (TypeError, ValueError):
                    z_raw = None
        elif isinstance(p.z_residuals, np.ndarray):
            raw_seq = p.z_residuals
            if raw_seq.dtype != np.bool_ and raw_seq.dtype.kind not in ("U", "S") and not any(
                _is_bool_like(x) or isinstance(x, str) or x is None for x in raw_seq.ravel()
            ):
                try:
                    z_raw = np.asarray(raw_seq, dtype=np.float64)
                except (TypeError, ValueError):
                    z_raw = None
        if z_raw is None or z_raw.ndim != 1 or len(z_raw) == 0 or np.any(~np.isfinite(z_raw)):
            unavail_reasons.append("corrupted_or_nonfinite_residual_pool")
        elif len(z_raw) < MIN_POOL_SIZE_HARD:
            unavail_reasons.append(f"insufficient_pool_size:{len(z_raw)}<{MIN_POOL_SIZE_HARD}")
        elif float(np.std(z_raw)) <= MIN_POOL_STD_HARD:
            unavail_reasons.append("degenerate_zero_variance_residual_pool")
        elif p.n_samples != len(z_raw):
            unavail_reasons.append(f"pool_n_samples_mismatch:{p.n_samples}!={len(z_raw)}")
        elif isinstance(p.pool_sha256, str) and p.pool_sha256.strip():
            actual_sha = compute_pool_sha256(z_raw)
            if actual_sha != p.pool_sha256.upper():
                unavail_reasons.append("pool_sha256_mismatch")
            else:
                z_arr = z_raw

        cutoff_dt = _parse_utc_iso(p.pool_cutoff_utc)
        max_lbl_dt = _parse_utc_iso(p.pool_max_label_available_utc)
        if cutoff_dt is None or max_lbl_dt is None:
            unavail_reasons.append("invalid_pool_timestamps")
        elif as_of_dt is not None:
            pool_age_days = round((as_of_dt - max_lbl_dt).total_seconds() / 86400.0, 2)
            if max_lbl_dt > as_of_dt or cutoff_dt > as_of_dt or max_lbl_dt > cutoff_dt:
                unavail_reasons.append("causal_future_leak_in_residual_pool")
            if p.causality_mode == "RESEARCH_14D_PURGE":
                purge_limit = as_of_dt - timedelta(days=14)
                if max_lbl_dt > purge_limit or cutoff_dt > purge_limit:
                    unavail_reasons.append("research_14d_purge_violated")

    if unavail_reasons:
        return _unavailable_response(
            as_of_utc=str(inp.as_of_utc),
            expiry_utc=str(inp.expiry_utc),
            qty_btc=inp.qty_btc,
            reasons=unavail_reasons,
            pool_version=pool_ver,
            pool_sha256=pool_sha,
            latency_us=(time.perf_counter() - t0) * 1e6,
        )

    assert z_arr is not None and rem_hours is not None and as_of_dt is not None and expiry_dt is not None
    s0 = float(inp.index_price_usd)
    sig14 = float(inp.sigma_14d_24h)
    sig16 = sig14 * SQRT_16_24

    # Volatility regime shift check (M3: missing rv_1d_24h in LIVE_ONLINE_ASOF degrades to LIMITED, never silent VALID)
    rv_ratio: float | None = None
    if inp.rv_1d_24h is None:
        if inp.pool.causality_mode == "LIVE_ONLINE_ASOF":
            limited_reasons.append("missing_rv_1d_vol_regime_unverified")
    else:
        rv_ratio = float(inp.rv_1d_24h) / sig14
        if rv_ratio > RV_RATIO_LIMITED_THRESHOLD:
            limited_reasons.append(f"rapid_volatility_regime_shift_rv_ratio:{rv_ratio:.3f}>{RV_RATIO_LIMITED_THRESHOLD}")

    # Strict OTM check (mathematically valid even if ITM, but outside standard underwriting domain -> LIMITED)
    if float(inp.put_candidate.short_strike_usd) >= s0:
        limited_reasons.append("put_short_strike_not_strictly_otm")
    if float(inp.call_candidate.short_strike_usd) <= s0:
        limited_reasons.append("call_short_strike_not_strictly_otm")

    # Shared historical scenario distribution (identical for Put and Call!) with overflow/underflow guard (C3)
    z_mean_removed = float(np.mean(z_arr))
    z_centered = z_arr - z_mean_removed
    scaled_log_r = sig16 * z_centered
    with np.errstate(over="ignore", under="ignore", invalid="ignore"):
        s_t_scenarios = s0 * np.exp(scaled_log_r)
    if np.any(~np.isfinite(s_t_scenarios)) or np.any(s_t_scenarios <= 0.0):
        return _unavailable_response(
            as_of_utc=as_of_dt.isoformat().replace("+00:00", "Z"),
            expiry_utc=expiry_dt.isoformat().replace("+00:00", "Z"),
            qty_btc=qty,
            reasons=["scenario_price_overflow_or_underflow"],
            pool_version=pool_ver,
            pool_sha256=pool_sha,
            latency_us=(time.perf_counter() - t0) * 1e6,
        )

    n_pool = int(len(z_centered))
    neff_z, lrv_z = compute_bartlett_neff(z_centered)

    def _eval_side(side: Literal["put", "call"], cand: SpreadCandidate) -> tuple[dict[str, Any], dict[str, Any], list[str]]:
        ks = float(cand.short_strike_usd)
        kl = float(cand.long_strike_usd)
        losses = inverse_spread_liability_btc(side, ks, kl, s_t_scenarios, qty_btc=qty)
        pos_mask = losses > 0.0
        n_br = int(np.sum(pos_mask))
        p_freq = n_br / n_pool
        d_sev: float | None = float(np.mean(losses[pos_mask])) if n_br > 0 else None
        r_exp = float(np.mean(losses))  # Exact identity: R = P * D (0.0 when n_br == 0)

        side_limits: list[str] = []
        tot_loss = float(np.sum(losses))
        if not math.isfinite(tot_loss) or not math.isfinite(r_exp) or (d_sev is not None and not math.isfinite(d_sev)):
            raise ValueError(f"{side}_liability_overflow_non_finite")

        if n_br == 0:
            side_limits.append(f"{side}_zero_historical_payout_scenarios_nonzero_tail_risk")
            top1_share = 0.0
            top3_share = 0.0
        else:
            desc = np.sort(losses[pos_mask])[::-1]
            top1_share = float(desc[0] / tot_loss)
            top3_share = float(np.sum(desc[:3]) / tot_loss)
            if n_br < MIN_PAYOUT_COUNT_VALID:
                side_limits.append(f"{side}_low_payout_sample_support:{n_br}<{MIN_PAYOUT_COUNT_VALID}")
            if top1_share > MAX_TOP1_SHARE_VALID:
                side_limits.append(f"{side}_high_top1_tail_concentration:{top1_share:.3f}>{MAX_TOP1_SHARE_VALID}")
            if top3_share > MAX_TOP3_SHARE_VALID:
                side_limits.append(f"{side}_high_top3_tail_concentration:{top3_share:.3f}>{MAX_TOP3_SHARE_VALID}")

        neff_br, lrv_br = compute_bartlett_neff(pos_mask.astype(np.float64)) if n_br > 0 else (neff_z, lrv_z)
        se_p_iid = math.sqrt(p_freq * (1.0 - p_freq) / n_pool)
        se_p_hac = math.sqrt(p_freq * (1.0 - p_freq) / max(neff_br, 1.0))
        cp95_zero_ub = clopper_pearson_zero_upper_bound(neff_z, alpha=0.05) if n_br == 0 else None
        # m2: Exact log-return distance matching s0 * exp(sig16 * z)
        z_dist = math.log(s0 / ks) / sig16 if side == "put" else math.log(ks / s0) / sig16

        # m1: Display rounding commensurate with estimation SE; never display 0.0% when n_br > 0
        pct_display = 0.0 if n_br == 0 else max(0.1, round(p_freq * 100.0, 1))
        player_side = {
            "short_strike_usd": ks,
            "long_strike_usd": kl,
            "width_usd": abs(ks - kl),
            "short_instrument": cand.short_instrument,
            "long_instrument": cand.long_instrument,
            "payout_frequency": p_freq,
            "conditional_mean_liability_btc": d_sev,
            "expected_liability_btc": r_exp,
            "display_rounded": {
                "payout_frequency_pct": pct_display,
                "conditional_mean_liability_ubtc": _round_ubtc_honest(d_sev) if d_sev is not None else None,
                "expected_liability_ubtc": _round_ubtc_honest(r_exp),
            },
        }
        audit_side = {
            "payout_count": n_br,
            "pool_n": n_pool,
            "neff_payout_indicator": round(neff_br, 1),
            "lrv_ratio_payout": round(lrv_br, 3),
            "payout_frequency_se_iid": round(se_p_iid, 6),
            "payout_frequency_se_hac": round(se_p_hac, 6),
            "zero_payout_cp95_upper_bound_neff": round(cp95_zero_ub, 6) if cp95_zero_ub is not None else None,
            "top1_liability_share": round(top1_share, 4),
            "top3_liability_share": round(top3_share, 4),
            "z_distance_16h_log": round(z_dist, 4),
            "put_unbounded_below_long_strike_note": (side == "put"),
            "call_exact_max_liability_btc": round(qty * (kl - ks) / kl, 8) if side == "call" else None,
            "side_limited_reasons": side_limits,
        }
        return player_side, audit_side, side_limits

    try:
        put_player, put_audit, put_lim = _eval_side("put", inp.put_candidate)
        call_player, call_audit, call_lim = _eval_side("call", inp.call_candidate)
    except ValueError as exc:
        return _unavailable_response(
            as_of_utc=as_of_dt.isoformat().replace("+00:00", "Z"),
            expiry_utc=expiry_dt.isoformat().replace("+00:00", "Z"),
            qty_btc=qty,
            reasons=[f"liability_numerical_overflow:{exc}"],
            pool_version=pool_ver,
            pool_sha256=pool_sha,
            latency_us=(time.perf_counter() - t0) * 1e6,
        )

    all_limited = [*limited_reasons, *put_lim, *call_lim]
    status = "LIMITED" if all_limited else "VALID"
    latency_us = (time.perf_counter() - t0) * 1e6

    # M5: Include ALL quality-affecting inputs in canonical input_sha256
    input_fingerprint = _canonical_json_sha256({
        "as_of_utc": as_of_dt.isoformat().replace("+00:00", "Z"),
        "expiry_utc": expiry_dt.isoformat().replace("+00:00", "Z"),
        "price_observed_utc": _parse_utc_iso(inp.price_observed_utc).isoformat().replace("+00:00", "Z") if inp.price_observed_utc else None,
        "vol_observed_utc": _parse_utc_iso(inp.vol_observed_utc).isoformat().replace("+00:00", "Z") if inp.vol_observed_utc else None,
        "index_price_usd": s0,
        "sigma_14d_24h": sig14,
        "rv_1d_24h": float(inp.rv_1d_24h) if inp.rv_1d_24h is not None else None,
        "qty_btc": qty,
        "data_source_tag": inp.data_source_tag,
        "put": [
            float(inp.put_candidate.short_strike_usd),
            float(inp.put_candidate.long_strike_usd),
            inp.put_candidate.short_instrument,
            inp.put_candidate.long_instrument,
        ],
        "call": [
            float(inp.call_candidate.short_strike_usd),
            float(inp.call_candidate.long_strike_usd),
            inp.call_candidate.short_instrument,
            inp.call_candidate.long_instrument,
        ],
        "pool_sha256": inp.pool.pool_sha256.upper(),
    })

    return {
        "contract_version": CONTRACT_VERSION,
        "distribution_method": DISTRIBUTION_METHOD,
        "player_facing_prior": {
            "quality_status": status,
            "blocks_player_decision": False,
            "as_of_utc": as_of_dt.isoformat().replace("+00:00", "Z"),
            "expiry_utc": expiry_dt.isoformat().replace("+00:00", "Z"),
            "horizon_hours": round(rem_hours, 4),
            "standard_qty_btc": qty,
            "distribution_version": inp.pool.pool_version,
            "put": put_player,
            "call": call_player,
            "epistemic_statement": EPISTEMIC_STATEMENT_ZH,
        },
        "audit_diagnostics": {
            "quality_status": status,
            "unavailable_reasons": [],
            "limited_reasons": all_limited,
            "input_sha256": input_fingerprint,
            "data_source_tag": inp.data_source_tag,
            "horizon_vol_scaling_mode": "FIXED_16H_CONSERVATIVE",
            "sigma_14d_24h": sig14,
            "sig16_rel": sig16,
            "rv_1d_to_sigma_14d_ratio": round(rv_ratio, 4) if rv_ratio is not None else None,
            "z_pool_mean_removed": round(z_mean_removed, 6),
            "pool_contract": {
                "pool_id": inp.pool.pool_id,
                "pool_version": inp.pool.pool_version,
                "source_tag": inp.pool.source_tag,
                "horizon_tag": inp.pool.horizon_tag,
                "causality_mode": inp.pool.causality_mode,
                "pool_cutoff_utc": inp.pool.pool_cutoff_utc,
                "pool_max_label_available_utc": inp.pool.pool_max_label_available_utc,
                "pool_age_days": pool_age_days,
                "pool_sha256": inp.pool.pool_sha256.upper(),
                "n_samples": n_pool,
                "neff_residuals": round(neff_z, 1),
                "lrv_ratio_residuals": round(lrv_z, 3),
            },
            "put": put_audit,
            "call": call_audit,
            "compute_latency_us": round(latency_us, 2),
        },
    }


def evaluate_fhs_prior_safe(inp: FhsPriorInput) -> dict[str, Any]:
    """Exception-safe wrapper: degrades to UNAVAILABLE on unexpected errors without crashing caller."""
    try:
        return evaluate_fhs_prior(inp)
    except Exception as exc:
        return _unavailable_response(
            as_of_utc=str(getattr(inp, "as_of_utc", "")),
            expiry_utc=str(getattr(inp, "expiry_utc", "")),
            qty_btc=getattr(inp, "qty_btc", None),
            reasons=[f"unexpected_runtime_error:{type(exc).__name__}"],
            pool_version=getattr(getattr(inp, "pool", None), "pool_version", None),
            pool_sha256=getattr(getattr(inp, "pool", None), "pool_sha256", None),
            latency_us=0.0,
        )


def load_pool_from_dict(raw: Mapping[str, Any]) -> EmpiricalResidualPool:
    if not isinstance(raw, Mapping):
        raise ValueError("pool payload must be a JSON object/mapping")
    raw_z = raw.get("z_residuals")
    if not isinstance(raw_z, (list, tuple)) or any(_is_bool_like(x) or isinstance(x, str) or x is None for x in raw_z):
        raise ValueError("pool z_residuals must be a list of finite numbers")
    # C4: Strict boolean parsing — NEVER bool("false") -> True!
    sel_uncond = raw.get("selection_unconditioned")
    if not isinstance(sel_uncond, bool):
        sel_uncond = False
    n_samples_raw = raw.get("n_samples")
    if isinstance(n_samples_raw, bool) or not isinstance(n_samples_raw, int):
        n_samples_val = -1
    else:
        n_samples_val = n_samples_raw
    return EmpiricalResidualPool(
        pool_id=str(raw.get("pool_id") or ""),
        pool_version=str(raw.get("pool_version") or ""),
        source_tag=str(raw.get("source_tag") or ""),
        horizon_tag=str(raw.get("horizon_tag") or ""),
        causality_mode=str(raw.get("causality_mode") or ""),
        pool_cutoff_utc=str(raw.get("pool_cutoff_utc") or ""),
        pool_max_label_available_utc=str(raw.get("pool_max_label_available_utc") or ""),
        pool_sha256=str(raw.get("pool_sha256") or ""),
        n_samples=n_samples_val,
        z_residuals=tuple(float(x) for x in raw_z),
        selection_unconditioned=sel_uncond,
    )


def evaluate_from_payload(
    payload: Any,
    *,
    default_pool: EmpiricalResidualPool | None = None,
    enforce_standard_qty_01: bool = True,
) -> dict[str, Any]:
    """JSON-boundary entrypoint for CLI and downstream integrations.

    `enforce_standard_qty_01` is controlled strictly by the host caller, NEVER overridable from untrusted JSON payload.
    """
    if not isinstance(payload, Mapping):
        return _unavailable_response(
            as_of_utc="",
            expiry_utc="",
            qty_btc=None,
            reasons=[f"malformed_payload_expected_object_got:{type(payload).__name__}"],
            pool_version=default_pool.pool_version if default_pool else None,
            pool_sha256=default_pool.pool_sha256.upper() if (default_pool and isinstance(default_pool.pool_sha256, str)) else None,
            latency_us=0.0,
        )
    try:
        pool_raw = payload.get("pool")
        pool = load_pool_from_dict(pool_raw) if pool_raw is not None else default_pool
        put_raw = payload.get("put_candidate")
        call_raw = payload.get("call_candidate")
        put_cand = (
            SpreadCandidate(
                short_strike_usd=put_raw.get("short_strike_usd"),
                long_strike_usd=put_raw.get("long_strike_usd"),
                short_instrument=put_raw.get("short_instrument"),
                long_instrument=put_raw.get("long_instrument"),
                contract_size_btc=put_raw.get("contract_size_btc", EXPECTED_CONTRACT_SIZE_BTC),
                min_trade_amount_btc=put_raw.get("min_trade_amount_btc", MIN_TRADE_AMOUNT_BTC),
            )
            if isinstance(put_raw, Mapping)
            else None
        )
        call_cand = (
            SpreadCandidate(
                short_strike_usd=call_raw.get("short_strike_usd"),
                long_strike_usd=call_raw.get("long_strike_usd"),
                short_instrument=call_raw.get("short_instrument"),
                long_instrument=call_raw.get("long_instrument"),
                contract_size_btc=call_raw.get("contract_size_btc", EXPECTED_CONTRACT_SIZE_BTC),
                min_trade_amount_btc=call_raw.get("min_trade_amount_btc", MIN_TRADE_AMOUNT_BTC),
            )
            if isinstance(call_raw, Mapping)
            else None
        )
        inp = FhsPriorInput(
            as_of_utc=str(payload.get("as_of_utc") or ""),
            expiry_utc=str(payload.get("expiry_utc") or ""),
            index_price_usd=payload.get("index_price_usd"),  # type: ignore[arg-type]
            sigma_14d_24h=payload.get("sigma_14d_24h"),  # type: ignore[arg-type]
            put_candidate=put_cand,  # type: ignore[arg-type]
            call_candidate=call_cand,  # type: ignore[arg-type]
            pool=pool,  # type: ignore[arg-type]
            qty_btc=payload.get("qty_btc", STANDARD_QTY_BTC),  # type: ignore[arg-type]
            enforce_standard_qty_01=bool(enforce_standard_qty_01),
            rv_1d_24h=payload.get("rv_1d_24h"),
            price_observed_utc=payload.get("price_observed_utc"),
            vol_observed_utc=payload.get("vol_observed_utc"),
            max_price_age_sec=payload.get("max_price_age_sec", DEFAULT_MAX_PRICE_AGE_SEC),  # type: ignore[arg-type]
            max_vol_age_sec=payload.get("max_vol_age_sec", DEFAULT_MAX_VOL_AGE_SEC),  # type: ignore[arg-type]
            data_source_tag=str(payload.get("data_source_tag") or "DERIBIT_BTC_USD_INDEX"),
        )
        return evaluate_fhs_prior_safe(inp)
    except Exception as exc:
        return _unavailable_response(
            as_of_utc=str(payload.get("as_of_utc") or ""),
            expiry_utc=str(payload.get("expiry_utc") or ""),
            qty_btc=payload.get("qty_btc"),
            reasons=[f"malformed_payload:{type(exc).__name__}:{exc}"],
            pool_version=default_pool.pool_version if default_pool else None,
            pool_sha256=default_pool.pool_sha256.upper() if (default_pool and isinstance(default_pool.pool_sha256, str)) else None,
            latency_us=0.0,
        )
