"""CCE-CAP-V1 Controlled Offline-First 2x2 Factorial Experiment Harness (Default Paid Auth = 0).

2x2 FACTORIAL ARMS (6 HTTP POSTs per board: A=1, B=1, C=2, D=2):
  - Arm A (`cap_v1_static_econ`): Static 1-turn shared contract economics (NO MRE).
  - Arm B (`cap_v1_static_mre`):  Static 1-turn exact Arm A + minimal MRE expiry outcomes.
  - Arm C (`cap_v1_tool_econ`):   2-turn read-only `query_frozen_contract_economics` + continuous reasoning.
  - Arm D (`cap_v1_tool_mre`):    2-turn read-only `query_frozen_mre_underwriting_outcomes` + continuous reasoning.

STRICT GOVERNANCE, SAFETY & BUDGET INVARIANTS:
  - Default paid authorization is 0. `run` REFUSES any non-loopback POST unless ALL THREE flags
    `--confirm-paid-api-authorized`, `--authorized-max-calls N` (1..12), and `--authorized-max-cny X`
    are explicitly passed.
  - Every HTTP POST counts as 1 call (`C` and `D` count as 2 HTTP POSTs each; NEVER counted as 1!).
  - Global hard cap = 12 HTTP POSTs across all runs on a ledger (cannot be raised via CLI).
  - Serial execution (`workers=1`), 0 automatic retries, HTTP 4xx / Turn-2 protocol error immediate
    fail-fast with full forensic capture, cross-process file-locked `PRE_DEBIT` + `POST_COMMIT` JSONL ledger.
  - NEVER reads post-hoc settlement columns (`delivery_price`, `log_ret_16h`, `s_t`, `l_real_u`, `crps_u`).
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import copy
import datetime as dt
from decimal import Decimal
import gzip
import hashlib
import http.server
import json
import math
import os
import pathlib
import secrets
import socketserver
import sys
import threading
import time
from typing import Any, Mapping
from urllib.parse import urlsplit

WS_ROOT = pathlib.Path(__file__).resolve().parent.parent
CAND_REPO = pathlib.Path(os.environ.get("CCE_CAP_REPO_ROOT") or (WS_ROOT / "candidate_repo"))
if str(CAND_REPO) not in sys.path:
    sys.path.insert(0, str(CAND_REPO))

from tools import astra_financial_instruction as fin
from tools import astra_llm_transport_v1 as transport
from tools.cognitive import get_plugin
from tools.cognitive import cap_v1_plugins  # noqa: F401 - register A/B/C/D plugins
from tools.cognitive import cap_v1_protocol as proto
from tools.cognitive import cap_v1_semantics as sem

V2_SCRATCH = WS_ROOT.parent / "xxproject-cce-mre-v2"
EXT_1H_PARQUET = pathlib.Path(
    os.environ.get("CCE_CAP_EXT_1H_PARQUET")
    or (WS_ROOT.parent / "xxproject-ofr-v1.0" / "fhs_hardening_v1" / "work" / "ext_deribit_index_1h_202211_202612.parquet")
)
MRE_PANEL_PARQUET = pathlib.Path(
    os.environ.get("CCE_CAP_PANEL_PARQUET")
    or (WS_ROOT.parent / "xxproject-mebo-mre-v1" / "work" / "mre2_vol_panel_ext1478.parquet")
)
RV8_PATH = pathlib.Path(
    os.environ.get("CCE_CAP_RV8_PATH")
    or r"C:\Users\Xu\Documents\中性回路整合工程\.worktrees\rv-prestudy\research\rv_chain_prestudy\data\frozen_hands_8_bundles.json.gz"
)
HD_DIR = CAND_REPO / "tests" / "fixtures" / "historical_dossiers_20261129_1201"
DEFAULT_LEDGER_PATH = WS_ROOT / "work" / "cce_cap_v1_api_budget_ledger.jsonl"

GLOBAL_HARD_CAP_HTTP_POSTS = 12
DEFAULT_MODEL = "deepseek-v4-pro"
DEFAULT_ENDPOINT = "https://api.deepseek.com/responses"
DEFAULT_EFFORT = "high"
DEFAULT_MAX_TOKENS = 32_768
DEFAULT_TIMEOUT_S = 600.0
DEFAULT_IDLE_TIMEOUT_S = 300.0

# Verified DeepSeek V4 Pro USD pricing + conservative FX buffer (CCE-MRE-V2 actual implied FX = 7.1155 -> buffer 7.20)
PEAK_IN_MISS_USD_PER_M = 1.32
PEAK_IN_HIT_USD_PER_M = 0.044
PEAK_OUT_USD_PER_M = 3.96
OFFPEAK_DISCOUNT = 0.5
CONSERVATIVE_FX_CNY_PER_USD = 7.20

ALL_ARMS = ("A", "B", "C", "D")
ARM_SPECS: dict[str, dict[str, Any]] = {
    "A": {"plugin": "cap_v1_static_econ", "http_posts": 1, "include_mre": False, "delivery": "static"},
    "B": {"plugin": "cap_v1_static_mre", "http_posts": 1, "include_mre": True, "delivery": "static"},
    "C": {"plugin": "cap_v1_tool_econ", "http_posts": 2, "include_mre": False, "delivery": "tool_2turn"},
    "D": {"plugin": "cap_v1_tool_mre", "http_posts": 2, "include_mre": True, "delivery": "tool_2turn"},
}

BOARD_REGISTRY: dict[str, dict[str, Any]] = {
    "LIVE024_20261208": {
        "kind": "live_export",
        "path": V2_SCRATCH / "inputs/live_024_exports/Deribit_BTC_20261208T080000Z/hands/hand_cede74e3b425aa59bf8459ae/evidence/source.json",
        "index_1h_path": V2_SCRATCH / "inputs/live_024_exports/deribit_index_1h_20261207T1600Z.json",
        "identity_path": V2_SCRATCH / "inputs/live_024_exports/Deribit_BTC_20261208T080000Z/hands/hand_cede74e3b425aa59bf8459ae/evidence/identity.json",
        "expected_path": V2_SCRATCH / "inputs/live_024_exports/Deribit_BTC_20261208T080000Z/hands/hand_cede74e3b425aa59bf8459ae/expected.json",
        "hand_id": "hand_cede74e3b425aa59bf8459ae",
        "expiry_date": "2026-12-08",
        "regime_tag": "0.24_delta_verified_live_v230",
        "sample_status": "LIVE_V230_024_NATURAL_FORCED_SOLE_BOARD",
        "mechanism": "sole_verified_024_live_board_high_vol_88pct_put_credit_vs_wing_severity_m2_failure_regression",
        "settlement_sealed": False,
    },
    "REAL_20261120": {
        "kind": "rv8",
        "index": 5,
        "expiry_date": "2026-11-20",
        "regime_tag": "0.35_delta_historical_diagnostic",
        "sample_status": "UNCONSUMED_0_PRIOR_LLM_CALLS_WEEKLY_FEE",
        "mechanism": "weekly_cond_itm_delivery_fee_2.02x_call_credit_vs_10.9pp_higher_net_loss_freq",
        "settlement_sealed": False,
    },
    "REAL_20261201": {
        "kind": "hd",
        "path": HD_DIR / "Deribit_BTC_20261201T080000Z/hands/hand_7bf30380911b46f2aa3023c9/evidence/source.json",
        "hand_id": "hand_7bf30380911b46f2aa3023c9",
        "expiry_date": "2026-12-01",
        "regime_tag": "0.35_delta_historical_diagnostic",
        "sample_status": "HISTORICAL_DIAGNOSTIC_ALIGNED_FLOW_CONFLICT",
        "mechanism": "aligned_4h_sell_flow_308btc_conflicts_with_lower_put_net_loss_freq",
        "settlement_sealed": False,
    },
    "REAL_20261117": {
        "kind": "rv8",
        "index": 0,
        "expiry_date": "2026-11-17",
        "regime_tag": "0.35_delta_historical_diagnostic",
        "sample_status": "HISTORICAL_DIAGNOSTIC_SYMMETRIC_PATH",
        "mechanism": "symmetric_path_similar_loss_freq_pure_cond_loss_severity_and_prot_gap",
        "settlement_sealed": False,
    },
    "REAL_20261124": {
        "kind": "rv8",
        "index": 7,
        "expiry_date": "2026-11-24",
        "regime_tag": "0.35_delta_historical_diagnostic",
        "sample_status": "HISTORICAL_DIAGNOSTIC_HAR_GT_IV_19PP",
        "mechanism": "har_71_vs_iv_51.8_extreme_divergence_2.04x_call_credit_trap",
        "settlement_sealed": False,
    },
    "REAL_20261121": {
        "kind": "rv8",
        "index": 6,
        "expiry_date": "2026-11-21",
        "regime_tag": "0.35_delta_historical_diagnostic",
        "sample_status": "OFFLINE_EDGE_LIMITED_SETTLEMENT_SEALED",
        "mechanism": "LIMITED_acute_vol_regime_shift_har_ratio_1.83",
        "settlement_sealed": True,
    },
    "REAL_20261117_17Z": {
        "kind": "rv8",
        "index": 1,
        "expiry_date": "2026-11-17",
        "regime_tag": "0.35_delta_historical_diagnostic",
        "sample_status": "OFFLINE_EDGE_UNAVAILABLE_HORIZON",
        "mechanism": "UNAVAILABLE_horizon_14.998h_lt_15.0h",
        "settlement_sealed": False,
    },
    "SYN_SINGLE_SIDE_1120": {
        "kind": "synthetic_single_side",
        "base_case_id": "REAL_20261120",
        "keep_side": "put",
        "expiry_date": "2026-11-20",
        "regime_tag": "synthetic_offline_edge",
        "sample_status": "OFFLINE_EDGE_SINGLE_SIDE_UNAVAILABLE",
        "mechanism": "UNAVAILABLE_single_side_put_only_no_fabricated_call",
        "settlement_sealed": False,
    },
}


def _utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _is_loopback_endpoint(endpoint: str) -> bool:
    parts = urlsplit(endpoint)
    return parts.scheme == "http" and parts.hostname in ("127.0.0.1", "localhost", "::1")


def _estimate_post_cny(
    *,
    input_tokens: int,
    cached_tokens: int,
    output_tokens: int,
    pricing_mode: str = "offpeak",
) -> float:
    disc = OFFPEAK_DISCOUNT if pricing_mode == "offpeak" else 1.0
    uncached = max(0, int(input_tokens) - int(cached_tokens))
    usd = (
        uncached * (PEAK_IN_MISS_USD_PER_M * disc)
        + max(0, int(cached_tokens)) * (PEAK_IN_HIT_USD_PER_M * disc)
        + max(0, int(output_tokens)) * (PEAK_OUT_USD_PER_M * disc)
    ) / 1_000_000.0
    return round(usd * CONSERVATIVE_FX_CNY_PER_USD, 6)


def _prune_legacy_future_history(src: dict[str, Any]) -> int:
    cards = src.get("cards") or []
    if not cards:
        return 0
    max_read = max(int(cd["read_at_ms"]) for cd in cards)
    hist = src.get("history") or []
    kept = [
        r for r in hist
        if isinstance(r, Mapping)
        and int(r.get("at_ms", 0)) <= max_read
        and (r.get("available_at_ms") is None or int(r["available_at_ms"]) <= max_read)
    ]
    pruned = len(hist) - len(kept)
    if pruned > 0:
        src["history"] = kept
        if "ard_history" in src:
            src["ard_history"] = list(kept)
    return pruned


def _verify_live_024_identity(
    src_path: pathlib.Path,
    src_bytes: bytes,
    ident_path: pathlib.Path | None,
    exp_path: pathlib.Path | None,
) -> tuple[bool, dict[str, Any]]:
    id_doc = json.loads(ident_path.read_text(encoding="utf-8")) if (ident_path and ident_path.is_file()) else {}
    ex_doc = json.loads(exp_path.read_text(encoding="utf-8")) if (exp_path and exp_path.is_file()) else {}
    src_sha = hashlib.sha256(src_bytes).hexdigest()
    plan_id = ((ex_doc.get("plan") or {}).get("plan_id")) if isinstance(ex_doc.get("plan"), Mapping) else None
    id_delta = id_doc.get("short_delta_target_abs")
    ex_delta = ex_doc.get("short_delta_target_abs")
    sha_ok = (id_doc.get("source_sha256") == src_sha) if id_doc.get("source_sha256") else False
    rv = id_doc.get("render_version")
    verified = (
        plan_id == "daily_r16@8"
        and id_delta is not None and math.isclose(float(id_delta), 0.24, abs_tol=1e-9)
        and ex_delta is not None and math.isclose(float(ex_delta), 0.24, abs_tol=1e-9)
        and rv in ("player_input_p0_strict@1.2", "player_input_p0_strict@1.3")
        and sha_ok
    )
    return verified, {
        "verified_024_regime": verified,
        "plan_id": plan_id,
        "identity_short_delta_target_abs": id_delta,
        "expected_short_delta_target_abs": ex_delta,
        "live_configuration_id": id_doc.get("configuration_id"),
        "live_render_version": rv,
        "hand_frozen_at_ms": id_doc.get("hand_frozen_at_ms"),
        "source_sha256_match": sha_ok,
        "source_sha256": src_sha,
    }


FORBIDDEN_SETTLEMENT_COLS = frozenset({"delivery_price", "log_ret_16h", "ret_16h_log", "s_t", "l_real_u", "crps_u"})
PURGE_DAYS = 14


def _load_rv8() -> list[dict[str, Any]]:
    raw = json.loads(gzip.decompress(RV8_PATH.read_bytes()).decode("utf-8"))
    return raw if isinstance(raw, list) else (raw.get("hands") or raw.get("bundles") or [])


def discover_custom_sources(custom_dir: pathlib.Path) -> dict[str, pathlib.Path]:
    found: dict[str, pathlib.Path] = {}
    cands = sorted(custom_dir.rglob("source.json")) or sorted(custom_dir.glob("*.json"))
    for p in cands:
        doc = json.loads(p.read_text(encoding="utf-8"))
        if not (isinstance(doc, Mapping) and isinstance(doc.get("cases"), list) and isinstance(doc.get("cards"), list) and doc["cards"]):
            continue
        exp_ms = int(doc["cards"][0]["expiry_ms"])
        d_str = dt.datetime.fromtimestamp(exp_ms / 1000.0, tz=dt.timezone.utc).strftime("%Y%m%d")
        tag = f"CUSTOM_{d_str}"
        idx = 2
        while tag in found:
            tag = f"CUSTOM_{d_str}_{idx}"
            idx += 1
        found[tag] = p
    return found


def load_raw_board(
    case_id: str,
    *,
    rv8_cache: list[dict[str, Any]] | None = None,
    custom_map: Mapping[str, pathlib.Path] | None = None,
) -> tuple[str, dict[str, Any], dict[str, Any]]:
    if custom_map and case_id in custom_map:
        p = custom_map[case_id]
        raw_b = p.read_bytes()
        src = json.loads(raw_b.decode("utf-8"))
        pruned = _prune_legacy_future_history(src)
        exp_ms = int(src["cards"][0]["expiry_ms"])
        exp_date = dt.datetime.fromtimestamp(exp_ms / 1000.0, tz=dt.timezone.utc).strftime("%Y-%m-%d")
        hid = str(src.get("hand_id") or (p.parent.parent.name if p.name == "source.json" else p.stem))
        is_024, proof = _verify_live_024_identity(
            p, raw_b, (p.parent / "identity.json") if p.name == "source.json" else None, (p.parent.parent / "expected.json") if p.name == "source.json" else None
        )
        return hid, src, {
            "kind": "custom_export",
            "expiry_date": exp_date,
            "regime_tag": "0.24_delta_verified_live" if is_024 else "unverified_delta_custom_export",
            "identity_proof": proof,
            "sample_status": "LIVE_CUSTOM_EXPORTED_NATURAL_HAND",
            "mechanism": "custom_exported_source_json",
            "settlement_sealed": False,
            "legacy_future_history_rows_pruned": pruned,
        }

    spec = BOARD_REGISTRY[case_id]
    kind = spec["kind"]
    if kind == "live_export":
        sp = pathlib.Path(spec["path"])
        raw_b = sp.read_bytes()
        src = json.loads(raw_b.decode("utf-8"))
        is_024, proof = _verify_live_024_identity(sp, raw_b, pathlib.Path(spec["identity_path"]), pathlib.Path(spec["expected_path"]))
        assert is_024, f"{case_id}: failed 0.240 Delta identity verification: {proof}"
        idx_p = pathlib.Path(spec["index_1h_path"])
        if idx_p.is_file():
            src["mre_input_1h"] = json.loads(idx_p.read_text(encoding="utf-8"))
        assert _prune_legacy_future_history(src) == 0
        return str(spec["hand_id"]), src, dict(spec, identity_proof=proof, legacy_future_history_rows_pruned=0)
    if kind == "hd":
        src = json.loads(pathlib.Path(spec["path"]).read_text(encoding="utf-8"))
        pruned = _prune_legacy_future_history(src)
        return str(spec["hand_id"]), src, dict(spec, legacy_future_history_rows_pruned=pruned)
    if kind == "rv8":
        items = rv8_cache if rv8_cache is not None else _load_rv8()
        it = items[int(spec["index"])]
        if str(it.get("expiry_date")) != spec["expiry_date"]:
            raise ValueError(f"RV8[{spec['index']}] expiry mismatch")
        sb = copy.deepcopy(it["source_bundle"])
        pruned = _prune_legacy_future_history(sb)
        return str(it["hand_id"]), sb, dict(spec, legacy_future_history_rows_pruned=pruned)
    if kind == "synthetic_single_side":
        base_hid, base_src, base_spec = load_raw_board(spec["base_case_id"], rv8_cache=rv8_cache)
        keep = spec["keep_side"]
        drop = "call" if keep == "put" else "put"
        s = copy.deepcopy(base_src)
        s["cases"] = [cs for cs, cd in zip(base_src["cases"], base_src["cards"]) if str(cd["side"]).lower() == keep]
        s["cards"] = [cd for cd in base_src["cards"] if str(cd["side"]).lower() == keep]
        s["absent_sides"] = {drop: {"reason": f"synthetic_offline_absence_proof_no_{drop}_spread"}}
        return f"{base_hid}_single_{keep}", s, dict(spec, legacy_future_history_rows_pruned=base_spec.get("legacy_future_history_rows_pruned", 0))
    raise ValueError(f"Unsupported board kind: {kind}")


class CausalHistoricalMreProvider:
    """Strictly forward-causal 14d-purged MRE refit + exact 673-point Deribit 1h closed index bars.

    NEVER loads any post-hoc settlement column (`delivery_price`, `log_ret_16h`, `s_t`, `l_real_u`, `crps_u`).
    """

    def __init__(self) -> None:
        import numpy as np
        import pandas as pd

        self._np = np
        idx_df = pd.read_parquet(EXT_1H_PARQUET, columns=["available_ts_utc", "index_price"])
        self._1h_ts = np.array(
            [int(round(t.timestamp() * 1000)) for t in pd.to_datetime(idx_df["available_ts_utc"], utc=True)],
            dtype=np.int64,
        )
        self._1h_px = idx_df["index_price"].astype(float).to_numpy()

        panel_cols = [
            "g_idx", "cycle_id", "decision_ts_utc", "delivery_ts_utc",
            "rv1h_1d", "rv1h_7d", "rv1h_14d", "rv1h_28d",
            "is_fri", "is_sat", "is_sun", "rv16_fwd_1h_ann", "in_full_1223",
        ]
        assert not (set(panel_cols) & FORBIDDEN_SETTLEMENT_COLS), "Forbidden settlement column requested!"
        self._edf = pd.read_parquet(MRE_PANEL_PARQUET, columns=panel_cols).sort_values("g_idx").reset_index(drop=True)
        self._cid_to_idx = {str(r): int(i) for i, r in enumerate(self._edf["cycle_id"])}
        self._X = np.column_stack([
            np.ones(len(self._edf)),
            np.log(np.maximum(self._edf["rv1h_1d"].to_numpy(dtype=np.float64), 0.02)),
            np.log(np.maximum(self._edf["rv1h_7d"].to_numpy(dtype=np.float64), 0.02)),
            np.log(np.maximum(self._edf["rv1h_28d"].to_numpy(dtype=np.float64), 0.02)),
            self._edf["is_fri"].to_numpy(dtype=np.float64),
            self._edf["is_sat"].to_numpy(dtype=np.float64),
            self._edf["is_sun"].to_numpy(dtype=np.float64),
        ])
        self._y_log = np.log(np.maximum(self._edf["rv16_fwd_1h_ann"].to_numpy(dtype=np.float64), 0.02))
        self._deliv_ts = pd.to_datetime(self._edf["delivery_ts_utc"], utc=True)

        core, _, pool_doc, err = sem._load_frozen_core()
        assert err is None and core is not None and pool_doc is not None
        self._core = core
        self._cid_to_z = dict(zip(pool_doc["cycle_ids"], pool_doc["z_residuals"]))

    def index_1h_payload(self, *, cutoff_ms: int) -> dict[str, Any]:
        from tools.cognitive import mre_index_1h_v1

        mask = self._1h_ts <= int(cutoff_ms)
        ts_sel = self._1h_ts[mask][-mre_index_1h_v1.REQUIRED_POINTS:]
        px_sel = self._1h_px[mask][-mre_index_1h_v1.REQUIRED_POINTS:]
        return {
            "schema": mre_index_1h_v1.INDEX_1H_SCHEMA,
            "venue": "Deribit",
            "index_name": "btc_usd",
            "fetched_at_ms": int(cutoff_ms),
            "points": [[int(t), float(p)] for t, p in zip(ts_sel, px_sel)],
        }

    def causal_override_for_cycle(self, *, expiry_date: str, cutoff_ms: int) -> dict[str, Any]:
        np = self._np
        if expiry_date not in self._cid_to_idx:
            raise KeyError(f"Cycle {expiry_date} not in pre-2026-12-02 panel")
        i = self._cid_to_idx[expiry_date]
        te = i - PURGE_DAYS
        if te < 240:
            raise ValueError(f"Insufficient warmup at {expiry_date}: te={te}")
        Xt, yt = self._X[:te], self._y_log[:te]
        reg = np.eye(Xt.shape[1]) * 1e-4
        reg[0, 0] = 0.0
        b = np.linalg.solve(Xt.T @ Xt + reg, Xt.T @ yt)
        res = yt - Xt @ b
        params_dict = {
            "beta_const": float(b[0]),
            "beta_log_rv1d": float(b[1]),
            "beta_log_rv7d": float(b[2]),
            "beta_log_rv28d": float(b[3]),
            "beta_fri": float(b[4]),
            "beta_sat": float(b[5]),
            "beta_sun": float(b[6]),
            "duan_smear_vol": float(np.mean(np.exp(np.clip(res, -2.0, 2.0)))),
            "duan_smear_var": float(np.mean(np.exp(2.0 * np.clip(res, -2.0, 2.0)))),
            "rv_floor_ann": 0.02,
        }
        zp_cids = [str(self._edf.loc[j, "cycle_id"]) for j in range(te) if bool(self._edf.loc[j, "in_full_1223"])]
        zp = np.array([self._cid_to_z[c] for c in zp_cids], dtype=np.float64)
        max_har_deliv = self._deliv_ts.iloc[te - 1].to_pydatetime()
        max_pool_deliv = self._deliv_ts.iloc[self._cid_to_idx[zp_cids[-1]]].to_pydatetime()
        as_of_dt = dt.datetime.fromtimestamp(cutoff_ms / 1000.0, tz=dt.timezone.utc)
        cut_dt = as_of_dt - dt.timedelta(days=PURGE_DAYS)
        har_gap_h = (as_of_dt - max_har_deliv).total_seconds() / 3600.0
        pool_gap_h = (as_of_dt - max_pool_deliv).total_seconds() / 3600.0
        assert max_har_deliv <= cut_dt and har_gap_h >= 336.0, f"HAR purge violated at {expiry_date}: {har_gap_h:.2f}h"
        assert max_pool_deliv <= cut_dt and pool_gap_h >= 336.0, f"Pool purge violated at {expiry_date}: {pool_gap_h:.2f}h"
        return {
            "causality_mode": "RESEARCH_14D_PURGE",
            "params": params_dict,
            "pool": {
                "pool_id": f"causal_purge14_{expiry_date}",
                "pool_version": "mre_har1h_pool@1.0.0-causal-prefix",
                "pool_cutoff_utc": cut_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "pool_max_label_available_utc": max_pool_deliv.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "pool_sha256": self._core.compute_pool_sha256(zp),
                "n_samples": len(zp),
                "z_residuals": [float(x) for x in zp],
                "selection_unconditioned": True,
            },
        }


def _contract_pair_from_source(source: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    pair: dict[str, dict[str, Any]] = {}
    for cs, cd in zip(source.get("cases") or (), source.get("cards") or ()):
        side = str(cd["side"]).lower()
        l1 = sem._case_entry(cs, "L1.contract").get("values") or {}
        pair[side] = dict(l1, side=side, expiry_ms=int(cd["expiry_ms"]))
    return pair


def build_arm_package(
    *,
    case_id: str,
    arm: str,
    provider: CausalHistoricalMreProvider | None,
    rv8_cache: list[dict[str, Any]] | None,
    custom_map: Mapping[str, pathlib.Path] | None = None,
    model: str = DEFAULT_MODEL,
    effort: str = DEFAULT_EFFORT,
    max_tokens: int = DEFAULT_MAX_TOKENS,
) -> dict[str, Any]:
    hand_id, src, spec = load_raw_board(case_id, rv8_cache=rv8_cache, custom_map=custom_map)
    cutoff_ms = min(int(cd["read_at_ms"]) for cd in src["cards"])
    expiry_ms = int(src["cards"][0]["expiry_ms"])
    exp_date = str(spec["expiry_date"])

    src_prep = copy.deepcopy(src)
    ctx: dict[str, Any] = {"expiry_ms": expiry_ms}
    use_override = False
    if exp_date <= "2026-12-02" and provider is not None:
        if not src_prep.get("mre_input_1h"):
            src_prep["mre_input_1h"] = provider.index_1h_payload(cutoff_ms=cutoff_ms)
        ctx["mre_override_params_pool"] = provider.causal_override_for_cycle(expiry_date=exp_date, cutoff_ms=cutoff_ms)
        use_override = True

    arm_spec = ARM_SPECS[arm]
    base_plugin = get_plugin(arm_spec["plugin"])
    plugin = type(base_plugin)(allow_research_override=use_override)
    sys_prompt = plugin.system_prompt(ctx)
    board_md = plugin.render_evidence(src_prep, ctx)
    payload = plugin.compute_capability_payload(src_prep, ctx)

    packet_hash = transport.digest({"hand_id": hand_id, "board_md_sha256": hashlib.sha256(board_md.encode("utf-8")).hexdigest()})
    pair = _contract_pair_from_source(src_prep)
    catalog = fin.candidates(pair, packet_hash, hand_id)
    user_id = f"cce_cap_v1_{case_id}_{arm}"

    tool_output_json: str | None = None
    if arm_spec["delivery"] == "static":
        wire_turn1 = proto.build_static_body(
            model=model,
            user=user_id,
            instructions=sys_prompt,
            board_md=board_md,
            catalog=catalog,
            reasoning_effort=effort,
            max_output_tokens=max_tokens,
        )
    else:
        wire_turn1 = proto.build_turn1_body(
            model=model,
            user=user_id,
            instructions=sys_prompt,
            board_md=board_md,
            catalog=catalog,
            include_mre=bool(arm_spec["include_mre"]),
            reasoning_effort=effort,
            max_output_tokens=max_tokens,
        )
        _, tool_output_json = plugin.execute_readonly_capability(src_prep, ctx, hand_id=hand_id, packet_hash=packet_hash)

    return {
        "schema": "cce_cap_v1_frozen_arm@1.0",
        "case_id": case_id,
        "hand_id": hand_id,
        "arm": arm,
        "plugin": arm_spec["plugin"],
        "delivery": arm_spec["delivery"],
        "http_posts": arm_spec["http_posts"],
        "include_mre": arm_spec["include_mre"],
        "capability_tool": plugin.capability_tool(),
        "prompt_version": plugin.prompt_version(ctx),
        "render_version": plugin.render_version,
        "regime_tag": spec["regime_tag"],
        "sample_status": spec["sample_status"],
        "mechanism": spec["mechanism"],
        "settlement_sealed": bool(spec.get("settlement_sealed", False)),
        "identity_proof": spec.get("identity_proof"),
        "packet_hash": packet_hash,
        "catalog": catalog,
        "system_prompt_chars": len(sys_prompt),
        "board_md_chars": len(board_md),
        "tool_output_chars": len(tool_output_json) if tool_output_json else 0,
        "system_prompt_sha256": hashlib.sha256(sys_prompt.encode("utf-8")).hexdigest(),
        "board_md_sha256": hashlib.sha256(board_md.encode("utf-8")).hexdigest(),
        "capability_payload": payload,
        "tool_output_json": tool_output_json,
        "wire_turn1": wire_turn1,
        "wire_turn1_sha256": transport.digest(wire_turn1),
        "board_md": board_md,
        "system_prompt": sys_prompt,
    }


@contextmanager
def _ledger_lock(ledger_path: pathlib.Path):
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = ledger_path.with_suffix(ledger_path.suffix + ".lock")
    fh = open(lock_path, "a+b")
    try:
        if os.name == "nt":
            import msvcrt
            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        yield
    finally:
        try:
            if os.name == "nt":
                import msvcrt
                fh.seek(0)
                msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
        finally:
            fh.close()


def _read_ledger_entries(ledger_path: pathlib.Path) -> list[dict[str, Any]]:
    if not ledger_path.is_file():
        return []
    return [json.loads(ln) for ln in ledger_path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def _append_ledger_entry(ledger_path: pathlib.Path, row: Mapping[str, Any]) -> None:
    with open(ledger_path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(dict(row), ensure_ascii=False, separators=(",", ":")) + "\n")
        fh.flush()
        os.fsync(fh.fileno())


def _ledger_check_arm_headroom(
    ledger_path: pathlib.Path,
    *,
    needed_posts: int,
    authorized_max_calls: int,
) -> None:
    """Fail BEFORE firing Turn 1 if fewer than `needed_posts` calls remain in budget."""
    cap_calls = min(int(authorized_max_calls), GLOBAL_HARD_CAP_HTTP_POSTS)
    with _ledger_lock(ledger_path):
        rows = _read_ledger_entries(ledger_path)
        total_pre = sum(1 for r in rows if r.get("event") == "PRE_DEBIT")
        if total_pre + int(needed_posts) > cap_calls:
            raise RuntimeError(
                f"CALL_CAP_HEADROOM_GATE: used={total_pre} + needed={needed_posts} > cap={cap_calls}"
            )


def _ledger_pre_debit(
    ledger_path: pathlib.Path,
    *,
    post_base_id: str,
    authorized_max_calls: int,
    authorized_max_cny: float,
    reserve_cny: float,
    meta: Mapping[str, Any],
) -> str:
    cap_calls = min(int(authorized_max_calls), GLOBAL_HARD_CAP_HTTP_POSTS)
    with _ledger_lock(ledger_path):
        rows = _read_ledger_entries(ledger_path)
        pre_rows = [r for r in rows if r.get("event") == "PRE_DEBIT"]
        committed_ids = {r["post_id"] for r in rows if r.get("event") == "POST_COMMIT"}
        committed_cny = sum(float(r.get("actual_cny") or 0.0) for r in rows if r.get("event") == "POST_COMMIT")
        open_reserves = sum(
            float(r.get("reserve_cny") or 0.0)
            for r in pre_rows
            if r["post_id"] not in committed_ids
        )
        if len(pre_rows) + 1 > cap_calls:
            raise RuntimeError(f"CALL_CAP_GATE: {len(pre_rows) + 1} > cap {cap_calls}")
        if committed_cny + open_reserves + reserve_cny > authorized_max_cny + 1e-9:
            raise RuntimeError(
                f"CNY_CAP_GATE: committed={committed_cny:.4f} + open={open_reserves:.4f} + reserve={reserve_cny:.4f} > {authorized_max_cny:.4f}"
            )
        attempt_n = sum(1 for r in pre_rows if r.get("post_base_id") == post_base_id) + 1
        unique_post_id = f"{post_base_id}__a{attempt_n}"
        _append_ledger_entry(ledger_path, {
            "event": "PRE_DEBIT",
            "ts_utc": _utc_now_iso(),
            "post_id": unique_post_id,
            "post_base_id": post_base_id,
            "reserve_cny": round(reserve_cny, 6),
            **meta,
        })
        return unique_post_id


def _ledger_post_commit(ledger_path: pathlib.Path, *, post_id: str, actual_cny: float, meta: Mapping[str, Any]) -> None:
    with _ledger_lock(ledger_path):
        _append_ledger_entry(ledger_path, {
            "event": "POST_COMMIT",
            "ts_utc": _utc_now_iso(),
            "post_id": post_id,
            "actual_cny": round(actual_cny, 6),
            **meta,
        })


def _resolve_deepseek_api_key() -> str:
    cfg = transport.load_llm_config_from_env()
    if cfg.get("api_key"):
        return str(cfg["api_key"]).strip()
    for name in ("DEEPSEEK_API_KEY", "ASTRA_PLAYER_LLM_API_KEY", "LLM_API_KEY"):
        val = (os.environ.get(name) or "").strip()
        if val:
            return val
    if os.name == "nt":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as k:
                for name in ("DEEPSEEK_API_KEY", "ASTRA_PLAYER_LLM_API_KEY", "LLM_API_KEY"):
                    try:
                        reg_val, _ = winreg.QueryValueEx(k, name)
                        if str(reg_val or "").strip():
                            return str(reg_val).strip()
                    except FileNotFoundError:
                        continue
        except OSError:
            pass
    return ""


def _is_deepseek_offpeak_now() -> tuple[bool, str]:
    now_utc = dt.datetime.now(dt.timezone.utc)
    now_cst = now_utc + dt.timedelta(hours=8)
    is_weekday = now_cst.weekday() < 5
    hhmm = now_cst.hour * 60 + now_cst.minute
    in_peak = is_weekday and ((9 * 60 <= hhmm < 12 * 60) or (14 * 60 <= hhmm < 18 * 60))
    return (not in_peak), now_cst.strftime("%Y-%m-%d %H:%M:%S CST")


def fetch_deepseek_balance(api_key: str, *, base_url: str = "https://api.deepseek.com") -> dict[str, Any]:
    url = base_url.rstrip("/") + "/user/balance"
    return transport.http_get_json(url, token=api_key, timeout_s=15.0)


def _extract_reasoning_text(terminal_event: Mapping[str, Any]) -> str:
    resp = fin.unwrap_terminal_response(terminal_event)
    chunks: list[str] = []
    for item in resp.get("output") or []:
        if isinstance(item, Mapping) and item.get("type") == "reasoning":
            for part in item.get("content") or []:
                if isinstance(part, Mapping) and isinstance(part.get("text"), str):
                    chunks.append(part["text"])
    return "\n".join(chunks)


def execute_arm_run(
    *,
    pkg: Mapping[str, Any],
    out_dir: pathlib.Path,
    endpoint: str,
    api_key: str,
    ledger_path: pathlib.Path,
    authorized_max_calls: int,
    authorized_max_cny: float,
    pricing_mode: str = "offpeak",
    timeout_s: float = DEFAULT_TIMEOUT_S,
) -> dict[str, Any]:
    """Execute one arm (1 POST for A/B; 2 POSTs for C/D) with full forensic capture & strict safety fences."""
    out_dir.mkdir(parents=True, exist_ok=True)
    record_path = out_dir / "arm_record.json"
    if record_path.is_file():
        existing = json.loads(record_path.read_text(encoding="utf-8"))
        if existing.get("status") == "COMPLETED":
            return existing

    case_id, arm = pkg["case_id"], pkg["arm"]
    is_loopback = _is_loopback_endpoint(endpoint)
    t_start = time.monotonic()

    def _do_post(turn_idx: int, body: Mapping[str, Any], expect_verdict: bool) -> dict[str, Any]:
        post_base_id = f"{case_id}__{arm}__t{turn_idx}"
        est_in = max(8_000, len(json.dumps(body, ensure_ascii=False)) // 2)
        reserve = 0.0 if is_loopback else max(0.55, _estimate_post_cny(
            input_tokens=est_in, cached_tokens=0, output_tokens=int(body.get("max_output_tokens") or 32_768), pricing_mode=pricing_mode
        ))
        unique_post_id = post_base_id
        if not is_loopback:
            unique_post_id = _ledger_pre_debit(
                ledger_path,
                post_base_id=post_base_id,
                authorized_max_calls=authorized_max_calls,
                authorized_max_cny=authorized_max_cny,
                reserve_cny=reserve,
                meta={"case_id": case_id, "arm": arm, "turn": turn_idx, "pricing_mode": pricing_mode},
            )
        (out_dir / f"turn{turn_idx}_request_wire.json").write_text(
            json.dumps(body, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        t0 = time.monotonic()
        try:
            res = proto.stream_responses_isolated(
                endpoint=endpoint,
                api_key=api_key,
                body=body,
                timeout=timeout_s,
                idle_timeout=DEFAULT_IDLE_TIMEOUT_S,
                expect_financial_verdict=expect_verdict,
            )
        except Exception as exc:
            elapsed = round(time.monotonic() - t0, 3)
            p_wire = getattr(exc, "partial_wire_bytes", b"")
            if p_wire:
                (out_dir / f"turn{turn_idx}_raw_sse_partial.wire").write_bytes(p_wire)
            http_st = getattr(exc, "http_status", None)
            err_doc = {
                "post_id": unique_post_id,
                "turn": turn_idx,
                "error_type": type(exc).__name__,
                "error_code": getattr(exc, "code", None),
                "http_status": http_st,
                "detail": str(exc),
                "raw_body": getattr(exc, "raw_body", ""),
                "partial_wire_bytes": len(p_wire),
                "elapsed_s": elapsed,
            }
            (out_dir / f"turn{turn_idx}_error.json").write_text(json.dumps(err_doc, ensure_ascii=False, indent=2), encoding="utf-8")
            if not is_loopback:
                # Only confirmed HTTP 4xx before streaming commits 0.0; mid-stream failures commit conservative reserve!
                is_4xx = isinstance(http_st, int) and 400 <= http_st < 500
                _ledger_post_commit(
                    ledger_path,
                    post_id=unique_post_id,
                    actual_cny=0.0 if is_4xx else reserve,
                    meta={"ok": False, "error": err_doc["error_code"], "est_upper_bound": (not is_4xx)},
                )
            raise
        elapsed = round(time.monotonic() - t0, 3)
        usage = res.get("usage") or {}
        in_tok = int(usage.get("input_tokens") or 0)
        cached_tok = int((usage.get("input_tokens_details") or {}).get("cached_tokens") or 0)
        out_tok = int(usage.get("output_tokens") or 0)
        rsn_tok = int((usage.get("output_tokens_details") or {}).get("reasoning_tokens") or 0)
        act_cny = 0.0 if is_loopback else _estimate_post_cny(
            input_tokens=in_tok, cached_tokens=cached_tok, output_tokens=out_tok, pricing_mode=pricing_mode
        )
        if not is_loopback:
            _ledger_post_commit(
                ledger_path,
                post_id=unique_post_id,
                actual_cny=act_cny,
                meta={"ok": True, "in_tok": in_tok, "cached_tok": cached_tok, "out_tok": out_tok, "rsn_tok": rsn_tok, "elapsed_s": elapsed},
            )
        (out_dir / f"turn{turn_idx}_raw_sse.wire").write_bytes(res["raw_sse_bytes"])
        (out_dir / f"turn{turn_idx}_terminal_event.json").write_text(res["terminal_event_text"], encoding="utf-8")
        rsn_txt = _extract_reasoning_text(res["terminal_event"])
        (out_dir / f"turn{turn_idx}_reasoning.txt").write_text(rsn_txt, encoding="utf-8")
        t_rec = {
            "turn": turn_idx,
            "http_status": res["http_status"],
            "elapsed_s": elapsed,
            "raw_sse_sha256": res["raw_sse_sha256"],
            "wire_body_sha256": res["wire_body_sha256"],
            "usage": {"input_tokens": in_tok, "cached_tokens": cached_tok, "output_tokens": out_tok, "reasoning_tokens": rsn_tok},
            "est_cny": act_cny,
            "completed_financial_item": res["completed_financial_item"],
            "finish_reason": res["finish_reason"],
        }
        (out_dir / f"turn{turn_idx}_meta.json").write_text(json.dumps(t_rec, ensure_ascii=False, indent=2), encoding="utf-8")
        return {**t_rec, "terminal_event": res["terminal_event"]}

    turns: list[dict[str, Any]] = []
    turn1_meta: dict[str, Any] | None = None
    tool_exec_s: float = 0.0

    if pkg["delivery"] == "static":
        if not is_loopback:
            _ledger_check_arm_headroom(ledger_path, needed_posts=1, authorized_max_calls=authorized_max_calls)
        t1 = _do_post(1, pkg["wire_turn1"], expect_verdict=True)
        turns.append({k: v for k, v in t1.items() if k != "terminal_event"})
        final_terminal = t1["terminal_event"]
    else:
        # Resume from completed Turn 1 if already archived with matching wire_turn1_sha256 (zero double-spend!)
        t1_term_path = out_dir / "turn1_terminal_event.json"
        t1_meta_path = out_dir / "turn1_meta.json"
        resumed_t1 = False
        if t1_term_path.is_file() and t1_meta_path.is_file():
            saved_meta = json.loads(t1_meta_path.read_text(encoding="utf-8"))
            if saved_meta.get("wire_body_sha256") == pkg["wire_turn1_sha256"]:
                if not is_loopback:
                    _ledger_check_arm_headroom(ledger_path, needed_posts=1, authorized_max_calls=authorized_max_calls)
                t1 = {**saved_meta, "terminal_event": json.loads(t1_term_path.read_text(encoding="utf-8"))}
                resumed_t1 = True
        if not resumed_t1:
            if not is_loopback:
                _ledger_check_arm_headroom(ledger_path, needed_posts=2, authorized_max_calls=authorized_max_calls)
            t1 = _do_post(1, pkg["wire_turn1"], expect_verdict=False)
        turns.append({k: v for k, v in t1.items() if k != "terminal_event"})
        t_tool0 = time.perf_counter()
        v1 = proto.validate_turn1_capability_response(t1["terminal_event"], expected_tool_name=str(pkg["capability_tool"]))
        tool_out = str(pkg["tool_output_json"])
        wire_turn2 = proto.build_turn2_body(turn1_body=pkg["wire_turn1"], turn1_validated=v1, tool_output_json=tool_out)
        tool_exec_s = round(time.perf_counter() - t_tool0, 6)
        turn1_meta = {
            "call_id": v1["call_id"],
            "tool_name": v1["tool_name"],
            "board_focus": v1["board_focus"],
            "has_reasoning_item": v1["has_reasoning_item"],
            "has_encrypted_content": v1["has_encrypted_content"],
            "tool_output_sha256": hashlib.sha256(tool_out.encode("utf-8")).hexdigest(),
        }
        (out_dir / "stage2_tool_output.json").write_text(tool_out, encoding="utf-8")
        t2 = _do_post(2, wire_turn2, expect_verdict=True)
        turns.append({k: v for k, v in t2.items() if k != "terminal_event"})
        final_terminal = t2["terminal_event"]

    judgment, plan = proto.reduce_turn2_verdict(final_terminal, pkg["catalog"])
    tot_in = sum(t["usage"]["input_tokens"] for t in turns)
    tot_cached = sum(t["usage"]["cached_tokens"] for t in turns)
    tot_out = sum(t["usage"]["output_tokens"] for t in turns)
    tot_rsn = sum(t["usage"]["reasoning_tokens"] for t in turns)
    tot_cny = round(sum(t["est_cny"] for t in turns), 6)

    rec = {
        "schema": "cce_cap_v1_arm_record@1.0",
        "status": "COMPLETED",
        "case_id": case_id,
        "hand_id": pkg["hand_id"],
        "arm": arm,
        "plugin": pkg["plugin"],
        "delivery": pkg["delivery"],
        "http_posts_executed": len(turns),
        "model": pkg["wire_turn1"]["model"],
        "endpoint": endpoint,
        "pricing_mode": pricing_mode,
        "finished_utc": _utc_now_iso(),
        "total_elapsed_s": round(time.monotonic() - t_start, 3),
        "tool_exec_s": tool_exec_s,
        "turns": turns,
        "turn1_capability": turn1_meta,
        "totals": {
            "input_tokens": tot_in,
            "cached_tokens": tot_cached,
            "output_tokens": tot_out,
            "reasoning_tokens": tot_rsn,
            "est_cny": tot_cny,
        },
        "verdict_reduction": {"ok": True, "judgment": judgment, "plan": plan},
        "text_lengths": {
            "rationale_chars": len(judgment.get("comparison") or ""),
            "conditions_chars": len((plan or {}).get("accepted_conditions") or ""),
            "strongest_counter_chars": len(judgment.get(f"{judgment.get('side')}_counter") or "") if judgment.get("side") else 0,
            "cognitive_notes_chars": len(judgment.get("cognitive_notes") or ""),
        },
    }
    record_path.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
    return rec


def _scrub_blind_text(text: str) -> str:
    out = text
    for tok in (proto.CAP_TOOL_ECON, proto.CAP_TOOL_MRE, "cap_v1_static_econ", "cap_v1_static_mre", "cap_v1_tool_econ", "cap_v1_tool_mre"):
        out = out.replace(tok, "[CAPABILITY_REDACTED]")
    return out


def generate_blind_packets(run_dirs: list[pathlib.Path], out_dir: pathlib.Path) -> dict[str, Any]:
    """Generate randomized balanced Latin-square blind packets with tool-name redaction & ARD fields."""
    out_dir.mkdir(parents=True, exist_ok=True)
    by_board: dict[str, dict[str, dict[str, Any]]] = {}
    for d in sorted(run_dirs):
        rp = d / "arm_record.json"
        if not rp.is_file():
            continue
        rec = json.loads(rp.read_text(encoding="utf-8"))
        if rec.get("status") != "COMPLETED":
            continue
        by_board.setdefault(rec["case_id"], {})[rec["arm"]] = rec

    rng = secrets.SystemRandom()
    base_perm = list(ALL_ARMS)
    rng.shuffle(base_perm)
    latin_orders = [tuple(base_perm[i:] + base_perm[:i]) for i in range(len(base_perm))]
    rng.shuffle(latin_orders)
    labels = ("BLIND_ALPHA", "BLIND_BETA", "BLIND_GAMMA", "BLIND_DELTA")

    key_map: dict[str, dict[str, str]] = {}
    for b_idx, case_id in enumerate(sorted(by_board)):
        arm_map = by_board[case_id]
        order = [a for a in latin_orders[b_idx % len(latin_orders)] if a in arm_map]
        mapping = {labels[i]: arm for i, arm in enumerate(order)}
        key_map[case_id] = mapping
        lines = [f"# Blind Review Packet — `{case_id}`\n", "*(Arms randomized via CSPRNG Latin square & scrubbed of tool identifiers; judge final verdict quality only.)*\n"]
        for lbl, arm in mapping.items():
            rec = arm_map[arm]
            vr = rec["verdict_reduction"]
            j, p = vr["judgment"], vr["plan"] or {}
            side_key = f"{j.get('side')}_counter" if j.get("side") else ""
            counter_txt = _scrub_blind_text((j.get(side_key) or "") if side_key else "")
            ard_block = ""
            if j.get("depends_on_ard"):
                ard_block = (
                    f"- **ARD Responsibility**: {_scrub_blind_text(str(p.get('ard_responsibility_meaning') or ''))}\n"
                    f"- **ARD Review Basis**: {_scrub_blind_text(str(p.get('ard_review_on') or ''))}\n"
                )
            lines.extend([
                f"## {lbl}\n",
                f"- **Action**: `{j.get('action')}` | **Side**: `{j.get('side')}` | **M1**: `{p.get('invalidation')}` | **ARD depends**: `{j.get('depends_on_ard')}`",
                ard_block,
                f"- **Rationale (`comparison`)**:\n{_scrub_blind_text(j.get('comparison') or '')}\n",
                f"- **Strongest Counter**:\n{counter_txt}\n" if side_key else "",
                f"- **Frozen Conditions (`C`)**:\n{_scrub_blind_text(p.get('accepted_conditions') or '')}\n",
                f"- **Cognitive Notes (Non-Authoritative)**:\n{_scrub_blind_text(j.get('cognitive_notes') or '')}\n",
            ])
        (out_dir / f"BLIND_PACKET_{case_id}.md").write_text("\n".join(lines), encoding="utf-8")

    (out_dir / "BLIND_KEY_SEALED.json").write_text(json.dumps(key_map, ensure_ascii=False, indent=2), encoding="utf-8")
    return key_map


def cmd_freeze(args: argparse.Namespace) -> None:
    boards = args.boards or ["LIVE024_20261208", "REAL_20261120", "REAL_20261201", "REAL_20261117", "REAL_20261124", "REAL_20261121", "REAL_20261117_17Z", "SYN_SINGLE_SIDE_1120"]
    custom_map = discover_custom_sources(pathlib.Path(args.custom_sources)) if args.custom_sources else {}
    provider = CausalHistoricalMreProvider() if EXT_1H_PARQUET.is_file() and MRE_PANEL_PARQUET.is_file() else None
    rv8_cache = _load_rv8() if RV8_PATH.is_file() else None

    out_root = pathlib.Path(args.out_dir)
    out_root.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, Any] = {"schema": "cce_cap_v1_frozen_manifest@1.0", "generated_utc": _utc_now_iso(), "boards": {}}

    for case_id in boards:
        b_dir = out_root / case_id
        b_dir.mkdir(parents=True, exist_ok=True)
        b_summary: dict[str, Any] = {}
        for arm in ALL_ARMS:
            pkg = build_arm_package(case_id=case_id, arm=arm, provider=provider, rv8_cache=rv8_cache, custom_map=custom_map)
            (b_dir / f"{arm}_package.json").write_text(json.dumps(pkg, ensure_ascii=False, indent=2), encoding="utf-8")
            (b_dir / f"{arm}_board.md").write_text(pkg["board_md"], encoding="utf-8")
            if pkg["tool_output_json"]:
                (b_dir / f"{arm}_tool_output.json").write_text(pkg["tool_output_json"], encoding="utf-8")
            mre_st = (pkg["capability_payload"].get("mre_outcomes") or {}).get("quality_status")
            b_summary[arm] = {
                "plugin": pkg["plugin"],
                "delivery": pkg["delivery"],
                "http_posts": pkg["http_posts"],
                "sys_chars": pkg["system_prompt_chars"],
                "board_chars": pkg["board_md_chars"],
                "tool_chars": pkg["tool_output_chars"],
                "mre_status": mre_st,
                "wire_turn1_sha256": pkg["wire_turn1_sha256"],
            }
        # Parity assertions on every frozen board!
        pkg_a = json.loads((b_dir / "A_package.json").read_text(encoding="utf-8"))
        pkg_b = json.loads((b_dir / "B_package.json").read_text(encoding="utf-8"))
        pkg_c = json.loads((b_dir / "C_package.json").read_text(encoding="utf-8"))
        pkg_d = json.loads((b_dir / "D_package.json").read_text(encoding="utf-8"))
        assert pkg_a["capability_payload"]["economics"] == pkg_c["capability_payload"]["economics"]
        assert pkg_b["capability_payload"]["economics"] == pkg_d["capability_payload"]["economics"]
        assert pkg_b["capability_payload"]["mre_outcomes"] == pkg_d["capability_payload"]["mre_outcomes"]
        assert pkg_c["board_md_sha256"] == pkg_d["board_md_sha256"]
        manifest["boards"][case_id] = b_summary
        print(
            f"[FROZEN] {case_id:20s} | MRE={str(b_summary['B']['mre_status']):11s} | "
            f"A_bd={b_summary['A']['board_chars']:5d} B_bd={b_summary['B']['board_chars']:5d} "
            f"C/D_bd={b_summary['C']['board_chars']:5d} C_tool={b_summary['C']['tool_chars']:4d} D_tool={b_summary['D']['tool_chars']:4d}"
        )

    (out_root / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")


def cmd_loopback_e2e(args: argparse.Namespace) -> None:
    """Zero-cost local 127.0.0.1 HTTP SSE end-to-end verification across all 4 arms (6 HTTP POSTs)."""
    pkg_dir = pathlib.Path(args.frozen_dir)
    case_id = args.board
    out_root = pathlib.Path(args.out_dir)
    out_root.mkdir(parents=True, exist_ok=True)
    pkgs = {arm: json.loads((pkg_dir / case_id / f"{arm}_package.json").read_text(encoding="utf-8")) for arm in ALL_ARMS}
    chosen_cand = sorted(pkgs["A"]["catalog"])[0]
    post_counter = {"count": 0}

    class _MockDeepSeekHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *a: Any) -> None:
            pass

        def do_POST(self) -> None:
            post_counter["count"] += 1
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))).decode("utf-8"))
            is_turn1_cap = isinstance(body.get("input"), list) and len(body["input"]) == 1
            if is_turn1_cap:
                cap_tool_name = [t["name"] for t in body["tools"] if t["name"] in proto.READONLY_CAP_TOOLS][0]
                resp = {
                    "id": f"mock_t1_{post_counter['count']}",
                    "object": "response",
                    "status": "completed",
                    "model": body["model"],
                    "store": False,
                    "previous_response_id": None,
                    "output": [
                        {
                            "type": "reasoning",
                            "id": f"rs_{post_counter['count']}",
                            "status": "completed",
                            "content": [{"type": "reasoning_text", "text": "Loopback stage 1 objective board reading."}],
                            "summary": [],
                            "encrypted_content": f"mock_t1_{post_counter['count']}-0",
                        },
                        {
                            "type": "function_call",
                            "id": f"fc_{post_counter['count']}",
                            "status": "completed",
                            "call_id": f"call_00_mock_{post_counter['count']}",
                            "name": cap_tool_name,
                            "arguments": json.dumps({"board_focus": "核对路径余量、ARD 与对齐价流。", "sides": "both"}, ensure_ascii=False),
                        },
                    ],
                    "usage": {"input_tokens": 6200, "input_tokens_details": {"cached_tokens": 0}, "output_tokens": 450, "output_tokens_details": {"reasoning_tokens": 380}},
                }
            else:
                if isinstance(body.get("input"), list):
                    inp = body["input"]
                    assert len(inp) == 4 and inp[1]["type"] == "reasoning" and inp[2]["type"] == "function_call"
                    assert inp[3]["type"] == "function_call_output" and inp[3]["call_id"] == inp[2]["call_id"]
                verdict_tool = [t for t in body["tools"] if t.get("name") == fin.FUNCTION][0]
                req_cand = verdict_tool["parameters"]["properties"]["verdict"]["anyOf"][0]["properties"]["candidate"]["enum"][0]
                verdict_args = json.dumps({
                    "verdict": {
                        "action": "Accept",
                        "candidate": req_cand,
                        "m1": "new_entry",
                        "ard": {"depends": False},
                        "conditions": "（1）已知不利事实；（2）核心承担理由；（3）时钟/覆盖不确定性；（4）独立可观测证伪事实。",
                        "strongest_counter": "所选侧最强反证。",
                        "rationale": "回环验证裁决：结合客观路径与合同经济/到期结果完成承保判断。",
                        "cognitive_notes": "loopback verification",
                    }
                }, ensure_ascii=False)
                resp = {
                    "id": f"mock_v_{post_counter['count']}",
                    "object": "response",
                    "status": "completed",
                    "model": body["model"],
                    "store": False,
                    "previous_response_id": None,
                    "output": [
                        {
                            "type": "reasoning",
                            "id": f"rs_{post_counter['count']}",
                            "status": "completed",
                            "content": [{"type": "reasoning_text", "text": "Loopback final verdict reasoning."}],
                            "summary": [],
                            "encrypted_content": f"mock_v_{post_counter['count']}-0",
                        },
                        {
                            "type": "function_call",
                            "id": f"fc_{post_counter['count']}",
                            "status": "completed",
                            "call_id": f"call_00_verdict_{post_counter['count']}",
                            "name": fin.FUNCTION,
                            "arguments": verdict_args,
                        },
                    ],
                    "usage": {"input_tokens": 7200, "input_tokens_details": {"cached_tokens": 6100}, "output_tokens": 700, "output_tokens_details": {"reasoning_tokens": 520}},
                }
            events = [
                {"type": "response.created", "response": {"id": resp["id"], "status": "in_progress", "model": resp["model"]}},
                {"type": "response.output_item.added", "output_index": 1, "item": {**resp["output"][1], "status": "in_progress", "arguments": ""}},
                {"type": "response.function_call_arguments.done", "output_index": 1, "item_id": resp["output"][1]["id"], "arguments": resp["output"][1]["arguments"]},
                {"type": "response.output_item.done", "output_index": 1, "item": resp["output"][1]},
                {"type": "response.completed", "response": resp},
            ]
            raw = ("".join(f"data: {json.dumps(e, ensure_ascii=False)}\n\n" for e in events) + "data: [DONE]\n\n").encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

    with socketserver.TCPServer(("127.0.0.1", 0), _MockDeepSeekHandler) as srv:
        port = srv.server_address[1]
        th = threading.Thread(target=srv.serve_forever, daemon=True)
        th.start()
        try:
            ep = f"http://127.0.0.1:{port}/responses"
            run_dirs: list[pathlib.Path] = []
            for arm in ALL_ARMS:
                rd = out_root / f"{case_id}__{arm}"
                rec = execute_arm_run(
                    pkg=pkgs[arm],
                    out_dir=rd,
                    endpoint=ep,
                    api_key="loopback-zero-cost",
                    ledger_path=out_root / "loopback_unused_ledger.jsonl",
                    authorized_max_calls=0,
                    authorized_max_cny=0.0,
                    timeout_s=15.0,
                )
                assert rec["status"] == "COMPLETED"
                assert rec["http_posts_executed"] == ARM_SPECS[arm]["http_posts"]
                assert rec["verdict_reduction"]["ok"] is True
                run_dirs.append(rd)
            assert post_counter["count"] == 6, f"expected 6 HTTP POSTs (1+1+2+2), got {post_counter['count']}"
            blind_key = generate_blind_packets(run_dirs, out_root / "blind")
            assert len(blind_key[case_id]) == 4
            print(f"LOOPBACK_E2E_PASS: board={case_id}, arms=A/B/C/D, http_posts={post_counter['count']}, blind_packets=OK")
        finally:
            srv.shutdown()


def cmd_run(args: argparse.Namespace) -> None:
    endpoint = str(args.endpoint or DEFAULT_ENDPOINT)
    if not _is_loopback_endpoint(endpoint):
        if not (args.confirm_paid_api_authorized and args.authorized_max_calls and float(args.authorized_max_cny or 0.0) > 0.0):
            raise SystemExit(
                "REFUSED: Paid external API execution requires --confirm-paid-api-authorized, "
                "--authorized-max-calls (1..12), and --authorized-max-cny (>0)."
            )
        if not (1 <= int(args.authorized_max_calls) <= GLOBAL_HARD_CAP_HTTP_POSTS):
            raise SystemExit(f"REFUSED: --authorized-max-calls must be in 1..{GLOBAL_HARD_CAP_HTTP_POSTS}")

    api_key = "" if _is_loopback_endpoint(endpoint) else _resolve_deepseek_api_key()
    if not _is_loopback_endpoint(endpoint) and not api_key:
        raise SystemExit("REFUSED: missing DeepSeek API key in environment or Windows HKCU Environment registry")
    if not _is_loopback_endpoint(endpoint) and str(args.pricing_mode) == "offpeak":
        is_off, cst_str = _is_deepseek_offpeak_now()
        if not is_off:
            raise SystemExit(f"REFUSED: --pricing-mode offpeak blocked during weekday peak window ({cst_str})")

    pkg_dir = pathlib.Path(args.frozen_dir)
    out_root = pathlib.Path(args.out_dir)
    out_root.mkdir(parents=True, exist_ok=True)
    ledger_path = pathlib.Path(args.ledger_path or DEFAULT_LEDGER_PATH)

    if not _is_loopback_endpoint(endpoint):
        bal_before = fetch_deepseek_balance(api_key)
        (out_root / "balance_before.json").write_text(json.dumps(bal_before, ensure_ascii=False, indent=2), encoding="utf-8")

    # Recommended execution order: run C first if --probe-tool-first (default True) to fail-fast on protocol issues!
    arms = list(args.arms or (["C", "A", "D", "B"] if args.probe_tool_first else list(ALL_ARMS)))
    for case_id in args.boards:
        for arm in arms:
            pkg = json.loads((pkg_dir / case_id / f"{arm}_package.json").read_text(encoding="utf-8"))
            rd = out_root / f"{case_id}__{arm}"
            try:
                rec = execute_arm_run(
                    pkg=pkg,
                    out_dir=rd,
                    endpoint=endpoint,
                    api_key=api_key or "loopback",
                    ledger_path=ledger_path,
                    authorized_max_calls=int(args.authorized_max_calls or 0),
                    authorized_max_cny=float(args.authorized_max_cny or 0.0),
                    pricing_mode=str(args.pricing_mode),
                    timeout_s=float(args.timeout_s),
                )
                print(f"[OK] {case_id} {arm} posts={rec['http_posts_executed']} out={rec['totals']['output_tokens']} cny={rec['totals']['est_cny']} action={rec['verdict_reduction']['judgment']['action']}/{rec['verdict_reduction']['judgment'].get('side')}", flush=True)
            except Exception as exc:
                print(f"[EARLY_STOP] {case_id} {arm} failed ({type(exc).__name__}: {exc}). Forensic files saved in {rd}. Stopping batch!", flush=True)
                if not _is_loopback_endpoint(endpoint):
                    try:
                        bal_after = fetch_deepseek_balance(api_key)
                        (out_root / "balance_after_early_stop.json").write_text(json.dumps(bal_after, ensure_ascii=False, indent=2), encoding="utf-8")
                    except Exception as bal_exc:
                        (out_root / "balance_after_early_stop_error.txt").write_text(str(bal_exc), encoding="utf-8")
                raise SystemExit(2)

    if not _is_loopback_endpoint(endpoint):
        bal_after = fetch_deepseek_balance(api_key)
        (out_root / "balance_after.json").write_text(json.dumps(bal_after, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description="CCE-CAP-V1 Controlled 2x2 Factorial Experiment Harness")
    sub = p.add_subparsers(dest="cmd", required=True)

    pf = sub.add_parser("freeze", help="Freeze boards & verify 2x2 parity (0 API calls)")
    pf.add_argument("--boards", nargs="*", default=None)
    pf.add_argument("--custom-sources", default=None)
    pf.add_argument("--out-dir", default=str(WS_ROOT / "work" / "frozen_packages"))
    pf.set_defaults(func=cmd_freeze)

    pl = sub.add_parser("loopback-e2e", help="Run local 127.0.0.1 HTTP SSE loopback E2E across A/B/C/D (0 API calls)")
    pl.add_argument("--board", default="LIVE024_20261208")
    pl.add_argument("--frozen-dir", default=str(WS_ROOT / "work" / "frozen_packages"))
    pl.add_argument("--out-dir", default=str(WS_ROOT / "work" / "loopback_e2e"))
    pl.set_defaults(func=cmd_loopback_e2e)

    pr = sub.add_parser("run", help="Execute real API batch (REFUSES unless explicitly authorized)")
    pr.add_argument("--boards", nargs="+", required=True)
    pr.add_argument("--arms", nargs="*", default=None)
    pr.add_argument("--frozen-dir", default=str(WS_ROOT / "work" / "frozen_packages"))
    pr.add_argument("--out-dir", default=str(WS_ROOT / "work" / "live_runs"))
    pr.add_argument("--endpoint", default=DEFAULT_ENDPOINT)
    pr.add_argument("--ledger-path", default=str(DEFAULT_LEDGER_PATH))
    pr.add_argument("--pricing-mode", choices=("offpeak", "peak"), default="offpeak")
    pr.add_argument("--timeout-s", type=float, default=DEFAULT_TIMEOUT_S)
    pr.add_argument("--probe-tool-first", action=argparse.BooleanOptionalAction, default=True)
    pr.add_argument("--confirm-paid-api-authorized", action="store_true", default=False)
    pr.add_argument("--authorized-max-calls", type=int, default=0)
    pr.add_argument("--authorized-max-cny", type=float, default=0.0)
    pr.set_defaults(func=cmd_run)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
