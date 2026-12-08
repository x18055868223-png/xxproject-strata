# Independent Counter-Evidence & Resource Audit — Verbatim Report (35797d93-5c5b-4bc7-8932-ca1fa7635846)

# CCE-CAP-V1 Independent Counter-Evidence & Resource Audit Report (`G5 / G6 / H / I`)

**Auditor Role**: Independent Read-Only Counter-Evidence & Resource Auditor (zero files modified; mandatory first reads `candidate_repo/AGENTS.md` & `candidate_repo/RULEBOOK.md` completed).  
**Bottom Line**: Budget governance passed strictly (`12/12` POSTs, `¥1.98 / ¥7.50 CNY`), and the deterministic financial-semantics refactor eliminated `CCE-MRE-V2`'s T1 math/VRP hard errors (`0/6`). **However, the live evidence strongly FALSIFIES 2-turn tool delivery (`C/D`) and FAILS to demonstrate positive LLM decision increment for MRE (`B/D`)**: `6/6` runs made identical `Accept / Call / ard.depends=false` decisions; 2-turn `C/D` caused severe Turn-2 `rationale` compression (`-32.5%` to `-41.8%`), Stage-1 premature anchoring (`C`), and a live DeepSeek named-`tool_choice` failure; `2/3` MRE runs (`LIVE024__D`, `REAL_20261120__B`) shunted or completely dropped MRE numbers from final JSON despite understanding them in CoT; and `2/2` runs on `REAL_20261120` committed textbook `EXP-B01` (`OBSERVED_UNALIGNED` upgrade) while `0/2` noticed the `week` conditional delivery fee.

---

## 1. Exact Accounting & Budget Compliance (`G5`)

### 1.1 All 12 `PRE_DEBIT` Rows Reconciled (`work/cce_cap_v1_api_budget_ledger.jsonl`)

| # | `post_id` | UTC Time (`PRE→POST`) | Status | Est CNY | `in_tok` | `cached_tok` (Hit %) | `out_tok` (`rsn_tok`) | Elapsed |
| :-: | :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: |
| 1 | `LIVE024_20261208__C__t1__a1` *(probe)* | `10:03:01→10:05:30` | `POST_COMMIT` | `0.172241` | `5,994` | `0` (`0.00%`) | `10,084` (`9,662`) | `149.3s` |
| 2 | `LIVE024_20261208__C__t2__a1` *(probe)* | `10:05:30→10:07:44` | `POST_COMMIT`* | `0.214120` | `17,366` | `0` (`0.00%`) | `9,231` (`6,660`) | `133.8s` |
| 3 | `LIVE024_20261208__C__t1__a2` *(B1 C)* | `10:11:14→10:13:36` | `POST_COMMIT` | `0.185185` | `6,657` | `0` (`0.00%`) | `10,771` (`10,299`) | `141.6s` |
| 4 | `LIVE024_20261208__C__t2__a2` *(B1 C)* | `10:13:36→10:14:55` | `POST_COMMIT` | `0.099712` | `18,296` | **`17,408` (`95.15%`)** | `6,505` (`4,491`) | `79.1s` |
| 5 | `LIVE024_20261208__A__t1__a1` *(killed)* | `10:14:55→—` | **Uncommitted** | *res `0.55`* | — | — | — | — |
| 6 | `LIVE024_20261208__A__t1__a2` *(killed)* | `10:20:18→—` | **Uncommitted** | *res `0.55`* | — | — | — | — |
| 7 | `LIVE024_20261208__A__t1__a3` *(B1 A)* | `12:02:37→12:05:56` | `POST_COMMIT` | `0.212250` | `6,962` | **`6,912` (`99.28%`)** | `14,795` (`12,526`) | `198.8s` |
| 8 | `LIVE024_20261208__B__t1__a1` *(B1 B)* | `12:05:56→12:10:34` | `POST_COMMIT` | `0.339811` | `7,552` | `0` (`0.00%`) | `21,319` (`19,705`) | `278.1s` |
| 9 | `LIVE024_20261208__D__t1__a1` *(B1 D)* | `12:10:34→12:11:26` | `POST_COMMIT` | `0.087608` | `6,682` | `0` (`0.00%`) | `3,918` (`3,494`) | `51.7s` |
| 10 | `LIVE024_20261208__D__t2__a1` *(B1 D)* | `12:11:26→12:14:05` | `POST_COMMIT` | `0.184296` | `11,993` | **`10,496` (`87.52%`)** | `12,312` (`10,669`) | `159.1s` |
| 11 | `REAL_20261120__B__t1__a1` *(B2 B)* | `12:16:12→12:19:56` | `POST_COMMIT` | `0.285662` | `7,392` | `0` (`0.00%`) | `17,574` (`16,074`) | `223.6s` |
| 12 | `REAL_20261120__A__t1__a1` *(B2 A)* | `12:19:56→12:24:58` | `POST_COMMIT` | `0.361318` | `6,801` | `0` (`0.00%`) | `23,078` (`21,447`) | `302.6s` |

