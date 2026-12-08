# `RESEARCH_LINEAGE.md` — `xxproject` 端到端科研演化链与历次修正记录

本文档按**“清洗数据 → 因子/数学模型 → 因果前向验证 → AI 牌手认知实验 → 独立裁决与事后修正”**的主轴串起全项目 15 个地层，并明确标出历史上每一项被推翻或修正的结论及其依据。

---

## 1. 全景演化主链

```mermaid
flowchart TD
    D0["1. 原始与清洗数据<br/>Binance 1m + Deribit 1h/Delivery<br/>dev-research-ready-v1 (859周期/844严格)<br/>P3(2020-11..2022-10) 严格封存"]
    F0["2. 早期信号与微结构因子<br/>Neutral Loop r3.0 / KPF-F / SLRP / VRP / SpaceGate<br/>→ KPF, SLRP, SpaceGate, 固定打分 全部证伪淘汰"]
    SA["3. 阶段 A 开放式发现 (A0-A3/G4)<br/>17 知识卡: 仅 P1(时段/周末波动) & P2(1h厚尾对称) 复现<br/>Confirm/Holdout 一次性消耗 → v2训练 NO_GO"]
    M0["4. 分布建模与基线硬化 (B/C/D/OFR/UCL/AHL/DAA/FHS)<br/>ML/TabPFN/C1-C7/Stress/AHL/CA-FHS 全部证伪<br/>冻结旧 FHS v1.2 (Ext-1478) + 上线 eligible_shadow_record@1.1"]
    OPT["5. 规则内金融数学优化 (MEBO V1-V6.1)<br/>确立唯一可执行最优解 0.240Δ / $2,000<br/>→ 上线 V2.3.0 / V2.3.1 (daily_r16@8)"]
    MRE["6. 统一数学资产 (MEBO-EXP E1/E2 → MEBO-MRE-V1)<br/>否决机械精算拒单; 冻结 MRE_FHS_HAR_1H_DOW_V1<br/>→ MATHEMATICAL_ASSET_ACCEPTED_WITH_LIMITS"]
    CCE["7. LLM 认知转化 (Bayes V2/V3 → CCE-R1/R2 → MRE-V1/V2 → CAP-V1)<br/>p0_strict@1.2/1.3 上线; 确定性合同经济零硬错;<br/>两阶段工具(C/D)与M2静态注入证伪; MRE进Prompt暂缓"]
    PROD["8. 现行线上基线 (V2.3.1, 2026-12-08)<br/>0.240Δ / $2,000 / M1+TP85 / 退役P5 / default_v1"]

    D0 --> SA
    F0 --> M0
    SA --> M0
    M0 --> OPT
    M0 --> MRE
    OPT --> PROD
    MRE --> CCE
    CCE --> PROD
```

---

## 2. 按阶段追踪：数据 → 模型 → 牌手 → 裁决

### 阶段 I：早期探索与微结构证伪（`2026-05 – 2026-10`）
- **起点**：`xxproject-r3.0` 信号栈（10 因子）、`KPF-F`（90d `aggTrades` 成交量接受台阶）、`SLRP`、`VRP` 定价门、`SpaceGate` 硬阻断与规则书固定打分（`-2..+2`）。
- **关键转折**：
  - `KPF-F` 在 56 个 as-of / 520 观测中三重证伪（A/B/C 反转率劣于随机基准）；`SLRP` 实测负 EV；`SpaceGate` 错杀 `83%` 胜率好单；固定打分使 LLM 坍缩为全拒或全接。
  - 哲学完成重构（见 [`00_charters_and_foundations/xxproject_cognitive_framework_note.md`](00_charters_and_foundations/xxproject_cognitive_framework_note.md)）：从“预测方向/找神奇因子”转向**“局部市场动力学观测 + 条件承保选择”**，默认承保（`Accept`），仅凭可核验空间/路径反证拒单。

### 阶段 II：纯净因果数据管线与阶段 A 结项（`2026-11-26 – 2026-12-01`）
- **数据层**：在 GCS（`gs://xxproject`、`gs://xxproject-dev-6c995ebf83`）与本地 `data_vault` 建立不可变规范快照 `dev-research-ready-v1`（`2022-11-01..2025-03-09`，`859` 周期 = `14` 预热 + `845` 评价，剔除 `2023-03-24` Binance 停机影响周期 `2023-03-25` 后为 `844` 严格有效周期）。
- **封存边界**：`Early_Archive_24m` / `P3`（`2020-11..2022-10`）永久维持 `CUSTODY_ARCHIVED_UNRELEASED`；阶段 A 于 `2026-11-26` 一次性消耗 `Confirm`（`286` 周期）与 `Holdout`（`287` 周期），登记入 `CONSUMED_SPLITS_REGISTRY_v1.json` 永久禁用为新盲测。
- **结论**：17 张知识卡仅 2 张描述性结构复现（`P1` 美欧时段/周末波动差、`P2` 1h 厚尾对称），`INCREMENTAL = 0`，`new_predictive_training = NO_GO`。但 `P1` 发现的周内/周末波动不对称直接启发了后来 `MEBO-MRE-V1` 的 `DOW` 项（贡献 `-1.20 bps` Shapley CRPS 增益）。

