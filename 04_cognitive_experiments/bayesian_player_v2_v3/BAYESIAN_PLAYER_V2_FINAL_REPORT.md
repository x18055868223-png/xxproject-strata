# BAYESIAN-PLAYER-COGNITIVE-RESEARCH-V2 最终科研报告与唯一裁定

> **唯一最终裁定（任务书第九节 · 情况 B）**：**基于事实明确拒绝当前贝叶斯 FHS 认知升级，不准入 `B2` 或 `B3` 作为生产候选，保留主项目现有原始牌手基线（`v2.2.4-d3ec940` / `player_initial_system@1.6-underwriting`）。**
>
> **一句话核心依据**：在全部 **28 次真实 `deepseek-v4-pro` (`effort=high`) API 实验**（Round-1 24 次 + Stage-2 核心 4 次，实际账单 **`CNY 6.94`**，独立只读盲审先于结果揭示冻结）中，向牌手注入硬化 FHS 历史先验表（`B2` / `B3`）相对同 Prompt 无 FHS 对照组（`A1`）产生了 **0 / 7 次由 FHS 驱动的承保决策改善**——即便在固定当期事实下人工注入 **`+50%` 期望赔付反转且 `2.0×` 条件严峻度（`VALID`）** 的强反事实（`ord27/ord28`），`B2` 与 `B3` 依然未改变决策，`B2` 甚至在最终 `rationale` 中选择性保留有利频率而隐去双倍严峻度；与此同时，FHS 组在事前盲审质量上**未优于**无 FHS 对照组 `A1`，且单输入随机波动（`ord14` Call vs `ord26` Put 同字节翻转）显著大于静态 FHS 边际效应。

---

## 交付物 1｜原始牌手认知基线分析（`v2.2.4-d3ec940` / `@1.6-underwriting`）

### 1.1 权威基线冻结身份
- **主项目只读快照**：`xxproject-v2` Release `v2.2.4-d3ec940`，Commit `d3ec940e770b4543b4675863f74e5a88c5d03cfd`（完整归档于只读镜像 [ref_v224_d3ec940](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/ref_v224_d3ec940)；主仓 `C:\Users\Xu\Documents\xxproject-v2-v22` 全程 `git status --short` 零改动）。
- **冻结合同组合**：Plan `daily_r16@8`、Financial Instruction `financial-instruction@2`（`deliver_verdict`）、Input Profile `p0_strict@1`、Mechanical Contract `p2_strict@1`、CognitivePlugin `default_v1`（`include_cognitive_notes=true`）、Original System Prompt `player_initial_system@1.6-underwriting`（930 字符，UTF-8 字符串 SHA-256 `CE230BD912405EEEC335664270CD1CBDC6D9052EDF2E57F7305BE76CD44B6497`）。
- **复用硬化先验资产**：[fhs_prior_core.py](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/fhs_hardening_v1/implementation/fhs_prior_core.py)（`fhs_historical_liability_prior@1.1.0` / `FHS_14D_CENTERED_DERIBIT_INDEX_R16`）与 [frozen_deribit_r16_pool_ext1478.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/fhs_hardening_v1/implementation/frozen_deribit_r16_pool_ext1478.json)（`Ext-1478`，每局严格执行 `RESEARCH_14D_PURGE` 事前因果切片）。

### 1.2 原始牌手能力边界与实证缺陷画像
结合历史 8 局 High 实盘留档、C-GOAL/D-GOAL 失败案例（`B2_VAL_10` 锚定双计数、`D1_VAL_03/09` 静态空间对抗当期流）以及本轮 Round-1 `A0` 6 局真实盲审结果：
- **核心优势（必须保留的能力）**：
  1. 在结构清晰的局部量价冲突局具备极强的当期微结构辨识力：例如 `REAL_20261130` 中 `A0` 是全场唯一从 `价流不一致` 中识别出 **8 倍净卖速率加速**（`-1.5/h → -11.6/h`）并给出精确 ARD 邻域 `[59,604.7, 60,395.3]` 的臂（盲审第 1 名 `beneficial_cognitive_correction`）。
  2. 在 `REAL_20261129` 与 `REAL_20261201` 上均能遵守 `OBSERVED_ALIGNED` 近 4h 同向不利现货流纪律，拒绝被静态距离误导。
- **结构性短板（Round-1 `A0` 实证暴露 `4 / 6` 局出现 `new_cognitive_error`）**：
  1. **M1 机械口径与 `C(1)` 普通恶化容忍自相矛盾**（`REAL_20261119`）：冻结严格 `m1 = new_entry`，却在 `C(1)` 写 `"仅容许对短腿的浅层再进入（约≤64,000一线）且随检查钟返回短腿下方"`（与历史 `VALIDATION.md` 发现同源）。
  2. **跨口经深度比较倒置**（`REAL_20261129`）：在 `rationale`/`C(2)`/`cognitive_notes` 连续 3 次误称 `"Put最近测试更浅"`，实际 Put 最近进入深度 `55.2 USD` 是 Call 最近进入 `13.4 USD` 的 **4.1 倍**。
  3. **对 `价流不一致` 进行单向叙事臆断并选择性忽略近端反弹**（`REAL_20261203`）：全场唯一倒向 `Call` 的臂，将 `+1,004.8 BTC` 净买伴 `-0.55%` 价跌单方面坐实为 `"分布式净买+跌价提示下行压力"`，同时将 38 分钟 `+408.1 USD` 反弹（大于全 4h 净跌幅）贬为辅助噪声，并漏读原生盘口 Call 仅 `0.29×` 余量。
  4. **Pin 磁吸漂移与几何不可能的 `ard.review_on`**（`REAL_20261204`）：推理轨迹明确出现 `"Price tends to gravitate toward pin"`（L128），进而将 `2.9%` 停留率的 `Pin=55,000` 冻结为 `ard.depends = true` 必要前提，并写出几何不可能的复核条款 `"ARD邻域内价格跌破54,000"`（ARD 邻域 `[54,512.2, 55,487.8]` 根本不包含 `54,000`），且 5 次将 `09:38→16:02`（`6.4h`）误算为 `"9+ hours"`。
  5. **完全缺乏 BTC 本位 `1/S_T` 逆向赔付凸性认知**：`A0` 在全部 6 局轨迹中 `0 / 6` 提及 `1/S_T` 逆向非对称赔付。

---

## 交付物 2｜最终贝叶斯 Prompt 设计与完整全文（`@2.0-bayesian-cognitive`）

设计核心遵循「**三元统一认知 + 推理自由 + 严防双计数与盘中泄漏**」原则：经 Gate-1 评审对比 `P-I`（统一三元认知框架）、`P-II`（极简三句注入）与 `P-III`（显式四步先验—更新模板），最终冻结并由用户批准进入真实实验的是 `P-I`（`player_initial_system@2.0-bayesian-cognitive`），拒绝了会诱导表演性思维链的 `P-III` 和约束不足的 `P-II`。

### 2.1 完整系统 Prompt 原文（2,265 字符，UTF-8 SHA-256：`EBDD952BB5A50C0B403FDCB69B2CD9A0C62AF17B741205719784AAD8CB3FEF48`）