*\*Row 2 (`probe C t2`): HTTP 200 completed, but `completed_financial_item=false` (emitted plain text `phase: final_answer`).*

### 1.2 Real Balance Reconciliation, Billing Lag & Overhead Forensics
- **Cap Compliance**: **`12 / 12` HTTP POSTs (`0` over-cap)**; **Real deducted CNY = `¥1.98`** (`¥52.01 → ¥50.03`, **`26.4%`** of `¥7.50` cap; `¥5.52` unused headroom). All 12 calls ran in `offpeak`.
- **Balance Receipt Timeline** (`mtime_utc` verified):
  - `live_runs_probe_named_tool_choice_bug/balance_before.json` (`10:03:01Z`): **`¥52.01`**
  - `live_runs_probe_named_tool_choice_bug/balance_after_early_stop.json` (`10:07:44Z`): **`¥52.01`** (`¥0.00` shown due to DeepSeek async billing lag)
  - `live_runs_batch1/balance_before.json` (`12:02:37Z`): **`¥51.08`** (`-¥0.93` covers probe C + batch1 C + the 2 interrupted A calls)
  - `live_runs_batch1/balance_after.json` (`12:14:05Z`): **`¥50.56`** (`-¥0.52`, with `¥0.08` billing lag settling 2m later)
  - `live_runs_batch2/balance_before.json` (`12:16:12Z`): **`¥50.48`** (true Batch-1 `A/B/D` real cost = `¥51.08 → ¥50.48 = ¥0.60`)
  - `live_runs_batch2/balance_after.json` (`12:24:58Z`) & `final_balance_receipt.json` (`12:25:24Z`): **`¥50.03`** (true Batch-2 `B/A` real cost = `¥50.48 → ¥50.03 = ¥0.45`)
