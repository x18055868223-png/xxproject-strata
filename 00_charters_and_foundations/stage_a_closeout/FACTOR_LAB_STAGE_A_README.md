# 因子工程研究包（Stage A 已结项）

- **任务书权威来源**：[xxproject_v1_0.md](file:///C:/Users/Xu/Documents/%E5%9B%A0%E5%AD%90%E5%B7%A5%E7%A8%8B/xxproject_v1_0.md)（SHA-256: `D198E0E8FCD0C01D5284377AAE88B760D03572E105A3A993994BA34952FE851D`）
- **阶段 A 总状态**：**CLOSED_OUT（A0 → A1 → A2 → A3 全部依规完成）**
- **未来训练准入裁决**：`new_predictive_training = NO_GO`｜`stage_b = NO_GO_DEFERRED`（`ARCHIVE_KNOWLEDGE_ONLY_DO_NOT_MODIFY_P5_OR_PRODUCTION`，生产系统零改动）

---

## 1. 核心交付与报告入口

- **未来训练前就绪审计报告**：[TRAINING_READINESS_AUDIT_REPORT.md](file:///C:/Users/Xu/Documents/%E5%9B%A0%E5%AD%90%E5%B7%A5%E7%A8%8B/outputs/TRAINING_READINESS_AUDIT_REPORT.md)（结构化 JSON：[training_readiness_audit_v1.json](file:///C:/Users/Xu/Documents/%E5%9B%A0%E5%AD%90%E5%B7%A5%E7%A8%8B/outputs/training_readiness_audit_v1.json)）
- **未来 v2 训练准入预冻结模板**：[training_readiness_v2_template.yaml](file:///C:/Users/Xu/Documents/%E5%9B%A0%E5%AD%90%E5%B7%A5%E7%A8%8B/configs/training_readiness_v2_template.yaml)
- **既用盲测隔离登记（`Confirm/Holdout` 永久禁用）**：[CONSUMED_SPLITS_REGISTRY_v1.json](file:///C:/Users/Xu/Documents/%E5%9B%A0%E5%AD%90%E5%B7%A5%E7%A8%8B/manifests/CONSUMED_SPLITS_REGISTRY_v1.json)
- **A3 一次性确认与 Holdout 终测报告**：[A3_CONFIRMATORY_REPORT.md](file:///C:/Users/Xu/Documents/%E5%9B%A0%E5%AD%90%E5%B7%A5%E7%A8%8B/outputs/A3_CONFIRMATORY_REPORT.md)
- **阶段 A 结项与阶段 B 建议报告**：[STAGE_A_CLOSEOUT_REPORT.md](file:///C:/Users/Xu/Documents/%E5%9B%A0%E5%AD%90%E5%B7%A5%E7%A8%8B/outputs/STAGE_A_CLOSEOUT_REPORT.md)
- **阶段 A 结构化成果库（17 张知识卡）**：[STAGE_A_KNOWLEDGE_REPO_v1.json](file:///C:/Users/Xu/Documents/%E5%9B%A0%E5%AD%90%E5%B7%A5%E7%A8%8B/outputs/STAGE_A_KNOWLEDGE_REPO_v1.json)
- **阶段清单与验收记录**：[03_launch_checklist.md](file:///C:/Users/Xu/Documents/%E5%9B%A0%E5%AD%90%E5%B7%A5%E7%A8%8B/docs/03_launch_checklist.md)

---

## 2. 冻结清单与一次性启封台账

- **原始快照清单**：[RAW_MANIFEST_v1.json](file:///C:/Users/Xu/Documents/%E5%9B%A0%E5%AD%90%E5%B7%A5%E7%A8%8B/manifests/RAW_MANIFEST_v1.json)（`snapshot_root_sha256`: `F057270037AB741DCA6DB05A342E91CD85AC87CE3A3AD85ACDF056FC9AF27CB7`）
- **交割周期分区清单**：[SPLIT_MANIFEST_v1.json](file:///C:/Users/Xu/Documents/%E5%9B%A0%E5%AD%90%E5%B7%A5%E7%A8%8B/manifests/SPLIT_MANIFEST_v1.json)（SHA-256: `D53065B2008B7AF64F48EA35E6A03566AEA974635147A0542C20DDA56B0B6A19`）
- **下载字节账本**：[DOWNLOAD_BYTE_LEDGER.json](file:///C:/Users/Xu/Documents/%E5%9B%A0%E5%AD%90%E5%B7%A5%E7%A8%8B/manifests/DOWNLOAD_BYTE_LEDGER.json)（累计 `395,941,218` 字节 / 上限 `1,000,000,000` 字节）
- **A1 冻结协议**：[a1_protocol_v1.yaml](file:///C:/Users/Xu/Documents/%E5%9B%A0%E5%AD%90%E5%B7%A5%E7%A8%8B/configs/a1_protocol_v1.yaml)（SHA-256: `CD7CB45DB7927160FF3BBB99F96B84B57D672982272846AB9A31D72328CEF947`）
- **A2 准入候选清单**：[A2_EXPLORATORY_CANDIDATES_FOR_A3.json](file:///C:/Users/Xu/Documents/%E5%9B%A0%E5%AD%90%E5%B7%A5%E7%A8%8B/outputs/A2_EXPLORATORY_CANDIDATES_FOR_A3.json)（SHA-256: `E02B3AD4DE56333A9B1E383D19FF68AEAAEB5A3EC8CA3542B5CDE7841BB1667B`）
- **A3 一次性启封锁账本**：[A3_UNSEAL_LEDGER.json](file:///C:/Users/Xu/Documents/%E5%9B%A0%E5%AD%90%E5%B7%A5%E7%A8%8B/manifests/A3_UNSEAL_LEDGER.json)
  - `Confirm`：`consumed: true`（`2026-11-26T15:08:40.150577+00:00`，`eval_rows = 411,840`）
  - `Holdout`：`consumed: true`（`2026-11-26T15:10:32.816778+00:00`，`eval_rows = 413,280`）
- **A3 执行代码哈希（`code_sha256`）**：`7460575CDF658E2CC2DE8895B92DD6DBC9CBDD45E450154C59CE2FCDDBA4B690`

> **门控红线**：`Confirm` 与 `Holdout` 均已永久消耗唯一一次启封资格；严禁重跑 `run-a3-confirm` 或 `run-a3-holdout`（门控器会拒绝并抛出 `PartitionAlreadyUnsealedError`）。

---

## 3. A3 实证与三维分级摘要

| Finding_ID | Confirm 裁决 | Holdout 裁决 | Reliability | Knowledge_Class | Increment_Status |
|---|---|---|---|---|---|
| `A2_F2_P1_DST_SESSION_VOL_v1` | `VALIDATED` | `REPLICATED` | `REPLICATED` | `DESCRIPTIVE_STRUCTURE` | `NOT_EVALUATED` |
| `A2_F1_P2_RETURN_TAIL_SYMMETRY_v1` | `VALIDATED` | `REPLICATED` | `REPLICATED` | `DESCRIPTIVE_STRUCTURE` | `NOT_EVALUATED` |
| `A2_F3_P3_SHOCK_MEAN_REVERSION_v1` | 未准入 | 保持封存 | `INCONCLUSIVE` | `PRIOR_PROPOSITION_FALSIFICATION` | `NOT_EVALUATED` |
| `P4–P6` & `F_DM`（13 项探索发现） | 未准入 | 保持封存 | `EXPLORATORY` | `CONDITIONAL_PREDICTIVE` | `REDUNDANT_WITH_BASELINE` |
| 类别 4（全跨度 1m Deribit Index） | 外部缺口挂起 | 保持挂起 | `INCONCLUSIVE` | `CONDITIONAL_PREDICTIVE` | `UNIDENTIFIABLE` |

---

## 4. 只读与回归验证命令（不触碰 Confirm/Holdout）

```powershell
uv run --no-sync ruff check src tests
uv run --no-sync pytest -v
uv run --no-sync factor-lab env-check
uv run --no-sync factor-lab training-readiness-audit
```