### 阶段 III：分布建模硬化与负结果出清（`2026-12-01 – 2026-12-05`）
- **核心验证**：`B-GOAL / B2-X / B-CLOSE` 证明简单 `sigma_14d` 因果去均值 FHS（`MCLR-v1`）大幅击败高斯正态（Put `tw02 SPA p_c=0.006`，ECE `0.0614→0.0244`），而所有复杂 ML/DFL/TabPFN/C1–C7 均未胜出。
- **反证闭环**：`C-GOAL` 证伪 `C3_NO_CRED_FULL`（`+1,433 μBTC` 超额责任）；`D-GOAL` 证伪压力比 `min_s15`（$R^2=0.9422$ 共线）与 `MCLR-v2-RMS`；`AHL` 证伪永续期货合成对冲；`DAA` 证伪 `CA-FHS(γ=2)` 与 47 种混合路由器。
- **留存资产**：`eligible_shadow_record@1.1`（消除幸存者偏差）正式上线；旧版冻结 FHS (`fhs_historical_liability_prior@1.1.0`, `Ext-1478`) 通过 4 年验证保留为不可变基准 `R0`。

### 阶段 IV：规则内最优制度与统一数学资产（`2026-12-06 – 2026-12-07`）
- **MEBO-OPT V1.0–V6.1**：在不改 R16 框架下确立唯一可执行最优解 **`0.240Δ / $2,000` 翼宽**（`Dev-844` `J_cyc -104.02→-35.02 μBTC`，EOOS `+65.69`，30d ES95 `-53.1%`；`Dev-104` 真实带状成交 `-158.60→-120.75`），证伪 `$1.5k/$1.75k`、`round1k` 与 `TP OFF`，直接驱动线上 **`V2.3.0 / V2.3.1`** 制度迁移。
- **MEBO-EXP E1/E2 → MEBO-MRE-V1**：E2 否决机械精算拒单（`Dev-104` 净收益坍缩 `97%`），但筛选出纯 Deribit 1h `log-HAR-RV(1d,7d,28d)+DOW`；`MEBO-MRE-V1` 将其与 14d-purged 因果 FHS 残差池（`N=1,223`）融合为 **`MRE_FHS_HAR_1H_DOW_V1`**，在 `FULL-1223` 上 4/4 年击败旧 FHS `R0`（`ΔRetCRPS -1.41 bps, p=0.0003`；`d0.240 ΔPayoffCRPS -2.30 μBTC, p=0.0105`；双向滞后缩减 `71%–96.5%`），获 **`MATHEMATICAL_ASSET_ACCEPTED_WITH_LIMITS`**。

### 阶段 V：LLM 认知转化工程与诚实定案（`2026-12-06 – 2026-12-08`）
- **Bayesian V2/V3**：静态 FHS 注入被证伪，但产出关键基础设施加固（`max_tokens=32,768`、重模型 `600s` 超时下限、五态原始 SSE 审计）。
- **CCE-R1/R2**：沉淀 `EXP-A01..E01`，确定性渲染辅助（`p0_strict@1.2`：相对时长、无符号跨源差幅、双通道退出说明）上线 `V2.2.8`；`P1 r2`、`deepseek-flash` 与事后正则拆 `C-ID` 被否决。
- **CCE-MRE-V1/V2 → CCE-CAP-V1**：`V2` 证明静态注入 `P/D/R`、`c₀−R`、`HAR−IV` 致 `M2` `0–4` 败于 `E2`；`CAP-V1` 通过确定性金融语义转换彻底清零数学硬错（`0/6`），但实测证伪两阶段工具调用（`C/D` 过早锚定、主理由压缩 `-32.5% ~ -41.8%`、DeepSeek Named `tool_choice` 服务端剥离缺陷），且 MRE 注入（`B/D`）出现 `2/3` 自我审查抹除与 `6/6` 零决策变化，最终诚实定案为 **`RESEARCH_ASSET_ONLY`**（生产保持 `default_v1`）。

---

## 3. 历次重要结论修正与独立勘误总表（绝不静默改写原件）

