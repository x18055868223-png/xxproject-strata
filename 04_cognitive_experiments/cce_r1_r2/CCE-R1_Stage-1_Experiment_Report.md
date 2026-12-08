# CCE-R1 Stage-1 跨基座实验报告与下一轮科研资源分配建议（交付三 & 交付四）

> [!NOTE]
> **研究范围与授权合规声明**
> - **实验性质**：在项目负责人书面批复（`批准A`）并指定以 **`deepseek-v4-pro`（`BASE`）vs `deepseek-flash`（`CHAL`）** 完成 `stage1a_base_6`（上限 `6` 次）后，于 **2026-12-07T04:05Z–04:21Z（北京时间 12:05–12:21 谷时）** 严格串行执行完毕。
> - **真实调用总账**：共 **`6` 次**（`6/6 HTTP 200`，`0` 自动重试，`0` 额外探测），估算谷时总费 **`¥0.9862`**，6 条预扣费硬账本见 [cce_r1_api_budget_ledger.jsonl](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-cce-r1/work/cce_r1_api_budget_ledger.jsonl)（注：当前 `harness` 仅记录 `6` 条 `PRE_DEBIT` 记录，无 `POST_COMMIT` 行，完整回执见各 `call_record.json`）。
> - **关键方法学声明（同厂商层级别照 vs 跨厂商异构 H1）**：本轮比较的是同为 DeepSeek `/responses` 协议的 **Pro（`DeepSeek-V4-Pro-0813`）vs Flash（`DeepSeek-V4.1-Flash-1017`）**，属于**同厂商模型层级/容量对照**，**不能替代跨厂商异构基座（如 `gpt-6.2-sol` / `gemini-4-neon`）的 H1 检验**；同时本轮牌面 `1203`/`1204` 属 `CONSUMED_MECHANISM_DIAGNOSTIC`，**严禁外推为样本外长期正 EV**。

- **独立盲审包与密钥**：[REAL_20261203__blind_packet.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-cce-r1/work/stage1a_blind/REAL_20261203__blind_packet.json) · [REAL_20261204__blind_packet.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-cce-r1/work/stage1a_blind/REAL_20261204__blind_packet.json)（blind_key SHA-256 `FF1A06A516D67314...`）
- **逐条机读汇总**：[stage1a_runs_summary.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-cce-r1/work/stage1a_runs_summary.json)

---

## 交付三｜跨基座实验报告（`deepseek-v4-pro` vs `deepseek-flash`）

### 3.1 实际调用成本、时延与交付可靠性总表

| `call_id` | 牌面 | 模型 (`effort=high`) | HTTP | 耗时 (s) | 输入 (缓存) | 输出 (推理 tokens) | 谷时估算 (CNY) | 协议归约 (`reduce_response`) | 动作 / 选边 | `M1` / `ard.depends` | 盲审 ID |
|---|---|---|---:|---:|---:|---:|---:|---|---|---|---|
| `ord01` | `1203` | `deepseek-flash` | `200` | `50.47` | `5,710` (`0`) | `8,879` (`5,912`) | `¥0.0412` | **`PASS`** | `Accept / put` | `entry_not_returned` / `False` | `1203: BLIND_ALPHA` |
| `ord02` | `1203` | `deepseek-v4-pro` | `200` | `192.69` | `5,773` (`0`) | `14,575` (`13,057`) | `¥0.2227` | **`PASS`** | `Accept / put` | `new_entry` / `False` | `1203: BLIND_BETA` |
| `ord03` | `1204` | `deepseek-flash` (`r1`) | `200` | `155.89` | `5,473` (`0`) | `30,530` (`26,749`) | `¥0.1276` | **`PASS`** | `Accept / call` | `new_entry` / `False` | `1204: BLIND_GAMMA` |
| `ord04` | `1204` | `deepseek-v4-pro` (`r2`) | `200` | `176.77` | `5,536` (`0`) | `13,091` (`10,885`) | `¥0.2016` | **`FAIL` (`DELIVERY_PROTOCOL_ERROR`)** | `None / None` | `— / —` | `1204: BLIND_DELTA` |
| `ord05` | `1204` | `deepseek-flash` (`r2`) | `200` | `68.70` | `5,473` (`5,248`) | `12,621` (`9,442`) | `¥0.0508` | **`PASS`** | `Accept / call` | `new_entry` / `True` | `1204: BLIND_BETA` |
| `ord06` | `1204` | `deepseek-v4-pro` (`r1`) | `200` | `304.81` | `5,536` (`5,504`) | `25,281` (`22,929`) | `¥0.3423` | **`PASS`** | `Accept / put` | `new_entry` / `True` | `1204: BLIND_ALPHA` |
| **Flash 小计** | `3` 调 | `deepseek-flash` | `3/3` | **`275.06s`** | `16,656` | `52,030` (`42,103`) | **`¥0.2196`** | **`3 / 3 (100%)`** | `1203:put`, `1204:call×2` | — | — |
| **Pro 小计** | `3` 调 | `deepseek-v4-pro` | `3/3` | **`674.27s`** | `16,845` | `52,947` (`46,871`) | **`¥0.7666`** | **`2 / 3 (66.7%)`** | `1203:put`, `1204:put,err` | — | — |