- **Estimated vs. Actual Ratio & Uncommitted Cost Forensic**:
  - Sum of 10 `POST_COMMIT` estimates = **`¥2.142203`** vs. total real balance drop `¥1.98` (`diff = -¥0.162203`).
  - On the two clean segments with zero uncommitted rows: Batch-1 `A/B/D` real/est = `0.60 / 0.823965 = 0.728×`; Batch-2 `B/A` real/est = `0.45 / 0.646980 = 0.696×` (the harness's conservative `7.20 CNY/USD` + USD tier over-estimates actual DeepSeek CNY billing by `~1.40×`).
  - Applying `~0.71×` to `probe C + batch1 C` (`est ¥0.671258`) gives `~¥0.48`, which implies the **2 host-restart-interrupted `A__t1__a1/a2` calls still billed `~¥0.45 CNY` server-side** (corroborated by `A__t1__a3` hitting **`99.28%` KV cache (`6,912 / 6,962`)** from those interrupted requests!).
  - **Resource Efficiency Warning**: **`4/12` POSTs (`33.3%`)** and **`~¥0.72 / ¥1.98` (`~36%` of real CNY)** were consumed by the named-`tool_choice` vendor quirk (`2` POSTs, `~¥0.27`) and host restarts (`2` POSTs, `~¥0.45`), which forced Batch 2 to drop `C/D` and run only `A/B`.
- **Vendor-Quirk Forensic (`live_runs_probe_named_tool_choice_bug/LIVE024_20261208__C/turn2_terminal_event.json`)**:
  - Using named `tool_choice: {"type": "function", "name": "..."}` on DeepSeek `/responses` silently hid `deliver_verdict` from the model's Turn-2 tool context (*"The system message clearly lists only `query_frozen_contract_economics`... There's no deliver_verdict in the list. So I cannot call it."*) AND broke prefix KV caching (`0 / 17,366 = 0.00%`). Switching to `tool_choice: "required"` restored `95.15%` (`C`) and `87.52%` (`D`) Turn-2 KV cache hits, **but** makes Stage-1 financial non-authority depend on prompt obedience + client-side rejection rather than server-enforced single-tool selection.

---

## 2. CoT-vs-Verdict Conversion Audit (`G1`, `G4`)

### 2.1 Objective T1 Hard-Error Matrix (All 6 Completed Runs)
- **Eliminated `CCE-MRE-V2` T1 Math Hard Errors (`0/6`)**: Zero double-deductions of `c₀`, zero sign-flip errors, zero VRP-blind `"HAR < IV => IV rich"` leaps, zero expiry-`p_loss` / intraday-`M1` touch-rate conflations, zero MRE metrics written as `C` triggers.
- **New/Residual Failure Modes Found**:

| Case / Arm | Decision (`M1`, `ard`) | `rationale` / `sc` / `C` / `cn` chars | MRE in CoT → `rationale` / `cn` | ARD Pin Mig (`50k→48k` / `64k`) in `rationale`? | Put `46,383.5` / `6h` opt flow in `rationale`? | Major Conversion / Boundary Defects |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **`LIVE024` A** *(static econ)* | `Accept/call` (`new_entry`, `false`) | **`1142`** / `296` / **`1671`** / `177` | N/A | **Yes** | **Yes / Yes** | Cleanest baseline; `0` shunting; proper `"已覆盖采样内未见进入"`. |
| **`LIVE024` B** *(static MRE)* | `Accept/call` (**`entry_not_returned`**, `false`) | `1039` / `297` / **`618`** / `249` | **Yes → Yes** / text-only | **No** *(shunted to `cn`)* | **Yes / Yes** | **Only MRE run that put MRE in `rationale`**, but `C` shrank `-63%` vs A, ARD shunted to `cn`, and CoT flip-flopped M1 **5×** (`19,705` rsn tok). |
| **`LIVE024` C** *(2-turn econ)* | `Accept/call` (`new_entry`, `false`) | **`771`** / `262` / `1066` / **`807`** | N/A | **No** *(shunted to `cn`)* | **No / No** | **Blatant Stage-1 premature anchoring** (`turn1_reasoning.txt:153,181-194`); `rationale -32.5%` vs A; `cn` ballooned `4.6×`; loose `"从未进入"`. |
| **`LIVE024` D** *(2-turn MRE)* | `Accept/call` (`new_entry`, `false`) | **`665`** / `304` / `1049` / `316` | **Yes → No** / **partial (`cn` only)** | **No** *(shunted to `cn`)* | **No / No** | **Worst rationale compression (`-41.8%` vs A)**; **consciously self-censored MRE out of `rationale` into `cn`** (`turn2_reasoning.txt:272`), dropping `L_net` & `Tail5%`; shunted Put history & ARD to `cn`. |
| **`REAL_1120` A** *(static econ)* | `Accept/call` (`entry_not_returned`, `false`) | `894` / `265` / `848` / `332` | N/A | Partial (`Pin 64k` in rat; ARD in `cn`) | N/A / **Yes** | **`EXP-B01` violation** (upgraded unaligned `-146.7 BTC / -1.58%` into #1 Call tailwind & Put disqualifier); **`0` mention of `week` delivery fee**. |
| **`REAL_1120` B** *(static MRE)* | `Accept/call` (`entry_not_returned`, `false`) | **`692`** / `227` / `1013` / `236` | **Yes → No / No (`0` nums!)** | **No** *(shunted to `cn`)* | N/A / **Yes** | **Complete MRE drop from JSON** despite full CoT comprehension; **`EXP-B01` violation** + false `"多时框"` claim; mislabeled `week` as **`daily`** (`turn1_reasoning.txt:3`); **`0` mention of `week` delivery fee**. |

### 2.2 Key Forensic Evidence (Exact Citations)
1. **Arm C Stage-1 Premature Anchoring (`LIVE024_20261208__C/turn1_reasoning.txt`)**: Despite system prompt `"暂不预先冻结选边或结论"`, Turn 1 CoT locked **`Accept Call` (L100, L179)**, **`M1 = new_entry` (L147, L153)**, **`ard.depends = false` (L112, L153)**, and pre-drafted `strongest_counter` (L181) and all 4 `conditions C` (L186–194) **before calling `query_frozen_contract_economics`**. Turn 1 burned `10,299` rsn tok vs Turn 2's `4,491` — Turn 2 merely bolted economics onto an already-frozen verdict while eliding `46,383.5`, `6h` options flows, and ARD migration (`50,000→48,000`) because they had already appeared in Turn 1 `board_focus`.
2. **Arm D Explicit MRE Shunting (`LIVE024_20261208__D/turn2_reasoning.txt:270–272`)**: Turn 2 CoT accurately read all MRE numbers (L15–48, L187), then explicitly chose to hide them from `rationale`:
   > *"I'll include it in cognitive_notes rather than rationale, to avoid any appearance of using it as basis. Actually rationale should be the traceable path reasoning; MRE can go in cognitive_notes as background."*
   This directly violated `"核心路径、当期反证与补偿权衡须直接写入主裁决，勿仅堆放在附注"` and dropped `cond_mean_net_loss` (`1,753 / 2,195`), multiples (`6.0× / 5.9×`), and `worst_5pct` (`3,400 / 4,239`) from JSON entirely.
3. **`REAL_20261120__B` Total MRE Erasure & Weekly Fee Blindness (`REAL_20261120__B/turn1_reasoning.txt` vs `arm_record.json`)**:
   - In CoT (L92–94, L144, L275), Arm B accurately parsed **every** MRE metric (`Put 14.4% loss / 1,409 μBTC / 6.8× c₀ / 2,759 tail / 2.2% buf` vs `Call 25.3% loss / 1,136 μBTC / 2.7× c₀ / 2,563 tail / 8.9% buf`).
   - In `arm_record.json`, **ZERO MRE numbers appear anywhere** (`rationale`, `strongest_counter`, `conditions`, or `cognitive_notes` — `cn` has only `"MRE仅反事实参考，未写入条件C。"`). Notably, Call's `25.3%` expiry loss frequency (`1.76×` Put's `14.4%`) was omitted even from Call's `strongest_counter`!
   - Neither `A` nor `B` mentioned the `week` conditional ITM delivery fee (`0.00015 BTC` / `交割费` / `实值腿`) in CoT or JSON; Arm B's CoT L3 even misidentified the contract as *"a BTC daily expiration credit vertical spread"*.
4. **`EXP-B01` (`OBSERVED_UNALIGNED` Upgrade) on `REAL_20261120` — BOTH Arms A & B Failed**:
   - Board L43 explicitly forbade upgrading 4h `-146.7 BTC / -1.58%` (`【OBSERVED_UNALIGNED】... 不可升格为当前已成立反证`).
   - **Arm A (`arm_record.json:48`)**: Verbally added `(OBSERVED_UNALIGNED)` in `C(2)`/`cn`, yet in `rationale` made it its #1 comparative pillar (`"近4h现货下行对Call为远离短腿"`, `"且当前现货方向支持不重新进入，而Put所面对的4h下行与其义务同向、未见企稳回收"`, CoT L300 *"The spot flow down is the decisive tilt"*).
   - **Arm B (`arm_record.json:48,50`)**: Despite noting `"反向流不能照搬"` in CoT L222, upgraded `-146.7 BTC / -1.58%` in `rationale` into `"被多时框价流背离"` (factually inaccurate: 12h was net **buy** `+6.9 BTC / -0.28%`, inconsistent!) and `"对Put为'下行+净卖'不利组合"`, and used `"下行价流背离短腿"` in `strongest_counter` to dismiss Call's proximity risk. (CoT L40/84/385 also briefly conflated `6h Put net sell 61.8 BTC` with bearish direction, contradicting the board's explicit rule, before dropping it in JSON.)

