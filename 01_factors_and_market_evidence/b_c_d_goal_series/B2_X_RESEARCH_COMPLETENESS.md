# B2-X Research Completeness Report

- **Terminal State**: **`B2_X_RESEARCH_COMPLETION_READY_FOR_REVIEW`**
- **Generated (UTC)**: `2026-12-02T03:23:10.173155+00:00`
- **Dataset & Evaluation Basis**: Strict `cycle_valid_strict == True` & `strict_path_ok_16h == True` (`N_strict = 844`, `N_oof = 590` over `20` forward-walk folds).
- **Economic Boundary Notice**: Synthetic conditional utility experiments (`S1`, `S2`, `S2b`, `S3`) verify conditional behavior under explicit pricing regimes with Deribit taker fees and `0.00008 BTC` net credit floor; **they do not claim real-market economic profitability**, and intraday path metrics strictly use `SPOT_1M_PROXY_NOT_PRODUCTION_M1` (never M1 mark or fabricated exit PnL).

## 1. Prerequisite Scientific Fixes Completed & Tested (`tests/test_b2x_fixes.py`)
1. Excluded `cycle_valid_strict == False` row (`2023-03-25`: 1 row removed -> `844` rows).
2. Eliminated full-sample clipping leakage via strict fold-training `fold_upper_clip`.
3. Replaced 250-point truncated CRPS grid with exact empirical CRPS & Gneiting-Ranjan chaining `twCRPS`.
4. Added exact inverse-leg Deribit taker fees to all synthetic scenarios (`S2` zero-fee bug fixed) plus live `0.00008 BTC` minimum net credit floor gate.
5. Kept unmasked counterparty outcomes (`pnl_put`, `pnl_call`) on rejected cycles to measure genuine reject counterfactuals (`reject_cf_*`).
6. Applied production stress-budget sizing cap (`0.004 BTC` per cycle using `spread_stress_loss_btc`) for `log_growth_cap`.
7. Built exact analytical + MC matched-sidemix, 50/50 matched-rate, and matched-risk-budget controls.
8. Enforced Hansen SPA (`B=500`, SBB block=5) and Romano-Wolf StepM multiplicity control across candidate families.
9. Added independent quote noise to `S3_Adverse_rho` and included `PolicyTree_Depth2_StateOnly` to prevent synthetic quote-inversion bias.

## 2. Explicit Answers to B2-X §9 Closing Questions

