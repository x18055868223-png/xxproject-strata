# CCE-CAP-V1 独立复核修正附录（不改写原报告）

> **档案纪律**：`original_reports/` 下保存的 `01–05` 号交付报告及 `CCE_CAP_V1_ACCEPTANCE_BUNDLE.zip` 保持**原字节不可变**，绝不静默改写原报告。本附录将后续独立代码审查中发现的两项真实工程缺口与四维状态拆分正式并列归档，供后续任何 Agent 准确消费。

---

## 1. 四维独立验收状态登记

| 验收维度 | 权威状态 | 依据与边界 |
| :--- | :---: | :--- |
| **数学资产验收（`mre_fhs_har_1h_dow@1.0.0`）** | **`MATHEMATICAL_ASSET_ACCEPTED_WITH_LIMITS`** | 冻结核心 `mre_har_fhs_core.py`、`frozen_mre_har1h_config.json` 与 `N=1,223` 残差池（二进制指纹 `34AF3437...`）在 `MEBO-MRE-V1` 获带边界数学验收；对零预警平静跳变滞后，`rv_1d/har_fc > 1.5` 或 `rv_1d/rv_14d > 2.0` 标 `LIMITED`。 |
| **认知转化验收（CCE-CAP-V1）** | **`RESEARCH_ASSET_ONLY`** | 确定性合同经济语义清零了 `CCE-MRE-V2` 的算术/VRP 硬错（`0/6`），但两阶段工具调用（`C/D`）被实测证伪，MRE 注入（`B/D`）在 `n=2` 上 `6/6` 零决策变化且 `2/3` 出现自我审查分流/抹除，尚未通过独立认知增量门控。 |
| **工程可装载状态** | **`PATCH_CLEAN_WITH_2_DEFECTS_RECORDED`** | `cce_cap_v1_isolated_candidate.patch`（`15` 个纯新增文件）在 `V2.3.0 (55220e5)` 与 `V2.3.1 (93795a1)` 均通过 `git apply --check`、`17/17 pytest` 与洁净 `build_release.py`；但独立复核确认存在下述 **2 项须在任何装载前修补的真实工程缺口**。 |
| **生产启用状态** | **`NOT_ACTIVATED`** | 线上 `xx-eu` 生产 `deploy/cognitive/active.json` 保持 `default_v1`（`V2.3.1`），未做任何切流。 |

---

## 2. 后续独立审查确认的两项真实缺陷（原文保留，独立补记）

### 修正一：周/月权 Call 最大净亏发生位置的渲染文字错误
- **精确位置**：`candidate_code/tools/cognitive/cap_v1_semantics.py` 第 `269–289` 行 vs 第 `1059–1061` 行（及 `CAPABILITY_SPEC.md:34`、原报告 `02_MRE_CAPABILITY_ASSET_AND_SEMANTICS.md` / `03_LIVE_COGNITIVE_EXPERIMENT_REPORT.md` 相应表述）。
- **事实核验**：
  - 在数值计算函数 `call_exact_max_outflow_btc()`（第 `269–289` 行）中，代码**正确**识别出：对 `week` / `month` 周期 Call 垂直价差，由于长腿实值条件交割费在 $S_T > K_l$ 区间以 $+0.125/S_T$ 上爬直至单位赔付达到 `0.0012`，真实全局最大总流出发生于 **$S_T^* = K_l / (1 - 0.0012) > K_l$**（高于保护腿行权价，而非保护腿 $K_l$ 本身）。
  - 然而在静态渲染函数 `_format_econ_lines()`（第 `1059–1061` 行）中，代码无条件输出 `cap_lbl = "保护腿处**精确封顶净亏**"`（例如在 `REAL_20261120` 周权上将峰值数值标为“保护腿处精确封顶净亏”），**渲染文字与数值峰值的真实发生价位 $S_T^* > K_l$ 不一致**。
- **影响与修复要求**：日权（`day`）无交割费，峰值严格在 $K_l$，不受影响；周/月权（`week`/`month`）的**最大净亏数值本身准确**，但任何未来复用或面向牌手渲染前，须将周/月权文案修正为明确标注峰值发生于 $S_T^* = K_l/(1-0.0012)$（保护腿上方约 `0.12%`），而非“保护腿处”。

### 修正二：A/B 插件在生产 `tools/cognitive/__init__.py` 中的冷启动动态发现缺口
- **精确位置**：上游 `xxproject-v2` `tools/cognitive/__init__.py` 第 `34–46` 行 vs `candidate_code/tools/cognitive/cap_v1_plugins.py` 第 `202–205` 行。
- **事实核验**：
  - 生产插件解析器 `get_plugin(name)` 在 `_REGISTRY` 未命中时，按约定尝试动态导入 `importlib.import_module(f"tools.cognitive.{name}")`。
  - 但 `cap_v1_static_econ`（Arm A）、`cap_v1_static_mre`（Arm B）、`cap_v1_tool_econ`（Arm C）与 `cap_v1_tool_mre`（Arm D）全部集中注册在单文件 `tools/cognitive/cap_v1_plugins.py` 中；独立测试与 harness 因显式 `import tools.cognitive.cap_v1_plugins` 而通过，但**在未预先导入 `cap_v1_plugins` 的生产冷启动进程中，若 `active.json` 直接填写 `"plugin": "cap_v1_static_econ"` 或 `"cap_v1_static_mre"`，`get_plugin()` 会因找不到 `tools.cognitive.cap_v1_static_econ` 模块而抛出 `KeyError`**。
- **影响与修复要求**：原交付四 §3.2 已口头提醒“需先导入 `tools.cognitive.cap_v1_plugins`”，但与生产 `active.json` 零改动冷启动装载约定存在缺口。若未来获批装载 `cap_v1_static_econ` 或 `cap_v1_static_mre`，必须新增薄转发模块 `tools/cognitive/cap_v1_static_econ.py`（仅含 `from . import cap_v1_plugins  # noqa: F401`）或更新注册发现机制，并补充冷启动子进程单测 `python -c "from tools.cognitive import get_plugin; get_plugin('cap_v1_static_econ')"`。