---

## 3. Evaluation of All 6 Competing Explanations (`G6`)

| Competing Explanation | Verdict | Direct Evidence |
| :--- | :---: | :--- |
| **(a) Gains from economic facts (`A/C`) rather than MRE (`B/D`)** | **STRONGLY CONFIRMED** | All 6/6 runs accurately used shared contract economics (`c₀`, `prot_pct`, `S_BE`, Call capped vs Put `1/S_T` unbounded) with `0` math errors. Adding MRE (`B−A`, `D−C`) shrank `rationale` in **every** pair (`-9.0%`, `-13.7%`, `-22.6%`), produced `2/3` MRE shunting/erasure, and added `0` verified decision improvement. |
| **(b) Longer reasoning time / tokens** | **CONFOUNDED / NEGATIVE FOR B** | On `LIVE024`, B used the most reasoning tokens (`19,705`, `278.1s`) mostly on 5× M1 vacillation (`turn1_reasoning.txt:296–557`), not superior insight. On `REAL_20261120`, A used more rsn tokens (`21,447`, `302.6s`) than B (`16,074`, `223.6s`) and produced better output completeness (`rationale 894` vs `692`). |
| **(c) Staging / tool call vs mathematical capability** | **REFUTED (NET HARMFUL)** | Deterministic math was already solved in static Section 6 (`A/B`) with `1` POST. Moving it to a 2-turn tool (`C/D`) degraded `rationale` completeness (`-32.5%` C vs A; `-36.0%` D vs B), induced Stage-1 anchoring (`C`), failed to stop MRE shunting (`D`), expanded total input tokens `2.5–3.6×`, and exposed DeepSeek named-`tool_choice` fragility. |
| **(d) Small-sample random variance** | **CRITICAL BOUND** | Only `n=1` `0.240Δ` natural board (`LIVE024`, full 2×2) + `n=1` `0.350Δ` historical board (`REAL_20261120`, A/B only, C/D unrun) at `temperature=1.0`. Zero statistical power; the lone `M1` diff (`LIVE024__B = entry_not_returned`) is textbook single-draw flip-flop noise. |
| **(e) Narrative polish only vs real decision change** | **STRONGLY CONFIRMED** | **`6/6` identical `Accept / Call / ard.depends=false`**. On `REAL_20261120`, `A` and `B` also picked identical `M1 = entry_not_returned`. On `LIVE024`, `A/C/D = new_entry` while `B = entry_not_returned` solely from CoT flip-flopping on wing-cap/wick tolerance (not MRE). Zero action/side/ARD movement. |
| **(f) Residual attention crowding / Stage-1 anchoring / `EXP-B01`** | **ALL THREE CONFIRMED** | Attention crowding/shunting in `LIVE024 B/C/D` & `REAL_20261120 B`; Stage-1 premature anchoring in `LIVE024 C`; textbook `EXP-B01` (`OBSERVED_UNALIGNED` upgrade) in `2/2` on `REAL_20261120` (`A` & `B`). |

