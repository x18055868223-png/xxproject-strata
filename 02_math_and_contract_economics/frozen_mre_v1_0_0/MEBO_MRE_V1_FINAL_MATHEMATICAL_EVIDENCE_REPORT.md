# MEBO-MRE V1 — Mathematical Risk Evidence 旗舰总报告
## FHS × HAR 数学融合、消融与合同级金融责任验证

- **最终定案（§12）**：**`C. HAR增强FHS形成统一数学资产`** — 单源极简冻结引擎 **`MRE_FHS_HAR_1H_DOW_V1`**（`mre_fhs_har_1h_dow@1.0.0`）
- **正式科研裁决（§15，仅报告语义，非运行时状态机）**：**`MATHEMATICAL_ASSET_ACCEPTED_WITH_LIMITS`**（并列标签：**`DATA_LIMITED`**）
- **权威基线**：`xxproject-v2` `main = a4e7012555dd` / **`V2.2.7` (`v2.2.7-9ee38b7`)** / `daily_r16@8` / `p0_strict@1`（生产 `0.350Δ` 对照；主研究基座 MEBO-OPT V6.1 冻结候选 `d0.240__FIX_2000`，尚未切流）
- **冻结资产哈希**：核心代码 `F446E2FF0CC6F2BB...` ｜ 相容残差池（`N=1,223`, 零回填）`34AF34376A00E9D8...`
- **合规零越界**：生产代码/Prompt/参数修改 **`0`** ｜ 真实交易 **`0`** ｜ 付费 LLM API **`0` 次** ｜ 封存区（`P3 / Embargo_1 / Confirm / Embargo_2 / Holdout / REAL_20261121` 结算）读取 **`0` 行** ｜ 原冻结 FHS v1.2 与 E2 HAR 资产 **`0` 改动**。

---

## 首页直答：十六项核心问题（§14 Q1–Q16）

