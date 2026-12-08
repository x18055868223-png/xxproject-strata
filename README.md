# `xxproject-strata` — `xxproject` 因子工程与量化认知全历史归档

> **定位**：本私有仓库是 `xxproject`（Deribit BTC 末日轮条件承保与 AI 牌手系统）自最早一轮因子探索（`2026-05`）截至 **`2026-12-08`** 的全历史权威科研地层归档。生产代码仓库（`x18055868223-png/xxproject-v2`，现行线上 **`V2.3.1`**）保持只读隔离；本仓库**零生产切流权限、零敏感密钥、零解封保留样本**。

---

## 一、给半年后新 Agent 的四个核心答案

### 1. 我们研究过什么？（15 个完整科研地层）
从早期的方向性信号与微结构因子，逐步收敛为严谨的统计验证、规则内金融数学优化与 LLM 认知转化工程：
1. **早期信号与微结构因子（`2026-05 – 2026-10`）**：中性回路 10 因子栈（`r3.0`）、`KPF-F` 成交量接受台阶、`SLRP` 波动外扩、`VRP` 建仓前定价门、`SpaceGate` 硬阻断与规则书固定打分。
2. **数据基建与阶段 A 开放式发现（`2026-11 – 2026-12-01`）**：`MRD-v1 / MRD-Q v1.1 / MRD-T / A0–A3 / G4`，构建纯因果 `dev-research-ready-v1`（`859` 周期、`844` 严格有效）、17 张知识卡与一次性的 `Confirm/Holdout` 启封封账。
3. **风险分布建模与决策框架（`2026-12-01 – 2026-12-05`）**：`B-GOAL / B2-X / B-CLOSE / C-GOAL / D-GOAL / OFR / UCL / AHL / DAA / FHS Hardening v1.1–v1.2`，确立精确逆向 BTC 赔付公式、非前瞻 `ARD`、全量无偏影子记录 `eligible_shadow_record@1.1`，并冻结零均值 `14d-RV` 因果 `FHS` 先验（`Ext-1478`）。
4. **规则内金融数学优化与统一数学资产（`2026-12-06 – 2026-12-07`）**：`MEBO-OPT V1.0–V6.1`（确立并推动生产迁移至 `0.240Δ / $2,000` 翼宽）、`MEBO-EXP E1/E2`（32 篇验证文献、否决机械精算拒单）、`MEBO-MRE-V1`（冻结并数学验收 `MRE_FHS_HAR_1H_DOW_V1` / `mre_fhs_har_1h_dow@1.0.0`）。
5. **LLM 认知转化工程（`2026-12-06 – 2026-12-08`）**：`Bayesian Player V2/V3`、`CCE-R1/R2`（`EXP-A01..E01` 与 `p0_strict@1.2`）、`CCE-MRE-V1/V2`、`CCE-CAP-V1`（确定性金融语义转换、两阶段 `/responses` 协议实测与证伪、`EXP-CAP-V1-01..06`）。

完整因果沿革与历次勘误见 [`RESEARCH_LINEAGE.md`](RESEARCH_LINEAGE.md)。

### 2. 哪些资产可以直接复用？（最有价值的五大核心资产）

| 资产名称 | 证据强度 | 数学 / 认知 / 工程 / 生产四维状态 | 仓内权威入口 |
| :--- | :---: | :--- | :--- |
| **1. `MRE_FHS_HAR_1H_DOW_V1` (`mre_fhs_har_1h_dow@1.0.0`)** | **强（4/4 年全胜，FULL-1223 `ΔCRPS -1.41 bps, p=0.0003`）** | 数学：`ACCEPTED_WITH_LIMITS`；认知：`HOLD`；工程：独立核心可用（`395 µs`）；生产：**未入 Prompt**（离线/工作台资产） | [`02_math_and_contract_economics/frozen_mre_v1_0_0/`](02_math_and_contract_economics/frozen_mre_v1_0_0/) |
| **2. `MEBO-OPT` `0.240Δ / $2,000` 规则内最优制度** | **强（`Dev-844` `ΔJ=+69.00 μBTC`, EOOS `-63.2%` 损耗, 30d ES95 `-53.1%`）** | 数学：受限于 30 周期前瞻验证；生产：**已于 `V2.3.0/V2.3.1` (`daily_r16@8`) 线上运行** | [`02_math_and_contract_economics/mebo_opt_v1_to_v6_1/`](02_math_and_contract_economics/mebo_opt_v1_to_v6_1/) |
| **3. 纯净因果数据集 `dev-research-ready-v1` + MRE 验证账本 + GCS 完整目录** | **极高（`8/8` GCS 逐字节/MD5 核验，零前视/零 P3 污染）** | 数据：`FROZEN_DEV_ELIGIBLE`（`859` 周期、`844` 严格有效、`1,223` 逐周期 MRE 验证行） | [`03_cleaned_data_and_gcs_archive/`](03_cleaned_data_and_gcs_archive/) + Release `archive-v1.0` |
| **4. 确定性合同经济转换与 `CCE` LLM 经验手册（`EXP-A01..E01` + `EXP-CAP-V1-01..06`）** | **高（`p0_strict@1.2` 已上线；`cap_v1_semantics` 实测 `0/6` 数学硬错）** | 数学/经济：精确验证（附独立勘误）；认知：`RESEARCH_ASSET_ONLY`；生产：`p0_strict@1.2/1.3` 已上线，`cap_v1` **未启用** | [`04_cognitive_experiments/cce_cap_v1/`](04_cognitive_experiments/cce_cap_v1/) & [`04_cognitive_experiments/cce_r1_r2/LLM_BUSINESS_EXPERIENCE_PLAYBOOK.md`](04_cognitive_experiments/cce_r1_r2/LLM_BUSINESS_EXPERIENCE_PLAYBOOK.md) |
| **5. 52+ 篇经核验学术文献库与 18 项止损负结果总账** | **高（零编造 DOI；每条负结果均连结具体失败牌局/检验）** | 科研基座：永久防重复投入 | [`05_academic_and_tech_surveys/`](05_academic_and_tech_surveys/) & [`06_negative_results_registry/NEGATIVE_RESULTS_MASTER.md`](06_negative_results_registry/NEGATIVE_RESULTS_MASTER.md) |

