# Decision Evidence, Fold/Hand Ledgers & Negative Results (`b_v1_1_20261201`)

## 1. Data Freeze & Exposure Audit
- **Dev Snapshot**: `dev-research-ready-v1` (`2022-11-01T08:00:00+00:00` to `2025-03-09T08:00:00+00:00`), root SHA-256 `8BE5C4A63708CF6811A862C89E30B6D0824039EEE300C02A0AD90781C3F5436F` (`expected_root_sha256_match=True`).
- **Sealed & Excluded Assets**: `custody_24m_status=P3_SEALED_NOT_RELEASED` (`2020-11` to `2022-10` untouched); `confirmation_eligible=False` (old Confirm/Holdout excluded).
- **Walk-Forward Integrity**: `20` expanding past-only folds (`fwd_00`..`fwd_19`), `min_history=240`, `purge_days=14`, `step_days=30`, total `N_oof=591`, `all_folds_zero_future_train=True`.
- **Detailed Machine-Readable Ledgers**:
  - `deliverables/fold_paired_ledger.json` (all 20 folds paired MSE, Brier, and S1 `r=0.15` PnL)
  - `deliverables/hand_paired_ledger.json` (all 10 unique real hands + `2026-11-29` live episode)

## 2. Full Search, Failure & Refutation Ledger
1. **B1 Channel Check**: `ASTRA_WORKBENCH_LLM_API_KEY=False`, `LLM_API_KEY=False`, `DEEPSEEK_API_KEY=False` -> **`UNTESTED`** (never substituted).
2. **B2 `T-16h` Model Competition (`N_oof=591`, `0` future training rows)**:
   - `put_live` RMSE: `M3_HAR_Dist_InverseBTC` (`0.00055978`) < `M2_GLM5_TwoPart` (`0.00056136`) < `M5_EBM` (`0.00056275`) < `M4_GAM_TwoPart` (`0.0005632`) < `M7_LGBM` (`0.00056903`) < `M0_Uncond` (`0.00056957`) < `M1_Sig14d` (`0.00057252`).
   - `call_live` RMSE: `M3_HAR_Dist_InverseBTC` (`0.00063494`) beats `M0_Uncond` (`0.00064415`, `p_sbb=0.002`), `M1_Sig14d` (`0.00064226`), `M5_EBM` (`0.00064027`), `M7_LGBM` (`0.00064909`).
   - `call_m25`: `M3_HAR_Dist_InverseBTC` `twCRPS=9.82e-05` beats `M1_Sigma14d` `0.00010089` (`p_sbb=0.015`).
3. **B2 `T-24h` Reference (`N_oof=591`, 1-sigma strikes)**:
   - Put: `M3_HAR_Dist_InverseBTC` Brier `0.09017` vs M0 `0.092462` / M1 `0.092943`, twCRPS `0.00014155` vs M1 `0.00014251`.
   - Call: `M3_HAR_Dist_InverseBTC` Brier `0.123834` vs M0 `0.125861`, twCRPS `0.0001861` vs M1 `0.00018822` (`p_sbb=0.056`).
4. **B2 Synergy Construct Ablation (16 Pre-Registered Ladders)**:
   - **ALL 12** `T-16h` constructs (`put`/`call` × `C1..C6`): `holm_p_synergy = 1.0`, `holm_p_additive = 1.0` -> **`NO_DEMONSTRATED_INCREMENT`**.
   - **C7 (`T-4h`/`T-2h` Late-Horizon)**: `holm_p_synergy = 1.0` (interaction hurts MSE); `holm_p_additive = 0.0` driven by additive breach Brier reductions (`Put T4h 0.05899->0.04701`, `Put T2h 0.05660->0.04514`, `Call T2h 0.05875->0.04407`).
