# OFR v1.0 DECISION BRIEF (`xxproject` Outcome-Focused Research)

- **Reference Code Commit**: `9d634d10e86f0d164d0aceabc5af9680492cf07c` (`codex/p5-exec-unified`; verified unchanged in discovery/factors/prompts/M1/TP/RX vs `codex/business-convergence` @ `dcdb65d4` and `codex/frontend-compat-v1` @ `7103bd9c`).
- **Live Production Identity**: `PRODUCTION_BASELINE_UNVERIFIED` (live host `xx-eu` untouched; zero production mutations, zero P3 access, zero paid LLM API calls).
- **Authorized Evidence Basis**: `dev-research-ready-v1` (`N=844` strict cycles `2022-11-16..2025-03-09`, `2023-03-25` excluded; `N_oof=590`), `class_a_real_original` (`A01`, `A02`), `class_b1_real_recon` (`B1_01..B1_08`), `class_d2_hold_dev` (`8` cases), `astra-credit-space-20260914`, and A/B/C/D formal archives.

---

## 1. Executive Answers (Section 10)

### 1.1 What Truly Limits `xxproject` Real-Game Performance?
Prior A/B/C/D research failed to beat the baseline NOT because the baseline is optimal, but because **every prior experiment held Layer C (candidate construction) and Layer F (`M1 + RX + TP` exit mechanics) fixed** and evaluated policies solely on `08:00 UTC` **Hold-to-Expiry settlement loss** (`MISALIGN-01`). In reality, performance is bottlenecked by four structural mechanisms:

1. **Upstream Economic Blindness + Fixed-$2k Delta Discovery (`Layer C` + `Layer B`)**:
   - `astra_underwriting_discovery_v20.py` hardcodes `DEFAULT_WIDTH_USD = 2000` (`8.18%` of spot `<$35k` shrinking to `2.50%` `>$65k`, a `3.27x` notional max-loss regime shift) and selects strikes purely by `min(|abs(delta) - 0.35|)` without evaluating net credit, fees, skew, or TP feasibility.
   - `astra_player_input_v1.py:build_input()` strips `L1.economics`, `breakeven_usd`, `L2.baseline`, `L2.compensation`, `L4.iv`, and `L6.entry_warnings`. Across all `9` real/recon hands (`A01`, `B1_01..B1_08`), Put protection `long_mark_iv` costs **`+11.44` to `+19.97` vol pts** above `short_mark_iv`, fees burn **`9.53%–15.87%`** of Put gross credit, and Call net credit reaches **`1.99x–3.70x`** Put net credit (`B1_01`, `B1_05`) unseen by the player.
2. **Mechanical Intraday Exit (`M1`) Whipsaw & Uncapped Single-Leg `RX` (`Layer E` + `Layer F`)**:
   - `M1` (`5m entry_not_returned`) liquidates **`26.07%`** of Put cycles (`220/844`) and **`27.49%`** of Calls (`232/844`) via irreversible single-leg short buyback, yet **`50.45%`** (Put) and **`44.40%`** (Call) of those exits would have settled with **zero expiry loss** (`new_entry` whipsaw: **`51.98%`** Put, **`46.47%`** Call).
   - Stage-2 `RX` (`astra_exec_policy_v1.py:1583`) sets `p_cap = sb.max_price` with **zero spread-dominance cap**, enabling single-leg buyback to exceed full spread max loss (`A02_STAGE2_REV_445B`: `0.005200 > 0.003279 BTC/0.1`, **`1.586x`**).
3. **Live Hold Quoting & Observability Defects (`Layer E/F`)**:
   - In `live_mode`, `short_buyback_quote` (`astra_player_tracking_v13.py:2575`) consumes `1.0 BTC` book depth when live exposure `actual_qty_btc` is `0.1 BTC`, while `_format_economics_lines` omits explicit unit-basis labels.
   - `Dossiers.settle` leaves `Reject`/unchosen counterfactuals uncomputed (`executable_net_return_btc=None`), and Stage-1 JSON validation uses `retries=0` (`A01_INCIDENT_20261201` dropped as `PARSE_FAILED`).
4. **Tail Concentration & Schedule Vulnerability (`Layer A`)**:
   - Top `10%` of cycles account for **`96.97%`** (Put) / **`92.30%`** (Call) of all expiry losses; `71.8%` (`606/844`) have zero loss on both sides. Meanwhile, **`55.51%`** of Put `M1` breaches occur within the first 4h (`16:00–20:00 UTC`).

### 1.2 What Already Has Sufficient Evidence? (`OFR_DIRECT_CORRECTION_READY`)
Four deterministic corrections require zero new statistical discovery and have isolated verified prototypes in [`ofr_minimal_fixes.py`](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/src/ofr_minimal_fixes.py) (`6/6` tests passing in [`test_ofr_minimal_fixes.py`](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/tests/test_ofr_minimal_fixes.py)):
- **`DC-01`**: Fee-aware Stage-2 `RX` spread-dominance cap (`w/K_long` Call, stressed `w/S_floor` Put + recoverable long bid).
- **`DC-02`**: Live Hold Review exact `actual_qty_btc` ask-depth walk + explicit `0.1 BTC` vs `1.0 BTC` unit labels.
- **`DC-03`**: Wire `eligible_shadow_record@1.1` for bilateral/Reject counterfactual settlement + Stage-1 JSON resilience.
- **`DC-04`**: Upstream TP-clamp (`< 0.00075 BTC/BTC` at `0.1 BTC`, verified on `2026-09-14` `call_2 = 0.000625 -> TP_CLAMPED_TO_MIN_TICK 82.0%`), fee-drag guard, and spot-proportional width option (`target_width_pct * spot`).

