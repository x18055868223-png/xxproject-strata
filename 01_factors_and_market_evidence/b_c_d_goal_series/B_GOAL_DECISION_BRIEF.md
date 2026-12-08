# B-GOAL v1.1 Executive Decision Brief (`b_v1_1_20261201`)

- **Terminal Status**: **`B_GOAL_PARTIAL_READY`** (Actionable engineering/decision drafts backed by strict causal Dev OOF, known-DGP exact oracle testing, real-hand forensics, and Colab T4 refutation; live `deepseek-v4-pro` telemetry and real settled full-Eligible counterfactuals remain blocked/pending).
- **Research Isolation**: **100% Read-Only vs Production & Sealed Assets**. Zero edits to `C:\Users\Xu\Documents\中性回路整合工程\.worktrees\business-convergence`; `dev-research-ready-v1` SHA-256 verified unchanged (`8BE5C4A63708CF6811A862C89E30B6D0824039EEE300C02A0AD90781C3F5436F`); P3 (`2020-11..2022-10`) & old Confirm/Holdout untouched; Colab runtime verified isolated (`ADC=False`, `Custody HTTP=403`) and stopped (`Usage rate: 0.00/hr`, `Active assignments: 0`).

## 1. What Actually Ran vs. What Remained Blocked

| Track / Module | Status | Verified Scope & N | Honest Boundary |
| :--- | :--- | :--- | :--- |
| **B0 Contract & Inverse Math** | Executed & Tested | `daily_r16@3` + `pytest` (5 passed) | Exact Deribit inverse BTC payoff, fees, CVaR |
| **B1 Real-Hand Forensics** | Executed | `2026-12-01` incident + H1–H5 + `2026-11-29` live | Confirms `p0_strict@1` hides credit/fees/BE already in `source.json` |
| **B1 Live LLM Channel (`deepseek-v4-pro`)** | **BLOCKED / UNTESTED** | All env API keys absent (`False`) | Never spoofed or substituted; live prompt impact is `UNTESTED` |
| **B1 Known-DGP Oracle & Parser Harness** | Executed & Tested | Dev 1,500 + Val 2,000; `pytest` (2 passed) | `BEHAVIOR_CAPABILITY_SYNTHETIC_ORACLE` (deterministic proxies, not live LLM) |
| **B2 Forward Models & Distributions** | Executed & Tested | 20 strict forward folds (`N_oof=591`, `0` future rows) | `DEV_CONDITIONAL_DECISION_CANDIDATE` (`SYNTHETIC_SCENARIO` credit grid) |
| **B2 Synergy Ablation (`C1–C7`)** | Executed | 16 construct ladders (`put`/`call` × `C1..C6` + `C7 T4h/T2h`) | T-16h `C1..C6`: **0/12 survived**; T-4h/T-2h `C7`: additive Brier only |
| **B2 `T-24h` Reference** | Executed | `panel_24h` 1-sigma (`N_oof=591`) | Confirms HAR Dist InverseBTC improvement aligns across clocks |
| **B3 Real Episode Audit** | Executed | 10 unique hands (`9` bilateral quoted, `0` rejects settled) | Real economic edge = **`UNIDENTIFIED_PENDING_EPISODES`** |
| **B4 Colab Heavy Refutation** | Executed on `Tesla T4` | Matched S4 Null (`B=499`), S5 DGP (`R=2000`), MDE, Torch/pyoperon | Confirms T-16h constructs & heavy ML/DL/SR fail to beat parsimonious M3 |

## 2. Top Verified Findings & Decision Recommendations

1. **Fix Stage-1 Value Blindness via Computational Offloading (`DEC-B-01`, MIXED, Highest Priority)**:
   - Production `p0_strict@1` strips L1/L2 net credit, fees, `net_credit_to_mark`, and breakeven already computed in `source.json`.
   - In Known-DGP Validation (`N=2,000`), deterministic `TypeII_HAR_InverseBTC_Offload` achieves **`8.324e-05` BTC/cycle EV** (`96.4%` of Bayes Oracle `8.639e-05`) vs no-credit heuristic `1.944e-05` and linear-USD approximation `6.607e-05` (inverse BTC convexity gain `+1.41e-06` BTC/cycle).
   - On Dev OOF (`N_oof=591`, strict past-only folds), parsimonious `M3_HAR_Dist_InverseBTC` outperforms `M0_Uncond`, `M1_Sigma14d_Analytic`, `M5_EBM`, `M7_LGBM`, `Torch_MLP`, and `pyoperon`:
     - Put live RMSE `0.00055978` (Brier `0.132641`, ECE `0.043758`, twCRPS `0.00016798`; vs M0 MSE `p_sbb=0.008`); Call live RMSE `0.00063494` (Brier `0.150062`, ECE `0.029623`, vs M0 MSE `p_sbb=0.002`); Call `m25` `twCRPS` beats `M1_Sigma14d` (`p_sbb=0.015`).
   - **Critical Counterexample (S3 Winner's Curse)**: When quotes carry unobserved adverse signal `Z_t` (`rho=0.20/0.40`), naive `c_t - L_hat(X_t)` selection loses **`-0.000153 / -0.000156` BTC/cycle**. Never blindly treat market credit surplus as pure alpha.
2. **Enforce Friction-Aware Hold/Revoke Discipline Outside M1 (`DEC-B-02`, Type II + Type I Additive Brier)**:
   - On `2026-11-29`, premature `DISCRETIONARY_REVOKE` outside untouched M1 locked in `-0.000160` BTC (`0.000070` BTC fees = `31.3%` of entry net credit). Across synthetic Dev OOF S4 (`N_oof=591`), Hold-to-Expiry outside M1 saves `0.000094` (Put T-4h, `p=0.0`) and `0.000087` BTC/cycle (Call T-4h, `p=0.0`). At `T-4h`/`T-2h`, additive `margin_ratio_t0` + `s3b_osc` reduces Breach Brier cleanly (`holm_p_additive=0.0`), while interactions add nothing.
3. **Eliminate Unverified Feature/Model Bloat (`NEG-B-01`, `NEG-B-02`)**:
   - **Zero** T-16h synergistic constructs (`C1–C6`, including `C6_FlowPriceAlignment`) beat `R0_baseline` or pass Holm (`holm_p_synergy=1.0`; Colab Matched S4 additive `p=0.454`, while S4 `R2->R3` `p=0.03` only reflects `put_C6` partially recovering `R2_additive`'s overfitting degradation while still underperforming `R0_baseline`). Demote Rulebook 4h flow-price alignment from a hard reject trigger unless corroborated by real quotes.
4. **Close Identification Gap First (`DEC-B-03`)**:
   - Patch `Dossiers.settle()` (draft only) to populate counterfactual net returns for BOTH `Accept` and `Reject` before expecting real-market profitability proof (`MDE @ 591` is `0.0000575` BTC/cycle).
