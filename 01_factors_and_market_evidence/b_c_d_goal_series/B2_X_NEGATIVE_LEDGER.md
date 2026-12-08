# B2-X Honest Negative & Falsification Ledger

## NEG-B2X-01: HAR_Full vs Sigma_14d Volatility Scale Non-Significant Under Same FHS Residuals
- Under identical FHS_Emp residuals, V4_HAR_Full_FHS vs V1_Sig14d_FHS_Emp MSE gain is Put `-1.500e-09` (`p2=0.6813`) and Call `+2.500e-09` (`p2=0.4336`). The HAR advantage in B-GOAL v1.1 came primarily from empirical FHS residuals over analytical Gaussian, not HAR vol weights alone.

## NEG-B2X-02: Direct Conditioned Quantile Regression (`Q1_LGBM_Quantile21`, `Q2_TwoPart_QuantileLinear`) Trails Structural FHS
- `Q1_LGBM_Quantile21` suffers worse CRPS than `V4_HAR_FHS_Emp` (Put `CRPS` diff `-3.793e-06`, `p2=0.029`; Call `CRPS` diff `-1.134e-05`, `p2=0.001`), and worse Call ECE (`0.094274` vs `0.029438`).

## NEG-B2X-03: Direct DFL / PolicyTree / EBM / LGBM Fail Hansen SPA Against `B0_Wider_Dist` & `PTO_V4_HAR` on `S1` & `S2`
- Under `S1_r=0.15`, SPA vs `B0_Wider_Dist` gives `p_cons=0.7565`; under `S2_Sig14d_kappa=0.00`, SPA gives `p_cons=0.2834` (over-rejection under `S2` hurts PnL because zero-edge fee scenarios cannot create free alpha).

## NEG-B2X-04: Epistemic Uncertainty != Expected Liability Risk, and Global `UncGate` Degrades Performance
- `U3_ParamBootSD` correlates `0.1341` with `|error|` yet high-uncertainty realized loss is `0.000177` vs low `0.000212`. Blocking trades via `UncGate_SurplusGtUnc` loses `-5.814e-06` BTC under `S1_r=0.15`.

## NEG-B2X-05: Both New Synergistic Constructs (`SC1`, `SC2`) Fail Incrementation Over Base State (`Holm p = 1.0`)
- Neither `SC1_ScaleAdjustedTailConvexity` nor `SC2_UncertaintyMarginRatio` improves MSE or Brier over causal state features (`holm_p_synergy = 1.0` on both Put and Call).

## NEG-B2X-06: Pretrained TabPFN v2 (Direct & Shared-Return) Fails to Outperform Parsimonious HAR/FHS & `B0_Wider_Dist`
- Even after recovering accuracy via `TabPFN_v2_Shared_Ret_Dist` (Put RMSE `0.000567` vs Direct `0.000582`), TabPFN v2 fails SPA vs `V4_HAR_Full_FHS` on both `S1_r=0.15` (`p=0.7385`) and `S2b_PutSkewPremium` (`p=0.4651`).

## NEG-B2X-07: Synthetic `S3_Adverse` Quote-Fading Cannot Be Treated as Live Quote-Fading Evidence
- Any quote-fading gains inside synthetic S3_Adverse_rho reflect S3's adversarial data-generating process (quotes constructed as (1-rho)*mu_har + rho*y_actual + noise) rather than empirical evidence to fade live Deribit quotes. PolicyTree_Depth2_StateOnly isolates state-only effects without quote-level features.