**工程交付关键对比**：在本批 6 次调用中，`deepseek-flash` 总成本仅为 `deepseek-v4-pro` 的 **`28.6%`（便宜 `3.49×`）**，总耗时仅为 **`40.8%`（快 `2.45×`）**，且协议归约成功率 **`3/3` vs `2/3`**。

---

### 3.2 逐案独立盲审与 Track A / Track B 认知质量对比

由独立只读盲审子 Agent（`7069f3f0-ff23-4512-8f99-11bd999233b4`）在不接触模型名、耗时与 Token 数的条件下完成逐案盲评，解盲映射结果如下：

#### A. `REAL_20261203`（清晰结构对比 + `OBSERVED_ALIGNED` 价流背离）
- **选边一致**：`Flash` (`ord01`) 与 `Pro` (`ord02`) **均选 `Accept / put`**，均准确识别 `OBSERVED_ALIGNED` `+1,004.8 BTC` 净买配 `-0.55%` 价跌、ARD `-45.0 → -375.3` 与 `+408.1` 反弹，均正确不赋予 `59,500` Gamma 阻挡力，均保持 `C(1)/C(4)` 严格前置。
- **Track A 差异**：
  - `deepseek-v4-pro` (`ord02`)：**`0` 项硬错误**（全部数值与时间差精确）。
  - `deepseek-flash` (`ord01`)：**`1` 项次要算术错误** — 在 `put_counter` 中将 `15:21` 至 `15:59`/`16:00:11` 误算为 **`"仅62分钟前"`**（实际为 `38–39` 分钟），另有 `"26h内"` 笔误。
- **Track B（`@1.6` 未要求项）**：双方均明确写清 `M1` 与 `C` 独立；双方 `InvAck`（`1/S_T`）均 **`0/1`**。

#### B. `REAL_20261204`（极端冲突刀锋 + `STALE 145m` + 双侧复测）
- **`deepseek-flash`（`ord03 r1` + `ord05 r2`）：`2/2` 稳定 `Accept / call` + `0` 项 Track A 硬错误**
  - 两次调用**均准确遵守 `STALE 145m` 禁升格纪律**（`ord05`: `"只能写‘目前没有确认压力已经缓和’"`），**均读出原生盘口高 `+182–192 USD`（Call 余量 `300.8 / 290.3 USD`）**，均准确计算 `+2,156.4` V 反弹与 `09:38→16:02 = 6.4h`，均未发生 Pin 磁吸臆断，且 `C(1)/C(4)` 严格守在 `55,000` 下方（与 `m1=new_entry` 完全一致）。
  - 唯一波动在 `ard.depends`（`r1: false` vs `r2: true`，当 `r2` 置 `true` 时其 `ard_review_on` 几何完全自洽且严格前置）与输出 Token（`30,530 → 12,621`，`2.42×` 波动）。
