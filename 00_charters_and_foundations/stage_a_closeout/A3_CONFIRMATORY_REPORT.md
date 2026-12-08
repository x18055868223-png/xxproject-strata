# A3 一次性确认检验（Confirm）与按门槛终测（Holdout）实证报告

- **代码版本 SHA-256**：`7460575CDF658E2CC2DE8895B92DD6DBC9CBDD45E450154C59CE2FCDDBA4B690`
- **A1 协议 SHA-256**：`CD7CB45DB7927160FF3BBB99F96B84B57D672982272846AB9A31D72328CEF947`
- **A2 候选清单 SHA-256**：`E02B3AD4DE56333A9B1E383D19FF68AEAAEB5A3EC8CA3542B5CDE7841BB1667B`
- **Confirm 启封时间**：`2026-11-26T15:08:40.150577+00:00`（唯一一次，`eval_rows=411840`）
- **Holdout 启封时间**：`2026-11-26T15:10:32.816778+00:00`（`status=HOLDOUT_COMPLETED`）

## 1. Confirm Set 一次性确认检验（286 交割周期）

### P1：`A2_F2_P1_DST_SESSION_VOL_v1`（日内时段波动集中度）
- **有效样本**：`6864` 1h 观测，对齐 `286` 个交割周期
- **原尺度比率**：`1.4874x`（3周期块 95% CI `[1.3922, 1.5886]`，Holm单侧下界 `1.3678` > `1.20`，`p_block3_vs_sesoi = 0.0005`，循环小时置换 `p_vs_sesoi = 0.000999`）
- **条件尺度比率**：`1.4696x`（3周期块 95% CI `[1.3811, 1.5667]`，Holm单侧下界 `1.3406` > `1.10`，`p_block3_vs_sesoi = 0.0005`，循环小时置换 `p_vs_sesoi = 0.000999`）
- **工作日 vs 周末**：Weekday Raw `1.7065x` / VolCond `1.6914x`；Weekend Raw `0.8846x` / VolCond `0.8626x`

### P2：`A2_F1_P2_RETURN_TAIL_SYMMETRY_v1`（1h 收益厚尾与尾部对称）
- **有效样本**：`6864` 1h 观测，`286` 个交割周期
- **厚尾证据**：超额峰度 `9.9956`（95% 簇 CI `[6.3431, 14.4875]`，`p_kurt_gt_3 = 0.001996`）；波动匹配正态零假设峰度均值 `0.8551`（`p = 0.001996`）；`2σ` 发生率 `0.0532`
- **TOST 对称检验（±0.015）**：`Up - Down = -0.004808`；Holm 校正 `(1-2α_adj)` TOST CI `[-0.012675, 0.002914]`（95% 参考 CI `[-0.010635, 0.001315]`），`p_tost_block3 = 0.001999`，Rademacher 置换 `p = 0.136863`

### Confirm Holm-Bonferroni 裁决
- 保守全族 `m=6`：`{"A2_F2_P1_DST_SESSION_VOL_v1": {"rank": 1, "p_value": 0.0005, "holm_threshold": 0.005, "passed": true}, "A2_F1_P2_RETURN_TAIL_SYMMETRY_v1": {"rank": 2, "p_value": 0.001999, "holm_threshold": 0.006, "passed": true}}`
- 最终裁决：`{"A2_F2_P1_DST_SESSION_VOL_v1": "VALIDATED", "A2_F1_P2_RETURN_TAIL_SYMMETRY_v1": "VALIDATED"}`

## 2. Holdout Set 按门槛一次性终测（287 交割周期）

- **P1 Holdout**（`287` 周期 / `6888` obs）：Raw `1.409x` `[1.3062, 1.5231]` (`p=0.0005`)，VolCond `1.4206x` `[1.3187, 1.5358]` (`p=0.0005`)，Weekday Raw `1.5982x` / Weekend Raw `0.849x`
- **P2 Holdout**（`287` 周期 / `6888` obs）：1h 峰度 `10.2925` (`p_kurt>3=0.001996`)，`Up - Down = -0.002178`，Holm TOST CI `[-0.009438, 0.006243]` (`p_tost_block3=0.0005`)
- **Holdout Holm 裁决**：`{"A2_F2_P1_DST_SESSION_VOL_v1": "REPLICATED", "A2_F1_P2_RETURN_TAIL_SYMMETRY_v1": "REPLICATED"}`

## 3. 可复现命令
```powershell
uv run --no-sync factor-lab a3-preflight
uv run --no-sync factor-lab run-a3-confirm
uv run --no-sync factor-lab run-a3-holdout
uv run --no-sync factor-lab build-stage-a-repo
```
