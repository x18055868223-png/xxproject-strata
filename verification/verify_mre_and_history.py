"""Offline verification #1 for xxproject-strata (ZERO paid API calls).

Proves BOTH:
  1. Frozen mathematical assets (MRE 1.0.0 & Legacy FHS v1.2) preserve exact original bytes,
     exact binary float64 residual-pool hashes, and run deterministically on a real 0.240Δ input.
  2. Discriminative historical comparison conclusions are independently recomputable directly
     from the archived cleaned Parquet datasets & forward validation ledgers.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import struct
import sys

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
MRE_DIR = ROOT / "02_math_and_contract_economics" / "frozen_mre_v1_0_0"
FHS_DIR = ROOT / "02_math_and_contract_economics" / "frozen_fhs_v1_2_legacy" / "FHS_MINIMAL_IMPLEMENTATION"
DATA_DIR = ROOT / "03_cleaned_data_and_gcs_archive" / "cleaned_datasets"


def sha256_file(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def verify_frozen_hashes() -> None:
    expected_files = {
        MRE_DIR / "mre_har_fhs_core.py": "f446e2ff0cc6f2bb7082da86dc3f3a01f5a925b8c2d50d8ca88c7846bb40fee7",
        MRE_DIR / "frozen_mre_har1h_config.json": "981f1099bd745505ba59dc06660f1d92e4101ddff7334189d283fd2e4083448b",
        MRE_DIR / "frozen_mre_har1h_pool_ext1223.json": "f637e46652faf1c8cdde2e71dba85b2d08a1ea464a0940ab376172e5f1c6fe6e",
        FHS_DIR / "fhs_prior_core.py": "70adf583170e8685b0aacc30a7a9c620156443ad5ae3f5e1628d790ebc059845",
        FHS_DIR / "frozen_deribit_r16_pool_ext1478.json": "24ae02b97f4d13b96c02002fd70a952b7bc75d491af8a97e903047751dfab8a6",
        FHS_DIR / "frozen_deribit_r16_pool_dev844.json": "3234c52f0d2256e81d035f9147baccd1509303d0c1036c5c2a5ed255fa47bc88",
    }
    for p, exp in expected_files.items():
        got = sha256_file(p)
        assert got == exp, f"Hash mismatch for {p.name}: got {got}, expected {exp}"

    # Verify float64 little-endian binary array hashes inside frozen JSON pools
    expected_arrays = {
        MRE_DIR / "frozen_mre_har1h_pool_ext1223.json": (1223, "34AF34376A00E9D83EF6D98BF848C1FEE8E1FBA101B02969E087564DD0A0FE7B"),
        FHS_DIR / "frozen_deribit_r16_pool_ext1478.json": (1478, "99826A2014F1D3022EE3761905BEF0FE60E0E34299C5415EAA53EE7CE4332428"),
        FHS_DIR / "frozen_deribit_r16_pool_dev844.json": (844, "0D5D86C6717646E297956D1D133F45FBDDADC11C6F08D14D24B5858804CF9EEE"),
    }
    for p, (exp_n, exp_hex) in expected_arrays.items():
        obj = json.loads(p.read_text(encoding="utf-8"))
        vals = [float(x) for x in obj["z_residuals"]]
        assert len(vals) == exp_n, f"{p.name}: expected n={exp_n}, got {len(vals)}"
        calc = hashlib.sha256(struct.pack(f"<{len(vals)}d", *vals)).hexdigest().upper()
        assert calc == exp_hex == str(obj["pool_sha256"]).upper(), f"Array hash mismatch in {p.name}"
    print("[PASS 1/3] Frozen MRE 1.0.0 & Legacy FHS v1.2 file + binary float64 pool SHA-256 verified.")


def run_frozen_mre_sample() -> None:
    sys.path.insert(0, str(MRE_DIR))
    import mre_har_fhs_core as core  # type: ignore

    cfg = json.loads((MRE_DIR / "frozen_mre_har1h_config.json").read_text(encoding="utf-8"))
    pool_doc = json.loads((MRE_DIR / "frozen_mre_har1h_pool_ext1223.json").read_text(encoding="utf-8"))
    p_cfg = cfg["frozen_params_full1478"]
    params = core.HarDow1hParams(
        beta_const=float(p_cfg["beta_const"]),
        beta_log_rv1d=float(p_cfg["beta_log_rv1d"]),
        beta_log_rv7d=float(p_cfg["beta_log_rv7d"]),
        beta_log_rv28d=float(p_cfg["beta_log_rv28d"]),
        beta_fri=float(p_cfg["beta_fri"]),
        beta_sat=float(p_cfg["beta_sat"]),
        beta_sun=float(p_cfg["beta_sun"]),
        duan_smear_vol=float(p_cfg["duan_smear_vol"]),
        duan_smear_var=float(p_cfg["duan_smear_var"]),
        rv_floor_ann=float(p_cfg["rv_floor_ann"]),
    )
    pool = core.CompatibleResidualPool(
        pool_id=pool_doc["pool_id"],
        pool_version=pool_doc["pool_version"],
        causality_mode=pool_doc["causality_mode"],
        pool_cutoff_utc=pool_doc["pool_cutoff_utc"],
        pool_max_label_available_utc=pool_doc["pool_max_label_available_utc"],
        pool_sha256=pool_doc["pool_sha256"],
        n_samples=int(pool_doc["n_samples"]),
        z_residuals=tuple(float(x) for x in pool_doc["z_residuals"]),
    )
    # Real 0.240Δ LIVE024_20261208 frozen input (Monday 16:00Z -> Tuesday 08:00Z)
    inp = core.MreInput(
        as_of_utc="2026-12-07T16:00:00Z",
        expiry_utc="2026-12-08T08:00:00Z",
        index_price_usd=47619.1,
        rv1h_1d_ann=0.9476,
        rv1h_7d_ann=0.8220,
        rv1h_28d_ann=0.7910,
        rv1h_14d_ann=0.9221,
        put_candidate=core.SpreadCandidate(short_strike_usd=46500.0, long_strike_usd=44500.0),
        call_candidate=core.SpreadCandidate(short_strike_usd=49000.0, long_strike_usd=51000.0),
        params=params,
        pool=pool,
    )
    out = core.evaluate_mre(inp)
    me = out["minimal_evidence"]
    assert me["quality_status"] == "VALID", f"Unexpected MRE status: {me['quality_status']}"
    assert me["blocks_player_decision"] is False
    for side in ("put", "call"):
        sd = me[side]
        p_val, d_val, r_val = sd["payout_frequency"], sd["conditional_mean_liability_btc"], sd["expected_liability_btc"]
        assert abs(r_val - p_val * d_val) <= 1e-15, f"{side} R != P*D"
    print(
        f"[PASS 2/3] Frozen MRE sample executed cleanly: status={me['quality_status']} "
        f"har_ann={me['har_scale_16h_ann']:.4f} "
        f"Put(P={me['put']['payout_frequency']*100:.2f}%, R={me['put']['expected_liability_btc']*1e6:.1f}uBTC) "
        f"Call(P={me['call']['payout_frequency']*100:.2f}%, R={me['call']['expected_liability_btc']*1e6:.1f}uBTC)"
    )


def recompute_historical_metrics() -> None:
    # A) Recompute Old FHS R0 vs New MRE E_hardow1h_fhs on FULL-1223 from archived forward validation ledger
    ext = pd.read_parquet(DATA_DIR / "mre_validation_ledgers" / "mre_per_cycle_validation_ledger_ext1223.parquet")
    d024 = ext[ext["contract_set"] == "d240_ext_recon"]
    m_r0 = d024[d024["model"] == "R0_fhs_rv14_1h"]
    m_mre = d024[d024["model"] == "E_hardow1h_fhs"]
    assert len(m_r0) > 2000 and len(m_r0) == len(m_mre), f"Unexpected paired row count: {len(m_r0)} vs {len(m_mre)}"

    # Paired per-cycle Return CRPS (bps) and d0.240 Payoff CRPS (uBTC)
    merged = m_r0[["cycle_id", "side", "ret_crps_bps", "crps_u"]].merge(
        m_mre[["cycle_id", "side", "ret_crps_bps", "crps_u"]],
        on=["cycle_id", "side"],
        suffixes=("_r0", "_mre"),
    )
    delta_ret_crps_bps = float((merged["ret_crps_bps_mre"] - merged["ret_crps_bps_r0"]).mean())
    delta_payoff_crps_u = float((merged["crps_u_mre"] - merged["crps_u_r0"]).mean())
    assert delta_ret_crps_bps < -1.0, f"Expected MRE return CRPS improvement < -1.0 bps, got {delta_ret_crps_bps:.4f}"
    assert delta_payoff_crps_u < -1.5, f"Expected MRE d0.240 payoff CRPS improvement < -1.5 uBTC, got {delta_payoff_crps_u:.4f}"

    # B) Independently verify Dev Research-Ready Core cleaned parquets (cycle count & 2023-03-25 outage quarantine)
    cqf = pd.read_parquet(DATA_DIR / "dev_research_ready_v1_core" / "CYCLE_QUALITY_FLAGS.parquet")
    deliv = pd.read_parquet(DATA_DIR / "dev_research_ready_v1_core" / "delivery_dev.parquet")
    idx1h = pd.read_parquet(DATA_DIR / "dev_research_ready_v1_core" / "index_1h_dev.parquet")
    n_total = len(cqf)
    n_eval_strict = int(((~cqf["is_warmup_cycle"]) & cqf["cycle_valid_strict"]).sum())
    assert n_total == 859, f"Expected 859 Dev cycles, got {n_total}"
    assert n_eval_strict == 844, f"Expected 844 strict Dev eval cycles (after 2023-03-25 outage), got {n_eval_strict}"
    assert len(deliv) == 859 and len(idx1h) == 20616, f"Unexpected cleaned parquet shapes: deliv={len(deliv)} idx1h={len(idx1h)}"

    print(
        f"[PASS 3/3] Historical conclusions independently recomputed: "
        f"FULL-1223 paired rows={len(merged)} | dRetCRPS={delta_ret_crps_bps:+.4f} bps | "
        f"d0.240 dPayoffCRPS={delta_payoff_crps_u:+.4f} uBTC | "
        f"Dev cycles={n_total} (strict eval={n_eval_strict}, idx1h={len(idx1h)})"
    )


if __name__ == "__main__":
    verify_frozen_hashes()
    run_frozen_mre_sample()
    recompute_historical_metrics()
    print("ALL_MRE_AND_HISTORICAL_CHECKS_PASSED")