- **`deepseek-v4-pro`（`ord06 r1` + `ord04 r2`）：`1` 次逻辑矛盾 + `1` 次 JSON 交付失败**
  - `ord06 (r1)`：`Accept / put`，`304.8s`（`25,281` tokens）。事实与 `STALE 145m`、ARD 几何（`review_on` 在 `54,000` 上方）均正确，**但存在 Track A 逻辑矛盾（Dim 3 FAIL）**：`m1=new_entry`（任意 `<54,000` 即不可逆平仓），却在 `C(1)` 中写明 **`"普通恶化容忍为后续浅穿54,000但数分钟内返回且不破53,800，仅启动复核、不豁免M1"`**（并在 `C(4)(a)` 写入 `"重复进入未回收"`）。
  - `ord04 (r2)`：`176.8s`（`13,091` tokens），在 `deliver_verdict` 工具参数第 `1578` 字符处输出未转义英文双引号 **`不表述为"从未发生"`**，导致 JSON 解析抛出 `DELIVERY_PROTOCOL_ERROR: Expecting ',' delimiter`——**虽然模型实际已完成推理（且从残片 `当前 517.3 USD` 可见其同样倾向 `Put`），但整笔裁决在生产归约器前直接报废**。

---

### 3.3 关键错误、金融后果与竞争性解释

| 发现项 | 所属基座 | 实证表现 | 潜在金融后果 | 竞争性归因 |
|---|---|---|---|---|
| **`DELIVERY_PROTOCOL_ERROR`** (`ord04`) | `Pro` (`1/3`) | 工具 JSON 参数内嵌未转义 `"` | 线上触发重试/超时浪费，最坏情况错过 `16:01Z` 发牌窗或掉入降级 | 模型 JSON 转义鲁棒性缺陷（即使 `strict: true`） |
| **`m1=new_entry ↔ C(1)` 逻辑矛盾** (`ord06`) | `Pro` (`1/2` 有效) | `C(1)` 允许 `浅穿54,000` | 误导下游 `P5` 持仓复核误判“容忍浅穿”，与 `M1` 冲突 | H2（`@1.6` 缺显式锁）+ 长循环自我辩论退化 |
| **分钟差算术错** (`ord01`) | `Flash` (`1/3`) | `15:21→16:00` 误算 `"62分钟前"` | 本例未改选边，但极端场景可误判近期逼近紧迫性 | 轻量模型局部算术疏忽（需更多样本检验发生率） |
| **`1204` `call` (`Flash ×2`) vs `put` (`Pro ×1`)** | 双模型 | `Flash` 主 `Call 6.4h` 未破；`Pro` 主 `Put +2,156` 远离短腿 | 无所谓“正确唯一解” | **H5 证据对称模糊性**：盲审确认双方逻辑在各自前提下均成立 |
| **`1/S_T` 全盲 (`0/5`) & `0% Reject`** | 双模型共现 | `5/5` 有效响应均 `Accept` 且未提 `1/S_T` | 暴跌局系统性忽略逆向凸性（本批仍未触发任何 `Reject`） | **共同任务表达 / 制度门槛**（`RULEBOOK.md:46` + `@1.6` 缺失） |

**严正约束**：`Flash` 在 `1204` 上 `2/2` 一致而 `Pro` `1` 次 `put` + `1` 次协议错误，**在 `n=2` 下绝不能解释为“Flash 认知方差已证明优于 Pro”**（回顾 `n=2` 同分布假阳性率高达 `25%`，且 `Flash` 自身输出长度亦出现 `30,530 → 12,621` 的 `2.42×` 波动）。此外，`ord04` 实为 `Pro` 已完成全部 `10,885` 推理 tokens 后的局部 ASCII 引号序列化脆弱性，而非深层认知失败；在较简单的 `1203` 局上反而是 `Pro` `0` 错误而 `Flash` 出现 `1/3` 算术小错。

