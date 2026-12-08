# `GAPS_AND_RESTRICTIONS.md` — 缺失资产、封存红线、权限限制与未独立复验项

本文件严格遵循“不以摘要冒充原件、不隐瞒缺失、不越界解封”的档案纪律，逐项列出全部缺失、受限、仅可外部恢复及存在已知勘误的项目。

---

## 1. 明确查无实物的线索（已穷尽检索位置）

| 线索名称 | 检索结果 | 已穷尽检索的全部位置 | 可恢复线索与说明 |
| :--- | :---: | :--- | :--- |
| **`ESF`**、`GFRI` | **零命中（`0` 处）** | 1. 本地全盘研究树：`C:\Users\Xu\Documents\`（`因子工程`、`xxproject-r3.0`、`xxproject-v2`、`xxproject-v2-v228`、`kpf`、`gexmonitorapi`）与 `C:\Users\Xu\.gemini\antigravity\scratch\xxproject-*` 全量词边界正则 `\b(ESF\|GFRI)\b` 扫描；<br>2. 桌面笔记 `xxproject项目认知更新.txt`；<br>3. GitHub `x18055868223-png` 名下全部 7 个仓库代码搜索（`gh api search/code` 返回 `total_count=0`）及 `xxproject-v2` 全历史 `git log --all --grep`。 | 当前本地与远端仓库均无任何名为 `ESF` 或 `GFRI` 的因子文档或代码；实际存在的早期因子为 `KPF-F`、`SLRP`、`Neutral Loop 10 因子`（`TMV-F`/`M-DIE`/`NeutralRepair`/`EDB`/`SRD`/`GGR`/`MPF` 等）、`VRP 门`与 `SpaceGate`。若 `ESF`/`GFRI` 曾存在于未归档的外部聊天或已删除临时目录，当前无本地可恢复副本。 |

---

## 2. 严格封存与隔离红线（只登记元数据，绝不解封入库）

| 封存对象 | 封存状态 | 受控存放位置 | 访问边界与治理约束 |
| :--- | :---: | :--- | :--- |
| **`P3 / Early_Archive_24m` (`2020-11-01..2022-10-31`)** | `CUSTODY_ARCHIVED_UNRELEASED` | `gs://xxproject/canonical/mrd-v1/binance_spot_1m/` & `raw/binance_vision_spot_1m/`（精确 generation 见 `03_cleaned_data_and_gcs_archive/GCS_FULL_CATALOG.json`） | `0` 行释放入 Dev/Confirm；本轮未下载、未解封、未打包进 Release。受人类事后知识限制，不可冒充盲测 Confirm。 |
| **`REAL_20261121` 事后交割结果** | `STRICTLY_SEALED_ZERO_READ` | 生产/案卷隔离区（不在本仓库中） | 跨 `CCE-R1/R2`、`CCE-MRE-V1` 与 `MEBO` 全程维持零读取；本轮严守未接触。 |
| **Stage A `Confirm` (`2025-03-23..2026-01-03`, `286` 周期) & `Holdout` (`2026-01-17..2026-10-31`, `287` 周期)** | `USED_HISTORICAL_SPENT`（已于 `2026-11-26` 消耗） | `gs://xxproject/canonical/mrd-v1/` + 本地 `data_vault/raw_readonly/`（隔离登记见 `CONSUMED_SPLITS_REGISTRY_v1.json`） | 永久丧失盲测资格，严禁重新标称为盲态 OOS；未来合法盲测起点必须 `>= 2026-11-14T08:00:00Z`（优先使用 `xx-eu` 冻结后自然实盘周期）。 |
| **`LIVE024_20261208` (`hand_cede74e3b425aa59bf8459ae`)** | `CROSS_ROUND_REUSED` | `04_cognitive_experiments/cce_cap_v1/offline_replay/LIVE024_20261208/` | 已跨 `CCE-MRE-V2`（6 调）与 `CCE-CAP-V1`（10 POSTs）反复使用，且实验期间保持事后结算未读；后续严禁再作为“全新未知牌局”统计独立样本量。 |

---

## 3. 体积与授权限制（外置大文件、第三方数据及版权）