| # | 核心问题 | 量化结论直答 |
| :---: | :--- | :--- |
| **Q1** | **原 FHS 与 HAR 是否均能独立复现？** | **是，全部达到机器精度。** 冻结 `FHS_14D` 全量 `1,223` 周期逐行最大偏差 `r_put = 0.00e+00 BTC`、`R−P×D = 0.00e+00`、`Decimal` 差 `0.00e+00`（`VALID 442/572, LIMITED 148/61`）；E2 `HAR-RV-DOW` 在 `OOF-590` 上特征与预测最大偏差均为 **`0.00e+00`**（`QLIKE: RV24_1h 0.8125 / RV14 0.6460 / DVOL 0.4564 / HAR-DOW 0.3339`；`Dev-104` MZ `R² 0.6013 → 0.6353`）。 |
| **Q2** | **HAR 改善有多少来自高频数据，有多少来自模型？** | **波动率 QLIKE 上模型+日历占绝对主导；终端收益/赔付上 5m 相对 1h 零正向增益。** `OOF-590` Shapley QLIKE 分解：`FHS RV14(1h)→HAR-DOW(5m)`（`-0.3121`）中 **5m 频率仅占 `11.2%` (`-0.0349`)**、**HAR 多尺度占 `56.1%` (`-0.1751`)**、**DOW 日历占 `32.7%` (`-0.1021`)**（从 `RV24_1h` 起分别为 `21.9% / 29.4% / 48.8%`）。但在 Return CRPS（`+0.20 bps, p=0.058`）与 `d0.240` Payoff CRPS（`+0.42 μBTC, p=0.172`）上，5m Binance **均未优于** 纯 Deribit 1h！ |
| **Q3** | **FHS 历史残差分布具有多少独立数学价值？** | **相对高斯极具价值，但 `≥95%` 源于对称厚尾峰度（非偏度）。** 即使换用 `HAR-RV-DOW`，不可预测方差误差 `var(η) = 0.4645` 仍令事前残差超额峰度高达 **`3.40`**（事后 `r/√RV_5m` 仅 `-0.174`）。固定 `HAR-DOW-1h` 时，`FHS vs 校准高斯` 在 `FULL-1223` 降 Return CRPS **`−1.29 bps (p=0.0002)`**、降 `d0.240` 赔付 CRPS **`−4.83 μBTC (p<0.0001)`**、消除 `+5.8pp` 违约高估；对比对称 `Student-t (ν≈2.82)` 则赔付 CRPS 几乎等价（`+0.09..+0.12 μBTC`），保留 FHS 因连续 `t` 在逆向 Put `1/S_T` 上理论期望 **`E[exp(-sZ)] = +∞` 发散**。 |
| **Q4** | **HAR 与 FHS 是否存在有效数学互补？** | **是，呈“次可加互补”。** `OOF-590 d0.240` 2×2 分解（`Gauss_cal+RV14 = 172.00 μBTC`）：单加 FHS 降 `−9.94u`，单加 `HAR-DOW` 降 `−6.49u`，联合降至 `160.63u`（总降 **`−11.37u`**，交互项 `+5.06u` — 原 FHS 的 `7.97` 峰度已吸收约半数滞后，但融合后两方仍各留独立增量）。 |
| **Q5** | **最优融合机制是什么？** | **数学内部尺度替换 + 严格相容前向因果去均值残差池**（`z_i = r_i / s_i`，`s_i` 仅由 `≤i−14d` 数据拟合，零回填），纯 Deribit `btc_usd` 1h 单源 `log-HAR-RV(1d,7d,28d) + DOW(Fri,Sat,Sun)` + Duan (1983) 抹平。禁用盲目混配 `HAR × z_RV14`（实证劣化 `+0.51..+0.68 bps, p<0.01`，Berkowitz `p=0.016..0.033` 失败）。 |
| **Q6** | **是否存在更简单、效果相近的替代方案？** | **存在两个接近的 5 参数对照，但各有明确短板。** (1) `E_rv14dow1h_fhs`（仅 `RV14+DOW`）平均 CRPS 仅差 `+0.23 bps / +0.73u`，但**对波动骤升完全失明**（`rv_ratio>1.5` Put `R=218 vs 332u`）且尾部 `FZ0(5%)` 显著差 **`+0.0385 (p=0.0137)`**；(2) `E_rv1ddow5m_fhs` 在 `OOF-590/Dev-104` 5m 上 QLIKE 略优（`0.304 vs 0.334`），但 `EXT_633` 1h `logR²` 落后 **`−6.0pp`**（`0.308 vs 0.368`）。`E_hardow1h_fhs` 本身已通过剪枝 Binance 5m、HAR-CJ、HAR-RS、QLIKE-MLE 实现单源极简。 |
| **Q7** | **最终模型是否改善实际 `0.240Δ` 赔付概率预测？** | **重构全量显著改善，真实成交带同向但功效不足。** `FULL-1223 d0.240` `ΔBrier = -0.00235 (p=0.0029)`（`Put 17.9%/17.7%, Call 17.0%/18.3%`）；`OOF-590` `ΔBrier = -0.00184 (p=0.0756)`；`Dev-104` 真实带 `ΔBrier = -0.00148 (p=0.7095, n=85/90)`。 |
| **Q8** | **是否改善条件赔付强度 `D` 与无条件期望赔付 `R`？** | **是，Call `D` 长期高估显著收窄，`R=P×D` 严格成立（误差 `0.0`）。** `FULL-1223` Call `r_D = D_real/D_pred` 由 `0.863→0.919`（`fhs_std`）、`0.801→0.858`（`d0.240`）、`0.898→0.936`（`d0.350`）；`d0.240` 赔付 CRPS `FULL-1223` **`−2.30 μBTC (p=0.0105)`**、`EXT_633` **`−2.25 μBTC (p=0.0340)`**、`fhs_std` **`−2.92 μBTC (Holm p=0.0195)`**；`Dev-104` 真实带 **`−3.30 μBTC (p=0.477)`**，且 `corr(c_0, R_pred)` 暴涨 **`0.088→0.449`**、`corr(R_pred, L_real)` **`0.070→0.185`**。Put `r_D` 温和微调（`0.954→0.941` `std` / `0.936→0.909` `d0.240`）。 |
| **Q9** | **是否改善 Put/Call 尾部风险校准？** | **是。** `FULL-1223` 联合 `(VaR, ES)` 评分 `FZ0(5%)` **`−0.1031 (p=0.0020)`**（`−3.1688→−3.2719`），`FZ0(2.5%)` **`−2.9162→−3.0557`**；左尾 `q01=1.06%`、`q05=4.99%` 几乎完美对齐，右尾 `q95=4.33%`、`q99=0.57%`（较 `R0` `0.25%` 明显改善），`Berkowitz p = 0.327`（较 `R0` `0.155` 提升）。 |
| **Q10** | **是否解决或减轻 FHS 双向波动滞后？** | **大幅减轻双向滞后。** `FULL-1223` `rv_ratio≤0.70`（`n=372` 骤降）波动率高估 **`+14.27→+0.50pp`（削减 `96.5%`）**、Put `R` `209→146` vs 实测 `142u`（**`−94%`**）；`rv_ratio>1.50`（`n=120` 骤升）低估 **`−10.95→−3.17pp`（削减 `71.0%`）**、Put `R` `208→314` vs 实测 `332u`（**`−86%`**）；周六高估 `204→68` vs `97u`。 |
| **Q11** | **是否存在方向漂移或尾部形状偏差？** | **零均值居中消除了跨周期方向漂移；残留温和 Call `D` 保守偏置（`8%–14%`）。** 未居中残差在 2025–2026 熊市 `EXT_633` 高估 Call 违约（`22.3% vs 19.7%`, `BerkP 0.509→0.154`）。`Dev-844` 漂移仅占二阶矩 `0.46%`，但位置偏移 `+0.068σ` 必须剔除；去漂移不损失尾部 `FZ0(2.5%)`。 |
| **Q12** | **路径责任与动态成本能够可靠覆盖到什么程度？** | **分层收窄：** Layer 1（到期赔付）**完全覆盖**；Layer 2（严格 1m M1 `new_entry / entry_not_returned` 频率）经布朗桥去漂移后 `OOF-590 d0.240` Put `NE` 偏差由 `−3.8pp` 降至 **`−0.5pp` (`30.4%/30.9%`)**、Call `−0.4pp` (`29.4%/29.8%`)、Brier `−0.0096 (p<0.0001)`，但缺 `EXT_633` 1m 数据暂留作**次级研究层**；Layer 3（M1/TP85/LX 动态成本）因 `Dev-104` 仅 **`62.0%`** 触发在 `±5m` 内双腿有成交且无 L2 盘口，**明确排除**。 |
| **Q13** | **最强反证和主要失效边界是什么？** | (1) **零预警平静跳变日（`n=19`）必然严重漏估**（Put `R = 157 vs 1,099 μBTC`）；(2) **极端骤升 `rv_ratio>2.0`（`n=26`）轻度反向过冲**（`356 vs 166 μBTC`，已设 `LIMITED`）；(3) **5m Binance 对赔付零增量**；(4) `Dev-104` 真实带仅 `n=104` 功效不足；(5) 反向 Put 币本位责任**无有限上界**；(6) 静态到期 `E[L]` 与完整机械 `M1+TP85` PnL 存在 **`127.4 μBTC`** 摩擦差。 |
| **Q14** | **最终首选数学资产及其最小充分输出是什么？** | **`MRE_FHS_HAR_1H_DOW_V1`**（`mre_fhs_har_1h_dow@1.0.0`，纯 Deribit 1h 单源 7 参数 + `N=1,223` 零回填残差池）。最小充分输出：(1) `quality_status` + `limited_reasons`；(2) `har_scale_16h_ann`；(3) `rv_1d/rv_14d` & `rv_1d/har_fc` 状态比；(4) 分侧 `P, D (nullable), R=P×D`（**仅 2 自由度，非 3 份独立证据**）；(5) 可选 `ES95`。 |
| **Q15** | **是否达到向 CCE 正式移交的数学准入标准？** | **是（附显式边界）。** `FULL-1223` 4/4 年份全胜、剔除前 5 冲击日（`p=0.0001`）与剔除周末（`p=0.0261`）仍显著、Hansen SPA `p_c=0.0000`、Holm `p=0.0013 / 0.0195`、延迟 **`395.2 μs`**。但**不等于**生产准入或已证 LLM 认知收益。 |
| **Q16** | **哪些问题需要未来自然样本才能进一步确认？** | (1) 真实线上 `0.240Δ` 挂牌盘口下的盲测赔付校准（`Dev-104` MDE 需长期累计）；(2) 真实 M1/TP85/LX L2 盘口退出成本；(3) 2027+ 新宏观/微结构周期下的 DOW 星期系数与 `har_rv_dow_1h` 系数漂移；(4) 与 `ARD / Pin / GEX` 当期特殊证据的真实联合认知效果（CCE 盲测）。 |

