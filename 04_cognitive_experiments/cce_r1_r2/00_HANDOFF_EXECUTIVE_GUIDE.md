# xxproject CCE 科研成果合计移交指南（面向主项目成果变现）

> **移交日期**：`2026-12-07`（`UTC+8`） · **覆盖周期**：`CCE-R1 (Stage-0 / Stage-1)` + `CCE-R2 (Stage-0 / Stage-1)`
> **目标受众**：`xxproject` 主项目工程团队、量化/产品负责人、科研总控
> **核心原则**：本移交包仅保留**经实证验证、可追溯、可直接转化为生产能力或工程治理的高信号资产**；已剔除原始 SSE 流、多 MB CoT 原始文本与未执行预锁包（完整科研底稿归档见文末各轮 `.zip` SHA-256 指针）。

---

## 一、一页纸总账与核心结论

| 维度 | 累计实证总账 | 关键结论（可直接用于决策） |
|---|---|---|
| **真实付费调用** | **`12` 次**（`R1` `6` 调 + `R2` `6` 调；合并历史 V2 `28` + V3 `9` 共 **`49` 次 DeepSeek 调用 / `45` 有效**） | 全部 `0` 自动重试、`0` loopback 污染；累计估算费用 **`¥3.8824`**（`R1` 谷时 `¥0.9862` + `R2` 峰时精确 `¥2.8962`） |
| **生产代码改动** | **`0` 行**（全程只读审计 `xxproject-v2-v22` / `v228`） | 本移交包不直接修改生产，所有落地方案均给出明确代码行号、风险分级与验收门控 |
| **基线对齐状态** | 线上 `LIVE` (`origin/main`)：**`V2.2.7` (`a4e7012`)**<br>本地未推送工程候选：**`V2.2.8-rc2` (`f71278a`)** | `V2.2.8-rc2` 已完整修复 R1 发现的 ARD/1m 路径漏传与旧 `L1406` 退出措辞；**上线前勿将 RC 基线与 `V2.2.7` 混淆** |
| **模型与 Prompt 裁决** | **R1（`Pro` vs `Flash`）**：`Flash` 便宜 `3.49×`、快 `2.45×`，但 `n=3` 且简单局有 `1/3` 分钟差算术错，**不直接切生产**<br>**R2（`A0` vs `P1 r2`）**：**`MIXED_NO_OVERALL_PROMOTION` + `DEFER_BATCH_2`** | **禁止用 `P1 r2` 整体替代 `A0`**（Track A `1/3 vs 1/3` 打平，盲审 `A0` `2:1` 胜［已降权］；`P1 r2` 清空牌面后提醒导致 `P5`/`85% TP` 丢失 `0/3` 与终稿漏事实），**仅摘取其验证有效的局部原语与工程改进** |
| **独立质量保障** | **3 轮独立只读红队反证** + **2 轮严格匿名盲审** | R2 Stage-1 红队 `PASS_WITH_TARGETED_FIXES` 的 `3 HIGH + 7 MEDIUM + 5 LOW` 发现已 **100% 闭环**；`REAL_20261121` 事后交割价全程保持封存未读取 |

---

## 二、主项目成果变现路线图（按确定性与 ROI 严格排序）

### Phase 1A｜立即落地：纯代码与解析契约修复（零模型随机性 · 最高 ROI）

> **无需新增任何 LLM API 预算，不改变模型推理自由度，建议直接纳入主项目最近一次发布窗口。**

| 优先级 | 落地项 | 目标文件与精确位置 | 解决的真实痛点 | 验收标准（Go / No-Go） |
|---|---|---|---|---|
| **P0** | **合入并发布 `V2.2.8-rc2` (`f71278a`)** | `astra_deal_runner_v1.py`, `tools/cognitive/default_v1.py`, `astra_player_input_v1.py` | 消除 `V2.2.7` 线上 **`9/9`** 丢 ARD 与 1m 24h 路径截断、`16:00Z` 边界桶漏洞及旧 `L1406` 误导文案 | `plugin.render_evidence() == build_input()` 在 `1129/1130/1201` 逐字节一致；按标准静默窗口发布 |
| **P1** | **修复 `P5` `C`-ID 解析坍缩** | `astra_decision_seal_v1.py:491–509` (`extract_frozen_c_ids`) | 解决 `Pro @1.6` **`14/14 (100%)`** 因 `\bC\d+\b` 不识别 `（1）..（4）`/CJK 边界而坍缩为单一 `{'C1'}` 的隐患（`EXP-E01`） | 支持顶层 `（1）..（4）` / `(1)..(4)` 与 CJK 边界；**单测防误匹配正文嵌套序号**；回归全部历史冻结案卷向后兼容 |

