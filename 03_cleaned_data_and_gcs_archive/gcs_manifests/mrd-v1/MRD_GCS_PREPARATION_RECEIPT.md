# MRD v1｜GCS 正式科学研究数据仓准备回执

- 版本：`mrd-v1`（2026-12-01）
- 数据仓状态：**`MRD_DATA_READY_FOR_REVIEW`**（待 GPT-6.2 独立验收；未开启正式发现 F / 确认 V / 生产）
- 科研模板实机状态：**`COLAB_T4_TEMPLATE_VERIFIED_WITH_DEGRADED_OPTIONAL_TOOLS`**（独立于数据准入报告）
- `DISCOVERY_ELIGIBLE`: `false` | `CONFIRMATION_ELIGIBLE`: `false`

## 1. 接管差异与环境核实

| 项目 | 结论 |
|---|---|
| 继承复用 | 本地 `因子工程`（Foundation 59 测试、G4 32 项 advanced 测试及 4 项修复、冻结账本、`raw_readonly` 150 文件）与 Codex Cloud Shell / GCS 3 桶 / Colab CLI 0.8.0（ADC 0600，未读取/复制凭据）。 |
| 缺失历史参考文档 | `d2_deribit.md`、`XXResearch_云端数据与Colab接入_实施任务书.md`、`D1_WORKFLOW_PROPOSAL.md`（用户确认不影响执行，由 `MRD`、`D12` 及官方条款原文覆盖）。 |
| 新增交付 | `outputs/mrd_v1/` 全套清单与报告、`scripts/mrd/` 可复用脚本、`gs://xxproject` 6 年归档、`gs://xxproject-dev-6c995ebf83` 冻结 Dev 快照、`gs://xxproject-runs-6c995ebf83` 合成闭环与 Colab T4 实测证据。 |
| 活动实例与运行任务 | Colab `active=0`，`Usage rate: 0.00/hr`；Cloud Shell `/tmp` 临时目录已清理。 |

## 2. D0–D2 实际数据仓与质量验收

- **D0 许可与分区**：
  - Binance Vision BTCUSDT 1m（`CC BY-NC-SA 4.0`，Terms v1.0 §4.1/§7.1）：个人私有非生产研究与 GCS/Cloud Shell/Colab 处理 **PASS**；商业/生产/再分发 **DENIED**。
  - Deribit 已有资产（交割 2681 行、1h 指数 35064 行、4 日 1m 成交代理 5657 行、TWAP 样本 1436 行）按 Deribit FZE §2.10（个人使用）与 §27.1(i)（禁止未授权自动化采集）仅复用既有资产，**0 次新增 Deribit API 采集**；P1 可选 API（DVOL/永续/funding）按 §27.1(i) 跳过，不阻断 P0。
  - 精确时间边界：`available_ts_utc = open_time_utc + 60s`，`open_time_utc ∈ [T_{d-1}, T_d)` 等价于 `available_ts_utc ∈ (T_{d-1}, T_d]`；Dev `(2022-11-01T08:00Z, 2025-03-09T08:00Z]`（859 周期 = 14 预热 + 845 评价）；Confirm/Holdout 保持 `USED_HISTORICAL_SPENT`；新增 24 月 `2020-11..2022-10` 仅入 Custody，未入 Dev。
- **D1 微验证（`PASS`）**：
  - 预冻结 30 个 Dev 评价周期（W1 ms 期 16 周期、W2 Deribit 1m 重叠 4 周期、W3 us 期 10 周期），0 次 HTTP 请求，0 Confirm/Holdout 行；13 位 ms 与 16 位 us 原始 ZIP `.CHECKSUM` 及 Parquet 一致性全通过；30/30 `08:00` 与 `08:01` 锚点无倒灌；M0 4 日 1m 代理对比 5657 匹配分钟（缺 103 分钟无成交），signed bias `-8.83 bps`，abs error p50/p95/p99 为 `8.025 / 16.905 / 23.537 bps`，4 个边界触界对比 0 误分类；越界/晚到/额外 Parquet 负例全拒绝。
- **D2 6 年归档与冻结 Dev 快照（`PASS`）**：
  - Cloud Shell 批处理补拉 `2020-11..2022-10`（48 HTTP 请求，54,034,012 B），全量 `.CHECKSUM` 实算 SHA-256 一致；本地 150 文件全量 SHA-256 与 48 份 `.CHECKSUM` 复核一致。
  - 72 个月 `[2020-11-01T00:01Z, 2026-11-01T00:00Z)` 总计 `3,153,617` 行、0 重复、0 非法 OHLC/taker 行、10 次缺失分钟事件（均已如实记录于 `DATA_QUALITY_REPORT.json`）；Deribit 交割在 `[2020-11-01, 2026-10-31]` 2191/2191 日历周期无缺日。
  - GCS 实存对象（含 URI 与 generation，详见 `ARCHIVE_MANIFEST.json` / `DEV_MANIFEST.json`）：
    - `gs://xxproject`（Custody）：225 个对象（含 144 份 Binance 原始 ZIP+CHECKSUM、72 份规范 Parquet、1 份 Deribit 原始 JSON、5 份 Deribit Parquet 等），`333,704,760 B`（约 318.2 MiB）；
    - `gs://xxproject-dev-6c995ebf83`（Dev）：`snapshots/dev-mrd-v1/` 6 个对象（`spot_1m_dev.parquet` 1,236,880 行、`index_1h_dev.parquet` 20,616 行、`delivery_dev.parquet` 859 行、`twap_dev.parquet` 836 行、`index_1m_proxy_dev.parquet` 5,657 行、`manifest.json`），root SHA-256 `408ECCE01C1D1D9433232D2B24EE621684C15490BDF2B138D3E441AB1D75F556`；另有 `snapshots/synth-canary-20261201/` 3 个合成对象；
    - `gs://xxproject-runs-6c995ebf83`（Runs）：`runs/synth-canary-20261201/` 17 个证据对象。
    - 三桶总计 `391,010,854 B`（`372.90 MiB`，远低于 10 GiB 上限）。

