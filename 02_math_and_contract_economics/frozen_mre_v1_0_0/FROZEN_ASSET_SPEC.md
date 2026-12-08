# FROZEN_ASSET_SPEC — `MRE_FHS_HAR_1H_DOW_V1` (`mre_fhs_har_1h_dow@1.0.0`)

- **资产裁决**：`MATHEMATICAL_ASSET_ACCEPTED_WITH_LIMITS`（并列标签：`DATA_LIMITED`；仅研究/CCE 移交，非生产准入）
- **核心代码**：[mre_har_fhs_core.py](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-mebo-mre-v1/deliverables/FROZEN_MRE_ASSET/mre_har_fhs_core.py)（SHA-256: `F446E2FF0CC6F2BB7082DA86DC3F3A01F5A925B8C2D50D8CA88C7846BB40FEE7`）
- **冻结参数**：[frozen_mre_har1h_config.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-mebo-mre-v1/deliverables/FROZEN_MRE_ASSET/frozen_mre_har1h_config.json)
- **冻结相容残差池**：[frozen_mre_har1h_pool_ext1223.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-mebo-mre-v1/deliverables/FROZEN_MRE_ASSET/frozen_mre_har1h_pool_ext1223.json)（`N=1,223`, `2023-07-29..2026-12-02`, 严格事前 14d purge 前向预测标准化，**零样本内回填**，SHA-256: `34AF34376A00E9D83EF6D98BF848C1FEE8E1FBA101B02969E087564DD0A0FE7B`）

## 1. 数学定义

1. **输入（纯 Deribit `btc_usd` 1h 闭盘指数序列，过去 672 小时 = 28 天）**：
   - `RV_H = sqrt((365 * 24 / H) * sum_{k=1}^{H} (ln(I_k / I_{k-1}))^2)`，取 `H ∈ {24, 168, 672}`（及诊断 `H=336`）。
   - 入场 UTC 星期指示：`I_Fri (dow=4), I_Sat (dow=5), I_Sun (dow=6)`（基准为 `Mon–Thu`）。
2. **对数 HAR-RV-DOW 尺度方程（Duan 1983 非参数抹平）**：
   $$\hat\ell_t = -0.226731 + 0.376143\ln\mathrm{RV}_{1d} + 0.337543\ln\mathrm{RV}_{7d} + 0.156869\ln\mathrm{RV}_{28d} -0.277249I_{\mathrm{Fri}} -0.517171I_{\mathrm{Sat}} +0.231317I_{\mathrm{Sun}}$$
   - 自回归持久度之和：`0.870555 < 1.0`（平稳均值回归）。
   - 年化 16h 波动率参考：`s_ann,t = clip(exp(l_hat_t) * 1.102557, 0.05, 3.00)`；16h 持有期相对尺度：`s_16h,t = s_ann,t / sqrt(365 * 24 / 16)`。
3. **相容去均值历史残差情景**：
   - 残差池 `1223` 个元素满足 `z_i = ln(S_T,i / S_0,i) / s_16h,i`（`s_16h,i` 仅使用 `<= i - 14d` 历史拟合）。
   - 零方向漂移中心化：`z_c,i = z_i - mean(z)`（`mean(z_raw) = +0.019730`，`std = 1.0362`，`skew = -0.2129`，`ex_kurt = 3.7804`）。
   - 终端价格情景：`S_T^(i) = S_0 * exp(clip(s_16h,t * z_c,i, -1.5, 1.5))`。
4. **精确逆向垂直价差到期赔付（`q = 0.1 BTC/腿`）**：
   - Put: `L_P = 0.1 * min(K_s - K_l, max(0, K_s - S_T)) / S_T`（`S_T -> 0` 时币本位赔付**无固定有限上界**）。
   - Call: `L_C = 0.1 * min(K_l - K_s, max(0, S_T - K_s)) / S_T`（精确上界 `0.1*(K_l - K_s)/K_l`）。
   - 输出 `P = P(L>0)`、`D = E[L | L>0]`（`n_br==0` 时返回 `null` 绝不为 `0`）、`R = E[L] = P * D`、`ES95`（非独立附加尾部量）。

## 2. 独立全量回放校验（`EXT_633`, `n=633`）

- 质量状态：`VALID = 564` / `LIMITED = 69` / `UNAVAILABLE = 0`
- Put `P = 19.843%`, `R = 206.67 μBTC`
- Call `P = 20.824%`, `R = 194.41 μBTC`
- 恒等式 `|R - P*D|` 最大误差：`1.63e-19 BTC` ｜ `Decimal` 交叉最大误差：`9.76e-18 BTC`
- 计算延迟：中位 **`395.2 μs`**（`p95 = 424.0 μs`）

## 3. 适用边界与禁止用途

- 仅覆盖 **Layer 1（16h 到期终端分布与精确逆向赔付）**；不含盘中 M1/TP85/LX 动态退出成本。
- 触发 `LIMITED` 降级条件：`horizon ∈ [15.0, 15.7)h`、`s_ann ∉ [0.15, 1.25]`、`rv1d/har_fc > 1.50`、`rv1d/rv14d > 2.00`（极端骤升后均值回归轻度过冲区）、`n_br < 20`、`top1 > 35%`、`top3 > 65%` 或非严格虚值。
- 触发 `UNAVAILABLE` 失败关闭（`blocks_player_decision: false`）：非 `08:00:00Z` 到期、期限超出 `[15.0, 16.05]h`、非标准 `0.1 BTC`、残差池哈希不匹配或因果时间戳泄漏。
- **不拥有承保准入、否决或选边决策权**；原冻结 `fhs_prior_core.py` 保持完全未改。