### Q1. Did Direct Decision-Focused Learning, Cost-Sensitive Learning, or Low-Complexity Policy Learning Outperform Prediction-then-Optimize?
- **Answer (Nuanced Negative / Conditional)**: No. Across realistic pricing regimes (`S1_r=0.15`, `S2_Sig14d_kappa=0.00`, `S2b_PutSkewPremium`), `DFL_Smooth_Utility`, `DFL_RiskSensitive_Tail`, `CSL_RegretWeighted_LogReg`, and `PolicyTree_Depth2/3` do **not** achieve statistically significant Hansen SPA outperformance against either `B0_Wider_Dist` (`p_cons=0.7565` on `S1_r=0.15`; `0.2834` on `S2_Sig14d`) or `PTO_V4_HAR_Full_FHS` (`p_cons=0.3154` on `S1_r=0.15`). No model was prematurely filtered by RMSE alone: `PTO_M5_EBM` and `PTO_M7_LGBM` competed directly in every scenario (note `M7_LGBM` ranked #2 under `S2_Sig14d_kappa=0.00` without SPA significance `p_cons=0.2834`).

### Q2. Where Did HAR-Like Advantages Truly Originate (Vol Scale vs Empirical Residuals vs Drift vs Inverse Convexity vs Tail)?
- **Answer (FHS Empirical Residuals Dominate Vol Weights)**: Replacing analytical Gaussian (`V1_Sig14d_Gauss_ZeroDrift`, Put ECE `0.061405`, `tw02=0.000145`) with causal empirical residuals (`V1_Sig14d_FHS_ZeroMean`, Put ECE `0.024403`, `tw02=0.000140`) accounts for nearly all predictive and decision gain (`Put tw02 SPA vs Gauss p_cons=0.008`). Holding `FHS_Emp` residuals fixed, `HAR_Full` vs `Sigma_14d` MSE differences are statistically indistinguishable (`Put p2=0.6813`, `Call p2=0.4336`). Exact `1/S_T` payoff mapping significantly beats linear USD on Call `twCRPS_0.0002` (`p2=0.015`), and direct quantile regression (`Q1`, `Q2`) trails structural FHS (`p2 <= 0.029`).

### Q3. In Bilateral Spread Selection, Does Shared / Relative Liability Modeling Beat Independent Absolute Liability Prediction?
- **Answer (Yes Against Independent Modeling, Tie Against `B0_Wider_Dist` Under Symmetric Credits)**: In Panel A (`100%` active side selection under `S1_r=0.15`), independent models `B1_Indep_TwoPart_GLM` (`+0.0003646`, `mc_p=0.2359`) and `B1b_Indep_LGBM_Quantile` (`+0.0003545`, `mc_p=0.4385`) fail to establish reliable side-selection skill over matched-sidemix. By contrast, `B0_Wider_Dist` (`+0.0003927`, `mc_p=0.0033`), `B2b_Shared_GJR_FHS` (`mc_p=0.0266`), and `B4_Direct_Bilateral_Utility` (`+0.0003976`, `mc_p=0.0066`) beat matched-sidemix cleanly; under `S2b_PutSkewPremium`, `B4_Direct_Bilateral_Utility` beats `B0_Wider_Dist` (`SPA p_cons=0.03`).

### Q4. Can Epistemic Uncertainty Separate High-Error / High-Risk Regimes and Improve Near-Boundary Decisions or New Synergistic Constructs?
- **Answer (No Global Risk Gate Gain; Local Boundary Tie-Break Only Suggestive)**: `U1`–`U4` correlate positively with `|error|` (e.g., `U3_ParamBootSD` `corr=0.1341`), but do **not** identify higher realized loss (`high=0.000177` vs `low=0.000212`). Global uncertainty gating (`UncGate`) reduces PnL under `S1_r=0.15` (`-5.814e-06` BTC). Near-boundary fallback to `B0_Wider_Dist` shows non-significant positive tendency under `S1` and hurts `S2`, while constructs `SC1` and `SC2` both fail (`holm_p_synergy = 1.0`).

### Q5. Do Pretrained TabPFN v2 or Joint Intraday Path-Terminal Models Deliver Significant Gains?
- **Answer (`TabPFN v2` Honest Negative; Path-Risk Joint Pareto Positive Structure)**: On Colab Tesla T4 (`wall_s=79.78s`, `ZERO_REAL_BTC_EXPOSURE (trained strictly on synthetic Structural Causal Models / synthetic tabular priors)`), shared-return decoupling (`TabPFN_v2_Shared_Ret_Dist`) dramatically outperforms direct TabPFN regression on Put/Call loss, yet fails Hansen SPA against `V4_HAR_Full_FHS` (`p=0.7385` on `S1_r=0.15`, `p=0.4651` on `S2b`). Meanwhile, causal 1m spot proxy (`SPOT_1M_PROXY_NOT_PRODUCTION_M1`) path risk is strongly predictable (`Put LogReg Brier=0.1988` vs Uncond `0.2478`, `p=0.0017`) and forms a genuine path-terminal Pareto frontier.

## 3. Colab T4 Execution & Cleanup Receipt (`session b2x-v1`)
- **Isolation**: `isolation_passed = True`, `custody_http_status = 403`, `adc_env_present = False`, `gcloud_config_present = False`.
- **Post-Run Runtime Verification (`colab_cli_post.txt`)**:
```text
Current balance: 1047.10 compute units
Usage rate: 0.00/hr
Active assignments: 0
---SESSIONS---
[colab] No active sessions found on server.

Listening on local port [57368].
FATAL ERROR: No supported authentication methods available (server sent: publickey)
Tunnel stopped.
Listening on local port [57372].
Tunnel stopped.
```
