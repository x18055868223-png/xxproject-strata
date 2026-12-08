# CCE-CAP-V1 独立对抗红队审查归档与闭环记录（Pre-Authorization Stage-0）

- **审查员角色**：独立只读子 Agent `Pre-Auth Adversarial Red-Team Reviewer`（`conversation_id: 5aa1d758-3552-4925-9fa6-ae2048bfc7b1`）
- **审查日期**：`2026-12-08`
- **裁决**：**`PASS_WITH_TARGETED_FIXES`**（`2 HIGH` / `4 MEDIUM` / `2 LOW`；核心逆向数学、冻结 `mre_har_fhs_core.py` `1e-12` 精度复现、14d 前向因果 purge、2×2 Prompt 卫生与 Stage-1 金融非授权防火墙均验证通过）

---

## 全部 8 项发现逐一闭环表（`8/8 CLOSED`）

| 编号 | 级别 | 发现摘要 | 根因修复落盘 | 回归复核 |
| :---: | :---: | :--- | :--- | :---: |
| **H1** | `HIGH` | `cce_cap_v1_harness.py` 账本以 `set(post_id)` 计数且无尝试 nonce，Turn-1 成功/Turn-2 失败后重跑会重复调用 Turn 1 并绕过 `CALL_CAP_GATE`；且未在 Turn 1 前校验剩余 `needed_posts=2` 裕度 | 改为统计总 `PRE_DEBIT` 行数、追加唯一尝试后缀 `__a{n}`、新增 `_ledger_check_arm_headroom(needed_posts)`、并将 `turn1_meta.json + turn1_terminal_event.json` 校验匹配 `wire_body_sha256` 后直接从 Turn 2 续跑（零双花） | **CLOSED** |
| **H2** | `HIGH` | `p_loss < 5%` 或 `n_loss == 0` 时 `tail5_net_loss_ubtc` 出现负值（如 `-305` / `-284`） | `n_loss == 0` 置 `None`（渲染 `零样本(≠零尾险)`）；`0 < n_loss < k95` 按 `max(0, outflow - c0)` 计算并显式标注 `tail5_includes_non_loss_scenarios: true`（静默审计保留原始有符号 `tail5_signed_es95_ubtc_raw`） | **CLOSED** |
| **M3** | `MEDIUM` | DeepSeek `/responses` 默认 `parallel_tool_calls: true` 存在双工具并发触发风险；Turn 1 缺 item 类型/尾项校验；流中途失败丢失 `.wire` 取证 | Turn 1/Turn 2 均显式锁定 `"parallel_tool_calls": False`；`validate_turn1_capability_response` 强制白名单类型且末项必须为目标 `function_call`；`stream_responses_isolated` 异常时附带 `partial_wire_bytes` 并落盘 `turn{n}_raw_sse_partial.wire` | **CLOSED** |
| **M4** | `MEDIUM` | `D_tool_output.json` 将 `mre_meta` 置于末尾（弱化 `LIMITED` 提醒）、缺 `parity_warning` 与 `UNKNOWN` 报价时的翼端粗赔付、`day` 选项显示歧义 `"delivery_fee_included": false`、`depth_btc` 浮噪 | 将 `mre_meta`（含 `caution_note`）提至 `sides` 之前；补齐 `parity_warning`、每侧 `quality_status` 与 `UNKNOWN` 翼端字段；改用无歧义 `"delivery_fee_mode": "exempt_zero" \| "conditional_itm_included" \| "unknown_excluded"`；`depth_btc` 经 `Decimal` 4 位舍入 | **CLOSED** |
| **M5** | `MEDIUM` | 流中途失败（超时/断流）账本提交 `actual_cny = 0.0` 低估实扣 | 仅确认流前 HTTP `4xx` 提交 `0.0`；流中途失败按保守上界 `reserve` 提交并标 `est_upper_bound: True` | **CLOSED** |
| **M6** | `MEDIUM` | 盲审包拉丁方固定无随机化、未清洗工具名（`query_frozen_*`）、缺 `depends_on_ard=True` 时的 ARD 责任与对照字段 | 改用 `secrets.SystemRandom()` 平衡拉丁方、新增 `_scrub_blind_text` 脱敏工具/插件名、完整输出 `ard_responsibility_meaning` 与 `ard_review_on` | **CLOSED** |
| **L7** | `LOW` | 独立舍入可能导致 `p_wing_pct > p_loss_pct` 或 `n_loss > 0` 却显示 `0.0%` | `_round_triad_pct1` 支持 `nonzero_flags` 保证非零桶 `≥ 0.1%`（从最大桶借 `0.1` 保持严格和 `100.0%`）；`outflow(K_l) > c0` 时钳制 `p_wing_pct ≤ p_loss_pct` | **CLOSED** |
| **L8** | `LOW` | `spread_gross_payout_btc_scalar` 缺行权价顺序校验、`unknown` 周期 Call 仍标“精确封顶”、未使用 import、`--probe-tool-first` 不可关闭、`authorized_max_cny > 0` 与早停余额异常保护 | 全部补齐（含 `argparse.BooleanOptionalAction`） | **CLOSED** |

---

## 残余未实测技术前提（必须在真实 API 首批 Arm C 首测门控验证）

1. **DeepSeek `/responses` 真实多轮回传字段兼容度**：本地零付费回环已验证 `reasoning`（含 `content` + `encrypted_content`）+ `function_call` + 紧邻 `function_call_output` 的严格交错结构；但 `https://api.deepseek.com/responses` 在 `store: false` 下是否无损接受服务端返回的 `id`/`status`/`summary` 字段，须以真实付费 **Arm `C` 首批第 1 局（`--probe-tool-first` 默认先跑 `C`）** 为协议实证门控——若 Turn 2 报 HTTP `400`，harness 立即早停、保全原始请求/响应与报错正文，绝不继续消耗剩余预算。
