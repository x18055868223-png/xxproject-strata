# 因子工程未来真实训练前就绪审计报告

> **权威任务书**：[xxproject_v1_0.md](file:///C:/Users/Xu/Documents/%E5%9B%A0%E5%AD%90%E5%B7%A5%E7%A8%8B/xxproject_v1_0.md)（SHA-256: `D198E0E8FCD0C01D5284377AAE88B760D03572E105A3A993994BA34952FE851D`）  
> **生成时间（UTC）**：`2026-11-26T16:46:57.093447+00:00`  
> **边界执行声明**：零 Confirm/Holdout 读取、零额外下载（维持 `395,941,218` B / `1,000,000,000` B 上限）、零付费算力、零正式训练、零 P5/生产接触。

---

## 1. 三项独立准入裁决（不混淆阶段与目标）

| 裁决对象 | 正式裁决 | 证据与硬约束依据 |
|---|---|---|
| **1. 已完成阶段 A（A0–A3）** | **`CLOSED_OUT_ARCHIVED`** | A0–A3 全阶段依规结项，Confirm 与 Holdout 已一次性消耗完毕并封档，产出 2 项高可靠描述结构认知、0 项预测增量、0 项 TOST 反证。 |
| **2. 拟新增预测训练（`v2` 新开训练）** | **`NO_GO`** | 现有 Dev+A2+F_DM 探索证实 P4–P6 及 F_DM 相对五要素完备基线 M0 均属冗余（增量=0）；且原 Confirm/Holdout 已消耗至 2026-10-31T08:00:00+00:00，无正当可证伪新目标与未见前瞻盲测集，裁定 NO-GO。 |
| **3. 阶段 B（P5 接入 / 牌手盲测）** | **`NO_GO_DEFERRED`** | 阶段 A 仅产生描述结构认知（P1/P2 != 预测增量），无任何递增预测因子或 TOST 反证可接入 P5；维持生产零改动，仅限未来另行立项在 Track B-Arch 下做只读认知审阅。 |

---

## 2. 十维训练就绪审计总表

| 维度 | 当前状态 | 关键核验事实与差距 |
|---|---|---|
| **1. 数据来源、频率与覆盖** | `PASS_WITH_CAVEAT` | 类别 1–3 数据齐全（2103760 条 1m 现货，仅 1 处 4860s 缺口；35064 条 1h 指数，0 缺口；三源共同完整周期 1460）；但全跨度 1m Deribit 指数与逐笔 aggTrades 缺失，类别 4 必须保持 SUSPENDED。 |
| **2. 字段因果可得时间** | `PASS_WITH_CAVEAT` | 原始 parquet 因果守恒通过（min open->available = 60.0s，Taker 相对误差 2.14e-16）；Caveat：现行 dataset_builder 使用 08:01 现货作 S(t_0) 边界锚点（与 08:00 Deribit 指数 P01/P99 基差达 [-28.912, 27.006] bps）。 |
| **3. 标签与状态机基线** | `PASS_WITH_CAVEAT` | 状态机 S0/S1/S2/S3a/S3b/UNKNOWN 互斥穷尽，四结局独立计数，M0 含 z_dist/tau/sigma/d/u；Caveat：1m close-only 与 high/low 插针标签在 Dev k=2.0 存在 8 周期差异，且 M0 尚未将 P1 工作日/周末结构设为显式基线项。 |
| **4. 未来切分与既用样本隔离** | `BLOCKED_FOR_V2_TRAINING` | 原 Confirm (286 周期) 与 Holdout (287 周期) 已全部一次性启封并写入 CONSUMED_SPLITS_REGISTRY 永久封档；当前至 2026-10-31 无可用新前瞻盲测集，新盲测最早合法起点为 2026-11-14T08:00:00+00:00。 |
| **5. 事件簇支持度与稀疏格点** | `PASS_WITH_CAVEAT` | Dev 完整周期 844 唯一，Weekday 607 / Weekend 243，后零费率 549 周期；但 k>=2.5（Dev 仅 3–49 簇）与 k=2.0 恢复子群支撑过低，仅可供探索不可立确认预算。 |
| **6. 制度偏差与潜在泄漏排查** | `PASS` | 确认三项关键结构边界：零费率断层（2023-09-07 前后量级差约 10x，Probe 3 已量化）、极端高波动同步负基差 -73 bps（Probe 1 禁用现货代理）、A3 P1 周末效应反转（0.85x–0.88x）；审计日志含 1 次 Confirm 与 1 次 Holdout 启封，零超界。 |
| **7. 可复现执行环境与依赖栈** | `PASS_WITH_CAVEAT` | core 依赖（Polars 1.44.2 / DuckDB 1.5.6）、Windows IANA DST、pyproject/uv.lock Hash 均就绪；Caveat：a2-explore 扩展包 ['scikit-learn', 'lightgbm', 'xgboost', 'torch', 'lifelines', 'pysubgroup', 'numba'] 当前未安装。 |
| **8. 模型对照梯队、SESOI 与误差预算** | `BLOCKED_FOR_V2_TRAINING` | A1 误差预算 (0.03 prior + 0.02 DM) 与 SESOI (ΔLL<=-0.005, ΔBrier<=-0.002) 已成体系；但目前尚无突破 M0 且具机制合理性的 v2 候选目标（A2 Search_K=62 均冗余），禁止无目标开启训练。 |
| **9. 算力、内存与预算清单** | `PASS` | 本机 16 线程 / 15.89 GB RAM / GPU NVIDIA GeForce RTX 3070 Ti / 168.99 GB 可用磁盘充足；下载账本 395,941,218 B / 1,000,000,000 B（39.59%），付费 CU = 0。 |
| **10. P5 / 生产与阶段 B 双隔离** | `PASS` | 研究代码全周期物理隔离于独立工作区，A3 结项建议 ARCHIVE_KNOWLEDGE_ONLY_DO_NOT_MODIFY_P5_OR_PRODUCTION；已固化 training_readiness_v2_template.yaml 与 CONSUMED_SPLITS_REGISTRY 防止误用既用盲测。 |

---

## 3. 既用样本隔离台账与允许 Dev 实证微核验

- **已启封样本永久隔离登记**：[CONSUMED_SPLITS_REGISTRY_v1.json](file:///C:/Users/Xu/Documents/%E5%9B%A0%E5%AD%90%E5%B7%A5%E7%A8%8B/manifests/CONSUMED_SPLITS_REGISTRY_v1.json)
  - `Confirm`（`2025-03-23T08:00:00+00:00` → `2026-01-03T08:00:00+00:00`，`286` 周期）：`USED_HISTORICAL_SPENT`（禁用作新盲测或反向调参）
  - `Holdout`（`2026-01-17T08:00:00+00:00` → `2026-10-31T08:00:00+00:00`，`287` 周期）：`USED_HISTORICAL_SPENT`（禁用作新盲测或反向调参）
  - **最小合法新前瞻盲测起始点（含 `14` 周期 / `336h` 隔离带）**：`2026-11-14T08:00:00+00:00`
- **允许 `Dev Set`（仅 Dev）实跑微审计发现**：
  - **因果与守恒校验**：`spot_causal_contract = CAUSAL_CONTRACT_PASSED`（`1236880` 行，`min_open_to_available_s = 60.0s`，Taker 最大相对误差 `2.14e-16`）；`index_1h_causal_contract = CAUSAL_CONTRACT_PASSED`。
  - **锚点基差缺口（`spot_0801_close` vs `deribit_0800_index`）**：在 `851` 个 Dev 完整周期上，`P01 = -28.912 bps`、`P50 = 0.415 bps`、`P99 = 27.006 bps`。现行 `dataset_builder.py` 以现货 `08:01` 收盘价作 $S(t_0)$ 锚点，训练前须显式修正或对齐 Deribit `08:00` 官方指数。
  - **1m `close`-only vs `high/low` 插针标签差异（已剔除缺口周期 `1` 个）**：`k=1.0` 仅插针多出 `29` 周期（占 `3.41%`）；`k=1.5` 多出 `18` 周期（`2.12%`）；`k=2.0` 多出 `8` 周期（`0.94%`）。
  - **制度与时区周期支持度（Dev `850` 完整周期）**：Weekday `607` / Weekend `243`；后零费率期（`>= 2023-09-07`）`549` 周期。

---

## 4. 数据缺口阻塞矩阵：可跑 vs 阻塞

| 数据缺口 / 外部前提 | 被阻塞的研究命题（必须挂起） | 现有数据**可直接**开展的任务 |
|---|---|---|
| **缺口 1：全跨度 1m Deribit BTC Index 缺失（当前仅有 48 个月 1h 指数 + 48 个月初 TWAP + 4 周期 1m 抽样）** | 类别 4 全域（Deribit 盘中 1m 精确触界、S1/S2/S3 驻留时间、07:30–08:00 实时 TWAP 锁定预测，以及低 $\tau<30\text{m}$ 短时交割收敛模型） | 类别 1（通用现货结构与 DST 时区特性）、类别 2（无量纲 TFI，按零费率分期）、类别 3（以现货+1h指数预测官方 08:00 $S_{\text{deliv}}$）之方法论审计、基线特征工程消融（仅限 Dev） |
| **缺口 2：Binance 现货逐笔 aggTrades 缺失（仅 1m 聚合 OHLCV + taker_buy_base）** | 亚分钟级订单流不平衡（OFI）、大单/散户拆分流量特征、毫秒级冲击滑点与微观毒性指标训练 | 1m 及以上尺度原生 TFI_1h/4h 守恒分析、后零费率期（2023-09-07+）量价背离审计、特征因果延迟核验 |
| **缺口 3：未来独立未见盲测窗口缺失（原 Confirm/Holdout 已消耗至 2026-10-31）** | 任何新训练出的预测模型之正式 Confirm 验证、Holdout 终测、以及阶段 B 准入评审 | 合成夹具端到端测试、Dev 内部基线审计（如检验修正 08:00 指数锚点及 weekend 标记后的 M0 基准改善幅度，但严禁调参并立项为正式确认发现） |

---

## 5. 可复现环境、算力基线与 MDE / 前瞻样本规划

- **已核验硬件**：`16` 逻辑核心、内存 `15.89 GB`、本地 GPU `{'name': 'NVIDIA GeForce RTX 3070 Ti', 'vram': '8192 MiB', 'driver_version': '621.14'}`、磁盘可用 `168.99 GB`。
- **依赖现状**：核心栈 `ready = True`（`polars 1.44.2`、`duckdb 1.5.6`、`scipy 1.18.1`）；扩展机器学习栈 `['scikit-learn', 'lightgbm', 'xgboost', 'torch', 'lifelines', 'pysubgroup', 'numba']` 当前 **`NOT_INSTALLED`**（未触发新装，启动 `v2` 训练前需显式 `uv sync --extra a2-explore` 并重锁）。
- **配对 `ΔLogLoss <= -0.005`（SESOI）所需新前瞻周期数估算（`VIF=1.25`, `power=0.80`）**：
  - `one_sided_alpha = 0.01`, `σ_ΔLL = 0.015` → 至少需 **`113`** 个独立周期
  - `one_sided_alpha = 0.01`, `σ_ΔLL = 0.025` → 至少需 **`314`** 个独立周期
  - `one_sided_alpha = 0.01`, `σ_ΔLL = 0.04` → 至少需 **`803`** 个独立周期
- **稀疏越界风险集（$C_{\text{event}} = 50 / 100$ 对应 `EPV=10`）积累所需日历天数**：
  - `k = 1.0`（Dev 越界率 `39.4%`）：`50` 事件需 **`127`** 天，`100` 事件需 **`254`** 天
  - `k = 1.5`（Dev 越界率 `19.5%`）：`50` 事件需 **`257`** 天，`100` 事件需 **`513`** 天
  - `k = 2.0`（Dev 越界率 `10.5%`）：`50` 事件需 **`475`** 天，`100` 事件需 **`950`** 天
  - `k = 2.5`（Dev 越界率 `5.8%`）：`50` 事件需 **`863`** 天，`100` 事件需 **`1725`** 天
  - `k = 3.0`（Dev 越界率 `3.8%`）：`50` 事件需 **`1321`** 天，`100` 事件需 **`2641`** 天

---

## 6. 下一轮最小增量数据、解锁条件与开跑顺序

1. **当下直接开跑（零新数据、零新训练）**：维护 `STAGE_A_KNOWLEDGE_REPO_v1.json` 归档；运行只读诊断、配置审计、`ruff`/`pytest` 回归、及已冻结规则对 `A2/A3` 方法论细节核验。
2. **须等新立项 + 新数据/预算才能启动的任务**：
   - **解锁路径 A（新前瞻预测研发，解除 `NO_GO`）**：先有显式新研究立项（例如基于 P1 工作日/周末结构或引入期权/资金费率外部新信息源） + 冻结 [training_readiness_v2_template.yaml](file:///C:/Users/Xu/Documents/%E5%9B%A0%E5%AD%90%E5%B7%A5%E7%A8%8B/configs/training_readiness_v2_template.yaml) + 等待/采集 `>= 2026-11-14T08:00:00+00:00` 之后的独立前瞻盲测窗口（推荐 `Confirm_v2 >= 180–270` 周期，`Holdout_v2 >= 180` 周期）。
   - **解锁路径 B（解冻类别 4 盘中 1m Deribit 指数与 TWAP）**：批准更高存储/速率预算，先对 `Dev`（`2022-11..2025-03`）流式拉取 `history.deribit.com` 逐笔 `index_price` 重建 1m OHLC（预计原始 `~2–4 GB` / ZSTD Parquet `~20–30 MB`，需串行限速数小时）。
   - **解锁路径 C（解冻高阶微观流 `aggTrades`）**：批准备选扩容存储（48 个月压缩包预计 `15–45 GB`，Parquet `8–22 GB`）并启用 Colab High-RAM（`~0.14 CU/h`）或流式按月清理，在后零费率 `>= 2023-09-07` 同质期重检。
   - **解锁路径 D（阶段 B P5 接入/验证）**：独立评估 Track B-Arch（仅审查已有 P1/P2 描述知识对牌手规则理解是否有认知助益），严格不得绕过阶段 A 增加未验证预测拒保因子。

---

- **结构化审计 JSON**：[training_readiness_audit_v1.json](file:///C:/Users/Xu/Documents/%E5%9B%A0%E5%AD%90%E5%B7%A5%E7%A8%8B/outputs/training_readiness_audit_v1.json)
- **复跑本审计命令**：
```powershell
uv run --no-sync factor-lab training-readiness-audit
```
