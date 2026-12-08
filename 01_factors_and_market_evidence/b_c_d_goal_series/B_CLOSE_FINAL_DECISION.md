# 01. B-CLOSE Final Scientific Decision Brief

- **Terminal Status**: **`B_RESEARCH_CLOSEOUT_READY_FOR_REVIEW`**
- **Generated (UTC)**: `2026-12-02T04:11:34.657619+00:00`
- **Authoritative Project Reference**: `xxproject-server-9d634d10e86f-2bf0a4fa12a1` (commit `9d634d10e86f0d164d0aceabc5af9680492cf07c`, verified live on `xx-eu` at `2026-12-01T16:57:53.211144+00:00`; unaccepted `codex/business-convergence` excluded; `2026-12-02` `daily_r16@3` immutable-plan conflict documented).
- **Data Vault Integrity**: `dev-research-ready-v1` root SHA-256 `8BE5C4A63708CF6811A862C89E30B6D0824039EEE300C02A0AD90781C3F5436F` (`match=True`); P3 (`2020-11..2022-10`) & Stage-A Confirm/Holdout untouched (`N_strict=844`, `N_oof=590` after excluding `2023-03-25`).
- **Regression Suite**: **`23 passed in 36.27s`** (`0` failed, `0` skipped — 14 inherited tests + 9 B-CLOSE invariant/invariance tests in `tests/test_bclose_fixes.py`).
- **Colab Runtime Status**: Zero active assignments (`0.00/hr`, verified post-B-CLOSE via Cloud Shell CLI).

## 1. Substantive Fixes Completed (`SCIENTIFIC_CORRECTION_LEDGER`)
1. Fixed swapped Hansen (2005) SPA bounds (`p_lower <= p_consistent <= p_upper`), aligned EWC `df = B_use` (`14`), added Clopper-Pearson binomial CIs and zero `p=0.0` reporting.
2. Fixed `cond_sev_rmse_btc` (evaluating `E[L | L>0, X]` from predictive draws instead of unconditional `E[L]`) and added near-OTM `local_ece_near_otm` (`z <= 0.70`).
3. Fixed policy controls via `evaluate_policy_envelope_v2`: 4 disjoint gate-eligibility strata, voluntary-vs-forced Reject separation, stratum permutation MC, block time-preserving MC, real per-cycle `0.004 BTC` stress-budget cap (no post-hoc `pnl * rb_scale`), and purged fold-internal `tr`/`te` DFL fitting.
4. Added both `M0b_Uncond_Ret_Emp_Mapped` and true Corsi `V3b_Corsi_HAR_RV16h` (`spot_1m` train-target RV) to resolve volatility vs residual-shape attribution cleanly.
5. Withdrew leaked `S3_Adverse_rho` and leaked Student-t `96.4%` Oracle; replaced with strictly causal latent-state GSM adverse-selection DGP and past-only GARCH+GSM Oracle.
6. Re-audited `C7` (`T-4h`/`T-2h`) over `R0_StrongCurrentState` (`z_rem_sq`, `gauss_breach_prob_rem`, `dist_rem_pct`, `rv_4h`) with full Holm-40, and de-confounded Study 5 path Pareto via exact matched-participation thinning.
7. Ran fully aligned S5 (`R=2000` EWC/IM, `R=400` SBB/SPA) and conditioned S4 Gaussian-null (`B=499`) refuting Gaussian calibration for `V1_Sig14d_FHS_ZeroMean`.

