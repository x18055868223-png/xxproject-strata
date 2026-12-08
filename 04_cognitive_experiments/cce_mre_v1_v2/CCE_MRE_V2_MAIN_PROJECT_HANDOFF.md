# CCE-MRE-V2 主项目统筹窗口交接指南

**上游仓库：** `https://github.com/x18055868223-png/xxproject-v2`  
**候选隔离分支：** `cce-mre-v2-candidate` @ `32e36bdb2e876e82e421aa561829336d1ed0a1c2`（纯增量 `11` 文件，`+4,946 / -0` 行）  
**生产切流授权：** **无**（`deploy/cognitive/active.json` 必须继续保持 `default_v1` / `v2.2.8-cce-r2`）

---

## 一、双补丁交付清单（全部纯增量、零删除、零个人路径、无 BOM）

| 补丁文件 | 定位与推荐动作 | 文件数 / 字节 | SHA-256 | 三基线 `git apply --check` |
| :--- | :--- | :---: | :--- | :---: |
| **`patches/cce_mre_econ_v2_only_candidate.patch`** | **【唯一推荐消费】** 独立 `E2`（`mre_econ_v2`）纯合同经济事实插件，**100% Python 标准库**（仅依赖 `decimal/hashlib/math/pathlib/typing` + 宿主 `default_v1`/`register_plugin`，**零 `numpy`/`pandas`/`mre_v2`/网络/侧车依赖**）。**仅限隔离 shadow 候选，禁止直接切流。** | `3` 文件 / `25,030 B` | `39C255354C859A2C76509755B405BF3DF1E3836FD32134B11D05B406DE79DD6D` | `55220e5`: **0** / `063a20c`: **0** / `37000ea`: **0** |
| **`patches/cce_mre_v2_isolated_candidate.patch`** | **【研究归档，禁止上线】** 含 `E2` + `M2`（`mre_v2`）+ `mre_har_fhs_core.py` + `mre_index_1h_v1.py` + 冻结参数/残差池 + `tests/test_cce_mre_v2_plugin.py`（10/10 单测）。因 `M2` 单次 Prompt 注入已证伪，**勿装载 `mre_v2` 到生产决策链路**。 | `11` 文件 / `180,013 B` | `F1711FFC9A92B8F67DB2D891987F47B81BED423E3B3D01F50471CC13F472BC07` | `55220e5`: **0** / `063a20c`: **0** / `37000ea`: **0** |

> **本地 `xxproject-v2-v228` 并发改动提示**：本轮校验 `git apply --check` 时未对 `xxproject-v2-v228` 做任何写操作；检测到该工作树存在主项目窗口并行未提交改动（含 `deploy/cognitive/active.json`、`tools/astra_player_input_v1.py` 等）。两份补丁均为全新文件追加，建议优先装载在 `V2.3.1`（`063a20c` / `37000ea` 及之后支持 `tools/cognitive/<plugin>.py` 动态发现的版本）并在主项目提交稳定后运行全套隔离回归。

### `E2` 独立补丁包含的 3 个文件

1. `tools/cognitive/mre_econ_v2.py` — 纯合同经济事实计算与渲染（`Decimal(ROUND_HALF_UP)`、`BTC6` 精度、显式区分 `day` 交割费豁免与 `week`/`month` 每实值腿条件交割费，零改动原 `default_v1` 证据链）。
2. `deploy/cognitive/mre_v2/prompt_econ_v2.json` — `E2` 正向金融责任耦合 Prompt 资产。
3. `deploy/cognitive/active.econ_v2.example.json` — 示例配置（**不会**覆盖 `deploy/cognitive/active.json`）：
   ```json
   {
     "plugin": "mre_econ_v2",
     "version": "v2.3.1-cce-mre-econ-v2",
     "include_cognitive_notes": true,
     "prompt_file": "deploy/cognitive/mre_v2/prompt_econ_v2.json"
   }
   ```

---

## 二、`E2` 后续隔离 Shadow 验证准入与回滚流程

### 2.1 禁止立即切流的原因

`E2` 在高张力 `0.350Δ` 历史诊断局 `2–0` 显著占优（各 `+6.0` Core），但在唯一已冻结 `0.240Δ` 实盘周一局 `LIVE024_20261208` 上 **`0–2` 落后 `default_v1`**（`13.0 vs 16.0`、`14.0 vs 15.0`），且 3/3 唯一牌面均为 UTC 周一 `day` 期权（未实测 `week`/`month` 条件交割费）。

### 2.2 推荐装载与验证门禁（不消耗额外主链路风险）

1. **打补丁（不激活）**：
   ```powershell
   git apply --check patches/cce_mre_econ_v2_only_candidate.patch
   git apply patches/cce_mre_econ_v2_only_candidate.patch
   ```
   确认 `deploy/cognitive/active.json` 仍为 `"plugin": "default_v1"`。
2. **建议补测样本（`3–5` 个自然 `0.240Δ` 周期）**：
   - 覆盖 **非周一** 工作日及周末自然牌面（`LIVE024` 之后首个自然局：`2026-12-08T16:01:00Z` 起）；
   - 至少覆盖 `1` 局 **`week`/`month`** 到期期权以实测条件实值交割费文案与算术；
   - 必须通过 `Plan + short_delta_target_abs == 0.24 + configuration_id + render_version + source_sha256` 校验制度身份，**严禁仅凭到期日推断**；
   - 多批盲审改为 **跨批共享游标的连续拉丁方**（每臂在 `BLIND_ALPHA` 出现次数差 `≤ 1`），规避本轮 `1/12` PRNG 碰撞（`F2`）；
   - 结案时追加 1 条只读 `GET /user/balance` 原始时间戳回执（`F1`）。
