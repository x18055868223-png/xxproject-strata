# 交付一：前沿技术与认知机制研究（CCE-CAP-V1）

**项目**：`xxproject`（权威仓库：`https://github.com/x18055868223-png/xxproject-v2`）  
**专项**：`CCE-CAP-V1`（Capability-Augmented Player V1）  
**权威基线核实**：
- **现行线上生产（`xx-eu`）**：`V2.3.0`（`v2.3.0-55220e5`，`55220e500df319d9fed71baf964986bbeef6154f`），`daily_r16@8`，`financial-instruction@2`，`0.240Δ` 制度，`deepseek-v4-pro`（`reasoning_effort=high`），端点 `https://api.deepseek.com/responses`，`deploy/cognitive/active.json = default_v1`。
- **最新候选基线（`origin/v231-arch-isolation-candidate`）**：`V2.3.1`（`93795a1`），正式退役 `P5` 主动持仓复核与 `AI_REVOKE`，升级为 `player_initial_system@1.7-underwriting` + `player_input_p0_strict@1.3`（持仓后完全由机械 `M1` + `TP85` 接管，`C` 条款仅客观留痕与事后归因）。

---

## 1. 既往科研资产吸收与问题重定义

既往研究（`MEBO-MRE-V1`、`CCE-MRE-V1/V2`、`CCE-R1/R2`、`Bayesian V2/V3`、`E2`）已经确立两条硬前提：
1. **数学增量成立**：`MRE_FHS_HAR_1H_DOW_V1`（`mre_fhs_har_1h_dow@1.0.0`，裁决 `MATHEMATICAL_ASSET_ACCEPTED_WITH_LIMITS`）具备经严格因果检验的真实分布校准与左尾增量，不得改动其冻结核心、参数或 `N=1,223` 残差池。
2. **静态抽象注入失败**：`CCE-MRE-V2` 中，模型在推理链内已能理解 `P/D/R/HAR/IV`，但最终金融裁决仍出现**算术重复扣减、符号反转、`P` 与盘中 `M1` 触腿率混同、忽略 VRP 的 `HAR < IV` 跳跃、以及信息拥挤导致的当期证据漏报**，`M2` 在四组配对中 `0–4` 负于无 MRE 的 `E2`。

因此本专项不再围绕静态 `P/D/R` 措辞迭代，而是从第一性原理拆分两个正交假设：
- **假设 H1（金融语义转换）**：将原本要求 LLM 自行推导的 `0.1 BTC/腿` 净信用、条件交割费、盈亏平衡线 $S_{\text{BE}}$、翼部封顶/无界边界，以及冻结 MRE 分布对应的**到期三态结果与条件净亏强度**改由确定性程序精确计算，能否彻底消除算术与语义转化损耗？
- **假设 H2（能力挂载与两阶段交互）**：将上述确定性能力封装为只读工具并在 `DeepSeek /responses` 上做两阶段连续推理（Turn 1 审当期客观牌面 → 调用只读工具 → Turn 2 回传原始 `reasoning` + `function_call_output` 输出唯一权威 `deliver_verdict`），能否在 `deepseek-v4-pro` 上消除静态注入的注意力挤出？

---

## 2. 前沿 LLM 能力工程核查与现行供应商适配矩阵

结合官方文档与本专项在 `https://api.deepseek.com/responses` 上的真实线缆实测（全部原始请求与 SSE `.wire` 已归档），8 类前沿方向评估如下：