5. **B2 Synthetic Decision Grid (`S1`–`S4`, `N_oof=591`, `SYNTHETIC_SCENARIO_CONDITIONAL_ONLY`)**:
   - **S1 Fixed Gross Ratio Grid**:
     - `r=0.10`: `M3_HAR_Selective` EV `0.00018833` (`part=0.8291`) vs `Matched_Rate_Random` `0.00011929` (`p_sbb=0.005`).
     - `r=0.15`: `M3_HAR_Selective` EV `0.00036691` (`part=0.9966`) vs `Matched_Rate_Random` `0.00031413` (`p_sbb=0.025`).
     - `r=0.22`: `M3_HAR_Selective` EV `0.00063631` vs `Matched_Rate_Random` `0.00058335` (`p_sbb=0.025`).
   - **S3 Adverse Selection Counterexample**: At `rho=0.20` (`rho=0.40`), naive `c_t - L_hat` loses `-0.00015303` (`-0.000156`) BTC/cycle with realized excess loss `+0.0013589` (`+0.00182471`) BTC on highest surface surplus quartile.
   - **S4 Hold-vs-Revoke**: Holding to expiry outside M1 saves `9.36334e-05` (Put T-4h, `p=0.0`) & `8.69431e-05` (Call T-4h, `p=0.0`) BTC/cycle vs naive `BD` revoke.

## 3. Colab T4 Heavy Refutation, S5 Calibration, Empirical MDE & Complexity Ceiling
- **Environment & Isolation**: `Tesla T4`, `torch=2.14.1+cu130`, `cuda=True`, `adc_env_present=False`, `gcloud_config_present=False`, `custody_http_status=403`.
- **Task A (Matched S4 Two-Part Null, `B=499`)**:
  - `obs_max_additive_mse_gain = 1.141e-09` vs `null_q95 = 4.9e-09` -> `p_matched_s4_additive = 0.454`
  - `obs_max_synergy_mse_gain = 3.112e-09` vs `null_q95 = 2.286e-09` -> `p_matched_s4_synergy = 0.03` *(Note: `put_C6` `R2->R3` gain only partially recovers `R2_additive`'s overfitting degradation vs `R0_baseline`; `R3_interaction` still underperforms `R0_baseline` and fails Holm correction at `holm_p=1.0`)*
- **Task B (S5 AR(1)+GARCH+t(4.5) Calibration at `G=591`, `R=2000`)**:
  - `MSE diff`: `EWC_type1 = 0.0515` (`cov95=0.9485`, `cov90=0.9025`), `IM_type1 = 0.051` (`cov95=0.949`).
  - `PnL diff`: `EWC_type1 = 0.0`, `IM_type1 = 0.0`.
- **Task C (Empirical 80%-Power 1-Sided MDE across N)**:
  - Put MSE (`M0 - HAR`, `obs=1.1e-08`):
    - `N=50`: `4.46e-08` | `N=100`: `3.15e-08` | `N=250`: `1.99e-08` | `N=591`: `1.3e-08` | `N=1000`: `1e-08` | `N=2000`: `7e-09`
  - S1 `r=0.15` Bilateral PnL (`HAR_Selective - Wider_Dist`, `obs=-1.18786e-05`):
    - `N=50`: `0.0001977534` | `N=100`: `0.0001398328` | `N=250`: `8.8438e-05` | `N=591`: `5.75195e-05` | `N=1000`: `4.4219e-05` | `N=2000`: `3.12676e-05`
- **Task D (Colab GPU Complexity Ceiling, `put_live`, `N_oof=591`)**:
  - `Torch_MLP` (`cuda`): RMSE `0.0005683` (MSE `3.2297e-07`)
  - `pyoperon_d3` SR: RMSE `0.0005784` (MSE `3.34542e-07`)
  - Both fail to beat parsimonious `M3_HAR_Dist_InverseBTC` (`0.00055978`).

## 4. Colab Pre/Post Runtime Cleanup Proof
- **Pre-run CLI**:
```
Current balance: 1047.20 compute units
Usage rate: 0.00/hr
Active assignments: 0
---SESSIONS---
[colab] No active sessions found on server.

Listening on local port [52402].
FATAL ERROR: No supported authentication methods available (server sent: publickey)
Tunnel stopped.
Listening on local port [52406].
Tunnel stopped.
```
- **Post-run CLI**:
```
Current balance: 1047.10 compute units
Usage rate: 0.00/hr
Active assignments: 0
---SESSIONS---
[colab] No active sessions found on server.

Listening on local port [52562].
FATAL ERROR: No supported authentication methods available (server sent: publickey)
Tunnel stopped.
Listening on local port [52567].
Tunnel stopped.
```

## 5. Reproduction Command
```bash
python -X utf8 reproduce_all.py
```