## 2. Which Conclusions Changed vs. Previous Phase B Reports
- **FHS vs Gaussian vs Unconditional Return Distribution**: `V1_Sig14d_FHS_ZeroMean` decisively beats `V1_Sig14d_Gauss_ZeroDrift` (`Put tw02: 0.00014535 -> 0.00013984`, `ECE: 0.061405 -> 0.024403`, `SPA p_c=0.006`, `Conditioned S4 p=0.002`). **However**, against `M0b_Uncond_Ret_Emp_Mapped`, **NO** conditional volatility engine (`V1`–`V6`, including `V3b_Corsi_HAR_RV16h` and `V4_HARLike_Full`) achieves SPA significance (`Put tw02 p_c=0.2707`, `Call p_c=0.1429`), and true Corsi `V3b` vs `V1_Sig14d` MSE is null (`Put p2=0.932733`). Thus **minimal FHS with existing `sigma_14d` (`MCLR-v1`) captures all reliable calibration gain without complex HAR/GARCH weights**.
- **Strategy Competition & Real Stress Budget**: Under Hansen SPA and per-cycle `0.004 BTC` stress budgeting, `COMPLEX_METHODS_NO_DEMONSTRATED_INCREMENT` (`DFL`, `PolicyTree`, `CSL`, `EBM`, `LGBM`, `TabPFN v2`: `S1_r=0.15 SPA vs B0_Wider_Dist p_c=0.792`, `S2 p_c=0.3145`, `S2b p_c=0.0715`). With per-cycle stress cap on `S1_r=0.15`, `B0_Wider_Dist` (`+0.00025098`) even exceeds `PTO_V1_FHS` (`+0.0002337`).
- **`C7` & Intraday Path Gains Downgraded / Withdrawn**: **0/40** C7 tests survive Holm-40 (`adv_tfi_4h` negative on 4/4 arms); Study 5 intraday entry reductions were confounded by lower participation (`B0_Wider_Dist` thinned to `k=246` gives `entry1m=0.0424` vs `Joint=0.0542`).
- **Known-DGP Oracle Ratio**: B-GOAL `96.4%` withdrawn; clean GARCH+GSM past-only `Realistic_Qdet_Sig14d_FHS_PastFit` gets `67.6%` of latent Bayes Oracle (`NoCredit = -57.5%`).
- **Stage-2 Hold/Revoke**: `9d634d10` ALREADY contains spatial underwriter framing, sunk-cost rule, `short_buyback_total_btc` rendering, and `post-ES touch gate`; real-market exit value remains `UNIDENTIFIABLE`.

## 3. Aligned Statistical Calibration Summary (`S5`)
| Statistic (`G=590`, `ewc_df=14`) | EWC Type I [CP95] | EWC Cov95 | IM Type I [CP95] | SBB / SPA Type I |
| :--- | :--- | :--- | :--- | :--- |
| `mse_diff` (`R=2000`) | `0.044` `[0.0354, 0.0539]` | `0.956` | `0.043` `[0.0345, 0.0528]` | — |
| `tail_sq_diff` (`R=2000`) | `0.047` `[0.0381, 0.0572]` | `0.953` | `0.0475` `[0.0386, 0.0578]` | — |
| `pnl_high_disagree` (`dis=0.5072`) | `0.045` `[0.0363, 0.055]` | `0.955` | `0.047` `[0.0381, 0.0572]` | SBB `0.045` `[0.0269, 0.0702]` / SPA(K=8) `0.0575` |
| `pnl_low_disagree` (`dis=0.0428`) | `0.041` `[0.0327, 0.0506]` | `0.959` | `0.034` `[0.0265, 0.0429]` | SBB `0.0425` |

## 4. What Enters Next-Stage Real-Player Neon API Experiments (`PLAYER_EXPERIMENT_HANDOFF.md`)
- **Formally Stopped Research Lines**: Open-ended Dev feature discovery, C1-C7 / SC1-SC2 constructs, ML/DL/SR/TabPFN/DFL/PolicyTree complexity expansion, spot-1m path-penalty filters, and Student-t divergence labs.
- **Eligible Independent Enhancements**: ONLY **`CAND-01`** (rendering `source.json` credit/fee/breakeven/`1/S_T` payoff semantics into `p0_strict@1`) and **`CAND-02`** (`MCLR-v1` `V1_Sig14d_FHS_ZeroMean` advisory with explicit `VolSpike` caution & SBB band), tested **separately** in unbundled A/B against frozen `9d634d10` baseline + Adapted-Sham + `B0_Wider_Dist` + `Q_det`, plus infra-only **`CAND-08`** (`Dossiers.settle()` counterfactual patch spec).
- **Qualification Verdict**: **`ELIGIBLE_FOR_OFFLINE_PLAYER_AB_ONLY`** (`REAL_ECONOMIC_VALUE = UNIDENTIFIED_PENDING_EPISODES`, NO production promotion).