---

### Phase 1B｜渲染层确定性派生与文案澄清（零模型改参 · 须升 `RENDER_VERSION` + 影子回放）

> **属于喂给 LLM 的 `input.md` 渲染变更，须升级 `RENDER_VERSION` 并在影子流验证无副作用后再切主链。**

| 优先级 | 落地项 | 目标文件与精确位置 | 解决的真实痛点 | 关键工程约束 |
|---|---|---|---|---|
| **P1** | **预计算关键时间戳相对时长** | `astra_player_input_v1.py` | 根治跨 3 轮反复出现的 UTC 心算错误/丢弃（`V2 ord05` `6.4h→9+h`、`R1 ord01` `38m→62m`、`R2 1121` 双臂漏报距读牌仅 `16m`；`EXP-B02`） | 格式示例：`15:43:00 UTC（距图表末点 16 分钟）`；单测保证严格 `as-of` 非负与零前瞻 |
| **P1** | **标注无符号跨源盘口差幅 `\|OB − chart\|`** | `astra_player_input_v1.py` | 缓解 CoT 读到盘口数值却在终稿丢失（全量 `4/6→1/6`；`1204` 差幅 `182 USD`；`EXP-B03`） | **严禁输出带正负号的 `OB − chart`**（避免诱导模型违反分源规则、将其误读为盘中方向动量） |
| **P2** | **拆分 `exit_review_note` 为并列两短句** | `astra_player_input_v1.py:1373–1378` | 缓解 `V2.2.8-rc2` 单句复合结构导致 `A0` 在 **`2/3`** 局将 `P5` 触腿混写为 `M1触发事实` 的副作用（`EXP-A04`） | 明确分列：① 通道一 `M1` 越界即独立机械退出（不看 `C`）；② 通道二 `P5` 退出须 `入场后触腿 + 合格C破坏` |

---

### Phase 2｜极简 `A0+` Prompt 局部原语（低侵入 `<120` 字 · 待前瞻样本影子对照）

> **不要整包搬入 `P1 r2`！** 仅在 `V2.2.8` 上线并积累 **`6–10` 份全新未消费自然牌面**后，在现行 `@1.6` (`A0`) 上打包测试以下 3 条极简原语（参考 `04_REUSABLE_TOOLS_AND_REFERENCE_PROMPTS/prompt_diff_1.6_vs_p1_r2.patch`）：

1. **`m1=new_entry ↔ C1` 显式单句锁（`<30` 字，写入 `initial_prompt.json` `(1)`）**：`选 new_entry 时 C1 容忍保持在短腿外侧，排除浅入后返回`（`EXP-A02`：`new_entry` 风险子集跨 V3+R2 `0/6` vs `Pro @1.6` `3/9`，Fisher `p_two=0.2286`，待单因素验证）。
2. **分源独立观测 vs 四态标签澄清（写入 `initial_prompt.json` `(3)`）**：明确正常分源独立观测（图表末点 vs 原生盘口）勿统贴为 `OBSERVED_UNALIGNED`（`EXP-A03`：`A0 2/3` 错贴 vs `P1 0/3`）。
3. **适度去重 + 保留牌面后极简近邻自核卡（双锚布局）**：继承去重带来的耗时/成本下降信号（`P1` 本批 `3/3` 降 `-36.9%` 输出 / `-37.4%` 耗时，缓解 `ord01` `551.9s` 逼近 `600s` 超时险情；`EXP-D01`），同时**保留牌面后 5–8 行近邻自核卡**防止顶部规则衰减（`EXP-A01`），并明确 `cognitive_notes` 不可替代权威主字段汇报关键事实（`EXP-B03`）。

---

### Phase 3｜待未来 CCE-R3 定向验证的高价值假设（当前不上线）

1. **`UNALIGNED / STALE` 现货流原始 `BTC` 数值折叠实验（`EXP-B01`）**：当 `fast_4h` 缺失核心身份/完柱时钟或 `STALE` 时，主牌面仅渲染状态与原因、折叠具体 `BTC` 量级（如 `-1,314.6 BTC`），验证能否治本“口头合规 + 实质升格”分裂。
2. **`deepseek-flash` 影子对照（成本降低 `3.49×`、提速 `2.45×`）**：在 `V2.2.8` + 相对时长预计算上线后，于 `6–10` 份未消费自然牌面与 `deepseek-v4-pro` 并跑影子评估，重点核查其简单局算术错率与 `effort=high` 稳定性。
3. **`1/S_T` 锚点 BTC 赔付预计算（`EXP-C01`）**：若业务确需显式引入逆向凸性，由确定性代码给出 2–3 个锚点数值（替代抽象公式防长 CoT 自我摘要算错），同时监测是否诱发无依据偏 Call。