| 修正编号 | 原先结论 / 报告陈述 | 后续独立核查与修正依据 | 修正后权威事实 |
| :---: | :--- | :--- | :--- |
| **CORR-01** | `MRD-Q v1` 早期草稿记 `2023-03-24` 跨缺口伪跳空为 `45.58 bps`，并曾以全样本峰度近似不变推论无选择偏差。 | `MRD-Q v1.1` `MRD_Q_CLOSEOUT_REPORT.md` Part A1–A3 精确重算与子群审计。 | 精确伪跳空为 **`-55.14 bps` (`-0.00551411`)**；撤回 MCAR 推论；在 `labels.py` 与 `anchor.py` 定点补加零量与缺口掩码。 |
| **CORR-02** | 旧 `UCL v1.0` 报告 M1 NE 触发率仅 `27.73%`（`468/1,688`）。 | `MEBO V2.0` `UCL_PRODUCTION_ALIGNED_REPORT.md` 发现旧口径实为 `0.17–0.18Δ`（`AST-DEPRECATED-01`）。 | 对齐生产 `0.35Δ` 后真实 M1 NE 触发率为 **`50.76%`（`836/1,647`）**，其中归零反转 `50.72%`（`424/836`）。 |
| **CORR-03** | `MEBO V3.0` 早期结论认为 `TP OFF` 可改善收益。 | `MEBO V4.0` 引入 `Dev-104` `365,490` 笔真实带状成交微结构校准（`AST-DEPRECATED-02`）。 | `TP OFF` 被真实成交微结构证伪；`TP85` 保持生产最优。 |
| **CORR-04** | `MEBO V6.1` 报告混写“`30` 周期（`≥29` 零中止 `[95% LCB ≥ 90%]`）”。 | `MEBO_OPT_RESEARCH_ARCHIVE.md §4` 用 `Decimal(prec=50)` 复核 `mebo61_2` 第 1272 行。 | `n=30` 单侧 95% Clopper-Pearson 精确下界：`29/30 = 85.1404%`（不足 90%），**仅 `30/30 = 90.4966%`** 达标（`29` 原系 `29/29 = 90.1855%`）。 |
| **CORR-05** | 早期笔记将 *Risk Premia in the Bitcoin Market* 误归为 Alexander & Imeraj，并误引 `dupire_1994` 及两篇错配 arXiv ID。 | `MEBO-EXP-E2` 全文 OA HTML 核查（`ACADEMIC_ACTUARIAL_RESEARCH_LEDGER.md`）。 | 修正为 **Almeida, Grith, Miftachov & Wang (2024)** (`arXiv:2410.15195`)，并清除全部 3 条错配/未证实引用。 |
| **CORR-06** | `V2.2.8` Round 4 曾试行 `parse_frozen_c_clauses` 事后正则拆分 `P5` 条款 `C1..C4`。 | `CCE_LLM_BUSINESS_EXPERIENCE_ARCHIVE.md §5` 反例证伪（跳号 `C1,C2,C4` 吞并、共同约束被裁切）。 | Round 5 全面回退至 `e890ef4` 整体 `{'C1'}` 保留；随后 `V2.3.1` 正式退役 `P5` 主动持仓复核。 |
| **CORR-07** | `CCE-CAP-V1` 原报告与 `cap_v1_semantics.py:1060` 将周/月权 Call 最大净亏文案一律渲染为“保护腿处精确封顶净亏”。 | 独立代码复核（见 [`INDEPENDENT_CORRECTION_ADDENDUM.md`](04_cognitive_experiments/cce_cap_v1/INDEPENDENT_CORRECTION_ADDENDUM.md)）。 | `call_exact_max_outflow_btc()` 数值计算准确，但周/月权峰值真实发生于 **$S_T^* = K_l/(1-0.0012) > K_l$**（保护腿上方约 `0.12%`），而非 $K_l$ 处；原报告原字节保留，独立勘误并列归档。 |
| **CORR-08** | `CCE-CAP-V1` 交付四称补丁可直接配合示例 `active.*.example.json` 装载 `cap_v1_static_econ` / `cap_v1_static_mre`。 | 独立核查上游 `tools/cognitive/__init__.py:37-40` 动态导入逻辑（见 [`INDEPENDENT_CORRECTION_ADDENDUM.md`](04_cognitive_experiments/cce_cap_v1/INDEPENDENT_CORRECTION_ADDENDUM.md)）。 | 上游 `get_plugin(name)` 按 `tools.cognitive.<name>` 导入，冷启动进程未先导入 `cap_v1_plugins` 时会抛 `KeyError`；未来装载前须补薄转发模块与冷启动单测。 |
