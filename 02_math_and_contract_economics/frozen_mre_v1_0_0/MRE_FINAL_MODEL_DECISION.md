# 10. MRE_FINAL_MODEL_DECISION — 最终数学资产定案

- **§12 定案选项**：**`C. HAR增强FHS形成统一数学资产`** — 具体定案为单源极简版本 **`MRE_FHS_HAR_1H_DOW_V1`**（`mre_fhs_har_1h_dow@1.0.0`）。
- **§15 正式科研裁决（仅报告语义，非运行时状态机）**：**`MATHEMATICAL_ASSET_ACCEPTED_WITH_LIMITS`**（并列标签：**`DATA_LIMITED`**）。
- **是否达到 CCE 正式移交准入**：**是（`True`）**；**是否允许直接生产切流**：**否（`False`）**。

## 为何选择 `1h HAR-DOW × FHS` 而非其他选项？

| 选项 | 候选 | 裁决 | 关键理由 |
| :---: | :--- | :--- | :--- |
| A | 原冻结 `FHS 14D` (`R0`) | 保留对照 | 双向滞后严重（骤降 `+14.3pp`、骤升 `−11.0pp`、周六 `2×` 过估），4/4 年份弱于 `E_hardow1h_fhs`（`p=0.0003`）。 |
| B | 仅保留 `HAR-RV-DOW` 独立输出 | 不足 | 单独尺度 + 高斯严重高估 OTM 违约 `+6pp`（`ΔCRPS = +4.83u, p<0.0001`），且把数学融合推给 LLM 仲裁违背 §3.1。 |
| **C (1h)** | **`MRE_FHS_HAR_1H_DOW_V1`** | **首选定案** | **纯 Deribit 1h 单源零新交易所依赖**、1,478 周期零缺口、4/4 年份全胜、双向滞后削减 `71%–96.5%`、`FZ0` 显著最优、无 `Student-t` 逆向 Put `E[1/S_T]=+∞` 发散、逐日情景可审计。 |
| C (5m) | `E_hardow5m_fhs` | 降为次级对照 | 增加 Binance 5m 跨所管道与宕机缺口风险，对终端收益/合同赔付**零正向增量**（`+0.20 bps / +0.42 uBTC`）。 |
| C (`t`) | `C_hardow1h_student_t` | 降为次级对照 | 揭示 `≥95%` 分布增益来自对称厚尾，但连续 `t(ν≈2.82)` 在 `1/S_T` 上理论期望发散至 `+∞`。 |
| D | 简单 `EWMA / RV1d × FHS` | 淘汰 | 缺 DOW 日历修正且周日 16Z 严重低估（`28.8% vs 44.5%`）。 |
| D+DOW | `E_rv14dow1h_fhs` | 保留对照 | 在平均 CRPS 上非常强，但在 `rv_ratio > 1.5` 仍严重低估（`218 vs 332 μBTC`）且 `FZ0` 显著差（`+0.0385, p=0.0137`）。 |

## 事前 MMFI 验收计分卡

- **vol_scale_qlike_and_mae**：`PASS (FULL-1223 dQLIKE=-0.1340 p=0.00064; OOF-590 1h dQLIKE=-0.2787, dMAE=-4.34pp; beats EWMA/RV1d/RV14)`
- **return_dist_crps_and_pit**：`PASS (FULL-1223 dCRPS=-1.41 bps p=0.0003 Holm=0.0013; EXT_633 -1.32 bps p=0.0048; Berkowitz p=0.327)`
- **contract_payoff_d240**：`PASS_ON_RECON / UNDERPOWERED_ON_TAPE104 (FULL-1223 d240 -2.30u p=0.0105, Brier -0.00235 p=0.0029; Dev-104 -3.30u p=0.477 n=104)`
- **bidirectional_lag_ge_25pct**：`PASS (vol drop -96.5% / Put R -94.0%; vol spike -71.0% / Put R -85.5%)`
- **joint_var_es_fz0**：`PASS (FULL-1223 dFZ0_05=-0.1031 p=0.0020; beats rv14+DOW by -0.0385 p=0.0137)`
- **parsimony_pruning**：`APPLIED (pruned 5m Binance feed, HAR-CJ, HAR-RS, QLIKE-MLE, conditional hetero scaling, dynamic exit engine)`
- **path_layer_gate**：`NARROWED (Layer 2 M1 freq verified on Dev-844 only -> secondary research layer; Layer 3 exit cost lacks L2 book -> excluded)`

## 已被证伪或主动剪枝的数学主张

- 5m Binance data improves terminal return/payoff accuracy beyond Deribit 1h (rejected: +0.20 bps / +0.42 uBTC).
- Naive mixing HAR_scale x z_RV14 is valid (rejected: +0.51..+0.68 bps p<0.01, Berkowitz fails p=0.016..0.033).
- Single lumped weekend dummy captures BTC calendar effect (rejected: Sun rebound beta=+0.23 vs Fri -0.28 / Sat -0.52).
- Uncentered residuals improve long-run accuracy (rejected: fails in 2025-2026 bear market EXT_633).
- Brownian reflection principle approximates M1 breach frequency (rejected: +7..+9.5pp overestimate).
- HAR-CJ / HAR-RS / QLIKE-MLE / Normal-LogNormal mixture beat plain log-HAR-DOW x empirical FHS (rejected).
- Static hold-to-expiry E[L] approximates mechanical M1+TP85 EV (rejected: 127.4 uBTC gap on Dev-104).
