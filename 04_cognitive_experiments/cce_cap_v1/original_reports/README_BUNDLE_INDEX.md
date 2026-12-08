# CCE-CAP-V1 Acceptance Bundle Index (`CCE_CAP_V1_ACCEPTANCE_BUNDLE.zip`)

- **Project**: `xxproject` — Cognitive Capability Engineering (`CCE-CAP-V1`)
- **Authoritative Frozen Math Asset**: `MRE_FHS_HAR_1H_DOW_V1` (`mre_fhs_har_1h_dow@1.0.0`, `MATHEMATICAL_ASSET_ACCEPTED_WITH_LIMITS`, untouched)
- **Candidate Commit**: `0750c5fbe76aac356f1cf3e559e3f7e7cd022ceb` (`15` pure-additive files, `0` upstream edits; `git apply --check` passed on both `V2.3.0 55220e5` and `V2.3.1 93795a1`)
- **Production Status**: `deploy/cognitive/active.json` untouched (`default_v1`); **zero production cutover**.
- **Paid API Execution**: `12 / 12` authorized off-peak HTTP POSTs; actual account spend **`¥1.98 CNY`** (`¥52.01 → ¥50.03`, `26.4%` of `¥7.50` cap).
- **Task I Verdict**: **Outcome 4 (Provisional Primary)** — deterministic contract-economics conversion eliminated `CCE-MRE-V2` T1 math hard errors (`0/6`), 2-turn tool delivery (`C/D`) is **refuted** (Outcomes 2 & 3 rejected), and MRE (`B/D`) is **held** behind a prospective `0.240Δ` confirmation gate (`NO_DEMONSTRATED_INCREMENT` at `n=2`, `6/6` identical `Accept/Call`, `2/3` MRE runs shunted/erased MRE numbers from JSON).

## Contents
1. `deliverables/01_FRONTIER_TECH_AND_MECHANISM_RESEARCH.md` — 交付一：前沿技术、DeepSeek `/responses` 实测协议与 named-`tool_choice` 缺陷。
2. `deliverables/02_MRE_CAPABILITY_ASSET_AND_SEMANTICS.md` — 交付二：冻结 MRE 身份、确定性金融语义转换、`CAPABILITY_SPEC.md`、样本输出与离线验证。
3. `deliverables/03_LIVE_COGNITIVE_EXPERIMENT_REPORT.md` — 交付三：12 次真实 POST 逐笔复盘、严格盲审解盲、独立反证审计、§G6 六项竞争性解释与任务 I 定案。
4. `deliverables/04_LOADABLE_DELIVERY_AND_HANDOFF.md` — 交付四：候选补丁 SHA-256、双基线回归、装载与一键回退说明、V2.3.1 六问隔离自审与三句自检。
5. `deliverables/05_LLM_EXPERIENCE_PLAYBOOK_AND_RESOURCE_LEDGER.md` — 交付五：6 条带证据分级的 CCE 新经验（`EXP-CAP-V1-01..06`）与真实账户余额对账账本。
6. `docs/` — 授权前技术调研、预算申请、授权前独立红队审查（`5aa1d758`）与终期独立反证审计全文（`35797d93`）。
7. `blind_review/` — 两板盲审包、严格盲审评委原文（`057adcb9`）与密封解盲密钥（`BLIND_KEY_SEALED.json`）。
8. `patch_and_code/` — 隔离补丁 `cce_cap_v1_isolated_candidate.patch`、全部 15 个纯新增文件及实验脚手架 `cce_cap_v1_harness.py`。
9. `experiments_raw/` — 全部 12 次真实 HTTP POST 原始请求、SSE `.wire` 线缆流、终态 JSON、完整 CoT 推理链、归约裁决、余额回执、预算账本及两板冻结输入包。
10. `MANIFEST_SHA256.json` — 包内全部文件的精确字节数与 SHA-256 清单。
