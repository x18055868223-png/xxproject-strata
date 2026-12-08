# 交付五：LLM 业务经验扩展与全量资源账本（CCE-CAP-V1）

本文档以严格证据分级方式扩展既有 `LLM_BUSINESS_EXPERIENCE_PLAYBOOK.md`，完整保留正向成果与负向反证，并给出精确对账至 DeepSeek 真实账户余额回执的全量 Token / 延迟 / 费用资源账本。

---

## 1. 新增 CCE 业务经验条目（`EXP-CAP-V1-01` ~ `06`）

### `EXP-CAP-V1-01`：确定性金融语义转换彻底消除 LLM 承保算术与统计翻译硬错
- **证据强度**：`STRONG_EMPIRICAL`（`6/6` 跨板真实运行零复发，对比 `CCE-MRE-V2` `M2` 高频 T1 错）
- **适用范围**：`deepseek-v4-pro (high)` 及所有受固定合同公式约束的期权/衍生品承保牌面。
- **核心发现**：将 `0.1 BTC/腿` 净信用 `c₀`、保护费占比 `prot_pct`、精确到期盈亏平衡线 $S_{\text{BE}}$、Call 保护腿封顶/Put `1/S_T` 无界边界，以及 MRE 到期三态（`p_full + p_buf + p_loss = 100%`）与条件净亏强度由确定性 Python 程序预计算并**彻底移除 `P/D/R`、`c₀ − R`、`HAR − ATM IV`** 后，`CCE-MRE-V2` 中的 `c₀` 重复扣减、符号反转、`P`/盘中 `M1` 触腿率混淆、VRP 盲区推论与 MRE 写入 `C` 触发器在全部 `6/6` 真实运行中降至 **`0`**。
- **工程准则**：凡可由确定性程序精确求得的合同金融量，一律在进入模型前完成转换；绝不要求 LLM 现场做 `P×D` 或扣除费用的心算。

### `EXP-CAP-V1-02`：DeepSeek `/responses` Named `tool_choice` 服务端工具剥离缺陷与 `required` 规避模式
- **证据强度**：`VENDOR_WIRE_VERIFIED`（真实 SSE `.wire` + 模型自述原文 + 对比复测 `100%` 证实）
- **适用范围**：`https://api.deepseek.com/responses`（`deepseek-v4-pro`，无状态 `store: false` 携带 `reasoning.encrypted_content` 跨轮续推）。
- **负向反证**：在 Turn 1 传入指定名称 `tool_choice: {"type": "function", "name": X}` 时，DeepSeek 服务端会从 Turn 1 系统上下文中**静默剥离其余工具（`deliver_verdict`）**并将其固化于 `encrypted_content` 对应前缀中，导致 Turn 2 即使显式提供 `deliver_verdict` 亦无法调用（模型被迫输出纯文本 `phase: final_answer`），且 Turn 2 KV 缓存命中率为 `0.00%`。
- **规避准则**：若未来在确实需要外部检索的场景使用 DeepSeek 无状态多轮工具，必须在各轮保持完全一致的 `tools` 数组与 `tool_choice: "required"`（实测恢复 Turn 2 **`87.52%–95.15%`** KV 缓存命中），但同时必须在客户端对非终局轮次的敏感工具调用实施硬拒绝。

### `EXP-CAP-V1-03`：对固定冻结牌面的确定性算子，两阶段工具交互诱发 Stage-1 过早锚定与 Turn-2 主理由压缩
- **证据强度**：`STRONG_EMPIRICAL`（`LIVE024` 完整 2×2 受控对照 + CoT 逐行取证）
- **适用范围**：目标输入已唯一冻结、不存在开放外部查询分支的金融决策任务（`deepseek-v4-pro / high`）。
- **负向反证**：即使系统提示明确要求“暂不预先冻结选边”，模型在 Turn 1 仍消耗高达 `10,299` 推理 Token（`Arm C`），在调用只读工具前即在 CoT 中锁死 `Accept Call`、`M1`、`ard.depends` 与全部 4 条 `C`（`turn1_reasoning.txt:100,153,179-194`）。进入 Turn 2 后，模型因“第一轮已分析过”而严重省略客观主链（`rationale` 较单轮静态 `A` 压缩 **`-32.5%`** [`C`] 与 **`-41.8%`** [`D`]），并将 Put 历史路径、6h 期权流与 ARD 迁移挤入非权威 `cognitive_notes`（`C` 的 `cn` 膨胀 `4.6×`）。
- **工程准则**：不要为“看起来更像 Agent”把确定性已知计算拆成两轮工具调用；单轮静态注入在完整性、延迟、安全与成本上全面占优。

### `EXP-CAP-V1-04`：“防锚定硬禁令 → 自我审查与主理由抹除（Shunting）”悖论
- **证据强度**：`PROVISIONAL_SMALL_SAMPLE`（`2/3` MRE 真实运行出现：`LIVE024 D` 与 `REAL_20261120 B`）
- **适用范围**：向高推理深度 LLM 注入“仅作反事实参考、禁写入关键条款 `C`、不作触发器”的辅助量化信息。
- **负向反证**：
  - `LIVE024 D` 在 `turn2_reasoning.txt:270-272` 准确理解全部 MRE 后主动自我审查：*"I'll include it in cognitive_notes rather than rationale, to avoid any appearance of using it as basis."*，并丢弃了 `cond_mean_net_loss` 与 `worst_5pct`。
  - `REAL_20261120 B` 在 CoT 完整解析 `Put 14.4% / 6.8×` vs `Call 25.3% / 2.7×` 后，在最终 JSON 中**抹除了 100% 的 MRE 数值**（连 Call `strongest_counter` 都不写 `25.3%`）。
