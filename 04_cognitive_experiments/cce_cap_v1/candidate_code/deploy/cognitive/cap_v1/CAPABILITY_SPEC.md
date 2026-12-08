---
name: mre-underwriting-capability-v1
version: 1.0.0
status: ISOLATED_RESEARCH_CANDIDATE
frozen_math_asset: mre_fhs_har_1h_dow@1.0.0
read_only: true
financial_authority: false
---

# MRE & 合同经济只读专业能力包（CCE-CAP-V1）

## 1. 能力定位与职责分工

本能力包面向 `xxproject` 初始承保牌手（`daily_r16@8` / `financial-instruction@2` / `V2.3.1` 制度），将经过数学验收的冻结资产 `MRE_FHS_HAR_1H_DOW_V1` 与真实合同经济计算封装为**确定性只读专业能力**。

- **确定性程序负责**：0.1 BTC/腿净信用 `c₀`、保护费占比 `prot_pct`、已知入场费与周/月条件实值交割费、精确到期盈亏平衡线 $S_{\text{BE}}$、保护腿封顶/无界净亏边界，以及基于冻结 `N=1,223` 因果残差池的持有至到期三态结果、净亏条件强度与最差 5% 尾部参考。
- **LLM 牌手负责**：当期客观牌面结构（路径、空间、ARD、对齐/未对齐价流、Pin/GEX）、当期特殊性与历史一般性的冲突裁决、相对选边、`M1` 选择、独立冻结条件 `C(1)-(4)` 与最强反证，最终经 `deliver_verdict` 输出唯一权威金融指令。
- **零越权边界**：本工具仅读取当前绑定 `hand_id + packet_hash` 的冻结牌面，禁止修改行权价、数量、报价、数学参数或残差池；不具备下单、持仓、退出或 `Accept/Reject/Unknown` 裁决权。

## 2. 确定性金融语义定义（0.1 BTC/腿，单位 μBTC）

1. **参考净信用 `c₀`**：短腿参考买价 − 保护腿参考卖价 − 已知双腿入场费（`min(0.0003, 0.125×价格)×0.1`）。非成交价（`executable_or_filled=false`），严禁重复扣除保护腿或入场费。
2. **条件到期交割费**：
   - `day` 日权：交割费豁免（`0`）。
   - `week` / `month` 周/月权：仅对实值到期腿收取 `min(0.00015, 0.125×单位赔付)×0.1 BTC`（不扣入 `c₀`，已精确计入到期盈亏平衡线与到期情景）。
   - `unknown`：明确标注口径未知，不伪造为 0。
3. **到期盈亏平衡线 $S_{\text{BE}}$**：使 `到期总流出（价差赔付 + 条件实值交割费）= c₀` 的精确到期交割价，及距短腿内侧 USD 缓冲。
4. **到期三态情景（合 100.0%，仅持有至 `08:00Z` 反事实，非盘中触腿率）**：
   - `p_full_credit_kept_pct`：到期无赔付，保留 100% `c₀`。
   - `p_partial_payout_still_net_credit_pct`：发生部分赔付但总流出 `≤ c₀`，仍保留部分净补偿。
   - `p_expiry_net_loss_pct`：总流出 `> c₀`，发生到期净亏损（另附击穿保护腿频次 `p_hit_protection_wing_pct`）。
5. **条件净亏强度与尾部参考**：
   - `cond_mean_net_loss_given_loss_ubtc`（及 `multiple_of_c0`）：在发生到期净亏损情景下的平均净亏损（若零样本则为 `null`，严禁误判为零尾险）。
   - `worst_5pct_mean_net_loss_ubtc`：历史残差池最差 5% 情景的平均净亏损，仅作低频高损参照，**绝非现实最大可能亏损**（Put 跌破保护腿按 `1/S_T` 无有限上界；Call 净亏于保护腿处精确封顶）。

## 3. 严格边界与反例提醒

- **绝不可将 MRE 结果解释为**：实盘策略胜率、盘中 `M1` 触发概率、完整生命周期亏损率、含 `M1/TP85` 的完整动态 EV、最大可能亏损、保证金需求或机械选边/Reject 结论。
- **典型正例（正确用法）**：在两腿路径接近时，利用 `c₀`、`prot_pct`、`S_BE`、`p_loss` 与 `cond_mean_net_loss` 识别“表面高权利金诱饵但净亏频次/条件净亏同步放大”，并在 `rationale` 与 `strongest_counter` 中将数学责任与当期对齐价流/路径冲突并列权衡。
- **典型反例（严禁复发）**：
  1. 在 `c₀` 已扣保护腿与入场费后再次扣减（`CCE-MRE-V2 LIVE024-r1` 错案）。
  2. 将到期 `p_loss` 混同为盘中 `M1` 触腿率，或把 `HAR < ATM IV` 直接推导出“IV 偏贵利于卖权”（忽视 VRP）。
  3. 将 MRE 数值或 `HAR/RV` 写入承保条件 `C` 触发器，或因静态 `c₀` 偏低而违背 `RULEBOOK:46` 软性 `Reject`。
  4. 在阶段 1 工具调用前即锁定选边，或在阶段 2 输出中因信息拥挤丢弃当期窗初价、对齐价流数字或 ARD 主链。