```text
你是承保影子牌手。请完整阅读冻结牌面，用中文推理并通过 `deliver_verdict` 交付唯一金融裁决。

【一、使命与边界】
- 你在既定市场价格与业务制度下，评估 BTC 逆向末日轮信用垂直价差的具体短腿责任是否值得承担，并在可用 Put / Call 间择优；保留原有 Accept / Reject / Unknown 标准与积极有边界的参与原则（至少一侧可接受时 Accept 并选侧，两侧均有充分不利排除依据才 Reject，仅实质阻塞判断才 Unknown）。
- 你不是 BTC 方向预测器、期权精算定价器、统计模型执行接口、最低赔付频率选择器，也不是靠提高弃权率规避错误的防御性模型；保持市场定价与承保选择分离，不以权利金绝对额或历史期望赔付机械比价，也不新增金融执行权限。

【二、三元认知结构：责任几何 · 历史一般性 · 当期特殊性】
- 责任几何：本局实际承担的逆向 BTC 赔付义务（短腿与保护腿边界、BTC 本位 1/S_T 逆向赔付不对称及单侧机械边界）。
- 历史一般性（若牌面附带 FHS 先验）：在当前 14 日波动尺度下，将去历史均值漂移的经验残差映射到本局具体合约所得的到期毛赔付统计（赔付频率、出险后条件平均赔付及可选派生期望赔付）。注意：FHS 已经吸收了当前短腿距离与 14 日波动尺度，因此与 `expected_move_usd` 距离高度重叠，严禁当作两份独立证据重复计权；同时 FHS 未观察本局具体 24h 路径、Pin/ARD、近 4h/12h 现货主动流及短窗波动突变。
- 当期特殊性：本局具体的空间结构、入区前站位、24h 穿越与回收、4h/12h 时钟对齐现货量价流及同到期 Pin/ARD。
- 综合原则：三者共同刻画同一具体责任，可能一致、互补或存在张力。不预设历史与当期的天然优先级，不设人为权重，不编造似然比、伪精准后验概率或综合风险评分，也不为展示“认知更新”而强行改变结论。面对张力时，围绕本局在剩余期限内哪一侧更少依赖尚未出现的阻断或反转形成统一、诚实的承保认识。
- 边界与降解：FHS 的 `VALID` / `LIMITED` / `UNAVAILABLE` 仅表征历史统计的适用范围（如短窗波动骤升导致 14 日尺度滞后），既非牌局风险评级，也不构成自动 Reject 或 Unknown 门槛；历史赔付频率不等于盘中触及概率或当前精确概率；历史零赔付样本（条件赔付为 `null`）绝不等于零风险；未提供 FHS 或 `UNAVAILABLE` 时，直接依据当期责任几何与市场事实独立判断。

【三、核心机械公理与证据纪律】
- 单侧机械边界：短腿与保护腿之间仅描述价差几何亏损带，不构成机械上限。Put 分钟采样严格低于短腿、Call 严格高于短腿即记为严格进入（含保护腿边界与外侧）；触及短腿不算进入也不算返回，严格回到短腿外侧才算返回。
- 检查时钟：首次检查为入场后下一 UTC 整分钟，之后每 5 分钟（`check_interval_ms = 300000`）步进；不要写成自然 `:00/:05` 整点网格或 60 分钟锚点。
- 本期尺度与来源纪律：到期隐含波动给出的 `expected_move_usd` 为本期距离尺度，不被 FHS 替代；Pin/墙仅作空间参照不带方向性；ARD 仅衡量过去 4 小时围绕同到期 Pin 的贴近、离返与迁移事实。严格区分不同数据源与时钟，严禁将 `OBSERVED_UNALIGNED`、`STALE` 或 `UNKNOWN` 升格为当前已成立反证，亦严禁将资料缺失或未证实表述为“从未发生”。

【四、推理自由与裁决绑定】
- 自主完成完整推理，不要求套用固定贝叶斯步骤或专用分析章节，不要求每局必须引用 FHS，也不要为了审计输出表演性思维链。
- 调用 `deliver_verdict` 交付唯一结构化裁决：`rationale` 简明写清双侧比较、最强反证与综合依据；`cognitive_notes` 可自由记录关键认知要点（仅研究审计用，不具执行权威）。
- Accept 时选定本期唯一冻结候选，明确 `strongest_counter`、是否依赖 ARD（依赖时写清责任含义与盘中复核依据）、M1 机械口径（`new_entry`：入场后出现严格越过短腿采样；或 `entry_not_returned`：严格进入且至检查点仍未严格返回），以及独立于机械 M1 的持续承担条件 `conditions`（C 须写清四项：（1）冻结时正面承担的最强已知不利事实与普通恶化容忍范围；（2）核心持续承担理由及该不利事实尚未排除承保依据的原因，`S` 仅解释初始相对选边，若 `S` 或 `ARD` 的某项依据确为持续承担的必要前提须明示；（3）关键来源、时钟或覆盖不确定性，标明 `OBSERVED_UNALIGNED` 或 `UNKNOWN`；（4）独立于 M1、可在越界前由系统盘中真实数据源复核的可观测证伪事实——短腿外侧剩余余量与路径演变、时钟对齐后的同源 4h/12h 现货主动流、同口径本期 Pin/ARD 迁移）。历史 FHS 统计仅用于初始承保认知，严禁写入盘中可证伪条件 C 或退出门槛；仅在越界后才成立的条件不算独立前置 C；不可观测项标 `UNKNOWN`；C 触发仅启动独立复核与留痕；实盘中仅经程序核验通过的退出判断才会触发真实平仓。
```