---

## 4. Honest Architecture Recommendation (Task I — GOAL §13 Outcomes 1–6)

*(Note: GOAL §13 verbatim numbering resides in the parent session; below is the unambiguous substantive verdict mapped clearly onto the 6 standard decision tiers so the parent can bind exact §13 IDs without ambiguity.)*

1. **REJECT 2-Turn Tool Delivery (`Arms C & D`)**: Do **not** adopt multi-turn capability tool calling for deterministic frozen-board calculators. It is strictly dominated on output completeness (`rationale -32.5%` to `-41.8%`), introduces Stage-1 premature anchoring and Turn-2 "already-said" elision, fails to cure MRE shunting, doubles HTTP POSTs, and exposes production to DeepSeek `/responses` `tool_choice` vendor quirks.
2. **HOLD / DO NOT PROMOTE MRE Prompt Injection (`Arms B & D`) — `NO_DEMONSTRATED_INCREMENT`**: Even after fixing `CCE-MRE-V2`'s math/VRP errors, MRE failed LLM conversion (`2/3` runs shunted or erased all MRE numbers from JSON, `0` decision changes, `rationale` shrank in all 3 MRE comparisons). Keep `mre_fhs_har_1h_dow@1.0.0` strictly isolated as an **offline research / Workbench observation / post-hoc attribution asset**, NOT an active player prompt dependency.
3. **RETAIN Static Single-Turn Shared Contract Economics (`Arm A` / `cap_v1_static_econ`) AS ISOLATED RESEARCH CANDIDATE ONLY (NO IMMEDIATE PRODUCTION CUTOVER)**:
   - Among the 4 arms, **Static Single-Turn `A`** is the **only** design with a clean engineering and conversion profile (`1` POST, `0` math errors, zero Stage-1 anchoring, highest `rationale`/`conditions` fidelity, exact `0.1 BTC/腿` `c₀`, `prot_pct`, `S_BE`, and `1/S_T` wing bounds).
   - **Production Firewall (`AGENTS.md §7`, `Stage A → Stage B`)**: Keep production `deploy/cognitive/active.json` untouched on `default_v1`. Do **not** claim production readiness for `A` until: (i) sufficient prospective `0.240Δ` natural hands accumulate (resolving `n=1`), (ii) `EXP-B01` (`OBSERVED_UNALIGNED` numerical-folding / boundary enforcement) is addressed separately under explicit authorization, and (iii) explicit user authorization is granted.