1. **Binance Vision 与 Deribit 数据授权边界**：`dev-research-ready-v1` 受 Binance Vision `CC BY-NC-SA 4.0` 与 Deribit `§2.10` 约束，**仅限个人非生产科研留存，严禁公开再分发**（本仓库严格设为 GitHub **Private**）。
2. **`kpf` 原始 90d `aggTrades` 临时缓存（`~20.9 GB`）**：位于原本地 `C:\Users\Xu\Documents\kpf\kpf_workspace*`。因 `KPF-F` 已被三重证伪且原始 Binance 逐笔成交可按日期从公开源重建，本归档保留其设计文档、证伪报告（`KPF_INVALIDITY_REPORT.md`）与 `SLRP` 分析，不将 20 GB 原始缓存塞入 Git。
3. **GCS 大对象分层保存策略**：
   - `gs://xxproject-dev-6c995ebf83/snapshots/dev-research-ready-v1/`（`61.83 MB`）已逐字节校验并完整打包为私有 Release `archive-v1.0` 附件 `GCS_DEV_RESEARCH_READY_V1_202211_202503.tar.gz`；其中 6 个小核心文件同时直接入 Git 供离线脚本秒级重算。
   - `gs://xxproject/raw/binance_vision_spot_1m/`（`148.8 MB`）与 `canonical/mrd-v1/binance_spot_1m/`（`169.2 MB`）包含 `P3` 与已消费 `Confirm/Holdout` 月度文件，因此维持在受控 GCS 桶中，并在 `GCS_FULL_CATALOG.json` 中逐对象登记 generation、MD5 与边界，不盲目外搬。
4. **学术论文全文版权**：仅归档项目自研的文献调研账本、经核验的 DOI/arXiv 链接、公式核查与阅读笔记（`05_academic_and_tech_surveys/`），不违反出版商版权上传受限付费 PDF 全文。
5. **脱敏与隐私核验**：打包前对全部 43 个历史 ZIP 内层与全部入库文件执行全量正则扫描（API Key、GitHub Token、私钥、Bearer Token、GCS 签名 URL、AWS Key、个人邮箱），确认 **`0` 条真实密钥或隐私泄露**（唯一正则命中系 `C_GOAL_ACCEPTANCE_BUNDLE.zip/tests/test_cgoal_c0.py` 中的测试假串 `AIzaSyDummySecretTokenFo`）。因此全部原始验收 ZIP 均以**零改写原字节**保留。

---

## 4. 仅恢复报告 / 未独立重算项 & 独立勘误声明

1. **可从本仓库直接独立重算**：
   - 冻结 `MRE 1.0.0` 与旧 `FHS v1.2` 的三层 SHA-256、样本推理输出与恒等式；
   - `MEBO-MRE-V1` `FULL-1223` / `OOF-590` 对比旧 `FHS R0` 的 `ΔReturn CRPS` 与 `d0.240 ΔPayoff CRPS`；
   - `dev-research-ready-v1` 的 `859/844` 周期严格有效性与 `2023-03-25` 停机隔离；
   - `CCE-CAP-V1` 两板六臂离线对账（`hand_id`、版本、盲审密钥、归约终判、12 POST 账本与余额回执）。
2. **仅恢复原始报告与验收包（本轮未重跑上游训练/付费 LLM）**：
   - 历史付费 LLM 原始调用（`C-GOAL` Gemini `$38.18`、`Bayesian V2/V3` 37 调、`CCE-R1/R2` 12 调、`CCE-MRE-V1/V2` 24 调、`CCE-CAP-V1` 12 POSTs）：严禁重复付费调用，故以原始验收 ZIP + 归档终判与推理链原件方式保存。
   - `MEBO V1–V6.1` 全量 `Dev-104` `365,490` 笔期权带状成交回放及 `Stage A` `Confirm/Holdout` 一次性启封结果：前者以原验收 ZIP 归档保留，后者受 `PartitionAlreadyUnsealedError` 门禁永久禁止重跑。
3. **CCE-CAP-V1 两项独立代码复核缺陷**：详见 [`04_cognitive_experiments/cce_cap_v1/INDEPENDENT_CORRECTION_ADDENDUM.md`](04_cognitive_experiments/cce_cap_v1/INDEPENDENT_CORRECTION_ADDENDUM.md)（周权 Call 最大净亏发生位置渲染文字偏差、生产冷启动 `get_plugin` 发现缺口），均已与原报告并列保留，绝不静默篡改原件。
