# 交付二：数学专业能力资产与确定性金融语义转换（CCE-CAP-V1）

**权威数学资产**：`MRE_FHS_HAR_1H_DOW_V1`  
**冻结版本**：`mre_fhs_har_1h_dow@1.0.0`  
**数学验收裁决**：`MATHEMATICAL_ASSET_ACCEPTED_WITH_LIMITS`（核心、参数、残差池与数学定义**零修改**）  
**实现位置**：[cap_v1_semantics.py](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-cce-cap-v1/candidate_repo/tools/cognitive/cap_v1_semantics.py)、[CAPABILITY_SPEC.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-cce-cap-v1/candidate_repo/deploy/cognitive/cap_v1/CAPABILITY_SPEC.md)、[mre_index_1h_v1.py](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-cce-cap-v1/candidate_repo/tools/cognitive/mre_index_1h_v1.py)

---

## 1. 冻结数学资产身份与完整性校验

所有冻结资产逐字节原样拷贝自 `MEBO_MRE_V1_ACCEPTANCE_BUNDLE.zip` 至隔离目录 `deploy/cognitive/cap_v1/mre_frozen/`，并在运行时强制执行 SHA-256 与残差池二进制一致性校验（见 `cap_v1_semantics.py` 常量）：

| 冻结资产文件 | 字节数 | SHA-256（实测冻结指纹） | 校验口径 |
| :--- | ---: | :--- | :--- |
| `deploy/cognitive/cap_v1/mre_frozen/mre_har_fhs_core.py` | `18,211` | `f446e2ff0cc6f2bb7082da86dc3f3a01f5a925b8c2d50d8ca88c7846bb40fee7` | 核心数学实现零改动 |
| `deploy/cognitive/cap_v1/mre_frozen/frozen_mre_har1h_config.json` | `3,493` | `981f1099bd745505ba59dc06660f1d92e4101ddff7334189d283fd2e4083448b` | 冻结 HAR-1h-DOW 系数 |
| `deploy/cognitive/cap_v1/mre_frozen/frozen_mre_har1h_pool_ext1223.json` | `55,571` | `f637e46652faf1c8cdde2e71dba85b2d08a1ea464a0940ab376172e5f1c6fe6e` | `N=1,223` 扩展池；二进制浮点指纹 `34AF3437...` |
| `deploy/cognitive/cap_v1/CAPABILITY_SPEC.md` | `4,283` | `cc741256c7a8df77cf6ef0332a26ce0843be905c613c85f0f0ffbf077352c591` | 能力规范与正反例 |

- **情景网格零漂移校验**：直接调用冻结核心 `core.compute_har_dow_1h_scale_ann(...) / core.ANN_16H` 生成与原始 `mre_har_fhs_core.py` 终点情景 `0.00e+00` 漂移的 `N` 个因果有效终点价格 $S_T^{(i)}$（实盘在线模式使用完整 `N=1,223` 因果池；历史研究样本严格启用 `RESEARCH_14D_PURGE` 剔除发牌日及未来 14 天样本，杜绝前视泄露）。

---

## 2. 确定性金融语义转换公式与边界（`0.1 BTC/腿`，单位 `μBTC`）

为彻底消除 `CCE-MRE-V2` 中 LLM 反复出错的手算与统计术语翻译，所有可精确计算的金融关系全部下沉至 `cap_v1_semantics.py`（采用 `Decimal(ROUND_HALF_UP)` 与确定性浮点交叉验证），并**主动剔除**历史旧指标 `P / D / R`、`c₀ − R` 与 `HAR − ATM IV` 提示：

### 2.1 共享合同经济语义（Arms A / B / C / D 严格一致）
1. **参考净信用 `c₀`（非成交盘口参考，`executable_or_filled = false`）**：
   - `short_sale_ubtc` $= 0.1 \times P_{\text{bid,short}} \times 10^6$，`long_purchase_ubtc` $= 0.1 \times P_{\text{ask,long}} \times 10^6$。
   - `prot_pct` $= \text{long\_purchase\_ubtc} / \text{short\_sale\_ubtc} \times 100\%$。
   - `entry_fee_ubtc`：优先采用案卷真实 `L2.fee`，缺省时按 `RULEBOOK` 精确回退双腿 `min(0.0003, 0.125 × price) × 0.1 BTC` 并标注来源 `entry_fee_source`。
   - $c_0 = \text{short\_sale} - \text{long\_purchase} - \text{entry\_fee}$（已完整扣除保护腿与双腿入场费，严禁 LLM 再次扣减）。