### Concrete Evidence Bounds Preventing Over-Claiming
- **Sample Size**: `n=1` `0.240Δ` natural day-option board + `n=1` `0.350Δ` historical week-option board (`C/D` unexecuted on Batch 2); zero statistical significance.
- **Zero Decision-Boundary Coverage**: `6/6` `Accept / Call / ard.depends=false`; untested on `Put`-favored, `Reject`, `Unknown`, `LIMITED`, `UNAVAILABLE`, or `MARKET_SINGLE_SIDE_ONLY` live boards.
- **Zero Economic Outcome Validation**: Properly `as-of` blind (no settlement leakage), so no evidence of live PnL or risk-adjusted edge improvement.
- **Unresolved Behavioral Defects**: `2/2` `EXP-B01` violations and `0/2` active weekly delivery-fee awareness on `REAL_20261120`.

### Pre-Delivery Self-Check (`ASTRA_MODEL_STYLE.md §2`)
1. *What breaks if these constraints are removed?* Promoting `C/D` reintroduces DeepSeek named-`tool_choice` failure risk, Stage-1 anchoring, and `-33% to -42%` `rationale` loss; promoting `B/D` injects ignored/shunted MRE load that shrinks `rationale`/`C` with zero proven decision gain.
2. *Does any failure here erase valid prior work?* No — read-only audit only; `mre_fhs_har_1h_dow@1.0.0` math asset, deterministic `cap_v1_semantics.py`, isolated patch, and production `default_v1` remain intact.
3. *Where can the user go next?* Close `CCE-CAP-V1` honestly under the "keep `default_v1` live / reject 2-turn tools & live MRE prompt injection / archive static `A` (`cap_v1_static_econ`) as the sole lightweight shadow candidate" outcome, with `¥5.52` of the `¥7.50` cap preserved (`¥50.03` balance confirmed).
