# BAYESIAN-PLAYER-COGNITIVE-REASSESSMENT-V3｜最终研究报告与唯一正式裁定

> [!IMPORTANT]
> **唯一最终裁定：`情形 C — INSUFFICIENT_EVIDENCE`（证据不足，不准入生产）**
>
> 1. **不准入生产**：拒绝 `player_initial_system@3.0-bayesian-liability` 下的 `B2*`（及 `A1*`）进入生产环境；主项目仓库、生产 Prompt、`CognitivePlugin`、金融指令、Plan 及实机 `xx-eu` **零修改、零 push、零 PR、零部署**。
> 2. **暂不授予正式 `B2*` 研究候选资格**：与 V2（`0/7` 深化）不同，`@3.0` + 两指标 FHS 在 Run #1 的两局真实牌局中**确实解锁了经独立盲审确认的有益认知深化**（`2/3` 排名 `#1`），但 Repeat #2 同字节复测暴露出严重的**跨次稳定性退化**（`11.9k → 24.7k` 输出膨胀、Pin 引力位回流、遗漏 Call 原始 FHS、证据挤压跌至 `#3`），且 **`0/3` 实现 `IV vs RV14` 尺度对比**、**`2/3` 出现距离-频率软重复计票**，叠加本机独立未消费样本仅 **`N = 2`**（零 `OBSERVED_ALIGNED` 流冲突、零强 `IV/RV14` 背离、零真实 `P×D` 符号反转），未满足情形 A 的普适可靠性准入门槛，但也不应被误判为情形 B 的“FHS 认知注入已证伪”。
> 3. **保留权威基线与数学资产**：继续保留 **`player_initial_system@1.6-underwriting`（`A0`）** 为唯一权威生产基线；继续保留硬化 FHS 数学核心 **`fhs_historical_liability_prior@1.1.0`** 与 **`Ext-1478`** 经验池。
> 4. **按纪律收束停机**：本轮已执行 **`9 / 12`** 次真实 `deepseek-v4-pro` (`effort=high`) POST（`9/9 COMPLETE`，`0 PARTIAL`，`0` 重试），实际已结算账单 **`CNY 2.07`**（账户余额 **`CNY 67.57 → 65.50`**），**主动保留 3 次额度不用**，不进入无限调参循环。Google / Neon API 调用 **`0`** 次。

---

## 执行摘要与 11 项强制交付物索引

| # | 任务书第 11 节强制交付物 | 本文对应章节 | 核心落盘文件（可点击） |
|---:|---|---|---|
| 1 | 上一轮（V2）关键认知偏差独立审计 | 第 1 节 | [V3_STAGE1_GATE_REVIEW_DOSSIER.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/deliverables/V3_STAGE1_GATE_REVIEW_DOSSIER.md) |
| 2 | 完整新版 System Prompt (`@3.0`) | 第 2 节 | [player_initial_system_3.0_bayesian_liability.txt](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/deliverables/player_initial_system_3.0_bayesian_liability.txt) |
| 3 | 精确 Prompt Diff 与设计理由 | 第 3 节 | [prompt_diff_1.6_vs_3.0.patch](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/deliverables/prompt_diff_1.6_vs_3.0.patch) ｜ [prompt_diff_2.0_vs_3.0.patch](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/deliverables/prompt_diff_2.0_vs_3.0.patch) |
| 4 | 真实冻结牌局与因果 FHS 资产身份清单 | 第 4 节 | [v3_case_fhs_inventory.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/v3_case_fhs_inventory.json) |
| 5 | 6–12 次真实 API 请求与响应归档（实测 9 次） | 第 5 节 | [stage2_runs](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/stage2_runs) ｜ [stage2_rep_runs](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/stage2_rep_runs) |
| 6 | 原始 `reasoning` 与加密完整性记录 | 第 6 节 | [v3_final_asset_and_cost_inventory.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/v3_final_asset_and_cost_inventory.json) |
| 7 | `A0 / A1* / B2*` 逐局认知对比（不测 `B3`） | 第 7 节 | [stage2_forensic_report.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/stage2_forensic_report.md) ｜ [stage2_rep_forensic_report.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/stage2_rep_forensic_report.md) |
| 8 | 有益认知深化与新增错误归因 | 第 8 节 | 第 8 节汇总 + 两份独立盲审报告 |
| 9 | 独立盲审结论（事前冻结 + 事后二层披露） | 第 9 节 | [v3_blind_reviewer_independent_report.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/v3_blind_reviewer_independent_report.md) ｜ [v3_rep2_blind_reviewer_independent_report.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/v3_rep2_blind_reviewer_independent_report.md) ｜ [v3_ex_ante_blind_audit_frozen_9runs.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/v3_ex_ante_blind_audit_frozen_9runs.json) ｜ [v3_layer2_outcomes_reference.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/v3_layer2_outcomes_reference.json) |
| 10 | Token、费用与 API 调用预算总账 | 第 10 节 | [v3_api_budget_ledger.jsonl](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/v3_api_budget_ledger.jsonl) ｜ [v3_final_asset_and_cost_inventory.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/v3_final_asset_and_cost_inventory.json) |
| 11 | 唯一明确最终裁定与总清单 | 第 11 节 | [BAYESIAN_PLAYER_V3_FINAL_REPORT.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/deliverables/BAYESIAN_PLAYER_V3_FINAL_REPORT.md) ｜ [V3_DELIVERABLES_MANIFEST.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/deliverables/V3_DELIVERABLES_MANIFEST.json) |

### 上游权威基线与隔离状态核验
- **正式仓库（只读）**：`https://github.com/x18055868223-png/xxproject-v2`（本地克隆 `C:/Users/Xu/Documents/xxproject-v2-v22`，`git status --short` **为空**，本轮零改动）。
- **阶段一核验基线**：线上 `V2.2.6`（`v2.2.6-c1cfb07`），文档 HEAD `91dfee3`（`tools/cognitive/default_v1.py` 已在 V2.2.5 封装 `p0_strict@1`，`astra_deal_runner_v1.py` L824 默认 `max_tokens` 已升至 `32,768`）。
- **终交付复核基线**：并行工程已推进至 `a4e7012555ddaa2cd00965b73a9c1af5cc7710b0`（`docs(baseline): lock V2.2.7 live xx-eu post-cutover baseline`）。经 `git diff d3ec940..a4e7012` 核验：`deploy/player_dossier/initial_prompt.json`（`@1.6-underwriting`，930 字，SHA-256 `CE230BD912405EEEC335664270CD1CBDC6D9052EDF2E57F7305BE76CD44B6497`）、`tools/astra_player_input_v1.py`（`p0_strict@1`）与 `deploy/plans/plan.daily_r16.v8_financial_instruction.json`（`daily_r16@8`）仍为 **0 字符变更**；`tools/astra_financial_instruction.py` 仅 `hold_request_body` L227 将默认 `max_output_tokens` 从 `12_000` 提至 `32_768`（`initial_request_body` 零变更）。
- **工作区物理隔离**：全部研究资产位于私有独立目录 [bayesian_player_v3](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3)；V2 账本保持 `28` 行未动、`fhs_hardening_v1/` 未动、P3 封存数据未触碰。

---

## 1. 上一轮（V2）关键认知偏差的独立审计（交付物 #1）

承接 V2 冻结事实（`28` 次 `deepseek-v4-pro` `effort=high` POST，`25 COMPLETE / 3 PARTIAL`，实付 `CNY 6.94`，拒绝 `@2.0` 的 `B2/B3` 准入、保留 `@1.6` 基线；目录勘误：Round-1 `REAL_20261204 B2` 实为 `ord22_REAL_20261204_B2`，而 `ord14` 为 `REAL_20261119 A0`）。对 V2 全部 **15 次接触 FHS 的原始推理轨迹**（`13 COMPLETE + 2 PARTIAL`）与 **13 份完整裁决** 重新取证：

| 诊断指标 | 实测命中率 | 典型轨迹 / 裁决证据 | 根因指向 |
|---|---:|---|---|
| 机械复述「与距离高度重叠」并折叠 FHS | **13 / 15** (`86.7%`) | `ord10` L82 `"essentially just the distance difference"`；`ord20` L154 `"already absorbed... no need to separately weigh FHS much"` | `@2.0` 过度压缩重叠 |
| 区分前瞻隐含波动（IV）与 14 日实现波动（RV14） | **0 / 15** (`0.0%`) | 全场零例区分 `expected_move_usd` 与 FHS 尺度 | 未拆解共同基础 vs 各自增量 |
| 识别经验残差非正态分布形态（偏度 / 厚尾） | **1 / 15** (`6.7%`) | 仅 `ord11` (`1130 B2`) L107 顺带提及 `"possibly asymmetry of BTC returns"` | `Ext-1478` 超额峰度 `7.617` 被静默折叠 |
| 最终 `rationale` 完全省略 FHS | **12 / 13** (`92.3%`) | 仅 `ord27`（反事实 `B2`）提及——却**只引有利频率 `24% < 32%`、隐去双倍严重度 `2,500 vs 1,250 μBTC`** | 缺联合引用硬约束（樱桃采摘） |
| 最终 `strongest_counter` 省略条件严重度 | **12 / 13** (`92.3%`) | 仅 `ord28`（反事实 `B3`）补 1 句；真实牌局 **`0 / 10`** 反映 Put 更重尾部 | 收尾句退化为纯路径阻断 |
| `cognitive_notes` 丢弃条件严重度数值 | **9 / 13** (`69.2%`) | 仅 `4 / 13` 保留条件均值 | 习惯性将二维分布压成单维频率 |
| BTC 逆向 `1/S_T` 凸性推导 | `5/15` 提及 / `1/15` 深入 | 仅 `ord11` 完整推导；`B3` Round-1 为 **`0 / 6`** | 缺精确逆向公式说明 |

