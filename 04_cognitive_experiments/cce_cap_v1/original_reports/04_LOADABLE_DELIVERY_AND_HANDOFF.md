# 交付四：可装载隔离认知成果与交接说明（CCE-CAP-V1）

> **生产防火墙声明（铁律）**：本交付物为**完全隔离的候选工程资产**。生产配置 `deploy/cognitive/active.json` 在权威仓库与候选仓库中均保持 **`default_v1` 零改动**；上游核心 `astra_financial_instruction.py`、`astra_llm_transport_v1.py`、`astra_player_dossier_v1.py` 及全部交易/风控模块**零改动**。鉴于交付三实证结论（`Outcome 4` 初步成立、MRE 尚未通过准入、样本 `n=2`），**本交付不构成生产切流建议，不因工程就绪而降低认知准入标准**；但在技术上做到“统筹窗口可直接审查、零返工装载、一键回退”。

---

## 1. 候选 Commit、补丁指纹与纯增量文件清单

- **候选分支与最终 Commit**：`cce-cap-v1-candidate` @ **`0750c5fbe76aac356f1cf3e559e3f7e7cd022ceb`**（基于 `V2.3.1 93795a1`）
- **独立补丁文件**：[cce_cap_v1_isolated_candidate.patch](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-cce-cap-v1/patches/cce_cap_v1_isolated_candidate.patch)
  - 大小：`236,380` 字节
  - SHA-256：`a4e92a23ec713b5f55fd067830e4ca7fc1062b41fe267af8b7180a0f5af21279`
  - 卫生核验：`UTF-8 BOM = False`、`个人路径/密钥泄露 = False`、`上游文件改动数 = 0`（`15` 个纯新增 `A` 文件）

| 新增文件（相对仓库根目录） | 作用与定位 | SHA-256 |
| :--- | :--- | :--- |
| `tools/cognitive/cap_v1_semantics.py` | 确定性共享合同经济 + 冻结 MRE 到期金融语义转换引擎 | `83d3274e263b4dede1f4a2b97af1a7beb1088b471e474f411c1b1c2e2319bc7b` |
| `tools/cognitive/cap_v1_plugins.py` | 4 个隔离 `CognitivePlugin`（`cap_v1_static_econ` / `cap_v1_static_mre` / `cap_v1_tool_econ` / `cap_v1_tool_mre`） | `59c493e4a58f0027191e504967bf5d0f1f70f1c7e00d331a3d0f814d006b504d` |
| `tools/cognitive/cap_v1_protocol.py` | 隔离两阶段 `/responses` 协议实现（研究归档，不建议用于生产） | `08dc083dd2be597fb1a14c33845442e755e278c975c0d36a6383b6ff95a1ffc0` |
| `tools/cognitive/mre_index_1h_v1.py` | 纯 Deribit 1h 指数序列校验适配器 | `7240f2f26a521c46222a3f6eb6d8ccbe7735cb1d92c3226173d46de88baead7b` |
| `deploy/cognitive/cap_v1/CAPABILITY_SPEC.md` | 能力包规范、金融语义定义与正反例边界 | `cc741256c7a8df77cf6ef0332a26ce0843be905c613c85f0f0ffbf077352c591` |
| `deploy/cognitive/cap_v1/mre_frozen/*` (3 文件) | 逐字节原样冻结的 `mre_har_fhs_core.py`、配置与 `N=1,223` 残差池 | 见交付二 §1 校验表 |
| `deploy/cognitive/cap_v1/prompt_cap_v1_*.json` (4 文件) | 4 臂 SHA 校验 Prompt 配置（含 `static_econ`、`static_mre`、`tool_econ`、`tool_mre`） | 纳入补丁与总清单 |
| `deploy/cognitive/active.cap_v1_static_econ.example.json` | **非激活示例配置**（Arm A：推荐优先进入未来影子确认的轻量静态经济候选） | 纳入补丁与总清单 |
| `deploy/cognitive/active.cap_v1_static_mre.example.json` | **非激活示例配置**（Arm B：静态金融语义 MRE 研究候选，暂缓准入） | 纳入补丁与总清单 |
| `tests/test_cce_cap_v1.py` | 数学边界、红队回归与本地 `127.0.0.1` SSE 回环自动化测试 | `4ef2c6b8783c037bcf3f943954bbc699fe791f8877fcab41a1650e811d944328` |

---

## 2. 完整回归验证与双版本兼容性实证（Commit `0750c5f`）

| 验证项 | 执行命令 / 范围 | 实测结果 |
| :--- | :--- | :--- |
| **全套单元测试与架构不变式** | `pytest -q tests/test_cce_cap_v1.py tests/test_architecture_invariants.py tests/test_runtime_fault_isolation.py` | **`17 passed` (`0 skipped`, `27.51s`)** |
| **双基线补丁洁净应用检查** | `git apply --check cce_cap_v1_isolated_candidate.patch` 分别于 `V2.3.0 LIVE (55220e5)` 与 `V2.3.1 (93795a1)` 独立 worktree | **双基线均 `exit 0`（零冲突）** |
| **正式服务器发布打包校验** | `python deploy/xxproject_server/build_release.py --output ...`（不传 `--allow-dirty`） | **`worktree_state: clean`，`release_id: xxproject-server-0750c5fbe76a-85e3faaf0fb2`，`package_sha256: f83a8f97...`，`260` 文件，`daily_r16@8`** |
| **本地 `127.0.0.1` SSE 回环 E2E** | `cce_cap_v1_harness.py loopback-e2e` 于 `LIVE024_20261208` 与 `REAL_20261120` | **两案均 `LOOPBACK_E2E_PASS`（`A/B/C/D` 6 POSTs + 盲审包生成通过）** |
| **线上配置防污染核验** | 检查 `candidate_repo` 与 `xxproject-v2-v228` 之 `deploy/cognitive/active.json` | **两处均为 `default_v1`（零改动）** |