- **改进假设（待后续验证）**：后续单轮提示应把“禁止作为 `Reject/C` 触发器”与“允许在补偿权衡与最强反证中客观引用数值”明确解耦，避免模型因合规过度防御而静默隐藏有效数字。

### `EXP-CAP-V1-05`：`EXP-B01`（`OBSERVED_UNALIGNED` 4h 强方向流升格）独立于 MRE 顽固存在
- **证据强度**：`STRONG_EMPIRICAL`（跨 `CCE-MRE-V2` 延续至本轮 `REAL_20261120` `A/B` **`2/2` 全复发**）
- **适用范围**：现货 4h 成交柱存在显著单边幅值（如 `-146.7 BTC / -1.58%`）但跨源时钟标记为 `OBSERVED_UNALIGNED` 的牌面。
- **核心发现**：即便牌面明文禁止将 `OBSERVED_UNALIGNED` 升格为当前已成立反证，且两臂均在 `C(2)` 或 `cn` 中口头附注了 `(OBSERVED_UNALIGNED)`，两臂仍在 `rationale` 中将其升格为压倒性选边支柱（`A` CoT L300：*"The spot flow down is the decisive tilt"*；`B` 更误编“多时框价流背离”）。说明纯文字禁令对显著数值线索约束不足，需在后续独立研究“未对齐窗口的渲染降噪或结构折叠”。

### `EXP-CAP-V1-06`：周/月权条件交割费的“计算正确 ≠ 认知显性”鸿沟
- **证据强度**：`PROVISIONAL_SMALL_SAMPLE`（`REAL_20261120` `A/B` **`0/2`** 在文本中提及周交割费；`B` CoT L3 甚至误写为 `daily`）
- **适用范围**：非日权（`week` / `month`）到期合同。
- **核心发现**：尽管 `cap_v1_semantics.py` 已把周权条件实值交割费精确计入 $S_{\text{BE}}$ 与 MRE 三态，但只要模型默认沿用日权先验（`daily_r16`），就会忽略周期标签。若未来扩展至周/月权承保，需在合同身份首行高显性标出非日权交割费差异。

---

## 2. 全量 API 资源账本与真实账户余额对账

### 2.1 真实账户余额流水对账（`work/final_balance_receipt.json` 及各批次前后回执）

| 时间点（UTC） | 回执文件 | 账户余额（CNY） | 阶段实扣（CNY） | 对应 HTTP POST 范围与说明 |
| :--- | :--- | ---: | ---: | :--- |
| `2026-12-08T10:03:01Z` | `live_runs_probe_named_tool_choice_bug/balance_before.json` | **`¥52.01`** | — | 实验起始基准余额 |
| `2026-12-08T10:07:44Z` | `live_runs_probe_named_tool_choice_bug/balance_after_early_stop.json` | `¥52.01` | `¥0.00`* | *DeepSeek 异步计费延迟（扣费尚未入账）* |
| `2026-12-08T12:02:37Z` | `live_runs_batch1/balance_before.json` | `¥51.08` | **`-¥0.93`** | 结算 POST #1–#2（Probe C）、#3–#4（Batch1 C）及 #5–#6（2 次中断的 A） |
| `2026-12-08T12:14:05Z` | `live_runs_batch1/balance_after.json` | `¥50.56` | `-¥0.52` | Batch 1 `A/B/D`（另有 `¥0.08` 于 2 分钟后异步入账） |
| `2026-12-08T12:16:12Z` | `live_runs_batch2/balance_before.json` | `¥50.48` | `-¥0.08` | **Batch 1 `A/B/D` 4 POSTs 真实净扣 = `¥51.08 − ¥50.48 = ¥0.60`** |
| `2026-12-08T12:24:58Z` | `live_runs_batch2/balance_after.json` | `¥50.03` | **`-¥0.45`** | **Batch 2 `B/A` 2 POSTs 真实净扣 = `¥50.48 − ¥50.03 = ¥0.45`** |
| `2026-12-08T12:25:24Z` | `work/final_balance_receipt.json` | **`¥50.03`** | `¥0.00` | 终态确认余额（全专项总实扣 **`¥1.98 CNY`**） |

### 2.2 汇总预算与资源效率指标

| 指标 | 批准上限 / 预期 | 实测值 | 占比 / 备注 |
| :--- | ---: | ---: | :--- |
| **HTTP POST 总次数（谷时）** | `12` 次 | **`12` 次**（`0` 超额） | `10` 次 `POST_COMMIT` + `2` 次宿主重启中断诚实计入 |
| **真实账户扣费（CNY）** | `¥7.50` | **`¥1.98`** | 仅占硬上限 **`26.4%`**；结余 **`¥5.52 CNY`** |
| **10 次已完成 POST 估算汇总** | — | `¥2.1422` | 无中断区间实扣/估算比：`0.728×`（B1 `A/B/D`）、`0.696×`（B2 `B/A`），说明保守 USD 换算高估约 `1.40×` |
| **异常损耗归因** | — | `4/12` POSTs（约 `¥0.72`） | Named `tool_choice` 缺陷探针（`2` POSTs ≈ `¥0.27`）+ 2 次宿主重启中断 `A`（`2` POSTs ≈ `¥0.45`，同时预热了 `A__t1__a3` `99.28%` KV 缓存） |
| **10 次已完成 POST 总 Token** | — | 输入 `95,695`（缓存命中 `34,816` = `36.4%`）；输出 `139,591`（推理 `124,987` = `89.5%`） | 单轮静态 `A/B` 均耗 `199–303s`；两轮 `C/D` 含 Turn-2 高缓存命中均耗 `211–221s` |
