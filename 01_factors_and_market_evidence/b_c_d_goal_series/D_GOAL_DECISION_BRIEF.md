# xxproject D-GOAL v1.0 Executive Scientific Decision Brief

- **Final Closeout State**: **`D_RESEARCH_FINAL_CLOSEOUT_READY`** (Scientific Research Verdict: **`NO_DEMONSTRATED_INCREMENT`**; A/B/C/D research closed)
- **Generated (UTC)**: `2026-12-02T13:16:18.376613+00:00`
- **Baseline Preserved**: Original `A_BASE` + `S2_BASE` (`gemini-4-neon`, `low`), production reference `9d634d10e86f0d164d0aceabc5af9680492cf07c` (`PRODUCTION_BASELINE_UNVERIFIED` live check skipped; zero prod edits).
- **Zero Paid LLM API Guarantee**: `0` new API calls (`runs/c_goal_20261202/api_ledger.jsonl` SHA-256 unchanged `3A1D168FBA532EB024CA120C516BDC28D50274461AADD98966459DF2F87DA1C9`).
- **Colab Execution & Resource Hygiene**: Tesla T4 (`189.39s`), `isolation_passed=True`, `Active assignments: 0` (`1046.98 CU`).
- **4-Layer C4 (`2023-09-01..2025-03-05`, 30 VAL cycles) Boundary Accounting**:
  - **D Evaluation Targets & Level-2 OOF Meta-Models**: `0 / 560` C4 cycles included.
  - **Causal 14d-Purged Historical FHS Pools**: Strictly causal per decision (`label_available_ts <= t - 14d`), but cycles after `2023-09-15` legitimately draw matured historical returns falling within C4's calendar span.
  - **Inherited `bclose_dist_oof.npz` Benchmark Cache**: `18 / 20` expanding B-CLOSE folds include C4 calendar rows in `train_idx` (retained as fixed prior benchmark only; NOT claimed as C4-isolated across all fitting layers).

## 1. Executive Verdict & What Truly Changed
After fixing 8 scientific/record/engineering defects (`CORR-01`..`CORR-08`) and completing asset hardening without reopening model/factor/prompt search:
1. **Stress Pressure (`min_side_stress15_el`, `ΔR`, slopes, minimax) — `NO_DEMONSTRATED_INCREMENT`**:
   - `B1_NormalRisk` already predicts `min_s15` (`R^2 = 0.9422`), `r_p(1.5)` (`0.9849`), and `r_c(1.5)` (`0.9726`).
   - Within normal `R(1.0)` terciles, C3's 6x `min_s15` stratification collapses to `0.000147` vs `0.000147` BTC.
   - Across all **13** nested OOF regression/classification tasks (`Ridge`, `Spline`, `GBDT`, `LogReg`), stress features yield **0/13** improvements (`p_holm = 0.040..1.0` with negative gains). Switching on the 96 `1.5x` stress flips increases realized loss (`0.000240` vs `0.000135`, `p_ewc=0.371149`).
2. **VolSpike Recalibration (`MCLR-v2-RMS` & variants) — `NO_DEMONSTRATED_INCREMENT` (`SYNTHETIC_MECHANISM_SUPPORTED` only)**:
   - On All-560 BTC-denominated `tw02`, Hansen SPA gives `p_consistent=0.1898` (Put) and `0.3457` (Call) vs `D_MCLR_v1_Purged`, and `0.5455` / `0.1928` vs `M0b_Uncond`.
   - On `VolSpike_gt1p5 (n=56)`, `D_MCLR_v2_RMS_60_40` flips Put bias from `-0.000063` to `+0.000067` while worsening Put Brier (`0.1430 -> 0.1474`), ECE5 (`0.0203 -> 0.0404`), and side loss (`0.000215 -> 0.000217`).
3. **Epistemic Reliability — `NO_DEMONSTRATED_INCREMENT`**:
   - Controlling for `B1_NormalRisk`, epistemic signals improve **0/5** error/tail-miss/ranking tasks (`p_ewc = 0.069..0.844`); `SYN_4` confirms `14.8%` silent severe misses under calm `rv_mismatch`.
4. **Computational Distillation — Direct Exact Wins**:
   - Vectorized exact `1/S_T` FHS costs only **`103.48 us/cycle`** (`57.95 ms` for 560 cycles) with zero approximation error; `K64` causes `18/560` side flips.
5. **D4 Decision Failure-Mechanism Hypothesis (Supported Hypothesis, Not Uniquely Identified Causal Proof)**:
   - Across all **3** C4 `HARMFUL_FLIP` hands (`B2_VAL_10` `+0.001558`, `D1_VAL_03` `+0.000058`, `D1_VAL_09` `+0.000057`), paired trace comparison supports the failure-mechanism hypothesis that `C3_NO_CRED_FULL` anchored on static collinear MCLR/1.5x numbers to override `A_BASE`'s aligned 4h flow counter-evidence (recorded as an empirical hypothesis, not uniquely identified causal proof).

## 2. Hardened Retained Engineering Assets (Final Closeout)
| Asset | Hardened Version | Engineering Status | Dev Risk Increment | Confirmation / Economic Value |
| :--- | :--- | :--- | :--- | :--- |
| `D_ASSET_01_EXACT_RISK_CORE` (`src/dgoal_minimal_asset.py` + `src/dgoal_math.py`) | `dgoal_minimal_risk_core@1.1` | `MATH_OR_ENGINEERING_VERIFIED` | `NO_DEMONSTRATED_INCREMENT` beyond `MCLR-v1` | `CONFIRMATION_ELIGIBLE=false`, `REAL_ECONOMIC_VALUE=UNIDENTIFIED`, `PLAYER_EFFECT_UNTESTED` |
| `D_ASSET_02_ELIGIBLE_SHADOW_ADAPTER` (`src/dgoal_shadow_adapter.py`) | `eligible_shadow_record@1.1` | `MATH_OR_ENGINEERING_VERIFIED` | N/A (Observability Schema) | Enables future identifiable bilateral evaluation across Accept/Reject/Unchosen |

## 3. Standalone Verification & Engineering Migration Boundary
1. **Zero Production Modifications**: Production repository (`9d634d10`), `A_BASE`/`S2_BASE` prompts, hard gates, `TP`, `M1`, and live trading permissions remain completely untouched; no live services added.
2. **Research Permanently Closed**: No further historical Dev factor, stress, or paid LLM search rounds.
3. **Standalone Acceptance Entrypoint**: Inside unpacked `D_GOAL_ACCEPTANCE_BUNDLE.zip`, install `requirements_minimal.txt` (`numpy`, `scipy`, `pytest`) and run `python run_standalone_tests.py` (no historical parquet/vault files or paid API keys required).