---

### 明确停止投入清单（DO-NOT-DO 红线）

1. **禁止用 `P1 r2` 整体替代生产 `A0`**，亦禁止无尾部近邻提醒的纯顶部 `3k+` 字巨型 `instructions` 方案。
2. **禁止继续堆叠系统 Prompt 长度**（`@2.0` `+36%`、`@3.0 A1*` `+80%`、`P_MIN` `+32%` 均证伪“越长越稳”）。
3. **禁止靠微调 Prompt 措辞强拧 `Reject` 率**（累计 `45/45` 有效 DeepSeek 调用 `100% Accept`，属 `RULEBOOK:46` 与隐藏权利金制度边界，应由制度/MEBO 层治理）。
4. **严禁对非法金融指令 JSON 做自动正则修补**（面对 `R1 ord04` 类未转义英文双引号导致的 `DELIVERY_PROTOCOL_ERROR`，必须维持严格拒收，只允许协议层合规重试或 Prompt 避免 ASCII `"` 诱导，绝不静默篡改金融指令文本）。
5. **严禁使用已消费诊断局（`1203/1204/1129/1130`）或单次 `n=3` 样本外推长期正 EV**；`REAL_20261121` 交割价在完成正式前瞻盲测前应继续保持封存。

---

## 三、移交包目录导航（`20` 份核心资产 + `MANIFEST_SHA256.json` = `21` 个文件）