---

## 一、核心冻结参数与单源极简架构 (`MRE_FHS_HAR_1H_DOW_V1`)

- **方程**（纯 Deribit `btc_usd` 1h 闭盘指数，`672` 小时窗口，`1,478` 周期 `2022-11-16..2026-12-02` 拟合）：
  - `beta_const = -0.226731` ｜ `beta_1d = +0.376143` ｜ `beta_7d = +0.337543` ｜ `beta_28d = +0.156869`（平稳持久度和 **`0.8706 < 1`**）
  - `beta_Fri = -0.277249` ｜ `beta_Sat = -0.517171` ｜ `beta_Sun = +0.231317`（**周日正反弹**，不可与周五/六合并！）
  - Duan (1983) 非参数抹平：`smear_vol = 1.102557`，`smear_var = 1.524699`
- **全量 `EXT_633` 独立引擎回放**：`VALID = 564` / `LIMITED = 69` / `UNAVAILABLE = 0`；中位延迟 **`395.2 μs`**（`p95 = 424.0 μs`）；`R − P×D = 1.63e-19 BTC`。

---

## 二、跨轨道核心定量汇总（`R0` vs `E_hardow1h_fhs` vs 关键对照）

| 轨道 (`n`) | 对比 | `ΔQLIKE` | `ΔRet CRPS` (bps) | `ΔFZ0(5%)` | `ΔPayoff CRPS` (μBTC) | `ΔBrier` | 关键 `p` 值 (EWC / Holm) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| `OOF-590` (`590`) | `E_hardow1h vs R0` (`d0.240`) | `-0.2787` (5m) | **`-1.52`** | `-0.106` | `-1.67` | `-0.00184` | Ret `p=0.0102` / Pay `p=0.3313` |
| `OOF-590` (`590`) | `E_hardow5m vs E_hardow1h` | `-0.0334` (5m) | `+0.20` | `+0.009` | `+0.42` | `+0.00039` | Ret `p=0.0576` / Pay `p=0.1723` |
| `Dev-104` (`104` 真实带) | `E_hardow1h vs R0` (`d0.240`) | `-0.2716` (5m) | `-2.23` | `-0.161` | `-3.30` | `-0.00148` | Ret `p=0.2897` / Pay `p=0.4774` (`n` 小) |
| `EXT_633` (`633` 熊/震荡) | `E_hardow1h vs R0` (`fhs_std`) | **`-0.1106`** (1h) | **`-1.32`** | **`-0.099`** | **`-3.02`** | **`-0.00356`** | Ret **`p=0.0048`** / Pay **`p=0.0118`** |
| `EXT_633` (`633` 熊/震荡) | `E_hardow1h vs R0` (`d0.240`) | `-0.1106` (1h) | `-1.32` | `-0.099` | **`-2.25`** | **`-0.00278`** | Pay **`p=0.0340`** / Br **`p=0.0091`** |
| `FULL-1223` (`1,223` 4年) | `E_hardow1h vs R0` (`fhs_std`) | **`-0.1340`** (1h) | **`-1.41`** | **`-0.103`** | **`-2.92`** | **`-0.00289`** | Ret **Holm `0.0013`** / Pay **Holm `0.0194`** |
| `FULL-1223` (`1,223` 4年) | `E_hardow1h vs R0` (`d0.240`) | `-0.1340` (1h) | `-1.41` | `-0.103` | **`-2.30`** | **`-0.00235`** | Pay **`p=0.0105`** / Br **`p=0.0029`** |
| `FULL-1223` (`1218`) | 剔除前 5 冲击日 (`fhs_std`) | — | **`-1.28`** | — | **`-2.57`** | — | Ret **`p=0.0001`** / Pay **`p=0.0029`** |
| `FULL-1223` (`698` 工作日) | 剔除全部 Fri/Sat/Sun | — | **`-0.90`** | — | `-2.16` | — | Ret **`p=0.0261`** / Pay `p=0.0583` |
| `FULL-1223` (`1,223`) | `E_hardow1h vs Gauss_cal` | — | **`−1.29`** | `−0.004` | **`−4.83`** (`d240`) | **`−0.00251`** | Ret **`p=0.0002`** / Pay **`p<0.0001`** |
| `FULL-1223` (`1,223`) | `E_hardow1h vs MISMATCH` | — | **`−0.51`** | `−0.007` | `−0.60` (`std`) | `−0.00109` | Ret **`p=0.0086`** (`MISMATCH BerkP=0.016`) |

