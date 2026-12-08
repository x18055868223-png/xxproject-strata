# `REPRODUCE.md` — 最短可运行复现路径与大对象恢复指南

本文件面向从远端空目录克隆 `xxproject-strata`（标签 `archive-v1.0`）的新 Agent，提供**零付费 API 调用、零原工作区依赖**的完整复现与恢复步骤。

---

## 1. 环境与最小依赖

- **Python**：`3.11+`（实测 `3.12`）
- **最小依赖包**（仅用于离线数学核验与 Parquet 读取）：
  ```bash
  pip install numpy pandas pyarrow
  ```
- **可选工具**（仅用于拉取 GitHub Release 附件或直接核验 GCS 远端）：`gh`（GitHub CLI）、`gcloud`（Google Cloud SDK）。

---

## 2. 最短离线复现路径（克隆后直接运行，约 2 秒）

### 2.1 验证冻结数学核心（MRE 1.0.0 & 旧 FHS v1.2）+ 独立重算历史对照指标
```bash
python verification/verify_mre_and_history.py
```
**预期输出与数值容差**：
1. **`[PASS 1/3]`**：逐字节核验 `mre_har_fhs_core.py`（`f446e2ff...`）、`frozen_mre_har1h_config.json`（`981f1099...`）、`frozen_mre_har1h_pool_ext1223.json`（文件 `f637e466...`；float64 小端二进制数组 **`34AF34376A00E9D83EF6D98BF848C1FEE8E1FBA101B02969E087564DD0A0FE7B`**）以及旧 `fhs_prior_core.py`（`70adf583...`）和 `ext1478`/`dev844` 残差池数组指纹（容差：`0`，必须精确相等）。
2. **`[PASS 2/3]`**：在真实 `0.240Δ` 冻结样本（`LIVE024_20261208`，`2026-12-07T16:00:00Z → 2026-12-08T08:00:00Z`）上运行 `evaluate_mre()`，输出：
   - `quality_status = VALID`，`blocks_player_decision = False`
   - `har_scale_16h_ann = 0.7770`
   - `Put(P = 18.32%, R = 384.4 uBTC)`、`Call(P = 15.13%, R = 257.2 uBTC)`
   - 精确恒等校验 `|R - P*D| <= 1e-15`（实际 `< 1e-18`）。
3. **`[PASS 3/3]`**：直接从仓内已清洗 Parquet 独立重算两项关键历史结论：
   - 从 `mre_per_cycle_validation_ledger_ext1223.parquet`（`d240_ext_recon`，`2,446` 配对行）重算新 MRE (`E_hardow1h_fhs`) 对比旧 FHS (`R0_fhs_rv14_1h`)：**`ΔReturn CRPS = -1.4142 bps`**（报告值 `-1.41 bps`，容差 `±0.01 bps`）、**`d0.240 ΔPayoff CRPS = -2.2969 uBTC`**（报告值 `-2.30 uBTC`，容差 `±0.01 uBTC`）。
   - 从 `dev_research_ready_v1_core/` 重算 Dev 周期数与 `2023-03-25` 停机隔离：**`total_cycles = 859`、`strict_eval_cycles = 844`、`index_1h_rows = 20,616`**（容差：`0`）。

### 2.2 离线恢复 CCE 同牌面多臂对照（零付费调用）
```bash
python verification/verify_cce_offline_replay.py
```
**预期输出**：
- 核验 `LIVE024_20261208`（`hand_cede74e3b425aa59bf8459ae`）四臂 `A/B/C/D` 与 `REAL_20261120`（`hand_89df3d02846e56192937f6df`）两臂 `A/B` 的 `hand_id`、渲染包哈希（确认 `C` 与 `D` 共享同一洁净 `default_v1` 牌面哈希 `c2688c8e1a1a...`）、插件版本、归约终判（`6/6 Accept/call`，`depends_on_ard = False`、`LIVE024 B` 为 `entry_not_returned` 其余为 `new_entry`、`REAL_20261120 A/B` 均为 `entry_not_returned`）、盲审密封密钥完整性及付费账本（`PRE_DEBIT = 12/12`、`POST_COMMIT = 10`、实扣 `52.01 → 50.03 = 1.98 CNY`）。

---

## 3. 从 GitHub Release `archive-v1.0` 恢复全部原验收 ZIP 与完整 Dev 分钟级数据集

Git 仓库内已直接放置全部可浏览文档、代码、配置与小体积清洗 Parquet（`<4 MB`）。大体积清洗数据（`spot_1m_dev.parquet` `56.5 MB` + `DATA_QUALITY_FLAGS.parquet` `7.58 MB`）及全部 30+ 份原始验收 ZIP 原件作为私有 Release **`archive-v1.0`** 附件保存：

```bash
# 下载全部 Release 附件（或指定单个附件）
gh release download archive-v1.0 --repo x18055868223-png/xxproject-strata --dir ./release_downloads

# 例如：恢复完整 dev-research-ready-v1（含 1m 现货与全量质量标记）并核对 SHA-256
gh release download archive-v1.0 --repo x18055868223-png/xxproject-strata -p "GCS_DEV_RESEARCH_READY_V1_202211_202503.tar.gz"
tar -xzf GCS_DEV_RESEARCH_READY_V1_202211_202503.tar.gz
```
所有 Release 附件的精确字节数与 SHA-256 均记录于根目录 [`MANIFEST_SHA256.json`](MANIFEST_SHA256.json) 与 [`MANIFEST_SHA256.txt`](MANIFEST_SHA256.txt)。

---

## 4. 从受控 GCS 桶直接恢复（带精确 generation）

全部 3 个受控 GCS 桶（`gs://xxproject`、`gs://xxproject-dev-6c995ebf83`、`gs://xxproject-runs-6c995ebf83`，共 `1,016` 个对象）的精确 URI、generation、字节数、MD5 与访问边界已完整登记在 [`03_cleaned_data_and_gcs_archive/GCS_FULL_CATALOG.json`](03_cleaned_data_and_gcs_archive/GCS_FULL_CATALOG.json)。

示例（恢复已验证的 `dev-research-ready-v1` 精确 generation）：
```bash
gcloud storage cp gs://xxproject-dev-6c995ebf83/snapshots/dev-research-ready-v1/spot_1m_dev.parquet#1796122014938157 .
gcloud storage cp gs://xxproject-dev-6c995ebf83/snapshots/dev-research-ready-v1/DATA_QUALITY_FLAGS.parquet#1796118637062973 .
```
> **严禁越界**：`gs://xxproject` 中属于 `2020-11..2022-10`（`P3` 封存库）的对象在 `GCS_FULL_CATALOG.json` 中标为 `SEALED_P3_CUSTODY_ONLY_DO_NOT_UNSEAL`，未经正式科研治理授权严禁下载解封。
