# MRD-Q 定点收口验收总报告（Part A + Part B + Part C）

- **状态**：`MRD_Q_READY_FOR_GPT62_REVIEW`
- **准入标志**：`DISCOVERY_ELIGIBLE: false` | `CONFIRMATION_ELIGIBLE: false`
- **版本前缀**：`gs://xxproject/manifests/mrd-q-v1.1/`（既有 `dev-mrd-v1`、`dev-research-ready-v1` 与 `manifests/mrd-q-v1/` 均保持原样未覆写）
- **闭环机器依据**：[MRD_Q_CLOSEOUT_AUDIT.json](file:///C:/Users/Xu/Documents/因子工程/outputs/mrd_q/MRD_Q_CLOSEOUT_AUDIT.json) | [EARLY_24M_EXPOSURE_AND_PARTITION_STUDY.json](file:///C:/Users/Xu/Documents/因子工程/outputs/mrd_q/EARLY_24M_EXPOSURE_AND_PARTITION_STUDY.json)

---

## Part A｜MRD-Q 五项定点核验与外科护栏修复

### A1. 极端行情真实性验证口径修正
- **实测对照**：全 Dev（`1,236,806` 有效 1m 收益）共 `22` 次 `|r_1m| > 2%`：
  - **先前 Top-15 核查样本**：`14/15` 与 Deribit 1h 指数同向，`15/15` 成交量达到前 24h 中位量的 `7.61x–123.95x`（唯一异向样本为 Rank 1 `2022-11-08 19:35Z` `+4.48%`，属当小时 `-1.82%` 暴跌内的分钟级 V 型反弹）。
  - **第 16–22 名其余样本**：`4/7` 与 Deribit 1h 指数同向（Rank 20/21/22 为小时下跌内的 `+2.01%..+2.11%` 反弹），`7/7` 成交量达到 `8.78x–160.87x`（`30,532–50,084` 笔成交）。
  - **全量 22 次合计**：`18/22` 与 Deribit 1h 指数同向（亦 `18/22` 与 Spot 1h 同向），`22/22` 放量 `>=7.61x`（`23,440–149,713` 笔）。
- **结论校准**：1h Deribit 指数同向与放量比**仅能作为粗粒度宏观一致性旁证，不能表述为分钟级极值成交价（intra-minute wick/print）的绝对真实性证明**；已修正 [DATA_CLEANING_DECISIONS.md](file:///C:/Users/Xu/Documents/因子工程/outputs/mrd_q/DATA_CLEANING_DECISIONS.md) 与 [MRD_Q_RECEIPT.md](file:///C:/Users/Xu/Documents/因子工程/outputs/mrd_q/MRD_Q_RECEIPT.md)，保留全部真实及未完全核实的极端行情。

### A2. 撤销“峰度不变=无选择偏差”并补充条件子群暴露检查
- 明确撤回任何“全样本超额峰度几乎不变等价于无选择偏差”的过强推断，给出 [MRD_Q_CLOSEOUT_AUDIT.json](file:///C:/Users/Xu/Documents/因子工程/outputs/mrd_q/MRD_Q_CLOSEOUT_AUDIT.json) 的条件子群实测：
  - **Bar 级（`valid_for_1m_return == false` 共 74/1,236,880）**：按 `fee_regime` 划分为 `standard_fee` **`73`** 根（`72` 根零量停机 + `1` 根复牌 bar）vs `zero_fee_btcusdt` **`1`** 根（初始无前收盘 bar）；按 `dst_session` 划分：`Europe_Session` **`72`** 根零量 + `1` 根（仅停机期间），`EU_US_Overlap` **`1`** 根（`14:01Z` 复牌首根）。
  - **Cycle 级（`cycle_valid_strict == false` 共 1/859）**：`standard_fee` `1/717` vs `zero_fee_btcusdt` `0/142`；`is_warmup_cycle == false` `1/845`；`warmup_14d_has_gap == true` `1/14`。
  - **解释**：总体损失微弱仅是因为整个 28 个月 Dev 中恰只发生 1 次交易所停机，**并不说明停机对时段和费率制度随机独立（MCAR）**；后续研究需按制度和停机敏感性子群报告结果。

### A3. `2023-03-24` 停机传播实测与研究入口定点修复
- **停机与跨缺口数值实证**：`2023-03-24 11:29..12:40Z` 共 `72` 根 `volume=0, flat close=28080.0`，随后 `12:41..14:00Z` 缺失 `80` 分钟，`14:01Z`（`close=27925.59`）`gap_seconds_before = 4800.0s`。若不掩码直接计算跨缺口 1m 对数收益，会产生 **`-0.00551411`（`-55.14 bps`）** 伪跳空（原早期草稿误记 `45.58 bps` 已更正）；`DATA_QUALITY_FLAGS` 已将其 `valid_for_1m_return` 置为 `false`。
- **两处源码定点修复**（仅逻辑防护，底层 `dev-research-ready-v1` Parquet 零变动）：
  1. [labels.py](file:///C:/Users/Xu/Documents/因子工程/src/factor_lab/prep/labels.py) (`label_variants`)：新增时间步长缺口扫描（`gap_count`）与 `mask_zero_volume=True`（`zero_volume_bars`），当任意一项 `> 0` 时强制 `unknown=True, end_state="UNKNOWN"`。在周期 **`2023-03-25`**（`boundary=28030.0, side=1`）上：修补前（无时间/零量检查）输出 `unknown=False, end_state="inside"`；修补后自动输出 `unknown=True, end_state="UNKNOWN", gap_count=1, zero_volume_bars=72`。
  2. [anchor.py](file:///C:/Users/Xu/Documents/因子工程/src/factor_lab/prep/anchor.py) (`compute_sigma_14d`)：新增 `mask_zero_volume=True`、`valid_col` 与连续小时边界校验（仅保留 `bar_ts_diff == 3600s`），记录 `masked_zero_vol_rows` 与 `masked_gap_1h_returns`。对受 `2023-03-24` 停机影响的 **`2023-03-25..2023-04-07` 共 14 个滚动周期**实测：修补后全部剔除 `72` 根零量行与 `1` 个跨缺口 1h 收益，`sigma_14d` 修正幅度 `+0.00005463..+0.00010487`（`+0.233%..+0.267%`）。

### A4. `325` 个高基差小时与 `13` 个高基差压力周期精确对账
- 在 Spot vs Deribit 1h 指数全 Dev **`20,615` 个匹配小时**中，共有 **`325` 小时（1.58%）** 满足 `|spot_1h_close - index_1h| / index_1h > 25 bps`（显著聚类于 `2023-03` SVB/USDC 脱锚 **`256h`** 与 `2022-11` FTX 危机 **`39h`**）。
- 映射关系与阈值口径精确对账如下：
  1. **按 24h 日内任意小时**：这 `325` 个小时共落入 **`35` 个独立周期**。
  2. **按 `CYCLE_QUALITY_FLAGS.is_high_basis_stress` 定义（仅检测周期决策锚点 `08:00 UTC` 的 `|basis| > 25 bps`）**：`325` 小时中恰好 **`16` 个位于 `08:00 UTC`**（与 `CYCLE_QUALITY_FLAGS` 全集 **1:1 完全重合**，`exact_set_match_anchor_cycles: true`）：其中 **`3` 个属于前 14d 因果预热周期（`2022-11-11, 12, 13`）**，**`13` 个属于 `845` 评价周期**（`2023-03-12..22, 24` 与 `2023-06-16`）；另有 `19` 个周期仅在日内触及 `>25 bps` 而 `08:00 UTC` 锚点未超限。

### A5. 科研入口 Q5 契约消费核查与负例验证
- [anchor.py](file:///C:/Users/Xu/Documents/因子工程/src/factor_lab/prep/anchor.py)（已修复）、[labels.py](file:///C:/Users/Xu/Documents/因子工程/src/factor_lab/prep/labels.py)（已修复）、[flow.py](file:///C:/Users/Xu/Documents/因子工程/src/factor_lab/prep/flow.py)（`add_tfi` 零量返回 `null`）、[state.py](file:///C:/Users/Xu/Documents/因子工程/src/factor_lab/prep/state.py)（`UNKNOWN` 安全）、[twap.py](file:///C:/Users/Xu/Documents/因子工程/src/factor_lab/prep/twap.py)（120s 因果失效保护）均通过护栏验证。
- `advanced_research` 与 Colab 现状：[w4_event.py](file:///C:/Users/Xu/Documents/因子工程/advanced_research/w4_event.py) 默认 `require_contract=True`；**[w1_emm.py](file:///C:/Users/Xu/Documents/因子工程/advanced_research/w1_emm.py) 默认 `require_contract=False`**（后续 A0/A1 调用方必须显式传 `require_contract=True`）；`w2_symbolic.py`、`w3_null.py` 与 [run_advanced_smoke.py](file:///C:/Users/Xu/Documents/因子工程/colab/run_advanced_smoke.py) 尚无 DataFrame/时间戳入参层，且**目前还没有将 `dev_research_ready_v1` + `DATA_QUALITY_FLAGS` + `CausalFoldPreprocessor` 端到端串接起来的 A0/A1 正式市场发现运行器**（本阶段按纪律禁止开启正式发现，故仅保留负例测试验证）。
- 新增负例测试 [test_q7_closeout_guards.py](file:///C:/Users/Xu/Documents/因子工程/scripts/mrd_q/test_q7_closeout_guards.py) 与现有 [test_q5_causal_leakage.py](file:///C:/Users/Xu/Documents/因子工程/scripts/mrd_q/test_q5_causal_leakage.py) 全部通过。

---

## Part B｜Custody 24 个月（`2020-11..2022-10`）暴露审计与分区研究摘要

详细见 [EARLY_24M_EXPOSURE_AND_PARTITION_STUDY.md](file:///C:/Users/Xu/Documents/因子工程/outputs/mrd_q/EARLY_24M_EXPOSURE_AND_PARTITION_STUDY.md)。核心要点：
- **程序未暴露、人类不盲测**：项目历史下载台账、访问审计日志及代码均未读取过 `2020-11..2022-10` 收益与模型结果，但属公开已知市场周期，不具备真正前瞻盲测资格。
- **结构条件**：Spot `1,049,857` 行、`9` 次缺口分布在 `7` 个月、`730` 条官方交割价，但 **`deribit_index_1h` / `twap` / `1m_proxy` 均为 `0` 行**（R5a 不可直接观测）。
- **首选方案 `P3`**：先在 `dev-research-ready-v1`（`845` 评价周期）完成主发现与 A0 锁定，再经审批将 `2020-11..2022-10` 用作 Spot+Delivery 假说的门控机制外复现辅助队列，真实盲测严格保留给 `>= 2026-11-14`。当前零释放。

---

## Part C｜不可消除的残留科学局限与不可变快照校验索引

1. **不可消除的残留科学局限（交由 GPT-6.2 在后续准入时裁决）**：
   - 无全历史（48 月 / 72 月）官方分钟级 Deribit 指数，22 次极端 `|r_1m| > 2%` 分钟极值成交价无法获得分钟级跨源绝对实锤；
   - Deribit §27.1(i) 约束下无 `2020-11..2022-10` 小时指数数据（`deribit_index_1h = 0`），早期 24 个月若启用仅限 Spot+Delivery 假说；
   - **R5b / R9b 维持 `UNIDENTIFIABLE_SUSPENDED`**；**R1 3σ+ 极端尾部仅 15 个评价周期**；
   - **S5 序列相关 HAC 统计仍未获认证**，旧 Confirm/Holdout（`2025-03-23..2026-10-31`）维持永久已消耗冻结；
   - `CausalFoldPreprocessor` 已通过单元测试但尚未接入最终 A0/A1 发现主循环；`w1_emm` 依赖调用方开启 `require_contract=True`。
2. **不可变 GCS 快照与版本Prefix**：
   - `gs://xxproject-dev-6c995ebf83/snapshots/dev-mrd-v1/`（未变，6 对象）
   - `gs://xxproject-dev-6c995ebf83/snapshots/dev-research-ready-v1/`（未变，8 对象，root SHA-256 `8BE5C4A63708CF6811A862C89E30B6D0824039EEE300C02A0AD90781C3F5436F`）
   - `gs://xxproject/manifests/mrd-q-v1/`（保留初版未覆盖）
   - `gs://xxproject/manifests/mrd-q-v1.1/`（本轮闭环定稿、Part A/B/C 审计报告、护栏源码与轻量评审包 [MRD_Q_GPT62_ACCEPTANCE_BUNDLE.zip](file:///C:/Users/Xu/Documents/因子工程/outputs/mrd_q/MRD_Q_GPT62_ACCEPTANCE_BUNDLE.zip)）