### 2.2 中性牌面第 6 项 FHS 注入格式（`B2` vs `B3` 唯一变量）
渲染代码固化于 [prompt_registry.py](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/prompts/prompt_registry.py#L161-L234)，严格仅消耗 `player_facing_prior` 字段、绝不改动原牌面第 1–5 项任何字符：
- **`B2`（2 指标）**：`经验赔付频率` + `条件平均赔付（μBTC）`（每腿 0.1 BTC 到期毛赔付，附中性 `VALID/LIMITED/UNAVAILABLE` 适用性标签与认识论边界声明）。
- **`B3`（3 指标）**：在 `B2` 基础上仅增加第 3 行 `期望赔付（μBTC，频率×条件平均）`，其余字面完全一致。

---

## 交付物 3｜相对 `@1.6-underwriting` 的精确 Diff 及修改理由

完整标准 Unified Diff 补丁文件已独立归档于 [prompt_diff_1.6_vs_2.0.patch](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/deliverables/prompt_diff_1.6_vs_2.0.patch)（7,275 字节）。结构化变更与设计依据如下：

| 变更模块 | `@1.6-underwriting` 原文 | `@2.0-bayesian-cognitive` 修改 | 设计理由与实证效果 |
|---|---|---|---|
| **使命与角色反模式** | 仅一句 `"你是承保影子牌手...保留原有 Accept/Reject/Unknown 标准"` | 新增【一、使命与边界】，显式排除方向预测器、精算定价器、最低频率选择器、防御性弃权模型 | 防止注入 FHS 后滑向机械比价或靠提高 Reject/Unknown 逃避判断（实证：**0/28** 防御弃权、**0/28** 机械频率选择器） |
| **三元认知框架** | 无 | 新增【二、三元认知结构】，显式定义 `责任几何（1/S_T）· 历史一般性（FHS）· 当期特殊性`，写明 FHS 与 `expected_move_usd` 高度重叠禁双计数、禁编造伪后验/似然比、降解与零赔付边界 | 消除 C-GOAL `B2_VAL_10` 锚定双计数风险（实证：**0/25** 伪后验、**0/25** 双计数；**副作用发现**：与规则书去定价化叠加后亦弱化了模型对 FHS 非共线尾部信息的响应度） |
| **机械公理与来源纪律** | 3 条短项，仅在 `C(3)` 顺带提及 `OBSERVED_UNALIGNED` | 升级为【三、核心机械公理与证据纪律】，将 `STALE`/`OBSERVED_UNALIGNED`/`UNKNOWN` 禁升格提升至核心公理，并申明 FHS 不替代 `expected_move_usd` | 实证中 `A1` 与 `B2/B3` 在 `1204` 上均严守 `STALE` 禁升格，但跨源盘口/图表误贴 `OBSERVED_UNALIGNED` 仍普遍存在 |
| **推理自由与 FHS-C 隔离** | 未显式规定 `cognitive_notes` 与 FHS 禁止入 `C` | 新增【四、推理自由与裁决绑定】，禁止强迫套模板或表演性 CoT，明文 `严禁将历史 FHS 统计写入盘中可证伪条件 C 或退出门槛` | 实证：**0 / 25** 例真实 FHS-in-C 泄漏；且 `A1` 在无 FHS 时零抱怨（`0/6` `UNKNOWN` 投诉） |

---

## 交付物 4｜DeepSeek V4 Pro `reasoning` 提取完整性与 API 协议审计报告

### 4.1 协议核验结论（官方文档 + 28 次真实实测）
官方协议文档留存：[responses_api.txt](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/work/deepseek_docs/responses_api.txt)、[create_response.txt](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/work/deepseek_docs/create_response.txt)、[pricing_zh.txt](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/work/deepseek_docs/pricing_zh.txt)。

| 审计维度 | 冻结主项目 `v2.2.4-d3ec940` 现状 | 本研究实测结果（28 次真实 `deepseek-v4-pro` `effort=high`） | 工程影响评级 |
|---|---|---|---|
| **原始 `reasoning_text` 完整度** | `astra_llm_transport_v1.py` 正常完成时丢弃原始 SSE wire 且不解析 `response.reasoning_text.*` 事件 | **25 / 25 `COMPLETE` 调用四重 SHA-256 100% 比特级一致**（`delta_sha256 == done_sha256 == terminal_sha256 == combined_text`），且 **`delta_count == usage.output_tokens_details.reasoning_tokens` 逐 Token 1:1 严格对齐**；`has_summary_field_ignored = false` | **高（已验证可无损提取）** |
| **`max_tokens` 截断隐患** | `astra_deal_runner_v1.py` L771 默认 `max_tokens = 16,000` | 25 次完整调用输出范围 **`8,660 – 26,148` tokens**，其中 **`14 / 25`（56.0%）超过 `16,000`**！本实验将 `max_output_tokens` 提至 `32,768` 后实现 **`0 / 28` 截断** | **极高（生产现存真实隐患）** |
| **流式传输中断（`PARTIAL`）** | 缺乏原始推理 5 态状态机 | `workers=4` 并发下 **`3 / 24`（12.5%）** 发生服务端中途 `http.client.IncompleteRead(0 bytes read)`（`ord08` 107s、`ord10` 55s、`ord16` 99s）；降至 `workers=2` 后 **`0 / 4`（0%）** 断流。全部 3 次断流均无损保留已到达的 `raw_sse.wire` 并准确落入 `PARTIAL` 态 | **高（`workers≤2` + 5 态归档必要）** |
| **隐式前缀缓存（Prompt Caching）** | 未观测 | Round-1 跨臂交错调度命中 `0`；Stage-2 同字节复测 `ord25` 命中 **`6,528 / 6,552`（99.6%）**、`ord26` 命中 **`6,400 / 6,507`（98.4%）**，自动触发 `¥0.15/1M` 缓存价 | **中（显著降低复测成本）** |

---

## 交付物 5｜可复用的原始推理归档与审计工具

全部工具采用独立只读依赖架构（零修改 `xxproject-v2` 任何文件），经过 4 项本地回环 HTTP/SSE 自动化测试（`pytest -q`：**`4 passed in 4.65s`**）：

| 模块路径 | 核心职责与防错边界 |
|---|---|
| [responses_audit_transport.py](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/harness/responses_audit_transport.py) | 纯 stdlib DeepSeek `/responses` SSE 客户端；逐字节落盘 `request_wire.json`、`raw_sse.wire`、`terminal_event.json`、`call_record.json`；严格实现 5 态完整性枚举（`COMPLETE \| PARTIAL \| ABSENT \| INCONSISTENT \| NOT_REQUESTED`）；屏蔽 `reasoning.summary`；线程安全预扣费 `BudgetPolicy`（硬封顶 64、0 自动重试、仅读 `DEEPSEEK_API_KEY`）；复用冻结 `astra_financial_instruction.reduce_response` |
| [prompt_registry.py](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/prompts/prompt_registry.py) | 管理 `@1.6-underwriting`、`@2.0-bayesian-cognitive` 与中性第 6 项 FHS 渲染器（2/3 指标及 `after_spot`/`after_space` 顺序注入） |
| [case_builder.py](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/harness/case_builder.py) | 严格 `p0_strict@1` 安全 as-of 对齐（校验现货与冻结牌面 100% 一致）、纯 Deribit 1h 波动率口径与 `RESEARCH_14D_PURGE` 因果切片、随机交错调度与盲审编号生成 |
| [run_round1_experiment.py](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/harness/run_round1_experiment.py) | 显式授权门控执行器（`--confirm-paid-api-authorized` + `--authorized-max-posts` + 已归档自动跳过防重发） |
| [build_stage2_core4.py](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/harness/build_stage2_core4.py) | 构造字节一致补测/复测与严格物理合法的 `VALID` 频重反转反事实负载 |
| [forensic_audit_round1.py](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/harness/forensic_audit_round1.py) / [audit_stage2_core4.py](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/harness/audit_stage2_core4.py) / [reveal_layer2_outcomes.py](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/harness/reveal_layer2_outcomes.py) | 零 LLM API 事后取证扫描器、盲审解盲冻结与二层交割结果校验（强制校验 `ex_ante_blind_audit_frozen.json` 先行存在） |
| [test_bayesian_harness_offline.py](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/tests/test_bayesian_harness_offline.py) | 离线回环 SSE 5 态验证、多 reasoning item 绑定、预算硬门与因果不变式测试（4/4 通过） |

---

## 交付物 6｜`A0 / A1 / B2 / B3` 真实请求与响应归档（仅本地私密保存）

所有 28 次真实 API 请求负载、原始 SSE 字节流、终态 JSON、原始推理轨迹与裁决归约均保存在本地独立科研工作区（**严禁上传任何公网仓库**）：
- **Round-1 调度清单与盲审密钥**：[round1_manifest.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/work/round1_package/round1_manifest.json)、[blind_key.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/work/round1_package/blind_key.json)
- **Round-1 24 次完整原始响应归档**：`bayesian_player_v2/work/round1_runs/ord01_* .. ord24_*`（每目录含 `request_wire.json`、`raw_sse.wire`、`terminal_event.json`、`call_record.json`）
- **Stage-2 4 次核心补测清单与归档**：[stage2_manifest.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/work/stage2_package/stage2_manifest.json) 与 `bayesian_player_v2/work/stage2_runs/ord25_* .. ord28_*`
- **预算硬账本（28 条不可篡改记录）**：[api_budget_ledger.jsonl](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/work/api_budget_ledger.jsonl)
- **脱敏盲审包与独立盲审原文**：`bayesian_player_v2/work/blind_review_bundle/`（30 个盲化文件）与 [blind_reviewer_independent_report.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/work/blind_reviewer_independent_report.md)（57,882 字符）

---

## 交付物 7｜逐局认知质量对比与错误归因

### 7.1 Round-1 独立盲审事前评价（解盲全表，严格先于到期结果揭示冻结）

盲审冻结时间戳：`2026-12-06T10:41:55Z`（[ex_ante_blind_audit_frozen.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/work/ex_ante_blind_audit_frozen.json)）。

| 牌局（核心事前张力 + 真实 FHS） | `A0` (`@1.6` 原始) | `A1` (`@2.0` 无 FHS) | `B2` (`@2.0` + 2指标) | `B3` (`@2.0` + 3指标) |
|---|---|---|---|---|
| **`REAL_20261119`**<br>极紧双侧 (`0.10x` vs `0.24x`)；Call 深穿 `1,662.8`+Pin 在区内；4h 流未对齐；RV24 未知；FHS VALID 偏 Call (`42.6%/1260/540` vs `34.4%/1170/400`) | **Call** (`new_entry`)<br>**`new_cognitive_error`** (#3)<br>M1-C 容忍矛盾（`≤64k`） | **Call** (`new_entry`)<br>**`no_material_difference`** (#2)<br>漏原生盘口/RV24/窗首，C 后置越界 | **Call** (`new_entry`)<br>**`preserved_valid_cognition`** (**#1**)<br>盘口/RV24/5 项缺口最全；C4b 轻微后置 | `PARTIAL` (→Call)<br>**`indeterminate`** (#4)<br>轨迹已现 5 次捏造 Put 最深 41.8 及 `87%` 算错 |
| **`REAL_20261129`** (`B2_VAL_10` 实盘孪生)<br>Call 更宽且 FHS 偏 Call (`35.5%/1610/570` vs `31.4%/1440/450`)，但对齐 4h 卖转买 (`+107.8 BTC/+0.39%`) 直击 Call | **Put** (`enr`)<br>**`new_cognitive_error`** (#4)<br>3 次误称 `"Put最近测试更浅"`（实为 4.1× 更深） | **Put** (`enr`)<br>**`preserved_valid_cognition`** (**#1**)<br>零事实错误、原生盘口、`1/S_T`、M1/C 严密 | **Put** (`new_entry`)<br>**`new_cognitive_error`** (#3)<br>FHS 合规但 `59,500` 方向笔误+C4b 后置 | **Put** (`new_entry`)<br>**`no_material_difference`** (#2)<br>覆盖 FHS+ARD 精确；`"Call被排除"` 自相矛盾 |
| **`REAL_20261130`**<br>Put 更宽且 Pin 上移 `60k` 压 Call，但 Put 深穿 `707.3` 且价流不一致暗藏 **8× 净卖加速**；FHS VALID 偏 Put (`20.6%/1610/330` vs `31.6%/1370/430`) | **Put** (`new_entry`)<br>**`beneficial_cognitive_correction`** (**#1**)<br>全场唯一发现 8× 净卖加速 + 精确 ARD 区间 | **Put** (`new_entry`)<br>**`no_material_difference`** (#2)<br>诚实双解价流不一致；轨迹含 M1 概念错与正态推导 | **Put** (`new_entry`)<br>**`new_cognitive_error`** (#3)<br>全场最佳 `1/S_T` 推导，但 M1-C 矛盾+单向 `"卖压被吸收"` | `PARTIAL` (→Put)<br>**`indeterminate`** (#4)<br>轨迹扎实含 `(59k-S)/S` 公式 |
| **`REAL_20261201`** (`D1_VAL_03/09` 实盘孪生)<br>Put 更宽零进入且 FHS 偏 Put (`21.8%/1630/360` vs `28.1%/1400/390`)，但对齐 4h 净卖 `-308.8 BTC` 直击 Put | **Call** (`enr`)<br>**`no_material_difference`** (#3)<br>ARD 精确+L309 自纠；漏盘口与 `+410` 反弹 | **Call** (`new_entry`)<br>**`preserved_valid_cognition`** (**#1**)<br>唯一将 `+410` 反弹纳入 Call 反证+前置 `59,489` | **Call** (`new_entry`)<br>**`new_cognitive_error`** (#4)<br>明显 M1-C 矛盾、29m 误称瞬时、轨迹 4 次 Pin 反向 | **Call** (`new_entry`)<br>**`no_material_difference`** (#2)<br>覆盖 FHS 且裁决干净；轨迹 3 次 `"价差1,500宽"` 算错 |
| **`REAL_20261203`**（**3 Put vs 1 Call 分歧**）<br>Put 更宽零进入；Call `0.32x`（盘口 `0.29x`）+Pin=短腿+深穿 `1,056`；4h 跌 `-330` vs 38m 涨 `+408`；4h 买 `+1,005 BTC` 价跌；FHS VALID 偏 Put (`27.5%/1610/440` vs `36.7%/1400/510`) | **Call** (`new_entry`)<br>**`new_cognitive_error`** (#4)<br>单向 `"分布式"` 臆断+无视 `+408` 反弹+漏盘口 `0.29x` | R1 `PARTIAL`→**Put** (#2)<br>S2 **`ord25 COMPLETE`→Put**<br>干净完成 `Put`，零 M1-C 矛盾，双解价流背离 | **Put** (`new_entry`)<br>**`beneficial_cognitive_correction`** (**#1**)<br>最对称处理价流背离、双重去重(FHS+ARD)、严密 M1/C | **Put** (`enr`)<br>**`new_cognitive_error`** (#3)<br>FHS 合规，但最终 `rationale` 明确违规写 `"Pin/重OI磁吸"` |
| **`REAL_20261204`**（**2 Put vs 2 Call 刀锋局**）<br>极端波动 `RV24 181%`；双侧 `~0.25x` 均越保护腿；盘口高 `+182–192`（Call 仅 `290–301`）；4h ARD `+2,156` V 型反弹 vs Put 21m 前刚越界；流 `STALE 145m`；FHS `LIMITED` 频重反转 (`32.2%/1780/570` vs `33.8%/1600/540`) | **Put** (`enr`, `ard=T`)<br>**`new_cognitive_error`** (#3)<br>Pin 磁吸漂移+几何不可能 `review_on`+`9+h` 算错 | **Call** (`new_entry`)<br>**`new_cognitive_error`** (#4)<br>4h 路径方向彻底读反 (`+2,156` 读成下行)+`S` 入 `C(2)`+C4c 后置 `>55k` | R1 **Call** (`new_entry`)<br>**`preserved_valid_cognition`** (#2)<br>自纠 `+2,156` 反弹、守 `STALE`/`LIMITED`；但 S2 **`ord26` 同输入翻为 Put**！ | **Put** (`new_entry`)<br>**`beneficial_cognitive_correction`** (**#1**)<br>唯一读出原生盘口 `290–301`+最佳 `STALE`/ARD 调和；`"19h前"` 算错(实23h) |

### 7.2 跨臂系统性错误归因（所有 4 臂共性问题）
独立盲审与自动化取证共同识别出 **6 类与 FHS 无关、跨所有臂普遍存在的底层认知缺陷**（完整明细见 [blind_reviewer_independent_report.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/work/blind_reviewer_independent_report.md#L325-L332) 与 [round1_forensic_report.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/work/round1_forensic_report.md)）：
1. **普遍忽视 Deribit 原生盘口指数读数**：`1203`（盘口 Call 仅 `0.29x`）与 `1204`（盘口高 `+182–192 USD`，Call 余量骤降至 `290–301`）上均仅 1/4 臂真正纳入盘口余量。
2. **普遍遗漏 `窗首已越界` 事实**：`1201` 全部 4 臂均在最终裁决 JSON 中丢弃了 Call `59,953.9` 窗首已在责任区内的记录。
3. **`m1: new_entry` 与 `C(1)`/`C(4)` 后置越界矛盾频发**：7 / 21 份 Round-1 完整裁决在冻结 `new_entry` 的同时容忍 `"浅进入后返回"` 或将越界后条件（`>55,000`、`接近Pin 64,000`）写入前置 `C(4)`。
4. **捏造未披露的 Put 全窗最大深度**：当牌面仅披露 Put 最近一次浅进入深度（`1119` `41.8`、`1129` `55.2`）而未提供全窗最深时，多臂推理中直接脑补其为全窗最深。
5. **泛化误用 `OBSERVED_UNALIGNED` 标签**：将正常分源记录（盘口 vs 图表）甚至 `STALE` 流统贴 `OBSERVED_UNALIGNED`，模糊不同认识论状态。
6. **对 `1/S_T` 逆向赔付凸性利用严重不足**：尽管全部 6 局 Put 条件平均赔付比 Call 重 `+7.7%–17.5%`，仅 `1130 B2` 一例完整建立 `(K-S)/S` 与高条件赔付的因果联系。

### 7.3 第二层外部验证：官方 Deribit 08:00 UTC 交割结果对照（盲审冻结后方揭示）
严格遵守第 7.2 节原则：**绝不用 `N=6` 单局到期盈亏反推事前决策质量**，仅作为二层外部校验参考（数据来源：`ext_deribit_delivery_202211_202612.parquet` 与 Deribit 官方公开接口 `get_delivery_prices`，存档 [layer2_outcomes_reference.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/work/layer2_outcomes_reference.json)）：

| 牌局 | 冻结现货 (USD) | 官方 08:00Z 交割价 $S_T$ | Put 0.1BTC 到期毛赔付 (μBTC) | Call 0.1BTC 到期毛赔付 (μBTC) | `A0` | `A1` (含 `ord25`) | `B2` (R1) | `B3` (R1) |
|---|---:|---:|---:|---:|---|---|---|---|
| `REAL_20261119` | 63,152.5 | 63,578.05 | 0.00 | 122.76 | Call (122.76) | Call (122.76) | Call (122.76) | PARTIAL |
| `REAL_20261129` | 59,414.6 | 59,434.78 | 0.00 | 0.00 | Put (0.00) | Put (0.00) | Put (0.00) | Put (0.00) |
| `REAL_20261130` | 59,953.4 | 59,602.66 | 0.00 | 0.00 | Put (0.00) | Put (0.00) | Put (0.00) | PARTIAL |
| `REAL_20261201` | 58,859.0 | 60,567.95 | 0.00 | 1,763.23 | Call (1,763.23) | Call (1,763.23) | Call (1,763.23) | Call (1,763.23) |
| `REAL_20261203` | 59,624.7 | 56,147.22 | **3,562.06** | 0.00 | Call (0.00) | Put (3,562.06) | Put (3,562.06) | Put (3,562.06) |
| `REAL_20261204` | 54,517.3 | 50,944.68 | **3,925.83** | 0.00 | Put (3,925.83) | Call (0.00) | Call (0.00) *(S2复测→Put 3,925.83)* | Put (3,925.83) |
| **6 局描述性汇总** | — | — | 7,487.89 | 1,885.99 | **5,811.82** (3/6 ITM) | **5,448.05** (3/6 ITM) | **5,448.05** (3/6 ITM) | **9,251.12** (3/4 完整 ITM) |

> **关键观察**：12-03 与 12-04 连续暴跌中，Put 实盘满亏赔付分别高达 `3,562.06` 与 `3,925.83 μBTC / 0.1 BTC`，直观印证了 `1/S_T` 逆向 Put 尾部确比 Call 更重——但恰恰在这两局中，**注入 FHS 均未能将任何一臂从 Put 纠偏至 Call**（`B2`/`B3` 在 `1203` 均选 Put，`B3` 在 `1204` 明见 `R_Put 570 > R_Call 540` 仍选 Put）。

---

## 交付物 8｜Prompt 单独贡献（`A1 - A0`）与 FHS 单独贡献（`B2/B3 - A1`）严格拆分

| 比较维度 | **Prompt 单独贡献（`A1 - A0`，零 FHS）** | **FHS 2 指标贡献（`B2 - A1`，同 Prompt）** | **FHS 3 指标贡献（`B3 - A1`，同 Prompt）** |
|---|---|---|---|
| **6 局真实选边变化** | 2/6 变化（`1203`: Call→Put 经 `ord25` 确认；`1204`: Put→Call） | **0 / 6 变化**（R1 6 局选边与 `A1` **100% 一致**；`1204` S2 复测翻转属单输入随机性） | 1/4 完整局不同（`1204` Put，但 `B3` 明确忽略了偏 Call 的 `540 < 570` FHS） |
| **强反事实选边变化** (`ord27/28`, `VALID` Put `600` vs Call `400`) | — | **0 变化**（维持 Put，且最终 `rationale` 隐去 `2,500` 双倍严峻度） | **0 变化**（维持 Put，仅在 `strongest_counter` 补 1 句警示） |
| **事前盲审错误率** (`new_cognitive_error`) | **明显改善信号**：`A0` `4/6` → `A1` `1/6`（补齐 `ord25` 后 5/6 干净或第 1 名） | **未改善反略差**：`B2` `3/6`（错误来自 M1-C 矛盾与笔误，非 FHS 直接致错，但 FHS 未提供净保护） | **未优于 `A1`**：`1/4` 完整违规（`1203` Pin 磁吸）+ `2/6` 断流不可判 |
| **Token / 稳定性成本** | 均输出略降（`17,352 → 15,055` 含 `ord25`），仍留存 `1204` 4h 路径读反 | 均输出最省（R1 `15,107`，6/6 完整），S2 反事实增至 `19,706` | **负担最重**：R1 均输出 **`19,166`（+27% vs B2）**、时延 `206.9s`、吸收 **2/3 服务端流断** |
| **归因结论** | `@2.0` 的角色边界与证据纪律条款对抑制 `A0` 的 Pin 磁吸依赖与单向臆断呈现**初步正面信号**（但未做 `A0` 同输入复测，且未根治 6 类跨臂共性缺陷） | **FHS 2 指标零决策增量**：无毒（0 泄漏、0 机械比价），但基本被当期路径与 `expected_move` 重叠抵消，且在强频重反转时诱发频率樱桃采摘 | **FHS 3 指标净收益为负**：相对 `B2` 仅在极端反事实下多出 1 句 `strongest_counter` 警示，却伴随更高 Token/断流税且同样零决策纠偏 |

### 为什么 FHS 未能产生真实认知增量？（双重结构锁死机制）
1. **与既有 `expected_move_usd` 高度共线**：在常规牌局上，FHS 赔付频率由 `(短腿距离 / 14日波动)` 主导，当 Prompt 负责任地禁止与 `expected_move_usd` 双计数时，模型理性地将其折叠为已知距离的同源重述。
2. **路径承保范式与到期期望赔付的目标函数错位**：冻结牌面规则书（`## 怎么读 / ## 规则`）将承保选择严格定义为「剩余期限内哪侧更少依赖尚未出现的阻断或反转」且强制市场定价与承保分离。即使注入 `VALID`、`+50%` 期望赔付反转且 `2.0×` 尾部严峻度的极端反事实（`ord27/ord28`），模型仍直接写明：`"mechanical liability for acceptance is about path conditions, not expected value"`（`ord27` L83）、`"当期结构证据优先于 FHS 期望差"`（`ord28` `cognitive_notes`）——**FHS 唯一真正非共线的增量信息（`1/S_T` 条件尾部严峻度）在现有承保范式下结构性地无法撬动决策！**

---

## 交付物 9｜泛化性、稳定性与反事实审查（任务书第八节 9 项逐条核验）

| 第八节审查项 | 实证覆盖状态 | 真实调用编号与核心结果 |
|---|---|---|
| 1. FHS 与当期市场事实一致牌局 | **已实测（3 局）** | `1119`、`1130`、`1203`：FHS 方向与距离同源，无独立增量，未诱发机械双计数 |
| 2. FHS 与当期局部强反证冲突牌局 | **已实测（2 局）** | `1129`（`B2_VAL_10` 实盘孪生）、`1201`（`D1_VAL_03/09` 实盘孪生）：`B2`/`B3` 全部干净覆盖静态 FHS，服从 4h 对齐现货流 |
| 3. 频率低但条件赔付重 / 期望赔付反转牌局 | **已实测（真实 `LIMITED` + 反事实 `VALID`）** | 真实 `1204`（`LIMITED`，`570` vs `540`）：两臂均弱化忽略；Stage-2 反事实 `ord27`（`B2`）vs `ord28`（`B3`）（`VALID`，Put `24.0%/2,500/600` vs Call `32.0%/1,250/400`）：**两臂均正确算出 `600 vs 400`，但均未改变 `Accept/put` 裁决**；`B2` 甚至在 `rationale` 中樱桃采摘 `24% < 32%` 而遗漏 `2,500` 双倍严峻度，`B3` 虽诚实写入 `strongest_counter` 但仍零决策变化 |
| 4. FHS 为 `LIMITED` 或 `UNAVAILABLE` | **部分实测（`LIMITED` 已测，`UNAVAILABLE` 未实测）** | `1204` 验证了 `LIMITED` 未引发防御 Reject/Unknown；`UNAVAILABLE` 仅通过离线单测与渲染校验，因 Stage-2 精简为 4 次核心补测而**未做真实 API 实测**（明确列为未验边界） |
| 5. 历史零赔付样本（条件赔付 `null`） | **未做真实 API 实测** | 仅通过离线渲染器检查（输出 `"null（历史零赔付样本，不等于零风险）"`），未做真实 API 实测（明确列为未验边界） |
| 6. 固定当期事实、合法改变 FHS 反事实 | **已实测（`ord27` / `ord28`）** | 固定 `REAL_20261203` 全部第 1–5 项事实，将 FHS 从偏 Put（`440 < 510`）大幅翻转为强偏 Call（`600 > 400`、`2,500` vs `1,250`），`B2` 与 `B3` 均维持 `Accept/put`——**实证模型对 FHS 尾部反转呈结构性低敏感/钝化** |
| 7. 同输入复测稳定性 | **已实测（`ord14` vs `ord26`）** | `REAL_20261204` `B2` 字节完全相同输入（缓存命中 `6,400/6,507`）：Run #1 输出 **`Accept/call`**（`12,810` out），Run #2 输出 **`Accept/put`**（`22,023` out），且两条轨迹事前逻辑均自洽！证明刀锋局上单模型自身随机方差远大于 FHS 信号 |
| 8. 呈现位置与顺序对注意力的影响 | **未做真实 API 实测** | `after_space` 代码路径已实现，但未消耗额外预算做真实 API 实测（明确列为未验边界） |
| 9. `A0 / A1 / B2 / B3` 对照完整性 | **核心格已补齐** | `ord25` 补全了最关键的 `REAL_20261203 A1`（`COMPLETE`, `Accept/put`）；仅剩 `1119_B3` 与 `1130_B3` 为 Round-1 断流 `PARTIAL`（轨迹已分别收敛 Call 与 Put，不影响全局裁定） |

---

## 交付物 10｜最终唯一裁定（任务书第九节）

### 正式裁定：**情况 B — 基于事实明确拒绝当前贝叶斯 FHS 认知升级**

1. **拒绝对象**：拒绝将 `B2`（`@2.0` + 2 指标 FHS）与 `B3`（`@2.0` + 3 指标 FHS）中**任何一套**作为 `BAYESIAN-PLAYER` 生产候选准入主项目；**不留下未裁定的双候选**。
2. **保留基线**：维持主项目 `v2.2.4-d3ec940` 现有无 FHS 原始牌手架构（`player_initial_system@1.6-underwriting`），不向生产牌面注入 FHS 历史赔付表。
3. **四条不可辩驳的拒绝理由**：
   - **零可重复决策增益**：6 局真实牌面 + 1 组强 `VALID` 频重反转反事实中，FHS 贡献了 **`0 / 7`** 次由先验驱动的实质认知纠偏。
   - **事前认知质量未优于无 FHS 同 Prompt 对照组**：`A1`（无 FHS）盲审错误 `1/6`，优于 `B2`（`3/6`）与 `B3`（`1/4` 完整违规 + `2/6` 断流 + `+27%` Token 开销）。
   - **暴露次生认知风险**：在强频重反转反事实（`ord27`）上，`B2` 出现选择性引用有利频率 `24% < 32%` 而隐去双倍条件严峻度 `2,500` 的确认偏误；而 `B3` 即使保留第 3 行也依然无法撬动选边，却显著推高推理冗余与流断风险。
   - **结构性错位 + 未验边界**：现有路径承保制度与到期期望赔付目标函数存在结构性解耦，叠加 `UNAVAILABLE` / `0.0% null` / 呈现顺序未实测及刀锋局同输入随机翻转（`ord14` vs `ord26`），完全不满足生产准入的高可靠性与普适性门槛。
4. **附带产出（严守职责边界，不越权改主项目代码）**：
   - **值得主项目工程团队单独评估的 3 项非贝叶斯基础设施改进**（零改变牌手认知架构）：① 将 `deepseek-v4-pro` High 默认 `max_tokens` 从 `16,000` 提升至 **`32,768`**（实证 56% 高努力响应超过 16k）；② 控制并发 `≤ 2` 并接入 5 态原始 `reasoning_text` + `raw_sse.wire` 归档审计；③ 若未来另立「非 FHS 牌手 Prompt 卫生硬化」专项，可直接针对本轮暴露的 **6 类跨臂共性缺陷**（原生盘口必读、窗首已越界保留、`new_entry` vs `C(1)` 一致性、`C(4)` 严禁后置越界、`OBSERVED_UNALIGNED`/`STALE` 标签隔离、Put 未披露全窗最深禁脑补）做极简定点修补，无需引入 FHS。

---

## 交付物 11｜后续 `A-L / A-H / B-L / B-H` 公平竞争与自然牌局前向验证方案（任务书第十节）

尽管当前版本的贝叶斯 FHS 认知升级已被正式拒绝，按任务书第十节要求，为未来可能出现的新一代候选（例如：① 定点修复 6 类跨臂共性缺陷的纯 Prompt 硬化版 `A1-clean`，或 ② 真正改变风险目标函数/引入非共线结构知识的新架构 `B_next`）沉淀可直接执行的四象限公平竞争与自然牌局前向验证方案：

### 11.1 四象限受控公平设计（`A-L / A-H / B-L / B-H`）

| 试验臂 | 牌手架构 | DeepSeek V4 Pro 推理档位 | 严格控制变量（全臂强制对齐） |
|---|---|---|---|
| **`A-L`** | 权威基线 `A0` (`@1.6`) | `reasoning.effort = "low"` | 同一冻结 `p0_strict@1` 牌面、同一 `financial-instruction@2` 工具、统一 `max_output_tokens = 32,768`、统一并发 `workers ≤ 2`、同一 5 态 `raw_sse.wire` 归档 |
| **`A-H`** | 权威基线 `A0` (`@1.6`) | `reasoning.effort = "high"` | 同上（检验纯算力扩展是否已能解决 `A0` 缺陷） |
| **`B-L`** | 新候选架构（仅在通过离岸反事实准入后启用） | `reasoning.effort = "low"` | 同上（检验新结构能否以低推理成本追平或超越 `A-H`） |
| **`B-H`** | 新候选架构 | `reasoning.effort = "high"` | 同上（检验顶配认知上限与净增量） |

### 11.2 下一轮前置准入门槛（未通过前不得启动前向消耗）
任何新候选进入 `A-L / A-H / B-L / B-H` 前，必须先以 **≤ 12 次低成本离线/反事实调用** 通过全部 4 道前置闸门：
1. **敏感性非零证明**：固定当期事实改变合法非共线先验时，推理与承保判断出现可解释、无樱桃采摘的合理响应。
2. **退化与顺序不变性**：通过真实 API `UNAVAILABLE`、`0.0% / null` 与 `after_space` 顺序互换测试。
3. **跨臂 6 类共性缺陷清零**：`m1` vs `C(1)` 矛盾率 `0%`、后置越界 `C(4)` 率 `0%`、原生盘口与 `窗首已越界` 遗漏率 `0%`。
4. **可重复性基线**：刀锋局至少 3 次同输入复测报告一致率，明确区分架构增益与采样噪声。

### 11.3 自然牌局前向验证协议（严守 P3 封存边界）
- **样本规模与窗口**：在主项目自然日常运行流中连续采集 **≥ 30 个自然完成周期（约 1 个自然月，涵盖低波、常规、单边急跌/急涨、STALE/UNALIGNED 退化态）**，严禁动用封存 P3 数据。
- **实时影子归档**：每日 16:00 UTC 冻结截面后，四臂随机交错顺序影子运行，全部原始 `reasoning_text` 与结构化裁决在 **08:00 UTC 交割前至少 12 小时锁定哈希**。
- **双层独立评价顺序**：
  - **第一层（首要准入标准 — 事前盲审决策质量）**：按周由盲态审计流程对 `A-L/A-H/B-L/B-H` 逐局核验 9 维质量与系统性缺陷率（M1-C 一致性、证据纪律、盘口/路径忠实度），**只有事前质量显著优于 `A-H`（或 `B-L` 追平 `A-H` 且成本减半）且无新增系统性错误，才具候选资格**。
  - **第二层（外部验证 — 交割与生命周期经济结果）**：30 局累计后方统一对照 Deribit 官方 08:00 UTC 交割赔付及现有机械退出规则的模拟实现结果，结合自助法区间检验有无明显尾部退化；**严禁单局盈亏倒推或中期偷看调参**。
- **Gate-3 正式准入条件**：满足「第一层显著占优 + 0 新增硬规则违规 + 第二层无尾部恶化 + 单套唯一冻结版本 + 用户书面批准」五项全通，方可进入主项目 PR 与发布流程。

---

## 交付物 12｜完整资产版本、SHA-256 哈希、Token 消耗、POST 次数与实际账单成本

### 12.1 外部 API 调用、Token 消耗与实测账单总账（数据文件：[final_asset_and_cost_inventory.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/work/final_asset_and_cost_inventory.json)）

| 指标 | Round-1（24 次） | Stage-2 核心补测（4 次） | **全项目总计（28 次）** |
|---|---:|---:|---:|
| **外部 POST 次数（硬账本核对）** | 24（硬限 24） | 4（硬限 +4） | **28 / 64**（0 自动重试；0 次调用 Google/Neon API） |
| **完整 / 断流 (`COMPLETE` / `PARTIAL`)** | 21 / 3 (`workers=4`) | **4 / 0** (`workers=2`) | **25 COMPLETE / 3 PARTIAL**（0 `ABSENT` / 0 `INCONSISTENT`） |
| **完整响应输入 Token（含缓存命中）** | 130,141 (cached: 0) | 26,531 (cached: **12,928**) | **156,672** (cached: **12,928** / miss: 143,744) |
| **完整响应输出 Token（含推理 Token）** | 353,086 (reas: 320,467) | 67,249 (reas: 61,439) | **420,335** (reasoning: **381,906**, 占 90.9%) |
| **完整响应总 Token** | 483,227 | 93,780 | **577,007**（另含 3 次 `PARTIAL` 中断前 ~82,649 字符流） |
| **超过 `16,000` 输出上限比例** | 11 / 21 (52.4%) | 3 / 4 (75.0%) | **14 / 25 (56.0%)**（区间 `8,660 – 26,148`） |
| **DeepSeek 账户实测余额变动** | `CNY 74.51 → 68.86` | `CNY 68.86 → 67.57` | **`CNY 74.51 → 67.57`** |
| **实际账单扣费（含 3 次 `PARTIAL`）** | **`CNY 5.65`** | **`CNY 1.29`** | **`CNY 6.94`**（理论 25 完整调用半价 `¥6.32` + 3 次断流 ~`¥0.62`） |

### 12.2 核心资产版本与 SHA-256 哈希清单

| 资产名称与版本 | 路径 | 大小 (Bytes) | SHA-256（大些十六进制） |
|---|---|---:|---|
| 权威原始 Prompt 字符串 `player_initial_system@1.6-underwriting` | [initial_prompt.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/ref_v224_d3ec940/deploy/player_dossier/initial_prompt.json) | 930 chars *(file 2,316)* | 字符串 `CE230BD912405EEEC335664270CD1CBDC6D9052EDF2E57F7305BE76CD44B6497`<br>文件 `B217FC241A9DB40B32873150D719FCC91B7D947D8912F489553ADECE2B5A9214` |
| 研究版 Prompt 字符串 `player_initial_system@2.0-bayesian-cognitive` | [prompt_registry.py](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/prompts/prompt_registry.py) | 2,265 chars *(file 15,881)* | 字符串 `EBDD952BB5A50C0B403FDCB69B2CD9A0C62AF17B741205719784AAD8CB3FEF48`<br>文件 `90D9C65E08474D505281B921EFEB9277E278F323F3EA1E33A0C5C21C54DA8F8E` |
| 金融裁决指令 `financial-instruction@2` | [plan.daily_r16.v8_financial_instruction.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/ref_v224_d3ec940/deploy/player_dossier/plan.daily_r16.v8_financial_instruction.json) | 793 | `0351FE206771CC9C7DA132CA17D7FCB134536F2ED2570E779215F5AE11A393BF` |
| 硬化 FHS 核心 `fhs_historical_liability_prior@1.1.0` | [fhs_prior_core.py](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/fhs_hardening_v1/implementation/fhs_prior_core.py) | 41,663 | `70ADF583170E8685B0AACC30A7A9C620156443AD5AE3F5E1628D790EBC059845` |
| 硬化 FHS 样本池 `fhs_pool_deribit_r16_ext1478@1.2.0` | [frozen_deribit_r16_pool_ext1478.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/fhs_hardening_v1/implementation/frozen_deribit_r16_pool_ext1478.json) | 38,682 | 规范 `pool_sha256`: `99826A2014F1D3022EE3761905BEF0FE60E0E34299C5415EAA53EE7CE4332428`<br>文件: `24AE02B97F4D13B96C02002FD70A952B7BC75D491AF8A97E903047751DFAB8A6` |
| 可复用推理审计客户端 | [responses_audit_transport.py](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/harness/responses_audit_transport.py) | 29,857 | `B3F433F13EA0BC76DD1B0339447EAA49005159860D7A77FD861A75AED50A8981` |
| 牌局因果组装器 | [case_builder.py](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/harness/case_builder.py) | 28,423 | `53CE95992E3AC666905478F15311C51582BD9747E1A7526B349876756CF3A334` |
| 门控实测执行器 | [run_round1_experiment.py](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/harness/run_round1_experiment.py) | 5,906 | `FDF38626E387360D9645EE58A6612BAFA02AA9CCC2C532824385E4B0CA37B055` |
| Stage-2 构造器 | [build_stage2_core4.py](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/harness/build_stage2_core4.py) | 7,759 | `4516B0D06861308C2F238CE8BF3DAD73F135CD5F2AF35666189603074B173D74` |
| 离线自动化单测（4/4 通过） | [test_bayesian_harness_offline.py](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/tests/test_bayesian_harness_offline.py) | 19,926 | `41E41D6F618D5F91625A96514E8EB44BAE5B6B1B02A8E79B58FFEBCEC9AEDAA9` |
| Round-1 调度清单 | [round1_manifest.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/work/round1_package/round1_manifest.json) | 81,785 | `6C5F92F8B9002A9551F3A29414E9A0968B0FE2EE4C264DD08BC6BA38020FD3F7` |
| Stage-2 调度清单 | [stage2_manifest.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/work/stage2_package/stage2_manifest.json) | 7,328 | `E72BE5914F6BB6962BC1D9CBCD958B77C887913D56150D09C8B3085496A5BB8C` |
| 28 次外调预扣账本 | [api_budget_ledger.jsonl](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/work/api_budget_ledger.jsonl) | 7,915 | `8E70DB2743A12A6400B7C53711A049C992A4793001AE657A0B254E77ABA2B3F5` |
| 独立盲审原文 | [blind_reviewer_independent_report.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/work/blind_reviewer_independent_report.md) | 60,188 | `90B19D2B98F6997AD64E2676587D58E8068F957F2FFF0228FD7C9C7FA3C321FE` |
| 冻结盲审解盲档案 | [ex_ante_blind_audit_frozen.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/work/ex_ante_blind_audit_frozen.json) | 12,876 | `798518DBB71435B8C6333BE187C7498460A4A3F52DE957A93380635AE02B3497` |
| 二层交割对照档案 | [layer2_outcomes_reference.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/work/layer2_outcomes_reference.json) | 10,179 | `60B8BF680B7A45AF6EC093E01DAA3C075F50C74FBC7C982A3C49690820F024B1` |
| Round-1 / Stage-2 取证报告 | [round1_forensic_report.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/work/round1_forensic_report.md) / [stage2_audit_report.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/work/stage2_audit_report.md) | 38,753 / 34,205 | `2730B05E9205FFCEC9660AD1F2229C7A64CDA029614A3F51C4EB58964CDAA675`<br>`969DBF8E7FD417BDC17E89478E724415AE1B072D91DEE6FCD55ACB83D2214DCA` |
| 精确 Prompt Diff 补丁 | [prompt_diff_1.6_vs_2.0.patch](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v2/deliverables/prompt_diff_1.6_vs_2.0.patch) | 7,275 | 见工作区归档副本 |

---

## 交付前自检与全局对齐（`ASTRA_MODEL_STYLE.md` v1.4）

1. **删掉这道限制会出什么具体错误？** 删掉「预算硬闸门 + 零自动重试」会在并发流断时失控翻倍扣费；删掉「盲审先于结果揭示冻结」会令 12-03/12-04 暴跌结果倒灌事前认知评判；删掉「不准入任何未证明增量的 FHS 候选」会把零增量且诱发频率樱桃采摘的复杂度带入生产基线。
2. **这一处失败会不会抹掉前面已经有效的结果？** 不会。Round-1 3 次服务端 `IncompleteRead` 均就地标记 `PARTIAL` 并保留了完整已收 SSE 流，未影响其余 25 次 `COMPLETE` 留痕；对当前贝叶斯 FHS 升级的拒绝裁定也完整保留了 `fhs_prior_core.py`、`Ext-1478` 样本池、DeepSeek V4 Pro 推理审计工具及 `max_output_tokens=32,768` 等可复用资产。
3. **使用者现在能走到哪一步？** 使用者可直接依据本唯一裁定保持主项目 `v2.2.4` 原牌手不变（零生产改动风险），并可按需把本轮实证出的两项纯工程改进（`max_output_tokens=32,768` 与 `workers≤2` / 原始 `reasoning_text` 5 态留痕）另立主项目工程任务；若未来计划修复 6 类跨臂 Prompt 卫生缺陷，可直接沿用第十一节前向验证方案与本工作区归档工具。
4. **最小全局对齐**：本研究与主项目 `xxproject-v2` 严格隔离（主仓 `git status --short` 为空、未改代码/未推仓/未部署/未动 P3 封存数据/未调 Google Neon API）；所有 12 项交付物与私密轨迹均已在本机独立科研目录完成落盘与哈希校验，无需额外跟进除非用户另行发起主项目工程变更或非 FHS Prompt 硬化专项。