3. **一键回滚（零数据迁移）**：
   - 若仅作 shadow 配置：恢复 `active.json` 为 `default_v1 / v2.2.8-cce-r2` 并重启对应服务；
   - 若彻底移除代码：直接 `git apply -R patches/cce_mre_econ_v2_only_candidate.patch`（删除 3 个新增文件即可）。

### 2.3 Stage-0 隔离基线回归复核结果（参考）

- `pytest`（`candidate_repo @ 32e36bd`）：**`52 passed, 0 skipped`**（含 `test_cce_mre_v2_plugin.py` 10/10，parquet RV 误差 `< 1e-12`）；
- `test_runtime_fault_isolation.py`：**`5 passed`**；
- `deploy/xxproject_server/build_release.py`：**`exit 0`**（`265` 文件，`2,127,650 B`，`xxproject-server-32e36bdb2e87-9d40dfc63864`）；
- `scripts/verify_v2_harness_offline.py`：**`8/8 PASS`**（含 `_verify_live_024_identity` 升级后复核）。

---

## 三、`MRE_FHS_HAR_1H_DOW_V1` 数学资产推荐落点

| 落点 | 建议 | 理由 |
| :--- | :---: | :--- |
| 单次 `deliver_verdict` Prompt 注入（`mre_v2`） | **关闭** | 连续两代（V1+V2 共 24 次调用）未获正向认知增量；V2 强耦合下 `0–4` 负于 `E2`，T1 硬错达 `4.5×`（`17–18 vs 3–4`）。 |
| MEBO `ExecConfig` / 确定性策略参数 / 仓位/行权价选型 | **保留启用** | 数学验证完全有效，无自然语言压缩损耗与 VRP 语义滑坡风险。 |
| Workbench 审计面板只读指标列 | **可选展示** | 供人工复盘对比 `c₀ / R / P / D / HAR vs IV`（注意独立标注 `P` 为到期赔付概率而非盘中触腿率，并注明 VRP 正常溢价，严禁自动标注“市场错价”）。 |
| 未来若再探索 LLM 耦合 | **仅限非单次架构** | 若未来有研究预算，须评估两阶段草稿-校验或结构化字段分离，避免单次 JSON 压缩挤出（**本轮不立项、不申请预算**）。 |

---

## 四、沉淀的 LLM 业务经验档案（`EXP-MRE-V2-01 .. 05`）

| 编号 | 经验条目 | 核心实证 | 工程指导 |
| :--- | :--- | :--- | :--- |
| **`EXP-MRE-V2-01`** | **合同经济事实（确定性算术）可稳定融入主文** | `E2` 将 `c₀ / 净赔付 / 封顶尾损 / 费率` 从 V1 `0/4` 附注提升至 V2 **`4/4` 主文整合、零算术错** | 可在 `E2` 方向做小步精修，切勿塞入过多概率/波动率模型指标。 |
| **`EXP-MRE-V2-02`** | **“CoT 懂 ≠ 输出对”的输出压缩挤出定律** | `M2` 思维链 `4/4` 读懂 `HAR/IV`、`0/4` 混 `P`/触腿率，但单次 JSON 输出中 `rationale -21.4%`、反号、漏主链、丢 `M1` 论证 | 评估 Prompt 改动必须同时审 **CoT + 终稿 JSON**；控制单次裁决信息维度上限，避免“信息越多 → 终稿越短越错”。 |
| **`EXP-MRE-V2-03`** | **`HAR < ATM IV` 的 VRP 盲区** | `4/4` `M2` CoT 零提 VRP，`2/4` 受 Prompt 诱导直接得出“IV 偏贵利于卖权” | 严禁在无 VRP 正常溢价先验约束下提示模型“对比 `HAR` 与 `IV` 辅助选边”。 |
| **`EXP-MRE-V2-04`** | **主文长度比 CoT token 更贴近盲审质量，但 token 匹配不救 `M2`** | 合池 `core vs rat_chars ρ = +0.6900` > `rsn_tok ρ = +0.4729`；`LIVE024 r2` token 匹配（`20.4k/21.0k/21.6k`）`M2` 仍垫底 | 复测对照应同时记录 `rsn_tok` 与 `rat_chars / cond_chars / notes_chars`。 |
| **`EXP-MRE-V2-05`** | **新制度身份必须五要素校验，不得看日期** | `2026-12-07` 已是 `daily_r16@8` 却仍为 `V2.2.7 0.350Δ` | 自动化采样/归档管线强制核验 `plan_id + short_delta_target_abs + configuration_id + render_version + source_sha256`。 |

---

## 五、上游微瑕备忘（供主项目统筹评估）

1. **`tools/astra_player_input_v1.py` 文案微瑕**（对应 `LIVE024` 渲染文本第 43 行）：前 8h 与近 4h 均标 `价流不一致`，但紧接写 `延续净主动卖与上行（前后两段均价流同向）`，易被模型误解为“价与流同向”，建议后续微调为 `（前后两段价流背离方向一致）`。
2. **全臂共性 Prompt 提醒候选**（`default_v1` / `E2` 均可小修评估，非紧急）：
   - `6/12` 漏写 P5 入场后触腿门禁；
   - `4/6` `LIVE024` 将 `OBSERVED_UNALIGNED` 误贴到跨源报价/K 线；
   - `5/6` 历史局漏提已排除 `16:00:00Z` 桶（注：如主项目 `37000ea` 及后续版本已调整 bucket 预算与时窗说明，按最新 `default_v1` 基准复核）。