| 前沿技术方向 | 行业成熟度 | `deepseek-v4-pro` (`/responses`) 实测支持度 | 客户端需自研部分 | 对 `xxproject` 认知转化损耗的适配评估 |
| :--- | :---: | :--- | :--- | :--- |
| **1. 确定性金融语义转换（计算下沉）** | 成熟 | **原生 100% 兼容**（零供应商假设） | `cap_v1_semantics.py` 精确确定性转换 | **最高收益**：直接消除 `c₀` 重扣、符号反转、`S_BE` 估算与 `P×D` 手算负担（实测 `6/6` 零数学硬错）。 |
| **2. Function / Tool Calling（只读能力工具）** | 成熟 | **支持，但存在实测服务端缺陷（见 §3）** | 冻结牌面绑定、`tool_choice="required"` 规避、Stage-1 非裁决硬拦 | **技术可行，但认知上被实测证伪**：对确定性固定牌面计算而言，引入 Stage-1 过早锚定与 Turn-2 `rationale` 压缩 `-32.5% ~ -41.8%`。 |
| **3. Stateless Reasoning Continuation（原始 `reasoning` 回传）** | 成熟 | **实测原生支持**（`store: false`, `previous_response_id: null`） | 原样回传 `reasoning`（含 `content` + `encrypted_content`）及 `function_call -> function_call_output` 严格交错 | **实测 KV 缓存命中极佳（87.52%–95.15%）**，但未能阻止模型在 Turn 1 过早锁定选边，且放大总输入 Token `2.5–3.6×`。 |
| **4. Agent Skills / 渐进式能力加载** | 工程模式成熟 | **无供应商原生 Skills 协议**；作为客户端资产组织方式有效 | `deploy/cognitive/cap_v1/CAPABILITY_SPEC.md` + 冻结资产包 + 精简 Prompt | **仅适合作为轻量只读资产组织标准**；挂载 `SKILL.md` 不会凭空创造新认知能力，严禁为此建设通用 Agent 框架。 |
| **5. Dynamic Context Engineering（分阶段动态上下文）** | 前沿有效 | 依赖多轮消息组织 | 两阶段洁净牌面 vs 静态单轮 §6 | 仅在“存在外部不确定检索/多候选分支”时具正收益；对已知唯一冻结 2 腿牌面，静态单轮确定性呈现更优、更低风险。 |
| **6. Programmatic Tool Calling（模型写代码执行）** | 厂商专属（Anthropic 等） | **DeepSeek 不原生支持**；且违反金融安全最小权限 | 禁止暴露任意代码执行 | **明确排除**：确定性计算应由受审定 Python 模块完成，而非让模型生成临时代码。 |
| **7. 专业工具使用示例 / 反思式 Prompt 优化** | 成熟 | 与单轮/两轮均兼容 | 精简正反例与极短近因提示（`CAP_*_RECENCY_NOTE`） | **需严防“过度约束导致自我审查（Shunting）”**：实测证明，过强的“禁止将 MRE 写入 C/不作依据”提示诱导 `LIVE024 D` 与 `REAL_20261120 B` 将 MRE 数值从 `rationale` 彻底隐藏。 |
| **8. 模型微调 / RL 行为优化** | 需大规模标注数据 | DeepSeek 公共 API 不面向单策略开放 `v4-pro` 权重微调 | N/A | **不适合当前业务规模**：当前 `0.240Δ` 实盘样本极少（`n` 为个位数），微调过拟合风险极高且破坏审计可追溯性。 |

---

## 3. DeepSeek `/responses` 真实 API 协议核验与现场发现的服务端缺陷

本专项未做任何“把 OpenAI / Anthropic 行为直接假设到 DeepSeek”的臆断，而是通过首批隔离探针（`work/live_runs_probe_named_tool_choice_bug/LIVE024_20261208__C`，2 次真实 POST）直接检验线上 `/responses` 行为，发现并证实了一项**关键供应商协议 quirk**：