- **`Dev-104` 入场净信用区分（`d0.240, n=175`）**：`corr(c_0, R_pred)` = `0.4491`（`R0`: `0.0883`），`corr(R_pred, L_real)` = `0.1852`（`R0`: `0.0697`）；静态 HTE 平均 PnL = **`−16.1 μBTC`** vs 机械 `M1+TP85` 平均 PnL = **`−143.5 μBTC`**（**`127.4 μBTC` 摩擦差**）。

---

## 三、交付物索引

1. [MRE_ASSET_AND_DATA_LINEAGE_AUDIT.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-mebo-mre-v1/deliverables/MRE_ASSET_AND_DATA_LINEAGE_AUDIT.md) (`.json`)
2. [FHS_HAR_ORIGINAL_REPRODUCTION.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-mebo-mre-v1/deliverables/FHS_HAR_ORIGINAL_REPRODUCTION.md) (`.json`)
3. [MRE_ACADEMIC_AND_MATHEMATICAL_FOUNDATION.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-mebo-mre-v1/deliverables/MRE_ACADEMIC_AND_MATHEMATICAL_FOUNDATION.md) (`.json`)
4. [VOLATILITY_SCALE_COMPARISON.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-mebo-mre-v1/deliverables/VOLATILITY_SCALE_COMPARISON.md) (`.json`)
5. [FHS_HAR_FUSION_AND_ABLATION.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-mebo-mre-v1/deliverables/FHS_HAR_FUSION_AND_ABLATION.md) (`.json`)
6. [CONTRACT_PAYOFF_VALIDATION.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-mebo-mre-v1/deliverables/CONTRACT_PAYOFF_VALIDATION.md) (`.json`)
7. [TAIL_RISK_AND_CALIBRATION.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-mebo-mre-v1/deliverables/TAIL_RISK_AND_CALIBRATION.md) (`.json`)
8. [PATH_RESPONSIBILITY_APPLICABILITY.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-mebo-mre-v1/deliverables/PATH_RESPONSIBILITY_APPLICABILITY.md) (`.json`)
9. [REGIME_FAILURE_AND_FALSIFICATION.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-mebo-mre-v1/deliverables/REGIME_FAILURE_AND_FALSIFICATION.md) (`.json`)
10. [MRE_FINAL_MODEL_DECISION.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-mebo-mre-v1/deliverables/MRE_FINAL_MODEL_DECISION.md) (`.json`)
11. [MRE_CCE_HANDOFF.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-mebo-mre-v1/deliverables/MRE_CCE_HANDOFF.md) (`.json`)
- **冻结资产目录**：`FROZEN_MRE_ASSET/`（[FROZEN_ASSET_SPEC.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-mebo-mre-v1/deliverables/FROZEN_MRE_ASSET/FROZEN_ASSET_SPEC.md), `mre_har_fhs_core.py`, `frozen_mre_har1h_config.json`, `frozen_mre_har1h_pool_ext1223.json`, `sample_{input,output}_valid.json`, 3 份逐周期 Parquet 验证账本）
- **复现与校验**：[REPRODUCE.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-mebo-mre-v1/deliverables/REPRODUCE.md), `MANIFEST_SHA256.json`, `BUNDLE_SHA256.txt`, `MEBO_MRE_V1_ACCEPTANCE_BUNDLE.zip`

