"""Comprehensive Non-Relaxed Regression Tests for FHS-HARDENING v1.2 (Extended 2022-11..2026-12 Pool).

Covers all v1.1 mathematical, adversarial (C1-C4, M1-M5, m1-m4, N1-N2), and v1.2 extended-coverage invariants:
  - Exact inverse-BTC math cross-check (Decimal vs vectorized vs V2 commercial_math vs V2 exec_contracts).
  - Extended frozen pool `Ext-1478` (2022-11-16..2026-12-02, 0 P3 rows, SHA-256 verified, 0 missing cycles).
  - Real CLI 1,223-cycle extended replay (`ORIG_590` + `NEW_633`) with `< 1e-15` Colab FH-EXT-2 parity.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

import numpy as np
import pytest

FH_ROOT = Path(r"C:\Users\Xu\.gemini\antigravity\scratch\xxproject-ofr-v1.0\fhs_hardening_v1")
IMPL_DIR = FH_ROOT / "implementation"
WORK_DIR = FH_ROOT / "work"
V2_TOOLS = Path(r"C:\Users\Xu\Documents\xxproject-v2\tools")

for p in (str(IMPL_DIR), str(V2_TOOLS)):
    if p not in sys.path:
        sys.path.insert(0, p)

import astra_commercial_math_v17 as v2_cm  # noqa: E402
import astra_exec_contracts_v1 as v2_ec  # noqa: E402
import fhs_prior_core as core  # noqa: E402


@pytest.fixture(scope="module")
def frozen_pool() -> core.EmpiricalResidualPool:
    pool_path = IMPL_DIR / "frozen_deribit_r16_pool_ext1478.json"
    assert pool_path.is_file(), "Run --build-frozen-pool before pytest"
    p = core.load_pool_from_dict(core.strict_json_loads(pool_path.read_text("utf-8")))
    assert p.n_samples == 1478
    return p


def _base_input(pool: core.EmpiricalResidualPool, **overrides) -> core.FhsPriorInput:
    kwargs = dict(
        as_of_utc="2026-12-03T16:00:00Z",
        expiry_utc="2026-12-04T08:00:00Z",
        index_price_usd=60000.0,
        sigma_14d_24h=0.022,
        put_candidate=core.SpreadCandidate(59000.0, 57000.0, "BTC-4DEC26-59000-P", "BTC-4DEC26-57000-P"),
        call_candidate=core.SpreadCandidate(61000.0, 63000.0, "BTC-4DEC26-61000-C", "BTC-4DEC26-63000-C"),
        pool=pool,
        qty_btc=0.1,
        rv_1d_24h=0.021,
        price_observed_utc="2026-12-03T15:59:30Z",
        vol_observed_utc="2026-12-03T16:00:00Z",
    )
    kwargs.update(overrides)
    return core.FhsPriorInput(**kwargs)


def test_exact_math_cross_verification_with_v2_and_decimal():
    grid = [
        ("put", 80000.0, 78000.0, 85000.0, 0.1),
        ("put", 80000.0, 78000.0, 80000.0, 0.1),
        ("put", 80000.0, 78000.0, 79000.0, 0.1),
        ("put", 80000.0, 78000.0, 78000.0, 0.1),
        ("put", 80000.0, 78000.0, 40000.0, 0.1),
        ("put", 80000.0, 78000.0, 1000.0, 0.1),
        ("call", 82000.0, 84000.0, 80000.0, 0.1),
        ("call", 82000.0, 84000.0, 82000.0, 0.1),
        ("call", 82000.0, 84000.0, 83000.0, 0.1),
        ("call", 82000.0, 84000.0, 84000.0, 0.1),
        ("call", 82000.0, 84000.0, 120000.0, 0.1),
        ("put", 80000.0, 78000.0, 77000.0, 0.5),
    ]
    for side, ks, kl, st, q in grid:
        l_dec = float(core.inverse_spread_liability_decimal(side, ks, kl, st, qty_btc=q))
        l_vec = float(core.inverse_spread_liability_btc(side, ks, kl, st, qty_btc=q))
        l_v2cm = float(v2_cm.inverse_spread_payout(side, ks, kl, st, quantity=q))
        l_v2ec = float(
            -(
                v2_ec.inverse_option_expiry_payoff_btc(side, v2_ec.D(ks), v2_ec.D(st), -v2_ec.D(q))
                + v2_ec.inverse_option_expiry_payoff_btc(side, v2_ec.D(kl), v2_ec.D(st), v2_ec.D(q))
            )
        )
        assert abs(l_dec - l_vec) < 1e-15
        assert abs(l_dec - l_v2cm) < 1e-15
        assert abs(l_dec - l_v2ec) < 1e-15

    p_vals = core.inverse_spread_liability_btc("put", 80000.0, 78000.0, np.array([78000.0, 60000.0, 20000.0]), qty_btc=0.1)
    assert p_vals[2] > p_vals[1] > p_vals[0] > 0.1 * 2000.0 / 80000.0
    c_vals = core.inverse_spread_liability_btc("call", 82000.0, 84000.0, np.array([82000.0, 83000.0, 84000.0, 100000.0]), qty_btc=0.1)
    assert np.argmax(c_vals) == 2 and math.isclose(c_vals[2], 0.1 * 2000.0 / 84000.0, rel_tol=0, abs_tol=1e-15)

    for bad_st in (True, np.array([True, False]), [80000.0, True]):
        with pytest.raises(ValueError):
            core.inverse_spread_liability_btc("put", 80000.0, 78000.0, bad_st, qty_btc=0.1)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        core.inverse_spread_liability_decimal("put", 80000, 78000, np.bool_(True))  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        core.inverse_spread_liability_decimal("put", 80000, 78000, None)  # type: ignore[arg-type]


def test_valid_prior_identity_precision_and_no_forbidden_fields(frozen_pool):
    res = core.evaluate_fhs_prior(_base_input(frozen_pool))
    json.dumps(res, allow_nan=False)
    pf = res["player_facing_prior"]
    ad = res["audit_diagnostics"]
    assert pf["quality_status"] == "VALID"
    assert pf["blocks_player_decision"] is False
    assert pf["standard_qty_btc"] == 0.1
    assert ad["pool_contract"]["n_samples"] == 1478
    assert ad["horizon_vol_scaling_mode"] == "FIXED_16H_CONSERVATIVE"
    for side in ("put", "call"):
        s = pf[side]
        assert 0.0 < s["payout_frequency"] < 1.0
        assert s["conditional_mean_liability_btc"] > 0.0
        assert math.isclose(s["expected_liability_btc"], s["payout_frequency"] * s["conditional_mean_liability_btc"], rel_tol=1e-12, abs_tol=1e-15)
        assert isinstance(s["display_rounded"]["conditional_mean_liability_ubtc"], int)
        assert isinstance(s["display_rounded"]["expected_liability_ubtc"], int)
    pf_str = json.dumps(pf, ensure_ascii=False).lower()
    for forbidden in ("recommend", "preferred_side", "lower_el_side", "risk_score", "utility", "crra", "action", "accept", "reject"):
        assert forbidden not in pf_str


def test_c1_wrong_utc_session_and_horizon_gates(frozen_pool):
    for as_of, exp in (
        ("2026-12-03T00:00:00Z", "2026-12-03T16:00:00Z"),
        ("2026-12-03T08:00:00Z", "2026-12-04T00:00:00Z"),
        ("2026-12-03T16:00:00Z", "2026-12-04T08:30:00Z"),
    ):
        res = core.evaluate_fhs_prior(
            _base_input(
                frozen_pool, as_of_utc=as_of, expiry_utc=exp,
                put_candidate=core.SpreadCandidate(59000.0, 57000.0),
                call_candidate=core.SpreadCandidate(61000.0, 63000.0),
                price_observed_utc=as_of, vol_observed_utc=as_of,
            )
        )
        assert res["player_facing_prior"]["quality_status"] == "UNAVAILABLE"
        assert any("unsupported_expiry_clock_requires_0800z" in r for r in res["audit_diagnostics"]["unavailable_reasons"])

    for as_of in ("2026-12-03T08:00:00Z", "2026-12-04T04:00:00Z", "2026-12-04T06:00:00Z", "2026-12-04T09:00:00Z"):
        assert core.evaluate_fhs_prior(_base_input(frozen_pool, as_of_utc=as_of, price_observed_utc=as_of, vol_observed_utc=as_of))["player_facing_prior"]["quality_status"] == "UNAVAILABLE"

    assert core.evaluate_fhs_prior(_base_input(frozen_pool, as_of_utc="2026-12-03T16:17:00Z", price_observed_utc="2026-12-03T16:16:30Z", vol_observed_utc="2026-12-03T16:00:00Z"))["player_facing_prior"]["quality_status"] == "VALID"
    res_1630 = core.evaluate_fhs_prior(_base_input(frozen_pool, as_of_utc="2026-12-03T16:30:00Z", price_observed_utc="2026-12-03T16:29:30Z", vol_observed_utc="2026-12-03T16:00:00Z"))
    assert res_1630["player_facing_prior"]["quality_status"] == "LIMITED"


def test_c2_staleness_clocks_and_m3_rv1d_omission(frozen_pool):
    res_no_clk = core.evaluate_fhs_prior(_base_input(frozen_pool, price_observed_utc=None, vol_observed_utc=None))
    assert res_no_clk["player_facing_prior"]["quality_status"] == "UNAVAILABLE"
    for bad_age in (float("nan"), float("inf"), -10.0, 0.0, True):
        res_bad = core.evaluate_fhs_prior(_base_input(frozen_pool, price_observed_utc="2026-11-01T00:00:00Z", max_price_age_sec=bad_age))  # type: ignore[arg-type]
        assert res_bad["player_facing_prior"]["quality_status"] == "UNAVAILABLE"
    assert core.evaluate_fhs_prior(_base_input(frozen_pool, rv_1d_24h=None))["player_facing_prior"]["quality_status"] == "LIMITED"
    assert core.evaluate_fhs_prior(_base_input(frozen_pool, rv_1d_24h=0.045))["player_facing_prior"]["quality_status"] == "LIMITED"


def test_c3_overflow_underflow_and_degenerate_pool(frozen_pool):
    z_ov = [0.0] * 239 + [6000.0]
    p_ov = core.EmpiricalResidualPool(
        pool_id="ov", pool_version="ov@1", source_tag="test", horizon_tag="daily_r16_16h",
        causality_mode="LIVE_ONLINE_ASOF", pool_cutoff_utc="2026-12-02T08:00:00Z",
        pool_max_label_available_utc="2026-12-02T08:00:00Z", pool_sha256=core.compute_pool_sha256(z_ov),
        n_samples=240, z_residuals=tuple(z_ov), selection_unconditioned=True,
    )
    res_ov = core.evaluate_fhs_prior(_base_input(p_ov, sigma_14d_24h=0.18))
    assert res_ov["player_facing_prior"]["quality_status"] == "UNAVAILABLE"
    json.dumps(res_ov, allow_nan=False)

    res_scale = core.evaluate_fhs_prior(_base_input(frozen_pool, index_price_usd=1e-200, put_candidate=core.SpreadCandidate(1e200, 1e199), call_candidate=core.SpreadCandidate(2e200, 3e200)))
    assert res_scale["player_facing_prior"]["quality_status"] == "UNAVAILABLE"
    json.dumps(res_scale, allow_nan=False)

    z_const = [0.0] * 240
    p_const = core.EmpiricalResidualPool(
        pool_id="const", pool_version="c@1", source_tag="test", horizon_tag="daily_r16_16h",
        causality_mode="LIVE_ONLINE_ASOF", pool_cutoff_utc="2026-12-02T08:00:00Z",
        pool_max_label_available_utc="2026-12-02T08:00:00Z", pool_sha256=core.compute_pool_sha256(z_const),
        n_samples=240, z_residuals=tuple(z_const), selection_unconditioned=True,
    )
    assert core.evaluate_fhs_prior(_base_input(p_const))["player_facing_prior"]["quality_status"] == "UNAVAILABLE"


def test_c4_m1_m2_m5_json_boundary_instruments_and_fingerprint(frozen_pool):
    pool_dict = json.loads((IMPL_DIR / "frozen_deribit_r16_pool_ext1478.json").read_text("utf-8"))
    pool_dict["selection_unconditioned"] = "false"
    assert core.evaluate_fhs_prior(_base_input(core.load_pool_from_dict(pool_dict)))["player_facing_prior"]["quality_status"] == "UNAVAILABLE"

    sample_payload = json.loads((IMPL_DIR / "sample_input_valid.json").read_text("utf-8"))
    sample_payload["enforce_standard_qty_01"] = False
    sample_payload["qty_btc"] = 10.0
    assert core.evaluate_from_payload(sample_payload, default_pool=frozen_pool)["player_facing_prior"]["quality_status"] == "UNAVAILABLE"
    assert core.evaluate_from_payload([1, 2, 3], default_pool=frozen_pool)["player_facing_prior"]["quality_status"] == "UNAVAILABLE"

    res_inst = core.evaluate_fhs_prior(_base_input(frozen_pool, put_candidate=core.SpreadCandidate(59000.0, 57000.0, "BTC-28DEC26-95000-C", "ETH-4DEC26-3000-P")))
    assert res_inst["player_facing_prior"]["quality_status"] == "UNAVAILABLE"

    res_dec = core.evaluate_fhs_prior(_base_input(frozen_pool, qty_btc=Decimal("0.2")))  # type: ignore[arg-type]
    assert res_dec["player_facing_prior"]["quality_status"] == "UNAVAILABLE"
    json.dumps(res_dec, allow_nan=False)

    h1 = core.evaluate_fhs_prior(_base_input(frozen_pool, rv_1d_24h=0.021))["audit_diagnostics"]["input_sha256"]
    h2 = core.evaluate_fhs_prior(_base_input(frozen_pool, rv_1d_24h=0.045))["audit_diagnostics"]["input_sha256"]
    assert h1 != h2

    p_none_sha = core.EmpiricalResidualPool(**{**frozen_pool.__dict__, "pool_sha256": None})  # type: ignore[arg-type]
    assert core.evaluate_fhs_prior(_base_input(p_none_sha))["player_facing_prior"]["quality_status"] == "UNAVAILABLE"
    assert core.evaluate_fhs_prior(_base_input("not_a_pool"))["player_facing_prior"]["quality_status"] == "UNAVAILABLE"  # type: ignore[arg-type]


def test_zero_payout_sets_severity_none_and_limited(frozen_pool):
    res = core.evaluate_fhs_prior(
        _base_input(frozen_pool, put_candidate=core.SpreadCandidate(20000.0, 18000.0), call_candidate=core.SpreadCandidate(180000.0, 182000.0))
    )
    pf = res["player_facing_prior"]
    assert pf["quality_status"] == "LIMITED"
    for side in ("put", "call"):
        assert pf[side]["payout_frequency"] == 0.0
        assert pf[side]["conditional_mean_liability_btc"] is None
        assert pf[side]["expected_liability_btc"] == 0.0


def test_real_cli_replay_ext1223_colab_parity_and_strict_json(tmp_path):
    cli_path = IMPL_DIR / "fhs_prior_cli.py"
    panel_path = WORK_DIR / "fh_ext1_extended_panel.parquet"
    colab_pq = WORK_DIR / "colab_ext_out" / "fh_ext2_per_cycle_evidence_1223.parquet"
    proc = subprocess.run(
        [sys.executable, str(cli_path), "--replay-ext1223", str(panel_path), "--colab-parquet", str(colab_pq)],
        capture_output=True,
        text=True,
        check=True,
    )
    out = core.strict_json_loads(proc.stdout)
    assert out["n_replayed"] == 1223
    assert out["determinism_verified"] is True
    assert out["quality_status_counts"]["UNAVAILABLE"] == 0
    assert out["colab_parity"]["checked"] is True
    assert out["colab_parity"]["n_matched"] == 1223
    assert out["colab_parity"]["max_abs_diff_put_P"] < 1e-15
    assert out["colab_parity"]["max_abs_diff_call_P"] < 1e-15
    assert out["colab_parity"]["max_abs_diff_put_D_btc"] < 1e-15
    assert out["colab_parity"]["max_abs_diff_call_D_btc"] < 1e-15
    assert out["colab_parity"]["max_abs_diff_put_R_btc"] < 1e-15
    assert out["colab_parity"]["max_abs_diff_call_R_btc"] < 1e-15
    assert out["latency_us_median"] < 2000.0

    bad_json = tmp_path / "nan_payload.json"
    bad_json.write_text('{"max_price_age_sec": NaN}', encoding="utf-8")
    proc_nan = subprocess.run([sys.executable, str(cli_path), "--input", str(bad_json)], capture_output=True, text=True, check=True)
    assert core.strict_json_loads(proc_nan.stdout)["player_facing_prior"]["quality_status"] == "UNAVAILABLE"
