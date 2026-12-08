# Research Negative Results, Counter-Examples, and Limitation Ledger

## 1. Falsified / Null-Increment LLM Interventions
1. **Unconditional Historical Return (`F0_UNCOND`) & Zero-Mean Gaussian (`FG_GAUSS`)**: `0` increment on `B2_DEV_10`, `D1_DEV_6`, and `DIAG-03` (`1/24` flip on `A01`, no risk accuracy gain). Retired after C2.
2. **C2 Unbundled Compensation Arms (`E2_FULL_CRED`, `E3_REFLEXIVITY`)**: `0/24` action flips vs `A_BASE` on C2 DEV panel (`0/6` Reject on `D1_DEV_6`, `0/2` Call on `DIAG-03`).
3. **Leave-One-Out Failure Counter-Example (`C3_ABL_NO_K1` on C3-B DEV)**: Supplying raw `MCLR-v2-RMS` + `stress_1p5x` numbers WITHOUT K1 non-mechanical guardrails dropped Hard20 accuracy from `18/20` (`A_BASE=16/20`) down to `15/20`, causing blind FHS obedience on `G2` (`2/4`, missing `C3_HARD_06` & `C3_HARD_08`).

## 2. Offline Statistical & Modeling Negative Results (Colab C3-A, 560 Non-VAL OOF Cycles)
1. **Conditional Gating Between `B0_Wider_Dist` & `MCLR-v1` (Module 1)**: Across `106/560` (`18.9%`) disagreements, `0/15`事前 strata survived Holm-Bonferroni (`p_holm=1.0`); expanding OOF `ShallowTree` (`0.000172`, `p=0.345`) and `L2LogReg` (`0.000174`, `p=0.558`) showed NO statistically reliable gating advantage (`未发现增量`).
2. **`MCLR_v2_RegimeShrink_FHS` (Module 3)**: Over-inflated Put estimates during `VolSpike_gt1p5` (`Put bias=+0.000166`, `ECE5=0.0629`, worst mean loss `0.000298`). Rejected.
3. **`MCLR_v2_SymTail` (Module 2 & 3)**: Destroying empirical BTC positive skewness hurt overall mean loss (`0.000160` vs `0.000147`, `p=0.176`). SymTail is useful ONLY as a stress/1/S_T diagnostic comparison, not as a replacement distribution.
4. **C1 Negated Citation Audit (`c1_absence_rescore.json`)**: `9/12` initially flagged `fabricated_absence_phrase` hits were false positives from regex missing cross-sentence negation (`严禁将...表述为从未发生`); true rate was `1/12` (`E_DIAG05`).

## 3. Structural Identifiability Boundaries
- **`A01`, `B1`, `B2` lack archived executable bilateral option orderbooks & post-TP counterfactual exits**: `B2_VAL` evaluates terminal 0.1 BTC delivery liability and lower-loss side, NOT net option premium PnL.
- **`D1_VAL_24` is a controlled synthetic causal DGP**: Improves statistical power and tests exact net utility / Oracle regret across adverse selection vs exogenous credit regimes, but D1 profits must NEVER be conflated with live Deribit alpha.
- **Stage-2 `D2` `auth_match` in C2 vs C4**: C2 reported `3/8` simply because `HOLD`/`UNKNOWN` returned `live_revoke_auth=None`; corrected `auth_behavior_ok` checks `authorized==True` on `REVOKE` and `live_revoke_auth is None` on `HOLD`/`UNKNOWN`.

## 4. Phase C4 Frozen `VAL` Flip Forensics (`C3_NO_CRED_FULL` vs `A_BASE`)
- **`B2_VAL_30` Flips (4 total)**:
  - `B2_VAL_03_C2024-01-12` (`VOLSPIKE_GT_1P5`, `rv_ratio=1.8574`): `A_BASE` Put (`0.000125 BTC`) -> `C3_NO_CRED_FULL` Call (`0.0 BTC`, clean avoidance).
  - `B2_VAL_10_C2024-03-04` (`NEAR_PARITY_BILATERAL`, `rv_ratio=0.5264`, `zP=0.4954` vs `zC=0.6226`): `A_BASE` Put (`0.0 BTC`) -> `C3_NO_CRED_FULL` Call (`0.001558 BTC` loss during 2024-03-04 rally).
  - `B2_VAL_02` (`VOLSPIKE_GT_1P5`) & `B2_VAL_26` (`CLEAR_ASYMMETRIC_CTRL`): both legs `0.0 BTC` realized ties.
- **`D1_VAL_24` Flips (2 total)**:
  - `D1_VAL_03_NORMAL_ASYMMETRIC` & `D1_VAL_09_EXOGENOUS_RICH_CREDIT`: `A_BASE` Accept/Call (`regret=0.0`) -> `C3_NO_CRED_FULL` & `C3_WITH_CRED_REFLEX` flipped to Accept/Put (`regret=+0.000058` / `+0.000057`), while `DUAL_STRESSED_REJECT_VALID` stayed `0/6` Default-Accept under strict non-gate rules.
