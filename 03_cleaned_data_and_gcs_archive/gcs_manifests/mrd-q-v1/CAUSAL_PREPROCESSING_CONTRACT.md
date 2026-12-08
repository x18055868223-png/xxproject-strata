# MRD-Q Q5：因果预处理契约（Causal Preprocessing Contract）

版本：`mrd-q-v1`（2026-12-01）。适配现有 Foundation（`factor_lab/prep`）、`advanced_research` 与 Neon S1–S6 输入要求，实现于 [q5_causal_pipeline.py](file:///C:/Users/Xu/Documents/因子工程/scripts/mrd_q/q5_causal_pipeline.py)。

## 1. 四时间戳硬约束
所有正式建模与评估输入必须显式携带并经 `advanced_research.contracts.validate_clock` + `validate_feature_availability` 逐特征校验：
$$\text{observation\_ts} \le \text{available\_ts}(f) \le \text{decision\_ts} \le \text{label\_end\_ts} \le \text{label\_available\_ts}$$
- `observation_ts`：原始观测/K线开盘时刻（如 `07:59:00Z`）。
- `available_ts(f)`：逐特征信息可得时刻（如 1m K线闭合 `08:00:00Z`；08:01 K线严禁进入 08:00 决策）。
- `decision_ts`：策略/评估决策锚点（`08:00:00Z`）。
- `label_end_ts` / `label_available_ts`：目标结果形成及可得时刻；训练折内必须满足 `label_available_ts <= train_cutoff_utc`，并与验证折之间保留至少 14 周期 embargo / purge 隔离。

## 2. 按模型族区分的最小任务适配（不强行统一单一特征矩阵）

| 预处理模式 | 适用工具 / 研究族 | 转换策略（仅限训练折内拟合） | 缺失 / 停机 / 极端值处理 |
|---|---|---|---|
| `tree_gbdt` | LightGBM、QRF（R1, R4, R6, R8） | 保留原始/相对尺度；仅对右偏量特征做单调 `log1p`，不破坏树切分点 | 保留原生 `NaN` + 显式 `*_is_missing` 掩码；跨停机收益率掩码为 `null`；100% 保留真实极端事件 |
| `linear_gam_hazard` | 分位回归、GAM、MultinomialHazard、LP（R1, R2, R3, R5a, R9a, S6） | 训练折内 `fit` `RobustScaler`（中位数/IQR）与训练折中位数填补 + `fee_regime` 指示变量 | 显式 `*_is_missing` 掩码；`cycle_2023-03-25` 现货路径标签标为 `UNKNOWN`；不缩尾 |
| `emm_symbolic_torch` | EMM、pysubgroup、TemplateSR/SparseBasisSR、PyOperon、Torch（R8, S1–S3） | 训练折内 `fit` `RobustScaler` 与分位数候选网格（`qbin`），保留可逆映射到原始尺度以维持 AST 可解释性 | 显式掩码 + 公共支持校验（`strict_strata_weights`），禁止验证折参与分箱阈值估计 |

## 3. 合成泄漏负例验证
由 [test_q5_causal_leakage.py](file:///C:/Users/Xu/Documents/因子工程/scripts/mrd_q/test_q5_causal_leakage.py) 验证：
1. **未来信息扰动不变性**：将 `t0` 之后价格乘 100、成交量乘 1000，断言 `<= t0` 全部因果特征位级完全一致。
2. **时间边界与晚到特征拒绝**：`08:01` 特征入 `08:00` 决策、`label_available_ts > train_cutoff`、缺失逐特征映射均抛出 `ContractError`。
3. **折内预处理非泄漏**：验证折特征扰动 1000 倍，训练折 `CausalFoldPreprocessor` 输出与参数完全不变（对照全局缩放在训练折产生 >100 偏移）。
4. **高级科研工具合成接口联调**：覆盖 `evaluate_rule(require_contract=True)`、`TemplateSR`、`SparseBasisSR`、`lag_augmented_lp`、`MultinomialHazard.fit(require_contract=True)`（100% 合成数据，零真实市场搜索）。
