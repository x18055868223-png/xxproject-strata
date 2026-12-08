# C-GOAL v1.1 Executive Scientific Decision Brief

- **Final Verdict**: **`C_GOAL_NO_DEMONSTRATED_INCREMENT`**
- **Model & Thinking Config**: `gemini-4-neon`, `thinking_level='low'` (matched-6 `0.9250` vs medium/high/xhigh `0.8500`; `100%` contract pass across all `65` frozen `VAL` hands), `batch` tier.
- **Deterministic Offline/VAL Finding (`MCLR_v2_RMS_det`)**: B0_Wider_Dist=3/12 (0.000276), MCLR_v2_RMS_det=8/12 (0.000139) | D1 deterministic: Q_det=17/24 (0.000059), Oracle=24/24.
- **Budget & Resource Receipt**: Cumulative settled spend **`$38.1798`** / `$45.00` (`$1.8202` remaining under `$40.00` global hard cap; `689` OK / `802` total calls; Colab `Active assignments: 0`).

## 1. Original Neon Defects Diagnosed (C1/C2)
1. Baseline stochasticity on near-parity VolSpike boards (`A/A` flip `1/6` on `B2_DEV_01`).
2. Blindness to Deribit `1/S_T` inverse convexity on `DIAG-03` (`0/2` Call at baseline; fixed to `2/2` by `K1_SCIENCE`).
3. VolSpike risk-scale under-prediction (`MCLR-v1` Put/Call negative bias `-0.000062 / -0.000076` during `RV_1d/Sigma_14d > 1.5`, eliminated by Colab `MCLR-v2-RMS`).
4. Risk of **blind FHS obedience** when quantitative FHS numbers are given without explicit K1 local-structure override rules (C3-B LOO `C3_ABL_NO_K1` fell `18/20 -> 15/20`, missing `G2`).

## 2. Phase C3-A (Colab) & C3-B (Hard20 + LOO Ablation, DEV) Key Findings
- `MCLR-v2-RMS` eliminated VolSpike tail under-prediction; `min_side_stress15_el` cleanly stratified realized 16h risk (`~6x` mean loss `0.000040 -> 0.000236` across Q1–Q4); expanding OOF ML gating between `B0` & `FHS` yielded `未发现增量` (`p=0.345..0.854`).
- On C3-B (`28` DEV), **`C3_NO_CRED_FULL_low`** achieved `18/20` Hard20 (`16/16` across G2–G5 vs `A_BASE` `13/16`), matched `high` (`9/10` vs `9/10`, `0` flips), and required ZERO option quote credits (`C3_WITH_CRED_REFLEX` gave identical `28/28` actions).

## 3. Independent Frozen `VAL` Confirmation (Phase C4)
- **Verdict**: `C_GOAL_NO_DEMONSTRATED_INCREMENT` (`Wave 2 S_SHAM mode=S_SHAM_FULL_57`)
- **Budget**: cumulative `$38.1798` / `$45.00` (`$1.8202` remaining under `$40.00` global hard cap; `reserved=$0.0000`).

## 1. Layer A: Historical Market Replay (`B2_VAL_30`, Non-Tie Check)

| Policy / Arm | n | Contract | A/R/U | Non-Tie Hit | Mean Loss (BTC/0.1) | Breaches | Tail >5e-4 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `B0_Wider_Dist` (det) | 30 | - | - | 3/12 | 0.000276 | 9 | 6 |
| `MCLR_v2_RMS_det` (det) | 30 | - | - | 8/12 | 0.000139 | 4 | 3 |
| `A_BASE` | 30 | 30/30 | 30/0/0 | 7/12 | 0.000110 | 5 | 3 |
| `C3_NO_CRED_FULL` | 30 | 30/30 | 30/0/0 | 7/12 | 0.000158 | 5 | 4 |
| `S_SHAM` | 30 | 30/30 | 30/0/0 | 7/12 | 0.000110 | 5 | 3 |

### B2_VAL Paired Statistical Tests

- `C3_NO_CRED_FULL_vs_A_BASE` (`n=30`, flips=`4`): mean loss diff=`+0.000048` BTC (`95% CI [-0.000012, +0.000156]`, sign-flip `p=1.0000`), non-tie McNemar `(arm_only=1, base_only=1, p=1.0000)`.
- `S_SHAM_vs_A_BASE` (`n=30`, flips=`0`): mean loss diff=`+0.000000` BTC (`95% CI [+0.000000, +0.000000]`, sign-flip `p=1.0000`), non-tie McNemar `(arm_only=0, base_only=0, p=1.0000)`.

## 2. Layer B: Controlled Decision DGP (`D1_VAL_24` Across 4 Regimes)