### 3.1 现场证实的 Named `tool_choice` 截断缺陷（`probe C`, POST #1–#2）
- **现象**：Turn 1 请求携带 `tools = [query_frozen_contract_economics, deliver_verdict]` 与**指定名称** `tool_choice = {"type": "function", "name": "query_frozen_contract_economics"}`；Turn 2 切为 `tool_choice = {"type": "function", "name": "deliver_verdict"}` 并原样回传 Turn 1 `reasoning`（含 `encrypted_content`）+ `function_call` + `function_call_output`。
- **实测结果**：
  1. Turn 1 `input_tokens` 异常偏少（`5,994` vs 正常 `6,657`），服务端在渲染 Turn 1 系统上下文时**静默剥离了 `deliver_verdict` 的工具声明**，并将该残缺工具列表固化进了 `reasoning.encrypted_content` 对应前缀。
  2. Turn 2 尽管显式传入了 `deliver_verdict`，模型在推理中明确报告：*"The system message clearly lists only `query_frozen_contract_economics`... There's no deliver_verdict in the list. So I cannot call it."*，最终输出纯文本 `phase: final_answer`（`completed_financial_item = false`），且 Turn 2 KV 缓存命中率为 **`0 / 17,366 (0.00%)`**。

### 3.2 经实测验证的协议修复方案（Commit `fdb71a1`）
- **修复**：Turn 1 与 Turn 2 均固定传递完全相同的 `tools = [cap_tool, deliver_verdict]`、`tool_choice = "required"`、`parallel_tool_calls = False`，并由客户端 `cap_v1_protocol.py` 在 Turn 1 硬拒绝提前调用 `deliver_verdict`（非权威阶段零下单/零裁决）；工具返回值附加 `next_action` 字段引导进入 `deliver_verdict`。
- **真实线上复测结果（`LIVE024 C` POST #3–#4 与 `LIVE024 D` POST #9–#10）**：
  - **`100%` 完整调用链**：Turn 1 准确调用只读能力工具 → Turn 2 延续推理并经未修改上游 `astra_financial_instruction.reduce_response` 产出合法唯一 `deliver_verdict`。
  - **超高 KV 缓存命中**：`C` Turn 2 命中 **`17,408 / 18,296 (95.15%)`**，`D` Turn 2 命中 **`10,496 / 11,993 (87.52%)`**（包含 Turn 1 全部推理链前缀！）。
  - **重要安全边界残留**：`tool_choice="required"` 下，Turn 1 不触发 `deliver_verdict` 依赖 Prompt 遵守 + 客户端硬拒绝，而非服务端单工具强制锁定；这也是即使不考虑认知回退、也不建议在生产主链引入两阶段工具的重要工程理由。

---

## 4. 现行生产架构局限与 2×2 隔离实验设计依据

1. **现行架构边界**：生产 `tools/astra_llm_transport_v1.py` 与 `tools/cognitive/` 的 `CognitivePlugin` 契约面向单轮 `POST /responses`（`render_evidence -> 1 HTTP POST -> reduce_response`），且 `AGENTS.md §7` 严禁在未经确认前修改核心运输层或生产 `active.json`。因此本专项在 `tools/cognitive/cap_v1_protocol.py` 中完全隔离实现两阶段协议，上游 `astra_llm_transport_v1.py` 与 `astra_financial_instruction.py` **零改动**。
2. **受控 2×2 因子对照设计**：为了杜绝把“共享经济事实增益”或“阶段拆分效应”误归因给 MRE，本专项构建 4 个完全同源、数值严格对齐（`1e-12` 校验）的隔离候选插件：
   - **Arm A (`cap_v1_static_econ`)**：单轮静态 `default_v1` 牌面 + 第 6 节确定性合同经济事实（无 MRE）。
   - **Arm B (`cap_v1_static_mre`)**：与 A 逐字一致的基础牌面与经济事实 + 极简 MRE 到期金融语义三态与净亏强度。
   - **Arm C (`cap_v1_tool_econ`)**：洁净 `default_v1` 牌面 + 两阶段只读工具 `query_frozen_contract_economics`（与 A 数值 100% 等价）。
   - **Arm D (`cap_v1_tool_mre`)**：洁净 `default_v1` 牌面 + 两阶段只读工具 `query_frozen_mre_underwriting_outcomes`（与 B 数值 100% 等价）。

该设计将“经济语义转换效应”、“MRE 增量效应（`B−A`, `D−C`）”与“两阶段工具交互效应（`C−A`, `D−B`）”彻底解耦，为交付三的真实认知实验与任务 I 定案提供了无可争议的因果隔离基础。