---

## 3. 装载、影子验证与一键回退操作说明（仅在未来获单独授权后使用）

### 3.1 合入隔离补丁（零生效，不改变线上 `default_v1`）
```bash
git apply --check cce_cap_v1_isolated_candidate.patch
git apply cce_cap_v1_isolated_candidate.patch
pytest -q tests/test_cce_cap_v1.py tests/test_architecture_invariants.py tests/test_runtime_fault_isolation.py
```

### 3.2 仅在获明确授权进行单轮影子/确认测试时切换插件
由于 `Arm A (cap_v1_static_econ)` 与 `Arm B (cap_v1_static_mre)` 均为标准**单轮静态 `CognitivePlugin`**，与现行 `V2.3.0 / V2.3.1` 生产运输层 `astra_llm_transport_v1.py` **100% 原生兼容，无需任何两阶段改造**：
- **装载轻量静态经济候选（Arm A，优先推荐用于未来确认）**：
  在插件注册入口导入 `tools.cognitive.cap_v1_plugins` 后，按 `deploy/cognitive/active.cap_v1_static_econ.example.json` 配置运行（或通过隔离配置路径指定，不直接覆盖生产默认文件）。
- **装载静态 MRE 研究候选（Arm B，仅限离线/确认对照）**：
  对应 `deploy/cognitive/active.cap_v1_static_mre.example.json`（需确保实时 1h Deribit 指数源已按 `mre_index_1h_v1.py` 注入；缺失时自动降级为 `UNAVAILABLE` 且 `blocks_player_decision = false`，绝不阻断发牌）。

### 3.3 一键回退至现行生产基线 `default_v1`
```bash
# 1. 恢复 active.json 为 default_v1（若曾切换）
git checkout -- deploy/cognitive/active.json
# 2. 若需完全移除隔离候选文件（因全部为纯新增文件，零上游冲突）
git apply -R cce_cap_v1_isolated_candidate.patch
```

---

## 4. V2.3.1 六问架构隔离自审与 `ASTRA_MODEL_STYLE.md §2` 三句自检

### 4.1 架构隔离六问核查（`AGENTS.md`）
1. **能否不改上游核心文件？** 是，`15` 个纯新增文件，上游 `0` 行改动。
2. **故障时是否会阻断发牌或交易？** 否，MRE 数据异常/缺柱自动降级 `UNAVAILABLE` 且 `blocks_player_decision=false`；测试套件含故障隔离回归验证。
3. **是否保持 `deliver_verdict` 唯一金融指令权威？** 是，完全复用未修改的 `astra_financial_instruction.reduce_response`。
4. **是否遵守 `V2.3.1` 退役 `P5` 制度？** 是，所有 Prompt 显式声明持仓后仅由机械 `M1` + `TP85` 接管，零 `AI_REVOKE` / `P5` 残留。
5. **是否无任何前视/交割泄露？** 是，历史样本强制 `RESEARCH_14D_PURGE`，实盘采用 `LIVE_ONLINE_ASOF`，全流程未读任何交割价/事后损益列。
6. **生产 `active.json` 与远端仓库是否零污染？** 是，未推送任何远端分支，未修改任何上游仓库或 `active.json`。

### 4.2 交付前三句自检（`ASTRA_MODEL_STYLE.md §2`）
1. **拿掉这些约束什么会坏？** 若无视本轮反证强行把两阶段工具（`C/D`）切入生产，将引入 DeepSeek named-`tool_choice` 服务端剥离风险、Stage-1 过早锚定与 `-33% ~ -42%` 主理由压缩；若强行将未经确认的 MRE 注入（`B`）切入线上，则可能在零决策增益下引入 MRE 自我审查与 `rationale` 挤出。
2. **这里的失败是否会擦除任何已有成果？** 否——隔离实现、冻结数学资产 `mre_fhs_har_1h_dow@1.0.0`、双基线洁净补丁、`17/17` 回归测试与生产 `default_v1` 均完整保留，且 `¥5.52 CNY` 授权预算未动用。
3. **项目负责人下一步可以怎么走？** 维持线上 `default_v1` 稳定运行；按交付三 §5 决定是否在后续积累 `6` 局新鲜 `0.240Δ` 实盘牌面后，授权一次约 `¥2.2–2.7 CNY` 的单轮静态确认实验（`A` vs 微调版 `B` vs `default_v1`），同时将 `EXP-B01`（`OBSERVED_UNALIGNED` 数值防升格）列为独立牌面渲染改进课题。