| 目录 / 文件 | 角色与消费方式 |
|---|---|
| **[01_EXPERIENCE_PLAYBOOK/LLM_BUSINESS_EXPERIENCE_PLAYBOOK.md](01_EXPERIENCE_PLAYBOOK/LLM_BUSINESS_EXPERIENCE_PLAYBOOK.md)** | **最核心知识资产**：10 张 9 要素 LLM 业务经验卡（`EXP-A01..E01`），Prompt 工程师与量化研发必读 |
| **[02_DECISION_REPORTS/CCE-R2_Stage-1_Report.md](02_DECISION_REPORTS/CCE-R2_Stage-1_Report.md)** | **R2 最终主报告**（交付一至五，含四轨解盲表、四分类优化清单与红队 15 项全量处置矩阵） |
| **[02_DECISION_REPORTS/CCE-R1_Stage-1_Experiment_Report.md](02_DECISION_REPORTS/CCE-R1_Stage-1_Experiment_Report.md)** | **R1 `Pro vs Flash` 对照报告**（成本/耗时/可靠性/算术错/JSON 协议失败实证） |
| **[02_DECISION_REPORTS/CCE-R1_Stage-0_Research_Dossier.md](02_DECISION_REPORTS/CCE-R1_Stage-0_Research_Dossier.md)** | **R1 基线审计报告**（发现 `V2.2.7` ARD/1m 路径漏传与历史 V2/V3 适用边界的源头文档） |
| **[03_VERIFICATION_AND_REDTEAM/INDEPENDENT_COUNTER_EVIDENCE_REVIEW_R2_S1.md](03_VERIFICATION_AND_REDTEAM/INDEPENDENT_COUNTER_EVIDENCE_REVIEW_R2_S1.md)** | R2 Stage-1 独立只读对抗式反证逐字原文（含 3 条 Steelman 替代假说与门控建议） |
| **[03_VERIFICATION_AND_REDTEAM/INDEPENDENT_COUNTER_EVIDENCE_REVIEW_R2.md](03_VERIFICATION_AND_REDTEAM/INDEPENDENT_COUNTER_EVIDENCE_REVIEW_R2.md)** | R2 Stage-0 独立反证逐字原文（推动 `P1 r2` 补回 12 项条款与双相账本加固） |
| **[03_VERIFICATION_AND_REDTEAM/INDEPENDENT_COUNTER_EVIDENCE_REVIEW.md](03_VERIFICATION_AND_REDTEAM/INDEPENDENT_COUNTER_EVIDENCE_REVIEW.md)** | R1 Stage-0 独立反证逐字原文 |
| **[03_VERIFICATION_AND_REDTEAM/R2_Stage-1_BLIND_REVIEW_VERBATIM.md](03_VERIFICATION_AND_REDTEAM/R2_Stage-1_BLIND_REVIEW_VERBATIM.md)** | R2 Stage-1 独立盲审完整逐字原文（`29,544 B` 正文 + 隔离 `[Post-Unblinding Editor Note]`） |
| **[03_VERIFICATION_AND_REDTEAM/r2_43_calls_and_request_audit.json](03_VERIFICATION_AND_REDTEAM/r2_43_calls_and_request_audit.json)** | 跨 V2/V3/R1 共 43 次历史调用的机器审计原表（含 `P5` `C`-ID 与 `m1↔C1` 统计底座） |
| **[03_VERIFICATION_AND_REDTEAM/r2_stage1_runs_summary.json](03_VERIFICATION_AND_REDTEAM/r2_stage1_runs_summary.json)** / **[r1_stage1a_runs_summary.json](03_VERIFICATION_AND_REDTEAM/r1_stage1a_runs_summary.json)** | R2 (`6` 调) 与 R1 (`6` 调) 的机器汇总 JSON |
| **[03_VERIFICATION_AND_REDTEAM/cce_r2_api_budget_ledger.jsonl](03_VERIFICATION_AND_REDTEAM/cce_r2_api_budget_ledger.jsonl)** / **[cce_r1_api_budget_ledger.jsonl](03_VERIFICATION_AND_REDTEAM/cce_r1_api_budget_ledger.jsonl)** | R2 双相预算账本（`12` 行）与 R1 预算账本（`6` 行） |
| **[04_REUSABLE_TOOLS_AND_REFERENCE_PROMPTS/cce_r2_harness.py](04_REUSABLE_TOOLS_AND_REFERENCE_PROMPTS/cce_r2_harness.py)** / **[cce_r1_harness.py](04_REUSABLE_TOOLS_AND_REFERENCE_PROMPTS/cce_r1_harness.py)** | 可直接复用于影子测试 / CCE-R3 的双相账本、严格归约、匿名盲审与 `audit-p5` 工具链（*注：CCE-R3 盲审前按 R2 报告 `§5.2` 补上换行规范化与行内 `：(1)` 掩蔽*） |
| **[04_REUSABLE_TOOLS_AND_REFERENCE_PROMPTS/test_cce_r2_harness_offline.py](04_REUSABLE_TOOLS_AND_REFERENCE_PROMPTS/test_cce_r2_harness_offline.py)** / **[audit_r2_43_calls.py](04_REUSABLE_TOOLS_AND_REFERENCE_PROMPTS/audit_r2_43_calls.py)** | 离线回归测试（`4/4 PASS` on `V2.2.8-rc2`）与跨轮审计脚本 |
| **[04_REUSABLE_TOOLS_AND_REFERENCE_PROMPTS/candidate_task_p1_consolidated.json](04_REUSABLE_TOOLS_AND_REFERENCE_PROMPTS/candidate_task_p1_consolidated.json)** / **[prompt_diff_1.6_vs_p1_r2.patch](04_REUSABLE_TOOLS_AND_REFERENCE_PROMPTS/prompt_diff_1.6_vs_p1_r2.patch)** | **仅作局部原语摘取参考，勿整体上线**（供提取 `m1↔C1` 与分源独立观测单句） |
| **[MANIFEST_SHA256.json](MANIFEST_SHA256.json)** | 本移交包 100% 文件字节数与 SHA-256 校验总表 |

---

## 四、剔除项说明与原始全量归档溯源

为确保主项目移交包轻量化与高信噪比，以下底稿未重复装入本包，但已完整归档于对应阶段 `.zip` 中（若需审计原始 SSE 流或长 CoT 文本，可按 SHA-256 直接调取）：

- `CCE-R1_Stage-0_Deliverables_20261207.zip`（`42` 文件，`347,787 B`，SHA-256 `E64B81DE...`）
- `CCE-R1_Stage-1_Deliverables_20261207.zip`（`96` 文件，`2,069,151 B`，SHA-256 `0116004A...`）
- `CCE-R2_Stage-0_PreAuth_Deliverables_20261207.zip`（`31` 文件，`259,552 B`，SHA-256 `21D7CC6C...`）
- `CCE-R2_Stage-1_Deliverables_20261207.zip`（`92` 文件，`2,004,428 B`，SHA-256 `D58FBF58D2514309F0B8931CC5A150FBC0E61E36B8A7FC814CA4CC3F21BD6863`）