### 3. 哪些方向为什么停了？
所有已停方向、证伪检验与失败牌局集中在 [`06_negative_results_registry/NEGATIVE_RESULTS_MASTER.md`](06_negative_results_registry/NEGATIVE_RESULTS_MASTER.md)（18 项）。最核心的五大止损结论：
- **微结构/重型 ML/固定打分全部停用**：`KPF-F`、`SLRP`、`SpaceGate` 硬阻断、固定打分、`TabPFN v2 / DFL / C1–C7`、`AHL` 期货对冲、`DAA` 混合路由器均未打赢简单 `sigma_14d` 因果 FHS 或损害实盘尾部风险。
- **机械精算拒单（`MEBO-EXP E2`）停用**：`Dev-104` 真实带状成交下净收益坍缩 `97%`（`+32.2 → +0.9 μBTC`）。
- **静态抽象统计注入（`CCE-MRE-V2 M2`）与两阶段工具调用（`CCE-CAP-V1 C/D`）停用**：`M2` `0–4` 败于 `E2`；`C/D` 诱发 Stage-1 过早锚定、主理由压缩 `-32.5% ~ -41.8%` 且踩出 DeepSeek Named `tool_choice` 服务端剥离缺陷。
- **MRE 进牌手 Prompt（`Arm B`）暂缓**：`6/6` 零决策变化且 `2/3` MRE 运行自我审查抹除数值，同时在 `A0 + 0.24Δ + M1` 下剩余大亏高度集中在零预警外源突发冲击，历史波动率模型边际天花板极窄。

### 4. 怎样从数据和代码复现关键结论？
克隆本仓库（标签 `archive-v1.0`）后，执行两条零付费离线复验脚本即可在 2 秒内验证冻结数学核心、历史对照指标与 CCE 同牌面对照（详细步骤与 Release/GCS 恢复命令见 [`REPRODUCE.md`](REPRODUCE.md)）：
```bash
python verification/verify_mre_and_history.py
python verification/verify_cce_offline_replay.py
```

---

## 二、仓库导航入口

- [`ASSET_REGISTER.md`](ASSET_REGISTER.md) / [`ASSET_REGISTER.json`](ASSET_REGISTER.json) — 人类与机器双格式全量资产总账（含去重 SHA-256、因果区间与四维验收裁决）。
- [`RESEARCH_LINEAGE.md`](RESEARCH_LINEAGE.md) — 从清洗数据到最终裁决的完整科研演化链与历次独立修正记录。
- [`REPRODUCE.md`](REPRODUCE.md) — 最短可运行复现路径、数值容差、Release 附件及 GCS 大对象恢复指南。
- [`MANIFEST_SHA256.json`](MANIFEST_SHA256.json) / [`MANIFEST_SHA256.txt`](MANIFEST_SHA256.txt) — 覆盖仓内全部文件、Release 附件及 GCS 三桶 `1,016` 个对象的权威指纹清单。
- [`GAPS_AND_RESTRICTIONS.md`](GAPS_AND_RESTRICTIONS.md) — 缺失项（`ESF`/`GFRI` 查证记录）、封存红线（`P3`、`REAL_20261121`、已消费 `Confirm/Holdout`）、外部授权限制与独立勘误。
- [`04_cognitive_experiments/cce_cap_v1/INDEPENDENT_CORRECTION_ADDENDUM.md`](04_cognitive_experiments/cce_cap_v1/INDEPENDENT_CORRECTION_ADDENDUM.md) — CCE-CAP-V1 两项独立代码复核勘误（不改写原报告）。
- [`04_cognitive_experiments/CROSS_ROUND_HAND_REGISTRY.json`](04_cognitive_experiments/CROSS_ROUND_HAND_REGISTRY.json) — 跨轮复用牌局索引（明确标注 `LIVE024_20261208` 跨 `CCE-MRE-V2` 与 `CCE-CAP-V1` 复用）。
