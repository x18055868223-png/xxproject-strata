"""Real CLI Entrypoint for FHS-HARDENING v1.2 Historical Liability Prior.

Supports:
  - `--input <payload.json> [--pool <pool.json>]`: Evaluate a single candidate payload cleanly (strict RFC-8259 JSON).
  - `--build-frozen-pool <panel.parquet> --out <pool.json>`: Materialize frozen pure-Deribit pool (supports Ext-1478 or Dev-844).
  - `--replay-ext1223 <fh_ext1_extended_panel.parquet> [--colab-parquet <fh_ext2_per_cycle_evidence_1223.parquet>]`:
    Real end-to-end replay across all 1,223 strict forward cycles (ORIG_590 + NEW_633), verifying determinism, latency,
    quality-state breakdown, and bit-exact parity with Colab FH-EXT-2.
  - `--replay-dev590 <fh1_strict_panel_844_enriched.parquet> [--colab-parquet ...]`: Legacy 590-cycle replay compatibility.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

from fhs_prior_core import (  # noqa: E402
    EmpiricalResidualPool,
    FhsPriorInput,
    SpreadCandidate,
    _unavailable_response,
    compute_pool_sha256,
    evaluate_fhs_prior,
    evaluate_from_payload,
    load_pool_from_dict,
    strict_json_loads,
)


def build_frozen_pool(panel_path: Path, out_path: Path) -> dict[str, Any]:
    df = pd.read_parquet(panel_path)
    lbl_col = "delivery_ts_utc" if "delivery_ts_utc" in df.columns else "label_available_ts"
    df["lbl_utc"] = pd.to_datetime(df[lbl_col], utc=True)
    df = df.sort_values("lbl_utc").reset_index(drop=True)
    z_idx = df["z_raw_idx"].to_numpy(dtype=np.float64)
    n_rows = int(len(z_idx))
    assert n_rows >= 240 and np.all(np.isfinite(z_idx))
    max_lbl = df["lbl_utc"].max().strftime("%Y-%m-%dT%H:%M:%SZ")
    min_cid = str(df["cycle_id"].iloc[0])
    max_cid = str(df["cycle_id"].iloc[-1])
    sha = compute_pool_sha256(z_idx)

    if n_rows >= 1400:
        pool_id = f"deribit_btc_usd_r16_ext_{n_rows}"
        pool_ver = f"fhs_pool_deribit_r16_ext{n_rows}@1.2.0"
        src_tag = "dev-research-ready-v1+deribit_public_api:index_1h+official_delivery"
    else:
        pool_id = f"deribit_btc_usd_r16_dev_{n_rows}"
        pool_ver = f"fhs_pool_deribit_r16_dev{n_rows}@1.1.0"
        src_tag = "dev-research-ready-v1:index_1h_dev+delivery_dev"

    payload = {
        "pool_id": pool_id,
        "pool_version": pool_ver,
        "source_tag": src_tag,
        "horizon_tag": "daily_r16_16h",
        "causality_mode": "LIVE_ONLINE_ASOF",
        "pool_cutoff_utc": max_lbl,
        "pool_max_label_available_utc": max_lbl,
        "pool_sha256": sha,
        "n_samples": n_rows,
        "selection_unconditioned": True,
        "date_span_utc": [min_cid, max_cid],
        "p3_sealed": True,
        "z_residuals": [float(x) for x in z_idx],
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return payload


def _replay_panel(
    panel_path: Path,
    *,
    start_cycle_id: str,
    ks_suffix: str,
    pool_version_tag: str,
    colab_parquet: Path | None,
    colab_prefix: str,
) -> dict[str, Any]:
    df = pd.read_parquet(panel_path)
    dec_col = "decision_ts_utc" if "decision_ts_utc" in df.columns else "decision_ts"
    lbl_col = "delivery_ts_utc" if "delivery_ts_utc" in df.columns else "label_available_ts"
    df["dec_utc"] = pd.to_datetime(df[dec_col], utc=True)
    df["lbl_utc"] = pd.to_datetime(df[lbl_col], utc=True)
    df = df.sort_values("dec_utc").reset_index(drop=True)
    assert "deribit_idx_rv_1d" in df.columns

    lbl_ns = df["lbl_utc"].dt.as_unit("ns").astype("int64").to_numpy()
    dec_ns = df["dec_utc"].dt.as_unit("ns").astype("int64").to_numpy()
    day14_ns = int(14 * 86400 * 1e9)
    z_all = df["z_raw_idx"].to_numpy(np.float64)

    fwd_indices = np.flatnonzero((df["cycle_id"].astype(str) >= start_cycle_id).to_numpy())
    status_counts = {"VALID": 0, "LIMITED": 0, "UNAVAILABLE": 0}
    status_by_period: dict[str, dict[str, int]] = {}
    limit_reason_counts: dict[str, int] = {}
    latencies_us: list[float] = []
    out_rows: list[dict[str, Any]] = []
    determinism_ok = True

    for j, i in enumerate(fwd_indices):
        m_p14 = lbl_ns <= (dec_ns[i] - day14_ns)
        z_sub = z_all[m_p14]
        max_lbl_str = df.loc[m_p14, "lbl_utc"].max().strftime("%Y-%m-%dT%H:%M:%SZ")
        dec_str = df.loc[i, "dec_utc"].strftime("%Y-%m-%dT%H:%M:%SZ")
        exp_str = df.loc[i, "lbl_utc"].strftime("%Y-%m-%dT%H:%M:%SZ")
        cid = str(df.loc[i, "cycle_id"])
        per_lbl = "ORIG_590" if cid <= "2025-03-09" else "NEW_633"
        status_by_period.setdefault(per_lbl, {"VALID": 0, "LIMITED": 0, "UNAVAILABLE": 0})

        pool = EmpiricalResidualPool(
            pool_id=f"p14_{cid}",
            pool_version=pool_version_tag,
            source_tag="pure_deribit_r16",
            horizon_tag="daily_r16_16h",
            causality_mode="RESEARCH_14D_PURGE",
            pool_cutoff_utc=max_lbl_str,
            pool_max_label_available_utc=max_lbl_str,
            pool_sha256=compute_pool_sha256(z_sub),
            n_samples=int(len(z_sub)),
            z_residuals=tuple(float(x) for x in z_sub),
            selection_unconditioned=True,
        )
        rv1d_val = df.loc[i, "deribit_idx_rv_1d"]
        rv1d = float(rv1d_val) if np.isfinite(rv1d_val) else None
        inp = FhsPriorInput(
            as_of_utc=dec_str,
            expiry_utc=exp_str,
            index_price_usd=float(df.loc[i, "deribit_index_16z"]),
            sigma_14d_24h=float(df.loc[i, "deribit_idx_sigma_14d"]),
            put_candidate=SpreadCandidate(float(df.loc[i, f"ks_put_{ks_suffix}"]), float(df.loc[i, f"kl_put_{ks_suffix}"])),
            call_candidate=SpreadCandidate(float(df.loc[i, f"ks_call_{ks_suffix}"]), float(df.loc[i, f"kl_call_{ks_suffix}"])),
            pool=pool,
            qty_btc=0.1,
            rv_1d_24h=rv1d,
            price_observed_utc=dec_str,
            vol_observed_utc=dec_str,
        )
        res1 = evaluate_fhs_prior(inp)
        if j < 10:
            res2 = evaluate_fhs_prior(inp)
            if res1["player_facing_prior"] != res2["player_facing_prior"]:
                determinism_ok = False
        pf = res1["player_facing_prior"]
        ad = res1["audit_diagnostics"]
        qs = pf["quality_status"]
        status_counts[qs] += 1
        status_by_period[per_lbl][qs] += 1
        for lr in ad["limited_reasons"]:
            tag = lr.split(":")[0]
            limit_reason_counts[tag] = limit_reason_counts.get(tag, 0) + 1
        latencies_us.append(float(ad["compute_latency_us"]))
        put_d, call_d = pf["put"], pf["call"]
        out_rows.append({
            "cycle_id": cid,
            "quality_status": qs,
            "put_P": put_d["payout_frequency"] if put_d is not None else None,
            "put_D": put_d["conditional_mean_liability_btc"] if put_d is not None else None,
            "put_R": put_d["expected_liability_btc"] if put_d is not None else None,
            "call_P": call_d["payout_frequency"] if call_d is not None else None,
            "call_D": call_d["conditional_mean_liability_btc"] if call_d is not None else None,
            "call_R": call_d["expected_liability_btc"] if call_d is not None else None,
        })

    parity: dict[str, Any] = {"checked": False}
    if colab_parquet is not None and colab_parquet.is_file():
        cp = pd.read_parquet(colab_parquet)
        rdf = pd.DataFrame(out_rows)
        m = rdf.merge(cp, on="cycle_id", how="inner")
        assert len(m) == len(out_rows)
        parity = {
            "checked": True,
            "n_matched": int(len(m)),
            "max_abs_diff_put_P": float(np.max(np.abs(m["put_P"] - m[f"{colab_prefix}_put_P"]))),
            "max_abs_diff_call_P": float(np.max(np.abs(m["call_P"] - m[f"{colab_prefix}_call_P"]))),
            "max_abs_diff_put_D_btc": float(np.nanmax(np.abs(m["put_D"] - m[f"{colab_prefix}_put_D_btc"]))),
            "max_abs_diff_call_D_btc": float(np.nanmax(np.abs(m["call_D"] - m[f"{colab_prefix}_call_D_btc"]))),
            "max_abs_diff_put_R_btc": float(np.max(np.abs(m["put_R"] - m[f"{colab_prefix}_put_R_btc"]))),
            "max_abs_diff_call_R_btc": float(np.max(np.abs(m["call_R"] - m[f"{colab_prefix}_call_R_btc"]))),
        }

    return {
        "n_replayed": len(out_rows),
        "determinism_verified": determinism_ok,
        "quality_status_counts": status_counts,
        "quality_status_by_period": status_by_period,
        "limited_reason_counts": limit_reason_counts,
        "latency_us_median": round(float(np.median(latencies_us)), 2),
        "latency_us_p95": round(float(np.quantile(latencies_us, 0.95)), 2),
        "latency_us_mean": round(float(np.mean(latencies_us)), 2),
        "colab_parity": parity,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="FHS-HARDENING v1.2 Historical Liability Prior CLI")
    ap.add_argument("--input", type=Path, help="JSON payload to evaluate")
    ap.add_argument("--pool", type=Path, help="Optional frozen residual pool JSON file")
    ap.add_argument("--build-frozen-pool", type=Path, help="Build frozen pure-Deribit pool from panel parquet")
    ap.add_argument("--out", type=Path, help="Output JSON path")
    ap.add_argument("--replay-ext1223", type=Path, help="Replay 1,223 extended strict forward cycles (2023-07..2026-12)")
    ap.add_argument("--replay-dev590", type=Path, help="Replay 590 original Dev strict forward cycles (2023-07..2025-03)")
    ap.add_argument("--colab-parquet", type=Path, help="Optional Colab per-cycle parquet for parity check")
    args = ap.parse_args(argv)

    if args.build_frozen_pool is not None:
        out_p = args.out or (THIS_DIR / "frozen_deribit_r16_pool_ext1478.json")
        res = build_frozen_pool(args.build_frozen_pool, out_p)
        print(json.dumps({k: v for k, v in res.items() if k != "z_residuals"}, indent=2, allow_nan=False))
        return 0

    if args.replay_ext1223 is not None:
        res = _replay_panel(
            args.replay_ext1223,
            start_cycle_id="2023-07-29",
            ks_suffix="std",
            pool_version_tag="fhs_pool_deribit_r16_ext_p14@1.2.0",
            colab_parquet=args.colab_parquet,
            colab_prefix="fhs_p14_std",
        )
        txt = json.dumps(res, indent=2, ensure_ascii=False, allow_nan=False)
        if args.out is not None:
            args.out.write_text(txt + "\n", encoding="utf-8")
        print(txt)
        return 0

    if args.replay_dev590 is not None:
        res = _replay_panel(
            args.replay_dev590,
            start_cycle_id="2023-07-29",
            ks_suffix="live",
            pool_version_tag="fhs_pool_deribit_r16_dev_p14@1.1.0",
            colab_parquet=args.colab_parquet,
            colab_prefix="fhs_idx14_live",
        )
        txt = json.dumps(res, indent=2, ensure_ascii=False, allow_nan=False)
        if args.out is not None:
            args.out.write_text(txt + "\n", encoding="utf-8")
        print(txt)
        return 0

    if args.input is not None:
        try:
            payload = strict_json_loads(args.input.read_text(encoding="utf-8"))
        except Exception as exc:
            res = _unavailable_response(
                as_of_utc="",
                expiry_utc="",
                qty_btc=None,
                reasons=[f"cli_input_parse_failed:{type(exc).__name__}:{exc}"],
                pool_version=None,
                pool_sha256=None,
                latency_us=0.0,
            )
        else:
            default_pool = None
            pool_err = None
            if args.pool is not None:
                try:
                    default_pool = load_pool_from_dict(strict_json_loads(args.pool.read_text(encoding="utf-8")))
                except Exception as exc:
                    pool_err = f"cli_pool_parse_failed:{type(exc).__name__}:{exc}"
            if pool_err is not None:
                res = _unavailable_response(
                    as_of_utc=str(payload.get("as_of_utc") or "") if isinstance(payload, dict) else "",
                    expiry_utc=str(payload.get("expiry_utc") or "") if isinstance(payload, dict) else "",
                    qty_btc=payload.get("qty_btc") if isinstance(payload, dict) else None,
                    reasons=[pool_err],
                    pool_version=None,
                    pool_sha256=None,
                    latency_us=0.0,
                )
            else:
                res = evaluate_from_payload(payload, default_pool=default_pool, enforce_standard_qty_01=True)
        txt = json.dumps(res, indent=2, ensure_ascii=False, allow_nan=False)
        if args.out is not None:
            args.out.write_text(txt + "\n", encoding="utf-8")
        print(txt)
        return 0

    ap.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