## 3. D3 合成传输闭环（`PASS`）

- 链路：`gs://xxproject-dev-6c995ebf83/snapshots/synth-canary-20261201/` → Cloud Shell `/tmp/mrd_d3` → Colab T4 `/content/mrd_run/` → 检查点回传 Cloud Shell 再上传恢复 → `gs://xxproject-runs-6c995ebf83/runs/synth-canary-20261201/`。
- 校验：`synth_dev_canary.parquet` SHA-256 `F1284747DF2836BA31AF381B7A82F9588DFF405917964D2145FD10C915E0D638`；检查点往返 SHA-256 `2C2CF73D820FAACDB1E14BD41208728D4DC404FBE6547EDC11931D7E0AAB55AB`；代码包 `mrd_colab_bundle.zip` 仅含白名单科研代码，无凭据/原始行情/旧结果。
- 运行时隔离与负例：`GOOGLE_APPLICATION_CREDENTIALS` 未设置、`~/.config/gcloud` 不存在；在 Colab 运行时内无凭据直连 `https://storage.googleapis.com/xxproject/canary/synth_custody_canary.json` 返回 **`HTTP 403 Forbidden`**。注：此为程序性运行时隔离验证，不宣称已完成独立 IAM 研究账号或开放联网下的硬盲测隔离。

## 4. 并行 C 线：Colab T4 科研模板实机验证与继承能力

- **继承版本**：`advanced_research`（G4 32 测试）+ Foundation（59 测试）。
- **Colab 实机环境**（Linux 6.6.159+ / Python 3.13.16 / Tesla T4 / PyTorch `2.14.1+cu130` / polars `1.35.2` / pysubgroup `2.0.0` / gplearn `0.4.2` / pyoperon）：
  - **G4 四项回归**：`pytest advanced_research/tests -v` 在真实 Colab Linux 上 **32 passed in 14.66s**。
  - **内容寻址任务与恢复**：`colab/run_advanced_smoke.py --suite s1,s3,s6` 洁净目录运行及 `--resume` 复跑校验 `task_id` 与 `checkpoint` SHA-256 完全一致。
  - **Torch CUDA 模板负载**：`colab/run_torch_template.py` 在 `cuda`（Tesla T4）完成，`wall_s=0.642s`，`peak_vram_mb=17.2 MB`，`loss=1.8123`。
  - **Linux 符号回归实测**：`pyoperon` 在 Colab Linux 上实跑 S3 `SymbolicRegressor` 成功（`wall_s=0.048s`，`r2_test=0.4602`）。
- **剩余能力缺口（诚实保留，不冒称认证）**：
  - `pysr`（需 Julia 环境）与 `quantile_forest` 本轮 Colab 镜像未安装未实测，仅标记为未验证工具；
  - S5 HAC 精确边界在 2000 seeds 单 DGP 上仍偏激进（lag1 11.45% vs 名义 5%），未认证；S4 置换零模型仅输出诊断性 `rank_tail`（`inference_allowed=false`）；
  - 高成本 ADEMP 校准与正式全量研究搜索尚未开启。

## 5. 预算与资源消耗回执

- **数据采购**：`USD 0`。
- **Cloud 费用**：三桶存储合计 `372.90 MiB`、24 个月外部下载 `51.53 MiB`，位于既有 £2 预算授权内（GCP 计费控制台实时延迟下以操作量控限）。
- **Colab CU**：本次 T4 会话 `mrd-d3-20261201` 墙钟 `112 秒`（按此前实测 T4 速率 `1.24 CU/h` 估算约 `0.039 CU`；叠加 Codex 此前 84 秒估算 `0.029 CU`，累计估算约 `0.068 CU`，远低于 10 CU / 30 分钟上限）；CLI 余额显示 `1049.18 CU`，停止后确认 `Usage rate: 0.00/hr`、`Active assignments: 0`。

## 6. 交付文件清单（`outputs/mrd_v1/`）

1. `MRD_GCS_PREPARATION_RECEIPT.md`（本回执）
2. `DATA_SOURCE_REGISTER.json`
3. `CANONICAL_DATA_CONTRACT.md`
4. `DATA_QUALITY_REPORT.json`
5. `ARCHIVE_MANIFEST.json`
6. `DEV_MANIFEST.json`
7. `RESEARCH_DATA_MATRIX.json`
8. `partition_manifest.json`
9. 执行脚本：`scripts/mrd/mrd_custodian_micro.py`、`scripts/mrd/mrd_sync_existing_and_dev.py`、`scripts/mrd/mrd_cloud_etl.py`、`scripts/mrd/mrd_build_d3_bundle.py`、`scripts/mrd/mrd_colab_canary_job.py`、`scripts/mrd/mrd_finalize_manifests.py`
10. Colab 实测与 D3 证据：`outputs/mrd_v1/d3_canary_evidence/`（同步存 `gs://xxproject-runs-6c995ebf83/runs/synth-canary-20261201/`）