2. **条件到期交割费（按合同真实结算周期精确区分）**：
   - **`day`（日权）**：交割费豁免（`delivery_fee_status = "exempt_daily_option"`，$f_{\text{del}} = 0$）。
   - **`week` / `month`（周/月权）**：`delivery_fee_status = "conditional_itm"`，**不预先扣入 `c₀`**，仅在到期某腿处于实值（ITM）时对该腿收取 $f_{\text{del}}(K, S_T) = \min(0.00015,\, 0.125 \times \text{intrinsic}_{\text{btc}}) \times 0.1\text{ BTC}$。
   - **`unknown`**：诚实标注 `delivery_fee_status = "unknown"`，绝不静默伪造为 `0`。
3. **精确到期盈亏平衡线 $S_{\text{BE}}$**：
   - 严格求解满足 $\text{总到期流出}(S_T) = \text{价差赔付}(S_T) + f_{\text{del}}(S_T) = c_0$ 的精确解析交割价 $S_{\text{BE}}$（针对周/月权显式考虑实值交割费分段斜率），同时给出距短腿内侧 USD 缓冲距离。
4. **保护腿净亏物理边界**：
   - **Call 侧（精确有界）**：日权在 $S_T \ge K_l$ 时单调封顶于 $L_{\text{cap}} = 0.1\frac{K_l - K_s}{K_l} - c_0$；周/月权在保护腿处含短腿条件交割费且于 $S_T^* = K_l / (1 - 0.0012)$ 处取得精确全局峰值（已通过解析微积分及边界单测覆盖）。
   - **Put 侧（无有限上界）**：给出 $S_T = K_l$ 处的精确净亏损，并明确声明 $S_T < K_l$ 时币本位赔付按 $0.1(K_s - K_l)/S_T$ 随 $1/S_T$ 扩张、**无有限上界**。

### 2.2 最小充分 MRE 到期金融语义（仅 Arms B / D）
在 `mre_meta`（置于 `sides` 之前以防截断/注意力偏置）声明资产版本、因果池规模与适用性状态（`VALID` / `LIMITED` / `UNAVAILABLE` 且 `blocks_player_decision = false`）的基础上，每侧仅输出 **5 个直接面向承保责任的最小充分量**：
1. **`p_full_credit_kept_pct`**：到期无赔付、保留 100% `c₀` 的历史情景频次。
2. **`p_partial_payout_still_net_credit_pct`**：发生部分赔付但总流出 $\le c_0$、仍保留部分净补偿的频次。
3. **`p_expiry_net_loss_pct`**：总流出 $> c_0$、发生到期净亏损的频次（三态精确合计 `100.0%`，并附击穿保护腿频次 `p_hit_protection_wing_pct`；对非零极小频次应用 `0.1%` 显示下限防误读为 `0.0%`）。
4. **`cond_mean_net_loss_given_loss_ubtc`（及 `multiple_of_c0`）**：在发生到期净亏损情景下的条件平均净亏损及相对 `c₀` 倍数（当 `n_loss == 0` 时返回 `null` 而非 `0`，杜绝“零尾险”幻觉）。
5. **`worst_5pct_mean_net_loss_ubtc`**：历史残差池最差 5% 情景下的平均净亏损（非负钳位，绝不宣称为现实最大亏损）。

### 2.3 严格不可越界声明（代码 + `CAPABILITY_SPEC.md` + Prompt 三重锁死）
- 以上数值均属于**持有至 `08:00Z` 到期的条件反事实**，**严禁**解释为：实盘策略胜率、盘中 `M1` 触发概率、完整生命周期亏损率、含 `M1/TP85` 的完整动态 EV、现实最大可能亏损、保证金需求或机械选边/Reject 结论。
- MRE 不可用（`UNAVAILABLE`）或单侧候选缺失（`MARKET_SINGLE_SIDE_ONLY`）时，程序诚实返回不可用/缺失标记，绝不伪造单侧候选或阻断发牌。
- 不新增任何主观综合风险分、固定权重或机械最优合同排名。

---

## 3. 只读专业能力权限边界与输出样例

- **权限隔离**：工具仅读取当前会话绑定的冻结牌面（回显 `hand_id` + `packet_hash`），无交易、仓位、退出、任意代码执行、任意文件读写或外网能力；模型无法篡改行权价、数量、报价、HAR 参数或残差池。

