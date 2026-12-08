# MEBO2-3: Recomputed Production-Aligned UCL Path & Liability Report

> **Pure factual path & expiry liability asset (Layer C only — zero modeled exit cashflows).**
> `post_ne_zero_expiry_rate = P(expiry_liability == 0 | M1_NE triggered)` is strictly a factual path-reversal statistic and **MUST NOT** be called "M1 error rate".

## 1. Exact Traceable Bridge from Legacy UCL `468 / 230 / 49.15%`
| Scope | Candidates | `M1 NE` Triggers | `M1 NE` Rate | Zero-Expiry after `NE` | Post-`NE` Zero-Expiry Rate |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Historical UCL v1.0 Reported | 1,688 | 468 | 27.73% | 230 | 49.15% |
| Replayed Legacy Strikes (Exact Prod `responsibility_trace`) | 1688 | **468** | **27.73%** | **230** | **49.15%** |
| Production-Aligned `L_PROXY_DVOL_DEV844` (All) | 1688 | 839 | 49.7% | 425 | 50.66% |
| **Production-Aligned `L_PROXY_DVOL_DEV844` (Admitted)** | **1647** | **836** | **50.76%** | **424** | **50.72%** |

## 2. Production-Aligned Path & Liability Facts (`L_PROXY_DVOL_DEV844` Admitted vs `L_CAUSAL_TAPE_DEV104` Admitted)
- **Put (`Dev-844` adm `N=823`)**: `P(ITM) = 22.72%`, `P(FullLoss) = 1.82%`, `E[L] = 279.04 μBTC`, `ES95[L] = 2797.41 μBTC`, `M1 NE = 50.91%` (`ENR = 48.97%`), Post-`NE` returned-outside rate = `91.41%`, Post-`NE` `E[L] = 548.08 μBTC` (`ES95 = 3421.26 μBTC`).
- **Call (`Dev-844` adm `N=824`)**: `P(ITM) = 27.43%`, `P(FullLoss) = 1.82%`, `E[L] = 342.34 μBTC`, `ES95[L] = 3328.66 μBTC`, `M1 NE = 50.61%` (`ENR = 48.3%`), Post-`NE` returned-outside rate = `88.49%`, Post-`NE` `E[L] = 676.23 μBTC` (`ES95 = 4163.64 μBTC`).
- **Causal Trade-Tape `Dev-104` (Deribit 1m, adm `Put=95 / Call=102`)**: Put `M1 NE = 60.0%` (`P(ITM) = 35.79%`, `E[L] = 423.63 μBTC`), Call `M1 NE = 56.86%` (`P(ITM) = 28.43%`, `E[L] = 272.2 μBTC`). Deribit 1m vs Binance 1m exact M1 agreement = **`97.97%`**.
- **Breach-Depth Escalation (`Dev-844` Put `NE` triggered)**:
  - Peak depth `< 0.25W`: `P(ITM) = 25.0%`, `E[L] = 117.48 μBTC`
  - Peak depth `>= 0.75W`: `P(ITM) = 84.29%`, `E[L] = 1786.09 μBTC`
  - Peak depth `>= 1.00W`: `P(ITM) = 85.11%`, `E[L] = 1836.61 μBTC`
