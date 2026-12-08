# AHL-GOAL v1.0 Decision Brief — Asymmetric Underwriting & Futures Synthetic Exit

- **Generated UTC**: `2026-12-02T16:35:51.309921+00:00`
- **Production Baseline Status**: `PRODUCTION_BASELINE_UNVERIFIED` (reference `9d634d10` == local `16c50238` on core player/condition modules; zero source mutations)
- **Track A §5.6 Verdict**: **`NO_DEMONSTRATED_INCREMENT`** (`ASYMMETRIC_UNDERWRITING_SPEC.md` mechanism = `NONE`)
- **Track H §5.6 Verdict**: **`NO_DEMONSTRATED_INCREMENT`** (`SYNTHETIC_EXIT_SPEC.md` operational mechanism = `NONE`; theoretical deep-ITM friction edge documented separately)

---

## Page 1: Direct Answers to the Six Core Questions (§5.1)

### 1. Does Put vs Call have exploitable asymmetric underwriting affinity?
- **No exploitable production increment.** Under unscreened `1_LIVE_CANDIDATES` (`N_oof=590`, `INDICATIVE_ECONOMICS`), Call has lower lifecycle ES95 loss (`0.0008896` vs `0.0011443` BTC, `diff=-0.0002547`) and `+0.0000134 BTC (p=0.606)` mean difference. However, once both sides pass the identical official `0.0008 BTC/BTC` credit gate (`8_DUAL_ELIGIBLE`, `n_oof=418`), the mean gap is `+0.0000138 BTC (p=0.661, CI [-0.0000500, +0.0000782])` — entirely explained by the `+0.0000159` simulated Put wing skew — and the ES95 difference shrinks `6.4x` to `-0.0000398 BTC (CI [-0.0002001, +0.0000762])`, failing both pre-registered MEIs (`>= +0.000030` mean or `>= 0.000050` ES95 reduction).

### 2. Which differences are long-term structural vs market-regime or priced-in?
- **Structural (Mathematical & Contract)**: Put inverse BTC liability `q*min(w, (Ks-S)+)/S` expands convexly below `Kl` (`S -> 0`), whereas Call liability is strictly capped at `q*w/Kl` (`A1.1`). Including BTC collateral (`0.25 BTC` margin wallet, `OOF-590`), Put carries wrong-way USD equity risk (`ES95 4.65%` vs `4.32%` Call).
- **Priced-In / Surface-Dependent**: Under flat or matched `|Delta|=0.35` live Put-rich skew (real 2026-12-03 Deribit snapshot shows `61.0%` Put short IV vs `47.8%` Call short IV, plus steep smile skew on BOTH wings: `85.3%` long Put / `63.0%` long Call), Put earns `+0.0000435` more credit and `+0.0000402` higher mean lifecycle PnL than Call (`p=0.169`). Across Colab A2's `10,000` empirical block-resampled paths (`12` cells), `Call - Put` averages `-0.0000844 BTC` (`0%` of cells `> +0.000030`). Across `81` Heston SV `50,000`-path cells, Call only gains when exogenous Put skew is imposed alongside negative `rho=-0.5`.
- **Rule-Generated**: The unscreened Put tail loss spike (`2023-08-18`: `-0.007219 BTC`) occurred on low-credit/fixed-`$2000`-width spreads and delayed M1 triggers; enforcing the `0.0008 BTC/BTC` gate and `DC-01` cap eliminates most of the unpriced Put disadvantage.

### 3. Can we distill a simple asymmetric side prior?
- **No (`NONE`).** All strictly causal 14d-purged Track A3 candidates on `OOF-590` and `OOF-DUAL-ELIG (n=418)` fail statistical significance after Holm-Bonferroni (`p_holm = 1.0` across every candidate) and fail MEI (`A3-1_TIEBREAK_FHS_CALL_30U` best at `+0.0000149`, `p_ewc=0.500`, `ES95 -0.0000063`; `A3-1_ALWAYS_CALL` *loses* `-0.0000071` mean and worsens ES95 by `+0.0000140` on `DualElig-418`; `A3-5_ECON_STRESS_PENALTY` *loses* `-0.0000218`). Asymmetric side priors do not beat the symmetric baseline.

### 4. Does futures synthetic risk exit deliver real economic & risk-disposal value?
- **Not at the operational M1 exit node (`S2_m1_new_entry`), and not without transferring exit cost into tail risk.** At M1 trigger across Env A (`N=844`) and all `25` Colab multi-model evaluations (`Env B–F`), static or finite-rebalance futures hedges (`H1_BTC`, `H1_USD`, `H2`, `H3_LOCK`, `H4_REBAL3`) **strictly increase ES95 tail loss** vs direct buyback `E0` / `E0_DC01` (`+0.000473..+0.003155 BTC` on Env A; `~2x` ES95 across Colab `Env B–F`). The apparent mean saving (`+0.000180..+0.000224`) is smaller than simply holding untouched (`E2_cf: +0.000330` Put) and comes from surviving ~50% whipsaws while remaining net short Gamma near `Ks`.
- **Deep-ITM Caveat (`S5 >= 60%` erosion)**: On historical Env A `S5_put` (`n=72`), `H2_075` improved both mean (`+0.0003814`, `p=0.0`) and ES95 (`-0.0011694`) vs `E0_DC01` when RX is simulated at `1.15x` IV (`INDICATIVE_ECONOMICS`). However, in Colab `EnvB_Emp10K_Deep75_6h` (`24/25` Pareto frontiers have `h_strictly_beats_e0_dc01 = []`), `E0_DC01` still dominates on tail risk, and in full-cycle `OOF-590` where M1 fires at `S2` first, conditional `H_COND_DEEP60` fires too rarely to matter (`+0.0000017 BTC`, `p=0.324` on `OOF-590`; `0.0000000` on `DualElig-418`).