### 3.1 真实样本输出样例一：`LIVE024_20261208`（`0.240Δ` 日权、`LIVE_ONLINE_ASOF`、`N=1,223`）
- **静态第 6 节核心数值（Arm B）**：
  - **Put**（`46500-P/44500-P`，日权免交割费）：`c₀ = 372.5 μBTC`（`prot_pct = 33.8%`，`L2.fee = 57.5 μBTC`），$S_{\text{BE}} = 46,327$（内侧缓冲 `173 USD`），`44,500` 处净亏 `4,122 μBTC` 且跌破按 `1/S_T` 无上界；MRE 三态 **`78.8%` 满收 / `3.3%` 部分赔仍净盈 / `17.9%` 到期净亏**（击穿保护腿 `2.0%`），条件净亏 **`2,195 μBTC（5.9× c₀）`**，最差 5% 均值 **`4,239 μBTC`**。
  - **Call**（`49000-C/51000-C`，日权免交割费）：`c₀ = 292.5 μBTC`（`prot_pct = 15.4%`，`L2.fee = 47.5 μBTC`），$S_{\text{BE}} = 49,144$（内侧缓冲 `144 USD`），`51,000` 处净亏精确封顶 `3,629 μBTC`；MRE 三态 **`82.5%` 满收 / `1.6%` 部分赔仍净盈 / `15.9%` 到期净亏**（击穿保护腿 `1.7%`），条件净亏 **`1,753 μBTC（6.0× c₀）`**，最差 5% 均值 **`3,400 μBTC`**。
- **两阶段工具返回摘要（Arm D，`query_frozen_mre_underwriting_outcomes`）**：
  ```json
  {
    "capability": "frozen_contract_and_mre_outcomes@1.0",
    "read_only": true,
    "frozen_binding": {"hand_id": "hand_cede74e3b425aa59bf8459ae", "packet_hash": "c2688c8e1a1ad810..."},
    "lot_btc": 0.1, "unit": "uBTC", "executable_or_filled": false,
    "mre_meta": {"asset_version": "mre_fhs_har_1h_dow@1.0.0", "quality_status": "VALID", "blocks_player_decision": false, "har_scale_16h_ann_pct": 88.4, "pool_n": 1223, "causality_mode": "LIVE_ONLINE_ASOF"}
  }
  ```

### 3.2 真实样本输出样例二：`REAL_20261120`（`0.350Δ` 周权、`RESEARCH_14D_PURGE`、`N=1,196`）
- **关键制度差异**：`settlement_period = "week"`，`delivery_fee_status = "conditional_itm"`（短/长腿实值条件交割费精确计入 $S_{\text{BE}}$ 与到期情景，**未**预扣进 `c₀`）。
- **静态/工具一致核心数值**：
  - **Put**（`62000-P/60000-P`）：`c₀ = 206.25 μBTC`（`prot_pct = 30.6%`），$S_{\text{BE}} = 61,882$，MRE 三态 **`83.4%` 满收 / `2.2%` 部分赔仍净盈 / `14.4%` 到期净亏**，条件净亏 **`1,409 μBTC（6.8× c₀）`**，最差 5% 均值 **`2,759 μBTC`**。
  - **Call**（`64000-C/66000-C`）：`c₀ = 423.75 μBTC`（`prot_pct = 37.5%`），$S_{\text{BE}} = 64,296$，MRE 三态 **`65.8%` 满收 / `8.9%` 部分赔仍净盈 / `25.3%` 到期净亏**，条件净亏 **`1,136 μBTC（2.7× c₀）`**，最差 5% 均值 **`2,563 μBTC（保护腿封顶）`**。

---

## 4. 离线验证与授权前独立红队审查闭环

1. **自动化单元测试与回环验收（最终 Commit `0750c5f`）**：
   - `pytest -q tests/test_cce_cap_v1.py tests/test_architecture_invariants.py tests/test_runtime_fault_isolation.py`：**`17 passed, 0 skipped`**。覆盖：冻结 SHA-256 与残差池防篡改、`0.00e+00` 情景网格一致性、日/周/月/未知交割费与 Call 峰值 $S_T^* = K_l/(1-0.0012)$ 解析验算、`UNAVAILABLE` / `LIMITED` / `MARKET_SINGLE_SIDE_ONLY` / `n_loss==0` 边界、两阶段协议拒绝提前裁决与部分 `.wire` 留存、以及本地 `127.0.0.1` HTTP SSE 全链路回环。
   - 8 份冻结历史/实盘牌面 2×2 跨臂数值严格等价校验通过；`LIVE024_20261208` 与 `REAL_20261120` 本地回环 E2E 全部通过（`LOOPBACK_E2E_PASS`）。
2. **授权前独立红队审查（`5aa1d758`，详见 [INDEPENDENT_REDTEAM_REVIEW_PREAUTH.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-cce-cap-v1/docs/INDEPENDENT_REDTEAM_REVIEW_PREAUTH.md)）**：
   - 裁决 `PASS_WITH_TARGETED_FIXES`（2 HIGH、4 MEDIUM、2 LOW），**8/8 全部于任何付费调用前修复闭环**（账本 `PRE_DEBIT` 唯一 nonce 与余量拦截、Turn-1 断点续传防重复扣费、`tail5` 非负钳位与 `n_loss==0` 置空、`parallel_tool_calls=False`、`mre_meta` 前置与无歧义 `delivery_fee_mode`、CSPRNG 盲审拉丁方与工具名脱敏、极小非零三态 `0.1%` 下限、行权价有效性校验）。