### 1.3 Which Overlooked Directions Have Highest Real-Game Value? (`OFR_HIGH_VALUE_OPPORTUNITY_IDENTIFIED`)
- **`OPP-01` (Highest Priority): `M1` Mechanical Exit vs. Late-Horizon (`tau<=2h` / `KC-04`) Hysteresis Lifecycle Redesign**. Under `+15% IV` Black-76 exit stress on `N=844` Puts, `M1_5m_ENR` raises mean loss to **`0.000218 BTC/0.1`** vs **`0.000146`** (`Hold-to-Expiry`, bootstrap diff `+0.000072 [+0.000017, +0.000121]`) and **`0.000163`** (`late_2h_only`, `17.56%` whipsaw). Critically, naive deeper stops (`50%/75%` width) **fail** on both mean loss (`0.000184`) and `CVaR95` (`0.002450–0.002781`), whereas `late_2h_only` paired with Stage A `KC-04` (`p=0.002` CBS) separates recoverable dips from sustained breakdowns.
- **`OPP-02` (High Priority): Upstream Layer C Bilateral Economic Construction + Stage-1 Credit/Risk Visibility**. Replace single-strike `|delta|~0.35` with fee- & TP-screened multi-strike ranking and expose bilateral economics + `KC-05` (`tier1_glm`) risk telemetry structurally.
- **`OPP-03` (Medium-High, Conditional): Entry Clock (`16:00 -> 20:00/00:00 UTC`) & Credit-Conditioned Tail-Momentum Throttle**. `down_ret4h_q85` avoids **`37.81%`** of OOF Put losses (`19.49%` skip, `2.51x` risk ratio) when market net credit is below **`0.003569 BTC/BTC`**; `matched-z` entry at `20:00/00:00 UTC` drops Put mean loss `0.000257 -> 0.000176 -> 0.000139`.

### 1.4 Highest-Value Immediate Next Actions
1. Deploy **zero-API shadow option-chain logging** (every 5m: live short Ask, long Bid, IV, multi-strike book) + `DC-03` (`eligible_shadow_record@1.1`) for 60–90 live cycles (`OFR_DATA_LIMITED` resolution).
2. Port `DC-01` (`rx_spread_dominance_cap`), `DC-02` (live hold depth/units), and `DC-04` (TP/fee guards) through standard code review after verifying live `xx-eu` commit identity.
3. Run offline counterfactual evaluation on collected live chains using [`VERTICAL_RESEARCH_DESIGN.md`](file:///C:/Users/Xu/.gemini/antigravity/scratch/xxproject-ofr-v1.0/deliverables/VERTICAL_RESEARCH_DESIGN.md) before any Stage-1 LLM spend.
4. Keep **`CLOSED-01..03`** permanently closed (88-feature/DL/SR/kNN daily ML, spot TFI, prompt-only prose on economic-blind packets).

---

## 2. Final Multi-Track Verdict (Section 11)
| Verdict Code | Status | Scope & Rationale |
| :--- | :---: | :--- |
| **`OFR_DIRECT_CORRECTION_READY`** | **TRIGGERED** | `DC-01..DC-04` deterministic fixes proven via code, algebra, real `A01/A02/20260914`, and `6/6` unit tests. |
| **`OFR_HIGH_VALUE_OPPORTUNITY_IDENTIFIED`** | **TRIGGERED** | `OPP-01` (M1/late-2h lifecycle), `OPP-02` (Layer C + Stage-1 economics), `OPP-03` (entry clock + credit-gated throttle). |
| **`OFR_DATA_LIMITED`** | **TRIGGERED** | Local archive lacks historical 1m/5m option bid/ask/IV series & settled Reject counterfactuals (`PRODUCTION_BASELINE_UNVERIFIED`). |
| `OFR_NO_HIGH_VALUE_OPPORTUNITY_IDENTIFIED` | Rejected | Clear high-value upstream/lifecycle levers identified once freed from Hold-to-Expiry framing. |

---

## 3. Section 9 Paradigm-Bias Self-Audit Summary
1. *Started from outcomes, not ML tools?* Yes — exposed Layer C & M1/RX ignored by all A/B/C/D experiments.
2. *Avoided silent proxy substitution?* Yes — marked Black-76 bounds strictly as sensitivity bounds under `OFR_DATA_LIMITED`.
3. *Challenged "simple baseline is optimal"?* Yes — baseline loses to `tier1_glm` complexity cap in ML, yet carries `50%` M1 whipsaw, `$2k` drift, and uncapped `RX`.
4. *Protected normal underwriting?* Yes — rejected blanket weekday (`70.2%` clean loss) and prior-touch (`48.9%` loss) filters via causal OOF breakevens.
5. *Strict anti-hindsight?* Yes — tagged all historical archetypes `EX_POST_RETROSPECTIVE_CASE` and used causal expanding windows `[0..t-1]`.
6. *Distinguished rigor from real value?* Yes — audited why rigorous C4/D4 runs yielded 0 real-game improvement.
7. *Resisted sunk-cost bias?* Yes — terminated `CLOSED-01..03`, salvaged only `KC-04`, `KC-05`, `CAND-01/08`, `eligible_shadow_record@1.1`.
8. *Captured deterministic non-ML fixes?* Yes — elevated `DC-01..DC-04` to ready prototypes without waiting for multi-year stats.
