# DAA-GOAL v1.0 决策摘要简报 (`DAA_DECISION_BRIEF`)

**Verdict:** **`NO_NEW_AUTHORITY_EDGE_PROVEN`** | **Baseline Identity:** `PRODUCTION_BASELINE_UNVERIFIED` | **P3 Seal:** `<= 2025-03-09` (`0` P3 leaks) | **Paid LLM Calls This Round:** `0` (`api_ledger.jsonl` SHA-256 unchanged)

---

## Page 1：§11.1 七大核心决策问题直接回答

1. **当前正式生产规则与基线是什么？历史工作树有哪些必须修正的基线偏差？**
   - 实机生产环境未经核验，明确标注为 **`PRODUCTION_BASELINE_UNVERIFIED`**。可审计最新开发基线为本地洁净工作树 [astra_exec_contracts_v1.py](file:///C:/Users/Xu/Documents/中性回路整合工程/.worktrees/business-convergence/tools/astra_exec_contracts_v1.py)（基于精确 `Decimal` 刻度和 Deribit Taker/Maker 费率）及已验证资产 `dgoal_minimal_asset.py` / `ucl2_per_cycle.parquet` / `ahl_a1_paired_panel.parquet`。
   - 本轮修正了 6 项核心科研口径缺陷：`z_put/z_call` 误除 100（实测与无错版本绝对比差中位数 `0.257`、P90 `0.915`）、未严格剔除前 254 个预热期且必须统一 14 天因果隔离与样本量 `n_pool>=200`、精确连续插值 `ES95/99` 替代经验分位截断（对齐误差 `<1e-15`）、`CA-FHS` 小仓位风险测度与完整账户 `CRRA` 效用区分、以及全部候选规则在唯一统一 `OOF-590` 准入面板下盲比（`Dual=418, CallOnly=36, PutOnly=30, None=106`）。
2. **§3.4 探索数字（`-97.71 / -93.09 / -82.48 / -95.44 / -104.78 uBTC`）是否真实可复现？在统一口径与多市场检验后结论是否成立？**
   - **精确对账结果**：在 `DualElig-418` + `AHL_A1` 生命周期口径下，`Spatial_B0 = -97.71`, `FHS_RiskOnly = -93.09`, `CAFHS_Risk_g2_0 = -82.48`, `Fixed_Call = -104.78` **4 项与 §3.4 两位小数完全一致**（`52` 手 Put->Call 翻转中 `28` 胜 / `24` 负，净差 `+10.61 uBTC`）；`gamma=4` 在严格去均值及 P3 隔离 `z_pool` 下为 `-93.59 uBTC` (`AHL_A1`) / `-90.52 uBTC` (`UCL2`)，略高于探索草稿的 `-95.44 uBTC`。
   - **证伪结论：统计与结构均不成立。** (a) 在统一标准 `UCL2` 口径下 `CAFHS_Risk_g2_0` 仅领先 `FHS` `+10.43 uBTC` (`p_ewc=0.4252`, `p_boot=0.411`)；(b) 5,000 次同 Call 比例 (70.3%) 置换检验双侧 **`p = 0.2056`**，随机 52 手 Put->Call 翻转置换 **`p = 0.2628`**；(c) 剔除前 3 手或前 5 手翻转后净优势即跌至 `AHL: +0.99 / -4.46 uBTC` (`UCL2: +0.84 / -5.09 uBTC`)；(d) 零 FHS 的空间门槛对照组 (`MatchedCall_Spatial_Hurdle_g2`) 以同 70.3% Call 比例取得 **`+10.92 uBTC`** (UCL2)，完全覆盖 `CA-FHS(g=2)`；(e) 加入真实权利金并在完整账户 `CRRA (B=1.0 BTC)` 下评估，`CAFHS_CRRA_B1_g2_0` 直接反转为 **`-10.85 uBTC` (UCL2)** / **`-17.36 uBTC` (AHL_A1)**。
3. **在相同信息和交易宇宙下，`A_BASE`、`Spatial_B0`、`FHS`、`CA-FHS` 与混合规则真实能力边界何在？谁赢、谁输、在什么状态下赢？**
   - **大样本确定性面板 (`OOF-590`, `n=590`)**: `P2_FHS = -76.36 uBTC` (`ES95=945.97`), `P1_SPATIAL_B0 = -79.12 uBTC` (`diff=-2.76, p_ewc=0.7888`), `CAFHS_RISK_g2_0 = -68.97 uBTC` (`diff=+7.39, p_ewc=0.4906`), `CTRL_MATCH_SPATIAL_HURDLE = -68.62 uBTC`, `CTRL_FIXED_CALL = -80.06 uBTC`。确定性算法互相之间差异全部在噪音区间 (`p > 0.34`)。
   - **真实 LLM 同手盲比 (`B2_VAL n=30` & `B2_DEV n=9/11`)**: `A_BASE` 在 `B2_VAL` 得 **`-98.25 uBTC`**（落后 `Fixed_Call -71.54`、`Fixed_Put -71.31` 及随机 `Random50 -72.09`），虽因 2 次急跌反弹V形恢复领先 `FHS` (`-171.33`, 差 `+73.08`, `p_ewc=0.332`)；但在 `B2_DEV (n=9)` 上 `A_BASE = -222.92 uBTC`（落后 `FHS` `-86.39 uBTC`），而在两套真实现实注入实验中 FHS 增强提示 (`C3_NO_CRED_FULL = -88.83` on `B2_VAL`; `F1_MCLR_V1 = -102.61` on `B2_DEV`) 均优于或打平 `A_BASE`。
4. **哪一类主体适合哪类权力（全程主导 / 条件主导 / 只做择侧 / 退出或拒单边界 / 无增量退出舞台）？**
   - 没有证据支持任何主体或条件开关规则拥有稳健、可跨时期复现的择侧超额收益 (`nested OOF-440`: `-27.68 uBTC` / `+0.71 uBTC`)。在现有 16h 末日价差与冻结退出制度下，侧边选择的统计可预测性极弱；若计入 API 成本与延迟（`A_BASE` 每手均值 `$0.04986`、30 手合计 `$1.4958` / 批均耗时 `700.7s` vs `FHS/B0` `$0.00 / 0.001s`），**最需要审视的是取消无辅助 LLM 择侧权、改由零成本确定性 `MCLR-v1` 或 `Spatial_B0` 作为默认基线**（前提是先完成实机基线核验）。
5. **如果存在更优的决策权分配方案，最小极简机制是什么？**
   - **不存在 (`NONE`)**。所有 `47` 条组合/阈值/动量/稳定性混合规则经 `Holm/BH-FDR` 及嵌套外层 `OOF-440` 验证均归零，不输出复杂路由规格。
6. **相比现有方案，是否值得改、收益有多少、风险在哪里、成本与工程代价如何？**
   - **不建议新增任何复杂策略或 CA-FHS 覆写。** 潜在唯一高确定性工程收益来自“减法”：若实机生产确认仍以高成本慢速 LLM 独立决定 Put/Call 且无额外私密Alpha，用零成本 `MCLR-v1` 或 `Spatial_B0` 替代可立省 `100%` 推理费用与分钟级延迟，而最大风险在于实机基线未核验前盲目替换可能失去未入档上下文约束。
7. **如果不存在任何可靠增量，应如何干净给出负面裁决并避免继续在错误方向浪费算力？**
   - 本报告直接裁决 **`NO_NEW_AUTHORITY_EDGE_PROVEN`**，封存 `47` 条寻优搜索账本与负向 `nested OOF-440` 证据，建议停止继续在“Put vs Call 择侧规则微调 / CA-FHS gamma 调参 / Prompt 再增强”上消耗 API 或算力，转而核验实机基线并聚焦风控限额/流动性执行成本。

---

## 2. §3.4 历史探索数字精确对账与多维证伪 (`DualElig-418`)

### 2.1 `AHL_A1` 口径（精确复现 §3.4）与 `UCL2` 标准口径对照
| Arm | Evidence Tier | AHL_A1 Mean (uBTC) | Diff vs FHS (AHL) | UCL2 Mean (uBTC) | Diff vs FHS (UCL2) | p_ewc (UCL2) | Call Share | ES95 Diff (UCL2) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `Spatial_B0` | `INDICATIVE_ECONOMICS` | -97.71 | -4.63 | -96.08 | -3.89 | 0.8378 | 49.5% | -2.85 |
| `FHS_RiskOnly (MCLR-v1)` | `INDICATIVE_ECONOMICS` | -93.09 | +0.00 | -92.19 | +0.00 | 1.0000 | 57.9% | +0.00 |
| `CAFHS_Risk_g2_0` | `INDICATIVE_ECONOMICS` | -82.48 | +10.61 | -81.76 | +10.43 | 0.4252 | 70.3% | -2.14 |
| `CAFHS_Risk_g4_0` | `INDICATIVE_ECONOMICS` | -93.59 | -0.51 | -90.52 | +1.67 | 0.9363 | 84.0% | -38.34 |
| `MatchedCall_Spatial_Hurdle_g2` | `INDICATIVE_ECONOMICS` | -83.25 | +9.84 | -81.27 | +10.92 | 0.3216 | 70.3% | -8.96 |
| `MatchedCall_FHS_Offset_g2` | `INDICATIVE_ECONOMICS` | -98.42 | -5.34 | -98.42 | -6.23 | 0.6624 | 70.3% | +6.75 |
| `CAFHS_CRRA_B1_g2_0 (Full CRRA)` | `INDICATIVE_ECONOMICS` | -110.45 | -17.36 | -103.04 | -10.85 | 0.6285 | 80.1% | -36.11 |
| `Fixed_Call` | `INDICATIVE_ECONOMICS` | -104.78 | -11.70 | -97.42 | -5.23 | 0.8556 | 100.0% | -34.87 |
| `Fixed_Put` | `INDICATIVE_ECONOMICS` | -118.57 | -25.49 | -115.24 | -23.05 | 0.2707 | 0.0% | +0.44 |

### 2.2 四大 IV Skew 假设下 `Dual-418` 收益差（vs `P2_FHS`, uBTC）
| IV Skew Surface | Spatial_B0 | CAFHS_RISK_g2_0 | CAFHS_CRRA_B1_g2_0 | M3_FHS_STAB_0.75_ELSE_B0 |
|---|---:|---:|---:|---:|
| `emp_p5_ucl2` | -3.89 | +10.43 | -10.85 | +6.66 |
| `flat` | -2.78 | +9.60 | -21.01 | +8.28 |
| `sym10` | -1.36 | +9.01 | -13.54 | +8.98 |
| `live_pr` | -2.63 | +7.77 | -23.57 | +8.14 |

---

## 3. Colab 大规模稳定性、47 候选多重检验与嵌套前向消融（§7 & §8）

- **M1 (`590 OOF`, 2,000-rep 循环分块 Bootstrap 稳定性)**: `p_stab_fhs` 均值 `0.8244`（中位数 `0.8658`），`loo10` 十折留块一致率均值 `0.9210`，`+-15%` 波动率扰动一致率 `86.1%`。
- **M2 (`All 47 Candidates`, Holm-Bonferroni & BH-FDR)**: 样本内最高名义差为 `M4_FHS_IF_STAB75_ELSE_MOM4H` (`OOF-590 +9.07 uBTC`, `p_ewc=0.3388`, 经全族 47 项校正后 **`p_holm=1.0`, `p_bh=0.9828`**; 前半期 `H1=+23.24` vs 后半期 `H2=+2.36`)。
- **M2 (`Strictly Nested 14d-Purged Outer-440 Walk-Forward`)**: 因果选优器差 `FHS` **`-27.68 uBTC`** (`p_ewc=0.1871`, `ES95 diff=-28.75`); 极简稳定性路由 (`p_stab_fhs >= thr`) 仅得 **`+0.71 uBTC`** (`p_ewc=0.9489`).
- **M4 (`Accept/Reject` vs `Side`)**: 在 `OOF-590` 中剔除 `FHS Net EV <= 0` 周期后，按全周期口径 `M5=-65.15` vs 全接 `-76.36` (`diff=+11.21 uBTC, p_ewc=0.2875`).
- **AI 动量启发式全样本检视 (`HEURISTIC_MOM4H_AWAY`)**: `OOF-590` 均值 `-68.75 uBTC`, 相对 `FHS` **`+7.61 uBTC`** (`p_ewc=0.6342`).

---

## 4. §10 本轮必须直接回答的 8 个具体问题

1. **原始 `A_BASE` 能否证明自己配拥有比 `Spatial_B0` 与 `FHS` 更高的决策权？** **不能。** 在 `B2_VAL (n=30)` 上 `A_BASE (-98.25)` 输给 `Fixed_Call (-71.54)`, `Fixed_Put (-71.31)` 与 `Random50 (-72.09)`；在 `B2_DEV (n=9)` 上落后 `FHS` `-86.39 uBTC`；其依赖 4h 涨跌+TFI 的动量启发式在 `OOF-590` 因果检验为 `+7.61 uBTC` (`p=0.6342`)，且每手均值 `$0.04986`（30 手合计 `$1.4958`）、批均耗时 `700.7s`。
2. **`FHS (MCLR-v1)` 是否应在选边层面获得主导权？** **在确定性低成本基线比较中占优，但绝对统计边缘微弱。** `OOF-590` 上 `FHS (-76.36)` 领先 `Spatial_B0 (-79.12)` `+2.76 uBTC` (`p=0.789`)，与真实 LLM 相比兼具零 API 成本与可复现数学形式，但并不能突破末日双侧价差的低信噪比天花板。
3. **`CA-FHS(gamma=2)` 的 `+10.61 / +10.43 uBTC` (`Dual-418`) 是真科学优势还是机械偏移/偶发尾部/口径假象？** **机械 Call 偏向加极少数尾部运气（伪优势）。** 证据：5,000 次同 Call 占比置换 `p=0.2056`、零 FHS `MatchedCall_Spatial_Hurdle_g2` 跑出 `+10.92 uBTC`、剔除 top-3/5 翻转跌至 `+0.99/-4.46 uBTC`、计入净权利金的完整账户 CRRA (`B=1.0`) 反转为 `-10.85 uBTC`。
4. **存在怎样的状态信号，能够有效仲裁 AI、Spatial 与 FHS 的分歧？** **经严格因果嵌套检验，不存在显著仲裁信号 (`Nested Outer-440 = -27.68` / `+0.71 uBTC`)。**
5. **`A_BASE` 与 `FHS` 分歧时，是否存在可蒸馏的极简先验/例外机制，还是 AI 本身就在制造噪音？** 逐笔取证显示 AI 在部分剧烈单边急跌后的 V 型反弹日能避免机械追卖 Put（`2024-03-04`, `2025-02-04`），但在常规震荡与趋势延续日追逐短期动量反而踩雷（`2024-05-02`, `2024-12-31`），其 `4h` 动量规律无法在 590 周期上稳定蒸馏为正收益，整体倾向于均值净噪音。
6. **若由统计模型主导选边，AI 牌手在哪些明确状态下应保留最终否定权、Accept/Reject 权或直接退出选边权？** 当前所有实证数据均不支持 AI 保留昂贵且慢速的独立选边权；至于 AI 的 Accept/Reject 权，由于历史多为“高胜率但大亏”分布及本轮冻结退出，本轮未发现 FHS 净 EV 门槛 (`M5`) 能替代 Accept/Reject 的可靠增量。
7. **如果决策权必须重构，推荐架构是“单一主导”“分层仲裁”“AI退守Accept/Reject”还是“保留现状”？** 推荐**先核验实机生产基线 (`PRODUCTION_BASELINE_UNVERIFIED`)**；若实机确认与 `A_BASE` 一致且无未记录风控理由，建议架构演进为**确定性 `MCLR-v1` 或 `Spatial_B0` 主导低延迟选边、AI 仅在实机验证有必要时退守 Accept/Reject（且绝不上马 CA-FHS 或混合路由器）**。
8. **本轮结论受限于哪些市场结构、样本量与基线边界，哪些结论绝不可外推？** (a) 严格止于 `<= 2025-03-09` 的 P3 封印样本，严禁外推至未解封实盘；(b) 真实 LLM 同手仅 `B2_VAL (n=30)` 与 `B2_DEV (n=9/11)`，远不足以宣称小样本显著胜负；(c) 实机生产身份未经核验，所有基于历史资产的成本/收益比较均属于 `INDICATIVE_ECONOMICS` 与 `REAL_LLM_AUTHORITY_TEST`。