---

## 四、ASTRA_MODEL_STYLE v1.5 交付前三句自审

1. **删掉这道限制会出什么具体错误？** 删掉“相容前向因果标准化 + 14d purge（禁止混配 `HAR × z_RV14`）”会双重计入波动率误差峰度，导致 Return CRPS 显著劣化 `+0.51..+0.68 bps (p<0.01)` 且 Berkowitz 失败（`p=0.016..0.033`）；删掉零均值去漂移会在 2025–2026 熊市误投牛市趋势、令 Call 违约高估 `+2.6pp`（`BerkP 0.509→0.154`）；删掉 `rv_ratio > 2.0 / har_ratio > 1.5` 的 `LIMITED` 降级与 Layer 3 动态退出排除，会掩盖极端骤升后过冲（`356 vs 166 μBTC`）并用缺乏 L2 盘口支撑的 B76 代理伪造退出成本。
2. **这一处失败会不会抹掉前面已经有效的结果？** 不会。`mre_har_fhs_core.py` 为完全独立的纯函数无状态离线模块，原冻结 `fhs_prior_core.py` 与 E2 HAR 资产均 `0` 修改；任何时间戳、哈希、残差池或输入校验异常均 fail-closed 降级为 `UNAVAILABLE`（`blocks_player_decision: false`），绝不阻断牌手或污染既有历史账本。
3. **使用者现在能走到哪一步？** 使用者可直接基于 `MEBO_MRE_V1_ACCEPTANCE_BUNDLE.zip` 与 [MRE_CCE_HANDOFF.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-mebo-mre-v1/deliverables/MRE_CCE_HANDOFF.md) 验收 `MRE_FHS_HAR_1H_DOW_V1` 数学资产，并在独立授权后交由 **CCE** 开展认知表达与盲测对比，以及在实盘旁路零成本记录 Deribit 1h 指数 + 真实 `16:00Z` 挂牌盘口。**尚未接通部分**：V2 生产侧尚未接入 28d Deribit 1h 采集与 `MRE` 旁路日志、未开展任何 LLM 认知验证（`0` 付费调用）、`Dev-104` 真实带功效仍受限、且未触碰任何封存区或真实未来盲测样本。