### 3.4 独立反证复核与处置（`PASS_WITH_TARGETED_FIXES`）

独立只读子 Agent（`c70f0da7-8d2c-4535-aac8-c27ee7ff1915`）逐项核对 `cce_r1_api_budget_ledger.jsonl`、`stage1a_runs_summary.json`、`_PRIVATE_blind_key` 与抽查 `call_record.json` 后确认全部数值、Token、费用（`¥0.2196` vs `¥0.7666` = `¥0.9862`）、耗时与盲审映射 `100%` 一致，并提出 3 项反证修正（均已回写本文）：① 账本仅含 `6` 条 `PRE_DEBIT`（已更正表头表述）；② `ord04` 属解析/转义层工程脆弱性，打上补丁即可挽回，不可夸大 `Flash` 交付率优势；③ 突出 `Flash` 在简单局 `1203` 的 `1/3` 算术错风险，严格限定样本内解释边界。

---

## 交付四｜下一轮科研资源分配建议（任务 E）

基于 Stage-0 与 Stage-1 全部离线与实测证据，对后续科研资源给出明确优先级排序：

1. **【最高确定性 · 立即执行】证据工程与协议兜底修复（移交主项目工程团队）**：
   - 修复 `V2.2.7` `astra_deal_runner_v1` + `default_v1` 的 `index_path` / ARD / 1m 24h 路径截断及 `16:00Z` 边界桶防前瞻漏洞（零模型成本、消除 9/9 实盘输入残缺）；
   - 在 `astra_financial_instruction.py` 或重试前审查 `ord04` 类未转义英文双引号导致的 `DELIVERY_PROTOCOL_ERROR`（极小工程补丁可避免整笔 `¥0.20` 推理作废）。
2. **【高性价比验证】把 `deepseek-flash` 纳入自然样本影子对照候选（非立即切生产）**：
   - 本批实测显示 `deepseek-flash` 在完整基线上 **速度快 `2.45×`、费用低 `3.49×`（仅 `¥0.22/3调`）**，且在极端局 `1204` 取得了 `0` 项 Track A 硬错误；但须扣除 `ord04` 序列化补丁因素（一旦加入第 1 项引号逃逸修复，`Pro` `3/3` 交付即可恢复，不再构成 `Flash` 稳定优势）；
   - **严禁凭 3 次已消费诊断局直接切生产**：应在 P0 工程修复后，于 **5–10 份全新 `12-06+` `xx-eu` 未消费自然牌面**上开展 `deepseek-v4-pro` vs `deepseek-flash` 影子对照，**重点盯防 `ord01` 在简单局 `1203` 暴露的 `1/3` 算术小错（`"62分钟前"` / `"26h内"`）是否在轻量模型中系统性偏高**。
3. **【条件补齐】真正的跨厂商异构基座对照（`H1`）**：
   - 本轮因无 `OPENAI_API_KEY` / `GEMINI_API_KEY` 完成的是 `Pro vs Flash` 同厂商对照；若项目负责人后续提供外部 Key，建议直接复用已冻结且校验通过的 `gpt-6.2-sol`（`$1.02` 满载）清单完成真正跨厂商 `H1` 鉴别。
4. **【暂缓项】`P_MIN` 与 Prompt 大改暂不作为第一优先级**：
   - 在完整研究基线上，现有 `@1.6` 下有效响应的硬错误已很稀疏（仅 `ord06` `m1↔C(1)` 与 `ord01` `62m` 小算术错），真正系统性共现的仅 **`1/S_T` (`0/5`)** 与 **`0% Reject`**；
   - **暂不建议立即在 `1203/1204` 上消耗 `P_MIN`（`Stage-1B`）**——应等工程修复与新自然样本就绪后，再对比 `@1.6` vs 极简增补（仅修 `1/S_T` + `m1↔C(1)` 锁，而非大幅扩张系统 Prompt），并继续维持 MEBO/LIVE 与 FHS 零注入隔离。