### 5. What is the best hedging instrument, intensity, and management if futures were ever used in emergency?
- **Instrument**: `BTC-PERPETUAL` (`0.084 bps` live spread, `$2.025B` 24h vol, `10 USD` lot, continuous history, `0%` funding fee, `1.95 bps` mean basis / `4.13 bps` 1h std, `p01=-9.54 bps`, `min=-183.85 bps`; vs thin `BTC-3DEC26` daily future at `1.68 bps` spread and `$890k` vol).
- **Sizing & Convention**: BTC-mark-neutral inverse notional `N_BTC = -F * q * ((Delta_USD_long - Delta_USD_short) - (P_long - P_short))` (Deribit Net Transaction Delta) or `H2_075` (`0.75 * N_BTC`) to curb whipsaw over-hedging; **NEVER** `H3_LOCK` (`±q*Ks`), which creates naked-short recovery losses and explodes ES95 (`0.00521–0.00726 BTC`), and **NEVER** naive short-leg-only delta.
- **Management**: Finite event/periodic rebalancing (`H4_REBAL3`) shrinks ES95 bloat vs static `H1` by ~30–60%, and `0.1 BTC` option lot minimum blocks `50%` combo splits (`H6`) at baseline `0.1 BTC` position size.

### 6. Can the two lines enhance business independently or jointly?
- **No (`J0` remains optimal).** In the 2×2 `J0/JA/JH/JAH` competition on `OOF_DUAL_ELIG (n=418)`: `JA - J0 = -0.0000071 (p=0.830)`, `JH - J0` (`H2_075` at M1) `= +0.0001019` mean with **`+0.0003254` WORSE ES95**, `JAH - J0 = +0.0001073` with **`+0.0005229` WORSE ES95** (and interaction `+0.0000125, p=0.522`). Under conditional deep-ITM `H_COND_DEEP60` vs `E0_DC01`, `JH - J0 = 0.0000000` on `DualElig-418` (`+0.0000017` on `OOF-590`). Neither track nor their combination justifies altering production underwriting or M1 exit.

---

## Evidence Summary Table (Key Metrics by Tier)

| Study Line / Policy | Sample & Tier | Mean Diff vs Baseline (0.1 BTC) | ES95 Loss Diff | Key Causal Takeaway |
|---|---|---|---|---|
| Track A `8_DUAL_ELIGIBLE` (Call - Put) | `n=418` OOF (`INDICATIVE_ECONOMICS`) | `+0.0000138` (`p=0.661`) | `-0.0000398` | Unpriced edge disappears once credit gate & skew are controlled |
| Track A `DELTA_LIVE_ASYM_SKEW` (Call - Put) | `n=590` OOF (`INDICATIVE_ECONOMICS`) | `-0.0000402` (`p=0.169`) | `+0.0000134` | Live Put-rich IV (`61%` vs `48%`) favors Put credit/mean |
| Track A `Colab EMP_BLOCK_10K` (Call - Put) | `12 cells × 10k` (`SYNTHETIC_MECHANISM`) | `-0.0000844` | `-0.0000567` | `0%` of cells beat `+30 uBTC` MEI |
| Track A3 best `TIEBREAK_FHS_CALL_30U` | `n=418` Dual OOF (`INDICATIVE_ECONOMICS`) | `+0.0000149` (`p_holm=1.0`) | `-0.0000063` | Fails MEI & Holm multiple-testing correction |
| Track H `S2_m1_new_entry` Put `H1_BTC` vs `E0` | `n=227` Env A (`INDICATIVE_ECONOMICS`) | `+0.0001891` (`p=0.0`) | `+0.0006234` | Converts fixed exit cost into `+623 uBTC` worse ES95 |
| Track H `S2_m1_new_entry` Put `H3_LOCK` vs `E0` | `n=227` Env A (`INDICATIVE_ECONOMICS`) | `+0.0000390` (`p=0.692`) | `+0.0031552` | Naked-short recovery whipsaw explodes ES95 (`+3,155 uBTC`) |
| Track H `S5_near_long_leg_60pct` Put `H2_075` vs `E0_DC01` | `n=72` Env A (`INDICATIVE_ECONOMICS`) | `+0.0003814` (`p=0.0`) | `-0.0011694` | Helps deep-ITM option-spread blowouts locally, fails in Colab `Deep75_6h` |
| Track H Live Friction (`BTC-PERPETUAL` vs Option Close) | 2026-12-03 (`EXECUTABLE_QUOTE`) | Spread `0.084 bps`, Vol `$2.025B` | N/A | Perp entry friction is only `2.3%-2.7%` of option close, vs `day` fut `1.684 bps` |
| Track J2 `JH` (`H2_075` at M1) vs `J0` | `n=418` Dual OOF (`INDICATIVE_ECONOMICS`) | `+0.0001019` (`p_ewc=0.000146`) | `+0.0003254` | Eliminated: `+325 uBTC` worse ES95 tail risk |
| Track J2 `JH` (`H_COND_DEEP60`) vs `J0` (`E0_DC01`) | `n=418` Dual OOF (`INDICATIVE_ECONOMICS`) | `+0.0000000` (`p_ewc=1.0`) | `+0.0000000` | Too rare post-`S2` M1 (`0.0 uBTC` dual-elig increment) |