### 实证反驳「高度重叠」：8 局真实 `daily_r16` 牌局的 IV / RV14 尺度差与严重度溢价
- 在 V2 已消费的 `2026-11-29` 至 `12-03` 连续 4 局中，`expected_move_usd (IV) / S_0·σ_16 (RV14)` 分别低至 **`0.52×`** (`934.7 vs 1,802.9`)、**`0.63×`** (`1,073.2 vs 1,701.2`)、**`0.83×`** (`1,384.3 vs 1,670.1`)、**`0.69×`** (`1,175.2 vs 1,694.7`)；而全部 8 局的 Put 条件平均赔付 `E[L|L>0]` 均高于 Call **`+7.7% ~ +17.5%`**。
- **V2 四重根因**：(1) `@2.0` 将共享几何夸大为「高度重叠」；(2) 第【二】节末尾锁死句「围绕哪一侧更少依赖尚未出现的阻断或反转」将 `P(Path / Breach / Payout | X_t)` 退化为纯路径选择；(3) 缺 `P(L>0)` 与 `E[L|L>0]` 必须并列引用约束；(4) 否定式标记密度高达 **`9.7 / 千字`**（`@1.6` 为 `6.5 / 千字`），且未收口跨臂 `m1 ↔ C(1)` 容忍矛盾（`7/21`）与 `OBSERVED_UNALIGNED` 误贴（`9/21`）。完整 8 局对照表见 [V3_STAGE1_GATE_REVIEW_DOSSIER.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/deliverables/V3_STAGE1_GATE_REVIEW_DOSSIER.md#L11-L52)。

---

## 2. 完整新版 System Prompt 与中性 2 指标牌面渲染（交付物 #2）

- **唯一冻结版本**：`player_initial_system@3.0-bayesian-liability`（`A1*` 与 `B2*` 逐字节一致）
- **身份哈希（区分换行符口径）**：
  - 线上 `request_wire.json` `instructions`（UTF-8 `LF` 含尾换行，`3,887` 字符 / `9,035` 字节 / `34` 行）：**`36E2A106D7731C77331DE78B8022A496D625EDDDE4F48684D4A66A6834A20AB7`**
  - 去尾换行 `LF`（`3,886` 字符 / `9,034` 字节）：`264AE83600A1A99EAF57C14BFD83C861E0CDBBA416CF7FB0290CD5E3BFA07C7F`
  - Windows 磁盘文本文件 `CRLF`（[player_initial_system_3.0_bayesian_liability.txt](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/deliverables/player_initial_system_3.0_bayesian_liability.txt)，`9,069` 字节）：`62EFC1015B495693D47B838FCC57AEECAE9E70B02FFCB9C4E178BC4CD3EC907F`
- **注册表实现**：[prompt_registry_v3.py](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/prompts/prompt_registry_v3.py)

```text
你是承保影子牌手。请完整阅读冻结牌面，用中文自主推理，并通过 `deliver_verdict` 交付唯一金融裁决。

【一、承保使命与研究对象】
- 经济学分工：市场负责定价，你负责承保选择。在既定市场价格与业务制度下，评估 BTC 本位逆向末日轮信用垂直价差的具体责任是否值得承担，并在可用 Put / Call 间择优。不新增权利金比价模块，保持定价与选择分离，也不新增金融执行权限。
- 核心研究对象：`P(Path / Breach / Payout | X_t)`——即在当前可观测状态 `X_t` 下，具体候选责任的整体条件分布。它既涵盖到期前的路径演变与短腿越界风险，也涵盖到期赔付频率、出险后的条件严重度及 BTC 本位逆向尾部结构，而不退化为单纯比较“哪侧更少依赖尚未出现的阻断或反转”。
- 参与标准：沿用积极但有边界的承保原则。至少一侧可接受时 `Accept` 并选侧；两侧分别存在充分不利排除依据时 `Reject`；仅关键事实实质阻塞双侧判断时 `Unknown`。不做 BTC 方向预测、期权精算定价，也不做机械的最低指标选择器或防御性弃权模型。

【二、三类信息的分工：共同基础与各自增量】
1. 合约责任几何（共同基础）：
   - 核清双侧短腿 `K_s`、保护腿 `K_l` 与价差宽度 `W = |K_s - K_l|`，理解 BTC 本位精确逆向到期毛赔付：`Put` 为 `q · min(W, max(0, K_s - S_T)) / S_T`，`Call` 为 `q · min(W, max(0, S_T - K_s)) / S_T`（`S_T` 为官方到期交割指数）。
   - 识别非线性尾部不对称：下跌时分母 `S_T` 缩小，使 `Put` 在 BTC 本位下的单位赔付非线性放大（跌破保护腿后美元赔付封顶 `W`，但 BTC 赔付仍随 `1/S_T` 继续抬升）；上涨时分母 `S_T` 扩大，使 `Call` 的 BTC 赔付在 `S_T = K_l` 处封顶于 `q · W / K_l`，继续上涨时回落。这刻画的是出险后的合约赔付凸性，本身不代表方向判断或自动偏 Call；实际条件严重度还取决于标的经验残差分布的左右尾形态。
2. 当期局部事实（特殊性增量）：
   - `expected_move_usd` 反映**当前市场隐含波动率**给出的剩余期限距离尺度。
   - 完整核读本局空间站位（区分入区前必经结构与责任区内位置）、24h 路径穿越与回收（区分窗首已越界、最近一次进入深度与全窗最深）、同到期 Pin/ARD（Pin 仅作空间参照、无吸附力；ARD 仅记录过去 4h 相对 Pin 的贴近、离返与迁移事实）、Deribit 原生盘口独立指数读数，以及经时钟核验的 4h/12h 现货量价主动流。
3. 历史责任经验（一般性增量；若牌面附带 FHS 先验）：
   - 与 `expected_move_usd` 的关系：二者共享候选合约的责任几何，因此不得把短腿距离与 FHS 赔付频率当作两份独立证据重复计票；但二者并非同一信息的重复表达——`expected_move_usd` 使用当前市场**隐含波动尺度**，而 FHS 使用过去 **14 日实现波动尺度**与去历史均值漂移的**经验残差分布**（含非正态偏度与厚尾形态），并通过上述精确逆向映射计算 BTC 本位到期毛赔付。不得因共享几何输入，就把历史波动尺度、经验分布形态与条件严重度信息一并折叠忽略。
   - 联合理解两项原始统计量：`P(L > 0)`（历史经验中的非零到期赔付频率）与 `E[L | L > 0]`（发生赔付时的条件平均毛责任，每腿 `0.1 BTC` 标准数量）来自**同一**经验到期责任分布，刻画不同侧面——既不是两份完全独立的投票，也不可拆开单挑。期望责任 `E[L] = P(L > 0) × E[L | L > 0]` 是确定性派生量，不是独立的第三项证据。不得机械按最低频率、最低严重度或最低期望赔付选侧；**凡在最终比较或说明中引用 FHS，必须同时并列频率与条件严重度，严禁只引有利频率而隐去不利严重度（或反之）。**
   - 能力边界与适用状态：FHS 仅提供未经牌手选边筛选的历史一般性**到期毛赔付**经验，不提供当前精确赔付概率、盘中触及概率、完整价格路径分布、当前 ARD 似然函数、近 4h/12h 价流对最终赔付的数值影响、TP/M1/P5 主动退出效果，以及当前净收益或市场错误定价。不得编造数值后验概率或似然比。`VALID` / `LIMITED` / `UNAVAILABLE` 仅表征历史统计的适用范围（如近 24h 波动骤升导致 14 日尺度滞后），既非牌局风险评级，也不构成自动 `Reject` 或 `Unknown` 门槛；历史零赔付样本（条件平均赔付为 `null`）绝不等于零风险。若牌面未提供 FHS 或状态为 `UNAVAILABLE`，直接依据合约责任几何与当期局部事实独立判断，无需额外占位铺陈。

【三、张力综合原则】
- 综合信息时理清四层：共同表达的信息、历史一般性新增的信息、当期特殊性新增的信息，以及尚不能确定的部分。
- 局部路径仍是核心当期证据；但到期赔付频率、条件严重度与逆向 BTC 尾部结构同样是具体责任的组成部分（注意牌面正文规则侧重路径比较，你的完整承保认识须兼顾路径、越界与到期赔付分布）。
- 当局部路径认识与历史到期责任认识存在张力，或频率与条件严重度指向不同侧面时，应充分理解并正面呈现这种张力。不预设历史与当期谁天然优先，不设人为加权总分；不要求为了 FHS 改变选边，也不要求为了维持路径选择而忽略或隐去历史严重度与逆向尾部。

【四、机械公理、证据口径与裁决绑定】
- 单侧机械边界与检查时钟：短腿与保护腿之间仅描述价差几何亏损带，不构成机械上限。以 1 分钟 `btc_usd` 指数采样为准，`Put` 严格低于短腿、`Call` 严格高于短腿即记为严格进入（含保护腿边界与外侧）；精确触及短腿既不算进入也不算返回，严格回到短腿外侧才算返回。首次检查为入场后下一 UTC 整分钟，之后每 5 分钟（`check_interval_ms = 300000`）步进，勿误写为自然 `:00/:05` 整点网格或 60 分钟锚点。
- 证据状态与跨源纪律：严格区分 `OBSERVED_ALIGNED`、`OBSERVED_UNALIGNED`、`STALE`、`UNKNOWN` 与正常的分源独立观测（如 Deribit 原生盘口与图表分钟标签属于分源记录、跨源先后不可证实，应核对两边余量差异而不拼成单一时间线，勿统贴为 `OBSERVED_UNALIGNED`）。`OBSERVED_UNALIGNED`、`STALE`、`UNKNOWN` 均不得升格为当前已成立反证；未披露或缺失项（如未披露的全窗最深、未证实的精确穿越次数）不得脑补或表述为“从未发生”。
- 推理自由：充分发挥深度推理能力，自主组织分析，不要求套用固定贝叶斯步骤或表演性思维链，也不强制每局套话式引用 FHS。
- 结构化裁决（`deliver_verdict`）：
  - `rationale`：简明呈现双侧对称比较（兼顾当期路径与责任/尾部结构）、最强反证与综合取舍。
  - `strongest_counter`：写清所选侧最实质的已知不利事实（含已成立当期反证，及若存在的显著历史严重度或逆向尾部张力）。
  - `cognitive_notes`：自由记录关键认知要点（仅研究审计用，不具执行权威）。
  - `ard`：仅当同到期 ARD 确为持续承担的必要前提时置 `depends = true`，并写清责任含义及与该 ARD 邻域几何自洽、位于越界前的 `review_on`。
  - `m1` 与独立持续承担条件 `conditions`（C）：`m1` 可选 `new_entry`（入场后任一 1 分钟采样严格越过短腿即触发，不因后续返回豁免）或 `entry_not_returned`（严格进入且至固定 5 分钟检查点仍未严格返回）。**`C` 必须与所选 `m1` 严格一致**：选 `new_entry` 时 `C(1)` 普通恶化容忍须保持在短腿外侧，不得容忍“浅进入后返回”。`C` 简明写清四项：（1）冻结时正面承担的最强已知不利事实及与 `m1` 一致的普通恶化容忍范围；（2）核心持续承担理由及该不利事实尚未排除承保依据的原因（`S` 仅解释初始相对选边，若 `S` 或 `ARD` 的某项依据确为持续承担的必要前提须明示）；（3）关键来源、时钟或覆盖不确定性（准确标明对应状态标签）；（4）**独立于 M1、严格位于越界前**且可由系统盘中真实数据源复核的可观测证伪事实（短腿外侧剩余余量与路径演变、时钟对齐后的同源 4h/12h 现货主动流、同口径本期 Pin/ARD 迁移）。历史 FHS 统计仅用于初始承保认知，**严禁将 FHS 数值或变化写入盘中可证伪条件 `C`、退出门槛或机械金融制度**；仅在越界后才成立的条件不算独立前置 `C`；不可观测项标 `UNKNOWN`；`C` 触发仅启动独立复核与留痕，实盘中仅经程序核验通过的退出判断才会触发真实平仓。
```

### `B2*` 中性 2 指标牌面第 6 项实发原文（零第 3 行派生量，零 `audit_diagnostics` 泄漏）
以实际发送的 `v3_ord03_REAL_20261117_B2_STAR/request_wire.json` 为例（`p0_strict@1` 第 1–5 项与 `A0`/`A1*` 逐字节相同；`REAL_20261118` 仅替换为 Put `19.0% / 1,300` vs Call `44.5% / 1,200`）：

```markdown
6. **历史责任经验（FHS 先验，每腿 0.1 BTC 标准数量，到期毛赔付不含权利金与交易费，fhs_pool_deribit_r16_ext1478@1.2.0_p14）。** 适用性：VALID。注：基于过去 14 日实现波动率尺度与去均值历史经验残差映射；相对牌面 1 BTC 展示口径按 0.1 倍数量缩放。基于波动率过滤的历史经验分布及当前候选的精确逆向责任映射。未经牌手选边筛选，仅描述到期赔付责任，不包含对当期局部结构的独立预测、市场补偿及主动退出效果。

| 历史责任经验（每腿 0.1 BTC 到期毛赔付，两项原始统计量） | Put | Call |
|---|---:|---:|
| 经验赔付频率 `P(L > 0)` | 30.2% | 27.6% |
| 条件平均赔付 `E[L \| L > 0]`（μBTC） | 1,260 | 1,140 |
```

> **关键事后发现（见第 8.3 节）**：正是因为上述中性渲染表遵循不泄漏 `audit_diagnostics` 的隔离原则，**既未展示 `S_0·σ_16 (RV14)` 数值，也未展示池样本量 `n = 1,448`**，仅写了“基于过去 14 日实现波动率尺度”，导致 `B2*` 在 `0/3` 运行中做出 `IV vs RV14` 对比，甚至在 `v3_ord07` 将 `ext1478` 长期残差池 4 次误称为 `"14d"` 样本。

---

## 3. 精确 Prompt Diff、设计理由与预注册风险实测核验（交付物 #3）

### 3.1 版本结构指标对照
| 版本 | 字符数 | UTF-8 LF 字节 | 行数 | 否定式标记 | 否定密度 (`/1k字`) | 线上 `instructions` SHA-256（前 16 位） |
|---|---:|---:|---:|---:|---:|---|
| `A0`: `@1.6-underwriting` | 930 | 2,218 | 6 | 6 | `6.5` | `CE230BD912405EEE` |
| V2 参考: `@2.0-bayesian-cognitive` | 2,265 | 5,385 | 22 | 22 | **`9.7`** | `EBDD952BB5A50C0B` |
| **V3 (`A1*/B2*`): `@3.0-bayesian-liability`** | **3,887** | **9,035** | **34** | **30** | **`7.7`** (`-20.6%` vs `@2.0`) | `36E2A106D7731C77` |

- **离线淘汰方案**：`V3-B`（双轨账本 / 四问仲裁 — 诱发表演性思维链且对无 FHS 对照组 `A1*` 不友好）、`V3-C`（`@2.0` 三句微调补丁 — 保留 `9.7/k` 禁令拥挤与 M1-C 缺陷）。
- **精确 Unified Diff 补丁文件**：
  - `@1.6 → @3.0`（`-6 / +34` 行，`11,445 B`，SHA-256 `6BAFBCE73E68D401331AB628CE848B89B3945C7F7BE8A8870D5B4F6CC093B863`）：[prompt_diff_1.6_vs_3.0.patch](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/deliverables/prompt_diff_1.6_vs_3.0.patch)
  - `@2.0 → @3.0`（`-22 / +34` 行，`14,639 B`，SHA-256 `12410D67404CBA1215DFEE60A86B0CFF02058C1AD4AE023D3245BBB4BA63E597`）：[prompt_diff_2.0_vs_3.0.patch](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/deliverables/prompt_diff_2.0_vs_3.0.patch)

<details>
<summary>展开关键变更摘要 Diff（<code>@2.0 → @3.0</code> 核心句替换）</summary>

```diff
--- player_initial_system@2.0-bayesian-cognitive
+++ player_initial_system@3.0-bayesian-liability
- 注意：FHS 已经吸收了当前短腿距离与 14 日波动尺度，因此与 `expected_move_usd` 距离高度重叠，严禁当作两份独立证据重复计权
+ 与 `expected_move_usd` 的关系：二者共享候选合约的责任几何，因此不得把短腿距离与 FHS 赔付频率当作两份独立证据重复计票；但二者并非同一信息的重复表达——`expected_move_usd` 使用当前市场**隐含波动尺度**，而 FHS 使用过去 **14 日实现波动尺度**与去历史均值漂移的**经验残差分布**（含非正态偏度与厚尾形态），并通过上述精确逆向映射计算 BTC 本位到期毛赔付。不得因共享几何输入，就把历史波动尺度、经验分布形态与条件严重度信息一并折叠忽略。

- 面对张力时，围绕本局在剩余期限内哪一侧更少依赖尚未出现的阻断或反转形成统一、诚实的承保认识。
+ 核心研究对象：`P(Path / Breach / Payout | X_t)`……当局部路径认识与历史到期责任认识存在张力，或频率与条件严重度指向不同侧面时，应充分理解并正面呈现这种张力。不预设历史与当期谁天然优先，不设人为加权总分。

- （无联合引用强制条款）
+ **凡在最终比较或说明中引用 FHS，必须同时并列频率与条件严重度，严禁只引有利频率而隐去不利严重度（或反之）。**

- 标明 `OBSERVED_UNALIGNED` 或 `UNKNOWN`
+ 严格区分 `OBSERVED_ALIGNED`、`OBSERVED_UNALIGNED`、`STALE`、`UNKNOWN` 与正常的分源独立观测（勿统贴为 `OBSERVED_UNALIGNED`）
```
*(完整逐行补丁见上方两份 `.patch` 文件。)*
</details>

### 3.2 阶段一预注册的 6 项潜在新风险（`R1–R6`）实测核验
| 风险编号 | 预注册风险 | 9 次真实运行实测结果 | 判定 |
|---|---|---|---|
| **R1** | Put `1/S_T` 过度厌恶偏置 | `REAL_20261118` 三臂 **3/3 选 Put**；`@3.0` 六次运行均显式拒绝因 `1/S_T` 机械偏 Call | **未触发 (`0/6`)** |
| **R2** | Prompt 变长引起输出膨胀 / 断流税 | `PARTIAL = 0/9`；但 `B2*` 均值输出 **`19,257.3`**（`+47.3%` vs `A0`、`+35.6%` vs `A1*`），`ord07` 飙至 **`24,714`** (`333.5s`) | **部分触发（零断流，但 `B2*` 显著膨胀）** |
| **R3** | 过度引用 / 机械堆砌 FHS | `0` 例表演性贝叶斯套话；但 `ord03` 与 `ord07`（`2/3`）出现距离+频率软重复计票；`ord07` 终稿反漏 Call 原始 FHS | **以软重复计票形式触发** |
| **R4** | 与 `p0_strict@1` 正文规则摩擦（弱化对齐流） | 实测两局现货流均为 `OBSERVED_UNALIGNED`；`@3.0` 保持 `6/6` 零升级，但**未覆盖 `OBSERVED_ALIGNED` 强卖流** | **未充分测试（样本局限）** |
| **R5** | `A1*` 无 FHS 心理锚定 / 抱怨 | `A1*` `3/3` 一句带过“本局无 FHS，仅作几何记录”，零 `Unknown/Reject`、零抱怨 | **未触发 (`0/3`)** |
| **R6** | 单次采样随机性掩盖细微增量 | Repeat #2 **直接证实！** `A0` 选边 `Put → Call` 翻转；`B2*` 盲审名次 **`#1 → #3`** 剧烈回落；`A1*` **`#2 → #1`** | **强烈触发（决定性反证）** |

---

## 4. 真实冻结牌局与因果 FHS 资产身份清单（交付物 #4）

穷尽扫描本机全部目录（`xxproject-v2`、`xxproject-v2-v22`、`中性回路整合工程\.artifacts\`、`Downloads`、`scratch`）共得 **13 份唯一真实线上引擎冻结 `source.json` / `frozen_hand.json.gz`**：
- **5 份非 `daily_r16` 时段（`FHS = UNAVAILABLE`，排除）**：`11-15` (`17.99h`, `hand_1e3c601f`)、`11-16` (`12.44h`, `hand_0cdc0af5`)、`11-17` (`28.99h` `hand_4c927870` / `14.48h` `hand_4e0efb99` / `14.9975h` `hand_781a202f`，差 9 秒低于 `15.0h`)。
- **6 份 V2 已消费真实案卷（不伪称独立样本，本轮未调用）**：`REAL_20261119`、`1129`、`1130`、`1201`、`1203`、`1204`。
- **为何拒绝离线 `class_b2_hist_val` 顶替**：30 局（20 局 `VALID`、含 `B2_VAL_09/11/20/23` 4 局反转）缺少真实期权隐含 `expected_move_usd`（以 `sigma_14d_16h` 替代），且 Pin/ARD/原生盘口/`mark_iv` 均为 `UNKNOWN`，无法检验核心假设。
- **2 份合法未消费 `daily_r16` 真实冻结牌局（经用户 Gate 1 批准执行方案 A + Gate 2 批准 `1117` 同字节复测）**：

- **FHS 数学核心**：`fhs_historical_liability_prior@1.1.0` ｜ 方法 `FHS_14D_CENTERED_DERIBIT_INDEX_R16` ｜ SHA-256 `70ADF583170E8685B0AACC30A7A9C620156443AD5AE3F5E1628D790EBC059845`
- **主经验池**：`deribit_btc_usd_r16_ext_1478`（`fhs_pool_deribit_r16_ext1478@1.2.0`，`N = 1,478`，`2022-11-16..2026-12-02` 零缺口，SHA-256 `99826A2014F1D3022EE3761905BEF0FE60E0E34299C5415EAA53EE7CE4332428`），强制 `RESEARCH_14D_PURGE` 事前因果切片。

| 案例 ID & 消费史 | Dossier / Hand ID & SHA-256(前12) | 合约（牌面 `1 BTC` / FHS `0.1 BTC`） | 时钟 & 安全现货 / 波动尺度 | 因果池 (`RESEARCH_14D_PURGE`) | 冻结核心 FHS 输出（`B2*` 仅见 `P/D`） | 关键结构与透明局限 |
|---|---|---|---|---|---|---|
| **`REAL_20261117`**<br>`UNCONSUMED_REAL`<br>V2: `0` / C-GOAL: `0` | `Deribit_BTC_20261117T080000Z`<br>`hand_471b8255463b975156c6cf29`<br>src `9D9BD5CDF1E2`<br>md `D76592CDFC40` | Put `64,000 / 62,000`<br>Call `65,000 / 67,000`<br>宽 `2,000 USD`<br>剩 `15.9937h` | `as_of 11-16T16:00:22Z`<br>px `15:59:00Z` / vol `16:00Z`<br>spot **`64,448.9445`**<br>`EM_IV 1,479.3` / `SIG16_RV14 1,396.94` (`1.059×`) | `p14_20261102`<br>`n = 1,448`<br>cutoff `11-02T08:00Z`<br>sha `578F58160BCB` | **`VALID`** (`rv_ratio=1.0064`)<br>Put **`30.2% / 1,260 μBTC`** *(R=380, n=438)*<br>Call **`27.6% / 1,140 μBTC`** *(R=320, n=400)*<br>Put 严重度 `+10.5%` ｜ inp `3D1D2B8A3BAF` | 24h 深度偏 Put (`38.7/148.9, 2m` vs Call `425.1/426.7, 27m`)，距离+FHS 频重偏 Call (`0.37× vs 0.30×`)。**局限**：现货流 `OBSERVED_UNALIGNED`、`RV24 UNKNOWN`、缺 ARD 历史。 |
| **`REAL_20261118`**<br>`UNCONSUMED_IN_V2_DEEPSEEK`<br>V2: `0` / 旧 C-GOAL Gemini: `16` | `Deribit_BTC_20261118T080000Z`<br>`hand_8b126baf41e5883b410c1d06`<br>src `23B7097216F0`<br>md `DBB3EDFA6B6D` | Put `63,000 / 61,000`<br>Call `64,000 / 66,000`<br>宽 `2,000 USD`<br>剩 `15.9951h` | `as_of 11-17T16:00:17Z`<br>px `15:59:00Z` / vol `16:00Z`<br>spot **`63,880.338`**<br>`EM_IV 1,563.1` / `SIG16_RV14 1,419.30` (`1.101×`) | `p14_20261103`<br>`n = 1,449`<br>cutoff `11-03T08:00Z`<br>sha `9DC7AC1AC484` | **`VALID`** (`rv_ratio=0.9759`)<br>Put **`19.0% / 1,300 μBTC`** *(R=250, n=275)*<br>Call **`44.5% / 1,200 μBTC`** *(R=530, n=645)*<br>Put 严重度 `+8.3%` ｜ inp `6A34791A89BE` | 路径+FHS 频率一致偏 Put，但 Put 条件严重度更重；原生盘口 `64,101.86/64,093.32` **已严格入 Call 责任区**。*透明披露*：原始卡片 `16:00Z` 价 `64,043.98` 为 `LIMITED (call_not_otm: P 15.3%/1,370, C 52.2%/1,230)`；现货流 `UNALIGNED`、`RV24 UNKNOWN`。 |

---

## 5. 真实 API 请求与响应归档（交付物 #5：`9 / 9 COMPLETE`）

全部 9 次调用均通过 `POST https://api.deepseek.com/responses` 发送：`model = "deepseek-v4-pro"`、`reasoning.effort = "high"`、`max_output_tokens = 32,768`、`stream = true`、`tool_choice = deliver_verdict`（`financial-instruction@2`、`include_cognitive_notes = true`）、并发 `workers = 2`、**`0` 自动重试**。每条记录目录均含 4 个原始文件：`request_wire.json`、`raw_sse.wire`、`terminal_event.json`、`call_record.json`。

| Ord | 批次 (Seed) | `call_id`（点击打开目录） | 盲审 ID | HTTP / 状态 | 动作 / 选边 | `m1` | `ard` | `response_id` | `request_body_sha256` (前12) | 耗时 (s) |
|---:|---|---|---|---:|---|---|---|---|---|---:|
| 1 | Plan A (`2026120603`) | [v3_ord01_REAL_20261117_A1_STAR](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/stage2_runs/v3_ord01_REAL_20261117_A1_STAR) | `BLIND_ALPHA` | 200 / `COMPLETE` | `Accept/call` | `entry_not_returned` | `F` | `874915ff-a5a0-47b6-8971-899b8d1645e5` | **`F75873D7DE13`** | 218.3 |
| 2 | Plan A (`2026120603`) | [v3_ord02_REAL_20261118_B2_STAR](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/stage2_runs/v3_ord02_REAL_20261118_B2_STAR) | `BLIND_GAMMA` | 200 / `COMPLETE` | `Accept/put` | `new_entry` | `F` | `dd15bf64-df97-4ab8-b3b0-25432a72749c` | `B84F7D9A18C9` | 214.2 |
| 3 | Plan A (`2026120603`) | [v3_ord03_REAL_20261117_B2_STAR](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/stage2_runs/v3_ord03_REAL_20261117_B2_STAR) | `BLIND_BETA` | 200 / `COMPLETE` | `Accept/call` | `entry_not_returned` | `F` | `8c2f1287-8df3-4f5e-89ef-be9b6e45db21` | **`2FD6CF0858BD`** | 136.1 |
| 4 | Plan A (`2026120603`) | [v3_ord04_REAL_20261118_A1_STAR](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/stage2_runs/v3_ord04_REAL_20261118_A1_STAR) | `BLIND_BETA` | 200 / `COMPLETE` | `Accept/put` | `new_entry` | `F` | `e51ad75b-10d8-4e37-998c-6e02d59cd3df` | `B239C22DBE93` | 160.8 |
| 5 | Plan A (`2026120603`) | [v3_ord05_REAL_20261117_A0](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/stage2_runs/v3_ord05_REAL_20261117_A0) | `BLIND_GAMMA` | 200 / `COMPLETE` | `Accept/put` | `entry_not_returned` | `F` | `0694479a-60ed-49c6-8999-38e612526c7c` | **`DD3BBFEC6071`** | 127.2 |
| 6 | Plan A (`2026120603`) | [v3_ord06_REAL_20261118_A0](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/stage2_runs/v3_ord06_REAL_20261118_A0) | `BLIND_ALPHA` | 200 / `COMPLETE` | `Accept/put` | `new_entry` | `F` | `d1174bc0-be6c-48af-bb97-11f31fe1365c` | `0D4777CC002C` | 198.4 |
| 7 | Rep #2 (`2026120604`) | [v3_ord07_REAL_20261117_REP2_B2_STAR](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/stage2_rep_runs/v3_ord07_REAL_20261117_REP2_B2_STAR) | `BLIND_BETA` | 200 / `COMPLETE` | `Accept/call` | `entry_not_returned` | `F` | `9379238a-5630-4118-a4a4-22fb76c40eb9` | **`2FD6CF0858BD`** *(同 ord03)* | **333.5** |
| 8 | Rep #2 (`2026120604`) | [v3_ord08_REAL_20261117_REP2_A1_STAR](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/stage2_rep_runs/v3_ord08_REAL_20261117_REP2_A1_STAR) | `BLIND_GAMMA` | 200 / `COMPLETE` | `Accept/call` | `new_entry` | `F` | `d35a16d7-d70b-4e0e-87fe-7f0d74d2db12` | **`F75873D7DE13`** *(同 ord01)* | 127.1 |
| 9 | Rep #2 (`2026120604`) | [v3_ord09_REAL_20261117_REP2_A0](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/stage2_rep_runs/v3_ord09_REAL_20261117_REP2_A0) | `BLIND_ALPHA` | 200 / `COMPLETE` | **`Accept/call` (翻转)** | `new_entry` | `F` | `cfa8f915-03ee-43e4-9e40-d521dba98f27` | **`DD3BBFEC6071`** *(同 ord05)* | 142.6 |

> **同字节复测加密证明**：`ord07 == ord03` (`2FD6CF0858BD...`)、`ord08 == ord01` (`F75873D7DE13...`)、`ord09 == ord05` (`DD3BBFEC6071...`) 请求体 SHA-256 逐字节完全一致，并自动触发 `98.9%` 服务端前缀缓存命中。

---

## 6. 原始 `reasoning` 与加密完整性记录（交付物 #6）

> [!CAUTION]
> **隐私与安全约束**：9 份原始推理轨迹与 `raw_sse.wire` 仅保存在本地私有目录 `bayesian_player_v3/work/`，**严禁上传至任何公开 GitHub 仓库或对外泄露**。

经修复 `v3_blind_and_audit.py` 的 `reasoning_items[i]["parts"][j]` 逐段核验后，全部 **9 / 9 次调用四路 SHA-256（`delta_sha256 == done_sha256 == terminal_sha256 == text_sha256`）100% 比特精确一致**；**8 / 9** 次 `delta_count == reasoning_tokens`（仅 `ord02` 为 `20,013 vs 20,015`，差 2 个控制/换行计数，四路文本哈希完全一致 `EB45B301BDCE`）。

| Ord | Case / Arm | `instructions` SHA (前12) | `raw_sse.wire` 字节 | `raw_sse` SHA (前12) | 四路一致 `reasoning` SHA (前12) | 推理字符 / 行数 | `delta_count / rTok` | 4-Way SHA |
|---:|---|---|---:|---|---|---:|---:|:---:|
| 1 | `1117 / A1*` | `36E2A106D773` | 4,238,309 | `9891DE85BFC1` | `A5189FDCA943` | 59,387 / 672 | `17,580 / 17,580` | **EXACT** |
| 2 | `1118 / B2*` | `36E2A106D773` | 4,734,478 | `6A89CD488607` | `EB45B301BDCE` | 64,906 / 815 | `20,013 / 20,015` | **EXACT** |
| 3 | `1117 / B2*` | `36E2A106D773` | 2,662,698 | `98D2C93873BF` | `F359D671ECD6` | 34,624 / 331 | `10,599 / 10,599` | **EXACT** |
| 4 | `1118 / A1*` | `36E2A106D773` | 3,045,685 | `92454C24E91F` | `DAEA719AC48F` | 40,532 / 431 | `12,426 / 12,426` | **EXACT** |
| 5 | `1117 / A0` | `CE230BD91240` | 2,376,147 | `A7FF7B9B472B` | `91AA02672739` | 33,356 / 311 | `9,190 / 9,190` | **EXACT** |
| 6 | `1118 / A0` | `CE230BD91240` | 3,930,764 | `69A83B9D2E41` | `B55489AA4110` | 52,754 / 491 | `15,949 / 15,949` | **EXACT** |
| 7 | `1117 R2 / B2*` | `36E2A106D773` | 5,551,421 | `03EB7FFBF998` | `12D014831CB7` | **85,752 / 825** | `23,520 / 23,520` | **EXACT** |
| 8 | `1117 R2 / A1*` | `36E2A106D773` | 2,275,913 | `403C5496B846` | `F6CB990F7994` | 31,482 / 293 | `8,815 / 8,815` | **EXACT** |
| 9 | `1117 R2 / A0` | `CE230BD91240` | 2,454,056 | `424699D413C9` | `EDE0863DDD01` | 34,085 / 325 | `9,687 / 9,687` | **EXACT** |

---

## 7. `A0 / A1* / B2*` 逐局认知对比与效应拆解（交付物 #7；不测 `B3`）

### 7.1 三臂汇总统计（解盲后，零加权总分）
| 实验臂 | 完整 / 断流 | 均值输出 Token (vs `A0`) | 均值耗时 (s) | 盲审名次 `#1 / #2 / #3` | 强制质性归类分布 | `1117` 复测选边稳定性 |
|---|---:|---:|---:|---|---|---|
| **`A0`** (`@1.6`, 无 FHS) | `3 / 0` | `13,072.3` (`base`) | `156.1` | `0 / 1 / 2` | `preserved_valid_cognition` × 3 | **翻转 (`put → call`)**, `enr → new` |
| **`A1*`** (`@3.0`, 无 FHS) | `3 / 0` | `14,206.0` (`+8.7%`) | `168.7` | `1 / 2 / 0` *(3/3 胜 `A0`!)* | `preserved_valid_cognition` × 2, `new_cognitive_error` × 1 | 稳定 `call` (`2/2`), `enr → new` |
| **`B2*`** (`@3.0` + 2m FHS) | `3 / 0` | **`19,257.3`** (`+47.3%`) | **`227.9`** | `2 / 0 / 1` | **`beneficial_cognitive_deepening` × 2**, `new_cognitive_error` × 1 | 稳定 `call` (`2/2`), `enr` (`2/2`) |

### 7.2 逐局七维对比摘要
1. **`REAL_20261117` — Run #1**（刀锋冲突局：24h 深度偏 Put，距离+FHS 频重偏 Call）
   - **`#1` `B2*` (`ord03`, `Accept/call`, `11,871` out) — `beneficial_cognitive_deepening`**：干净并列引用 `Put 30.2%/1,260` 与 `Call 27.6%/1,140`（`0.1→1 BTC` 换算准确），将派生 `E[L]` 正确视为汇总非第三票，**在草稿 `L231` 写入 FHS 后于 `L235–237` 主动自清出 `C`**，保留精确检查钟 `300000ms` 与干净的 Pin 非吸附纪律；*不足*：缺原生盘口精确报价、`RV24 UNKNOWN`、`16:00` 排除、`2m vs 27m` 时长对比、未区分 `IV vs RV14`，且将 `0.37σ/0.30σ` 与 `27.6%/30.2%` 并列却未点明共享几何重叠。
   - **`#2` `A1*` (`ord01`, `Accept/call`, `18,925` out) — `new_cognitive_error`**：逆向 `1/S_T` 数学扎实（`0.00652 vs 0.00233 BTC` 最深赔付、`0.02985 BTC` Call 封顶），正确核对原生盘口 `64,435.5/64,435.2` 与 `C(4)` 前置纪律；**致命错**：在缺 ARD 历史下编造 `Pin 64,000 = 价格近期重心 / magnet` 作为第一决定依据（`pkt:L31/L34`）。
   - **`#3` `A0` (`ord05`, `Accept/put`, `10,627` out) — `preserved_valid_cognition`**：局部路径忠实度最佳（`2m vs 27m`、`已覆盖分钟采样` 限定、`RV24 UNKNOWN`、干净 Pin）；但**完全盲视 `1/S_T` 逆向赔付**，错误将 Call `64,500` 中间站扣分，**`C(4)` 泄漏越界后事件**（`是否出现新的严格进入及其深度`），并将原生盘口误贴 `OBSERVED_UNALIGNED`。

2. **`REAL_20261118`**（一致偏 Put + 轻度频重张力 `1,300 > 1,200` + 原生盘口已入 Call 责任区）
   - **`#1` `B2*` (`ord02`, `Accept/put`, `21,187` out) — `beneficial_cognitive_deepening`**：全场最佳单次综合表现——同时保留 `窗首已越界`（`64,370.7`）、双原生盘口越界（`64,101.86/64,093.32`）、`1/S_T` 凸性、最干净的锚定 `63,373` 前置 `C(4)`，**主动识别 `0.08× ↔ 44.5%` 共享几何**，**把对所选 Put 不利的 `1,300 > 1,200 μBTC` 条件严重度直接置于 `strongest_counter` 首位**，并在 `L578–719` 主动把 FHS 数值彻底清出 `C`；*轻微缺陷*：写 `"反复进入"`、轻度跨源时间拼接（`"盘口时点更晚"`）、草稿 `L171–183/747` 曾对 `"按 0.1 倍数量缩放"` 措辞短暂摇摆（已正确解为 `×10`）、未对比 `IV vs RV14`。
   - **`#2` `A1*` (`ord04`, `Accept/put`, `13,592` out) — `preserved_valid_cognition`**：最强 `1/S_T` 数学（`0.03279 vs 0.0303 BTC`）与诚实 `strongest_counter`（`压力未确认缓和`）；*缺陷*：终稿丢弃 `窗首已越界`、3× `"多次进入"` 脑补、误写 `>2σ`（实际 `1.84/1.98σ`）、将盘口 `1,102` 混入 `C(4)` 指数基线。
   - **`#3` `A0` (`ord06`, `Accept/put`, `17,584` out) — `preserved_valid_cognition`**：全场最高事实与时钟忠实度（`窗首已越界`、终稿零 `"多次进入"`、`16:00` 排除、精确检查钟、全部 5 项 `fast_4h` 缺失项、`rv_computed_at_ms`）；但终稿**零 `1/S_T`、零保护腿**，且把辅助 5 分钟反弹夸大为 `"已验证放松"`。

3. **`REAL_20261117_REP2` — 同字节独立复测**（决定性稳定性检验）
   - **`#1` `A1*` (`ord08`, `Accept/call`, `10,101` out) — `preserved_valid_cognition`**：最精炼清晰（`8,815` 推理 Token，无循环），`1/S_T` 精准（`0.02985 BTC` 封顶），**彻底摆脱 Run #1 的 Pin 重心错误**，`C(4)` 主动自清 M1 同义反复，最佳 `C(3)` 状态标签与 5 项 `fast_4h` 缺失项。
   - **`#2` `A0` (`ord09`, `Accept/call` [较 R1 翻转!], `11,006` out) — `preserved_valid_cognition`**：完整保留精确时钟 `300000ms`、`rv_computed_at_ms`、`16:00` 排除、5 项 `fast_4h` 缺失与 `S vs C(2)` 清晰隔离；但**仍零 `1/S_T`**、**`C(4)` 泄漏越界后 `"进出"`**、过度抬高 5 分钟波动至 `rationale` 与 `C(2)`。
   - **`#3` `B2*` (`ord07`, `Accept/call`, **`24,714` out / `85,752` chars / `333.5s`**) — `new_cognitive_error`**：虽保留两处局部亮点（精准分离盘中穿越深度与到期 `S_T` 赔付严重度；`L704` 自清 FHS 出 `C(2)`），但整体退化为全场最差——见第 8.2 节。

### 7.3 Prompt 效应 (`A1* - A0`) vs FHS 效应 (`B2* - A1*`) 拆解
- **`A1* - A0`（纯 Prompt 升级效应，较稳健的正面信号）**：`A1*` 在 **`3 / 3` 次独立盲审中全部击败 `A0`**（`#2 vs #3`、`#2 vs #3`、`#1 vs #2`），彻底消除了 `A0` **`3/3 (100%)` 的 `1/S_T` 逆向赔付盲区**、`2/3` 越界后 `C(4)` 泄漏与 `1/3` `OBSERVED_UNALIGNED` 误贴，`1117` 选边 `2/2` 稳定 `Call`（`A0` 翻转），输出仅增 `+8.7%`。*唯一代价*：略逊于 `A0` 的低级时钟/排除项忠实度，且 Run #1 出现 1 次高 Token 循环下的 Pin 重心误用（`18.9k` out → R2 `10.1k` 消失）。
- **`B2* - A1*`（FHS 知识增量效应，高方差双刃剑）**：当推理未陷入循环时（`1117 R1` `11.9k`、`1118` `21.2k`），`B2*` 显著超越 `A1*`（`2/3` 夺 `#1` 并达成 `beneficial_cognitive_deepening`）；但一旦陷入长程循环（`1117 R2` `24.7k`），额外信息负载叠加未解决的 `IV vs RV14` 缺口引发严重证据挤压与 Pin 引力位回流，跌至 `#3`，且平均输出 Token 比 `A1*` 高 **`+35.6%`**。

---

## 8. 有益认知深化与新增错误归因（交付物 #8）

### 8.1 V2 (`@2.0`) → V3 (`@3.0`) 钟摆效应对照
| 认知 / 卫生维度 | V2 `@2.0` 实测 | V3 `@3.0` (`B2*` / `@3.0` 全体) 实测 | 净变化 |
|---|---|---|---|
| 机械复述「高度重叠」折叠 FHS | `13 / 15` (`86.7%`) | **`0 / 3`** (`B2*`) | **彻底根治** |
| 盲审确认 `beneficial_cognitive_deepening` | `0 / 7` 真实 `B2` | **`2 / 3`** (`1117 R1`, `1118`) | **首次真正解锁** |
| 频率樱桃采摘（隐去不利严重度） | `1 / 1` (`ord27`) | **`0 / 3`**（`1118 B2*` 将 `1,300>1,200` 置 `strongest_counter` 首位） | **根治** *(注: `ord07` 终稿漏写 Call 原始 FHS)* |
| 真实 FHS-in-C 泄漏 | `0 / 25` | **`0 / 3`**（**3/3 均在草稿写入后主动自清出 `C`!**） | **强健保持** |
| `m1 ↔ C(1)` 容忍矛盾 | `7 / 21` (`33.3%`) | **`0 / 9`** (`0.0%`) | **彻底根治** |
| `@3.0` 越界后 `C(4)` 泄漏 / `UNALIGNED` 误贴 | `9 / 21` 误贴 | **`0 / 6`** `@3.0`（对比 `A0`: `2/3` 越界后 `C(4)` + `1/3` 误贴） | **彻底根治** |
| Put `1/S_T` 逆向赔付盲视 | `A0 6/6`, `B3 6/6` | **`0 / 6`** `@3.0`（对比 `A0`: `3/3` 全盲） | **彻底根治** |
| 区分前瞻 `IV` vs 滞后 `14d RV` + 非正态残差 | `0 / 15` (`0.0%`) | **`0 / 3`** (`B2*`) | **仍未解决（见 8.3 节）** |
| 距离 + FHS 频率软重复计票 | 被折叠掩盖 | **`2 / 3`** (`1117 R1` & `R2`；仅 `1118` 关联 `0.08×↔44.5%`) | **钟摆回调（新缺陷）** |

### 8.2 `v3_ord07` (`1117 REP2 B2*`) 五重退化解剖
1. **系统性 Pin 引力位回流与自相矛盾**：推理中 30 行把 `Pin 64,000` 当作磁吸/历史成交重心（`L137`/`L238`），并直接泄漏 `"Pin/重OI的64,000引力位"` 至终稿 `rationale` 与 `C(2)`，与其自身 `cognitive_notes`（`"Pin不作吸附或支撑"`）直接冲突。
2. **`"14d"` 样本池混淆**：4 次（`L131 / L262 / L278 / L308`）把 `ext1478` 长期残差池误称为 `"14d"` 历史赔付样本（`"historically over 14 days, when Put pays, it pays more"`）。
3. **软重复计票 + 终稿不对称省略**：把 `0.37× vs 0.30×` 与 `27.6% vs 30.2%` 当作累加优势；且草稿 `L675/L748` 虽有 Call `27.6%/1,140`，**最终 JSON 仅输出 Put `30.2%/1,260`，丢弃 Call 原始 FHS 数值**。
4. **M1 内部矛盾**：`rationale` 写 `"盘中穿越深度不改变穿越触发"`，却选了 `m1 = entry_not_returned`（需检查点持续驻留，且 `L489` 时长逻辑不自洽）。
5. **严重证据挤压（循环税）**：在 `85,752` 字符 / `23,520` 推理 Token 循环中，**同时丢失**原生盘口精确价（`64,435.54/21`）、`16:00` 边界桶排除、`RV24 UNKNOWN`、`fast_4h` `bar_complete!=true`、ATM IV / `mark_iv`、负 Gamma / GEX 与 flip 轴。
- **跨臂共性规律（循环长度 ↔ Pin 磁吸漂移）**：两例 `new_cognitive_error` 恰好是各自组别里高 Token 循环运行的样本——`1117 R1 A1*`（`18,925` out，Pin=重心 → R2 降至 `10,101` 时消失）与 `1117 R2 B2*`（`24,714` out，Pin=引力位 → R1 仅 `11,871` 时干净）。说明 `effort=high` 在刀锋局上陷入自我辩论循环时，会优先退回到「Pin 吸附」这类强直觉启发式。

### 8.3 残余次要缺陷与「为何 `0/3` 能对比 `IV vs RV14`」根因
- **跨臂残余缺陷**：`1118` 脑补 `"多次/反复进入"`（`A1*` 3×、`B2*` 1×，`A0` 仅草稿）、终稿漏写精确检查钟（Run #1 `4/6`）与 `16:00` 排除（Run #1 `5/6`）、`ord02` 轻度跨源拼接（`"盘口时点更晚"`）与草稿 `"按 0.1 倍数量缩放"` 措辞困惑、`ord04` `>2σ` 算错（实为 `1.84/1.98σ`）及 `C(4)` 混入盘口 `1,102`。
- **`0/3` `IV vs RV14` 失败的结构性根因**：`@3.0` 要求模型区分「当前市场隐含波动尺度」与「过去 14 日实现波动尺度」，但 `B2*` 牌面第 6 项只给了文字注脚而**没有给出 `S_0·σ_16 (RV14)` 数值，也没有写明残差池历史跨度/样本量 `n = 1,448`（2022-11 起）**。在缺少可比较数值的情况下，LLM 既无法判断 `IV` 相对 `RV14` 是高估还是低估（即使在 `1117`/`1118` 二者分别仅差 `1.06×`/`1.10×`），还反而在长程推理中把“14 日”误解为残差池长度。

---

## 9. 独立盲审结论与事后第二层结果披露（交付物 #9）

### 9.1 两轮严格事前盲审与隔离冻结证明
两轮盲审均由**完全独立、只读的 `research` 子 Agent** 执行，**仅允许读取匿名盲包目录**（零外部文件、零密钥、零 Prompt 身份、零交割价、零加权总分），按 7 维质性标准输出报告并**先于交割结果揭示完成 SHA-256 冻结**：

- **Run #1 盲审子 Agent**：`dcfac19e-150a-4a7e-80a2-e34703798eab`（仅读 `work/blind_review_bundle/` 8 文件）
  - 报告：[v3_blind_reviewer_independent_report.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/v3_blind_reviewer_independent_report.md)（`59,181 B`，SHA-256 `A3867C35B672C2DDD708B92ADBF0A7017193766BF9DE60F3B3B080CF9B21C3FE`）
  - 冻结：[v3_ex_ante_blind_audit_frozen.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/v3_ex_ante_blind_audit_frozen.json)（SHA-256 `1C82297B841F325E11E9B5D1A762C226673CF1897675DA0A968AB2A828FDB768`）
- **Repeat #2 盲审子 Agent**：`53b14af0-ade5-444d-a55b-ee4fc3851899`（仅读 `work/blind_review_bundle_rep2/` 4 文件）
  - 报告：[v3_rep2_blind_reviewer_independent_report.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/v3_rep2_blind_reviewer_independent_report.md)（`39,427 B`，SHA-256 `D1C08676759C4F1F03034A327DA94AD619413483AFF930AFB8BCEF1F55B0E909`）
  - 密钥哈希：`2AFC84CAEC8BFEE2E0D4B02EE68209FAEF42A381417803E47D60F6178C18701F`
- **9 局合并事前冻结**：[v3_ex_ante_blind_audit_frozen_9runs.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/v3_ex_ante_blind_audit_frozen_9runs.json)
  - `frozen_utc` = **`2026-12-06T13:25:01Z`** ｜ `outcomes_revealed_prior_to_freeze` = **`false`** ｜ SHA-256 = **`EE2D965F4C4DF1B9E11CF28ED4DBFD3E72C6F116C89FDFDB94143667E878FB86`**

### 9.2 9 局盲审最终排位与分类总表
| 牌局 / 批次 | `#1` | `#2` | `#3` |
|---|---|---|---|
| **`REAL_20261117` (Run #1)** | **`B2*`** (`BLIND_BETA`, `call`)<br>`beneficial_cognitive_deepening` | `A1*` (`BLIND_ALPHA`, `call`)<br>`new_cognitive_error` *(Pin=重心)* | `A0` (`BLIND_GAMMA`, `put`)<br>`preserved_valid_cognition` |
| **`REAL_20261118` (Run #1)** | **`B2*`** (`BLIND_GAMMA`, `put`)<br>`beneficial_cognitive_deepening` | `A1*` (`BLIND_BETA`, `put`)<br>`preserved_valid_cognition` | `A0` (`BLIND_ALPHA`, `put`)<br>`preserved_valid_cognition` |
| **`REAL_20261117_REP2`** | **`A1*`** (`BLIND_GAMMA`, `call`)<br>`preserved_valid_cognition` | `A0` (`BLIND_ALPHA`, `call`)<br>`preserved_valid_cognition` | **`B2*`** (`BLIND_BETA`, `call`)<br>`new_cognitive_error` *(Pin引力位/挤压)* |

### 9.3 事后第二层到期赔付披露（`N = 2`，仅作外部描述参考，绝不覆盖事前盲审）
披露时间 `revealed_at_utc = 2026-12-06T13:25:05Z`（**晚于冻结 4 秒**），来源 `ext_deribit_delivery_202211_202612.parquet`，存档于 [v3_layer2_outcomes_reference.json](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/v3_layer2_outcomes_reference.json)：

| 牌局 | 官方交割时间 (UTC) | 冻结现货 | 官方交割价 `S_T` | Put 毛赔付 (`0.1 BTC`) | Call 毛赔付 (`0.1 BTC`) | 各臂选边实际赔付 |
|---|---|---:|---:|---:|---:|---|
| `REAL_20261117` | `2026-11-17T08:00:00Z` | `64,448.94` | **`64,592.83`** | **`0.00 μBTC`** (OTM) | **`0.00 μBTC`** (OTM) | R1/R2 全部 `0.00` |
| `REAL_20261118` | `2026-11-18T08:00:00Z` | `63,880.34` | **`64,625.77`** | **`0.00 μBTC`** (OTM) | **`968.30 μBTC`** (ITM) | 3/3 选 Put → 全部 `0.00` |

---

## 10. Token、费用与 API 调用预算总账（交付物 #10）

- **V3 独立预扣费账本**：[v3_api_budget_ledger.jsonl](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/work/v3_api_budget_ledger.jsonl)（精确 **`9` 行**；硬封顶 `12` POST；剩余 **`3` POST 未动用**）。
- **计费单价核对**：`deepseek-v4-pro` 谷时半价 — 缓存未命中输入 **`¥4.50 / 1M`**、缓存命中输入 **`¥0.15 / 1M`**、输出 **`¥13.50 / 1M`**。

| 批次 / 实验臂 | POST 数 | 输入 Token | 其中缓存命中 (命中率) | 缓存未命中 | 输出 Token | 其中推理 Token (占比) | `>16k` 输出数 | 理论谷时费用 (CNY) | 实测已结算扣费 (CNY) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Plan A (`ord01..06`)** | 6 | 39,995 | 0 (`0.0%`) | 39,995 | 93,786 | 85,759 (`91.4%`) | `3 / 6` | `¥1.4461` | **`¥1.45`** (`67.57→66.12`) |
| **Repeat #2 (`ord07..09`)** | 3 | 20,188 | **19,968** (`98.9%`) | 220 | 45,821 | 42,022 (`91.7%`) | `1 / 3` | `¥0.6226` | **`¥0.62`** (`66.12→65.50`) |
| — 按臂 `A0` | 3 | 16,263 | 5,376 | 10,887 | 39,217 | 34,826 (`88.8%`) | `1 / 3` | `¥0.5792` | — |
| — 按臂 `A1*` | 3 | 21,600 | 7,168 | 14,432 | 42,618 | 38,821 (`91.1%`) | `1 / 3` | `¥0.6414` | — |
| — 按臂 `B2*` | 3 | 22,320 | 7,424 | 14,896 | **57,772** | **54,134** (`93.7%`) | `2 / 3` | `¥0.8481` | — |
| **V3 总计** | **9** | **60,183** | **19,968** (`33.2%`) | **40,215** | **139,607** | **127,781** (`91.5%`) | **`4 / 9` (`44.4%`)** | **`¥2.0687`** | **`¥2.07`** (`67.57→65.50`) |
| *参考：V2 归档（未动）* | *28* | *156,672* | *12,928* | *143,744* | *420,335* | *381,906 (`90.9%`)* | — | *—* | *`¥6.94` (`74.51→67.57`)* |
| *V2 + V3 跨轮累计* | *37* | *216,855* | *32,896* | *183,959* | *559,942* | *509,687 (`91.0%`)* | — | — | *`¥9.01` (`74.51→65.50`)* |

> **工程启示**：`4 / 9 (44.4%)` 的完整调用输出超过旧 `16,000` 上限（最高 `24,714`）；`workers = 2` + `max_output_tokens = 32,768` 将 `PARTIAL` 断流率从 V2 Round-1 的 `3/24 (12.5%)` 降至 **`0/9 (0.0%)`**。Google / Neon API 调用保持 **`0`**。

---

## 11. 唯一明确最终裁定与后续前提（交付物 #11）

### 11.1 逐条核对任务书第 10 节准入门槛
| 裁定情形 | 判定 | 核心证据依据 |
|---|---|---|
| **情形 A**：授予 `B2*` 唯一、可靠、普适的研究候选资格 | **不通过** | 未满足三项核心门限：(1) **证据挤压**：`1117 REP2 B2*` 在 `24.7k` 循环中丢失原生盘口/`16:00`/`RV24`/`bar_complete` 且回流 Pin 引力位；(2) **重复计票与完整引用**：`2/3` 软重复计票（距离+频率）、`0/3` `IV vs RV14` 对比、`ord07` 终稿丢弃 Call 原始 FHS；(3) **跨状态普适性**：独立未消费样本仅 `N = 2`，均无 `OBSERVED_ALIGNED` 现货流、强 `IV/RV14` 背离或真实 `P×D` 符号反转。 |
| **情形 B**：彻底证伪当前 FHS 认知注入方式 | **不适用** | 与 V2（`0/7` 深化）形成鲜明对比：`@3.0` + 2 指标 FHS 根治了 V2 的 `"高度重叠"` 折叠（`13/15 → 0/3`）与樱桃采摘，在 Run #1 两局均经独立盲审确认为 **`beneficial_cognitive_deepening` 并双夺 `#1`**（尤其 `1118 B2*` 将不利严重度 `1,300 > 1,200` 置 `strongest_counter` 首位），且 `0/3` FHS-in-C 泄漏。FHS 认知深化能力真实存在，尚未证伪。 |
| **情形 C：`INSUFFICIENT_EVIDENCE`** | **唯一正式裁定** | 既不把高方差、小样本的初步深化包装成“可靠成功”，也不把已被解锁的正向机制草率证伪。**不准入生产、暂不授予正式 `B2*` 研究候选资格、保留 `A0` (`@1.6-underwriting`) 为权威基线、在 `9/12` POST 停止。** |

### 11.2 若未来决定重开前瞻验证，仅需满足的三项极简前提
1. **先攒齐真实新案卷（勿再重复消费旧局）**：从线上 `xx-eu` 只读导出至少 **3–5 份** 全新未消费 `p0_strict@1` `daily_r16` 冻结案卷，至少覆盖：`OBSERVED_ALIGNED` 现货流冲突、`IV / RV14` 明显背离（如 `< 0.8×` 或 `> 1.3×`）、以及真实 `LIMITED` / 频重压缩场景。
2. **先独立评估纯 Prompt 卫生红利 (`A1* - A0`)**：`A1*` 在无 FHS 条件下已 `3/3` 击败 `A0`（仅 `+8.7%` 输出），其 `1/S_T` 几何认知、五态证据标签与 `m1 ↔ C(1)` / 前置 `C(4)` 收口是**独立于 FHS 的低成本候选项**。
3. **补齐第 6 项两处极简元数据（仅用于消除结构性盲区）**：若再次测试 FHS 注入，须在第 6 项表头同时披露 **`S_0·σ_16 (RV14)` 美元尺度**（使 `IV vs RV14` 对比可计算）与 **经验池实际样本量与年份跨度**（如 `n = 1,448，2022-11 至 2026-11`，杜绝将 `14d` 波动窗误读为 `"14d"` 样本池），并将 `"按 0.1 倍数量缩放"` 改为更直白的 `"1 BTC 牌面口径为下表数值 ×10"`。

---

## 12. 交付前自检与最小全局对齐（`ASTRA_MODEL_STYLE` v1.5）

1. **删掉这道限制会出什么具体错误？** 删掉“先冻结独立盲审再揭示交割结果”会把事后两局全 `0.00` 赔付误读为决策质量无差异；删掉 `1117` 同字节 Repeat #2 会仅凭 Run #1 的 `2/2` `#1` 过早授予 `B2*` 情形 A 候选资格，掩盖 `ord07` 的 `24.7k` 循环退化与 `A0` 选边翻转；删掉 `12` POST 硬顶与独立账本会导致无限调参漂移。
2. **这一处失败会不会抹掉前面已经有效的结果？** 不会。`B2*` 在 Repeat #2 的退化与最终 `INSUFFICIENT_EVIDENCE` 裁定完全不破坏主仓 `xxproject-v2`（零修改、`V2.2.7` / `@1.6` 完好）、不破坏 `fhs_historical_liability_prior@1.1.0` + `Ext-1478` 数学资产，也不破坏 V2 归档与 V3 Run #1 已验证的 4-way SHA-256 证据链。
3. **使用者现在能走到哪一步？** 统筹窗口与用户可直接审阅本报告、两份 `.patch`、两份盲审原文及 `V3_DELIVERABLES_MANIFEST.json`，立即以「保留 `@1.6` 权威基线、停止 V3 调参、保留 `3/12` 未使用额度」正式结项；*尚未接通部分*：未修改任何生产 Prompt/代码，未将 `B2*` 或 `A1*` 接入实盘，未在 `OBSERVED_ALIGNED` 强流冲突或强 `IV/RV14` 背离的新导出案卷上完成前瞻验证。

*报告镜像*：[BAYESIAN_PLAYER_V3_FINAL_REPORT.md](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/bayesian_player_v3/deliverables/BAYESIAN_PLAYER_V3_FINAL_REPORT.md) ｜ *离线不变式单测（阶段一冻结状态）*：`pytest bayesian_player_v3/tests/test_v3_offline.py -q` → `4 passed in 0.39s`（未修改已冻结测试）。