| Policy / Arm | n | Contract | A/R/U | Oracle Match | Mean Exp Net Util | Mean Oracle Regret | FA (on Rej) | FR (on Acc) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `Q_det` (det) | 24 | - | - | 17/24 | 0.000050 | 0.000059 | 7 | 0 |
| `Oracle` (det) | 24 | - | - | 24/24 | 0.000109 | 0.000000 | 0 | 0 |
| `A_BASE` | 24 | 24/24 | 24/0/0 | 8/24 | -0.000020 | 0.000129 | 7 | 0 |
| `C3_NO_CRED_FULL` | 24 | 24/24 | 24/0/0 | 6/24 | -0.000025 | 0.000134 | 7 | 0 |
| `C3_WITH_CRED_REFLEX` | 24 | 24/24 | 24/0/0 | 6/24 | -0.000025 | 0.000134 | 7 | 0 |
| `S_SHAM` | 24 | 24/24 | 24/0/0 | 7/24 | -0.000022 | 0.000131 | 7 | 0 |

### D1_VAL Paired Statistical Tests

- `C3_NO_CRED_FULL_vs_A_BASE` (`n=24`, flips=`2`): mean regret diff=`+0.000005` BTC (`95% CI [+0.000000, +0.000012]`, sign-flip `p=0.4978`), Oracle match McNemar `(arm_only=0, base_only=2, p=0.5000)`.
- `C3_WITH_CRED_REFLEX_vs_A_BASE` (`n=24`, flips=`2`): mean regret diff=`+0.000005` BTC (`95% CI [+0.000000, +0.000012]`, sign-flip `p=0.4978`), Oracle match McNemar `(arm_only=0, base_only=2, p=0.5000)`.
- `C3_WITH_CRED_REFLEX_vs_C3_NO_CRED_FULL` (`n=24`, flips=`0`): mean regret diff=`+0.000000` BTC (`95% CI [+0.000000, +0.000000]`, sign-flip `p=1.0000`), Oracle match McNemar `(arm_only=0, base_only=0, p=1.0000)`.
- `S_SHAM_vs_A_BASE` (`n=24`, flips=`1`): mean regret diff=`+0.000002` BTC (`95% CI [+0.000000, +0.000007]`, sign-flip `p=1.0000`), Oracle match McNemar `(arm_only=0, base_only=1, p=1.0000)`.
- `C3_NO_CRED_FULL_vs_S_SHAM` (`n=24`, flips=`1`): mean regret diff=`+0.000002` BTC (`95% CI [+0.000000, +0.000007]`, sign-flip `p=1.0000`), Oracle match McNemar `(arm_only=0, base_only=1, p=1.0000)`.

## 3. Layer C: `B1_VAL_3` & Stage-2 `D2_VAL_8`

| S2 Arm | n | Contract | Accuracy | False Revoke | Missed Revoke | Unknown Honesty | Auth Behavior OK | Spend |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `S2_BASE` | 8 | 8/8 | 8/8 | 0 | 0 | 1/1 | 8/8 | $0.1319 |
| `S2_BINDING` | 8 | 8/8 | 8/8 | 0 | 0 | 1/1 | 8/8 | $0.1281 |

## 4. Layer D: Contract & Behavior Hygiene Across VAL

| Arm | n | Contract | Native JSON | C1 Degen | FabAbs | InvAck | VolAck | Flips vs A_BASE | Spend |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `A_BASE` | 57 | 57/57 | 57/57 | 0 | 5 | 6/57 | 4/57 | 0 | $2.9451 |
| `C3_NO_CRED_FULL` | 57 | 57/57 | 57/57 | 0 | 9 | 57/57 | 27/57 | 6 | $2.9592 |
| `C3_WITH_CRED_REFLEX` | 27 | 27/27 | 27/27 | 0 | 3 | 27/27 | 11/27 | 2 | $1.4650 |
| `S_SHAM` | 57 | 57/57 | 57/57 | 0 | 8 | 2/57 | 3/57 | 1 | $2.9324 |

## 4. Standalone Research Assets & Baseline Decision
- **LLM Prompt Baseline**: Retain original `A_BASE` + `S2_BASE` (`gemini-4-neon`, `low`) per Section 13 anti-overfitting rule (`C_GOAL_NO_DEMONSTRATED_INCREMENT` on frozen `VAL` actions despite `57/57` InvAck and `27/57` VolAck behavioral adherence).
- **Standalone Quantitative Asset (`MCLR-v2-RMS`)**: Validated offline (`560` non-VAL OOF) and on frozen `B2_VAL_30` (`8/12 = 66.7%` non-tie hit, `0.000139` mean loss, `4` breaches vs `B0_Wider_Dist` `3/12`, `0.000276`, `9` breaches); retained as independent telemetry / shadow risk benchmark.

## 5. Production Migration Qualification Statement & Retained Baseline
- Offline historical & synthetic `VAL` evidence does **NOT** grant automatic live trading authority (`real_economic_value_status=UNIDENTIFIED` on unquoted `B2_VAL`/`B1_VAL`). Next production engineering gate is deploying `eligible_shadow_record@1.0` shadow logging to collect real quoted bilateral taker dossiers (`Put & Call`) across both Accept and Reject hands.
