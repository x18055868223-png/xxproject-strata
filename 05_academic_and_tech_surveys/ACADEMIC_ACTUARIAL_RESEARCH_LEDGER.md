# 2. ACADEMIC_ACTUARIAL_RESEARCH_LEDGER — 学术精算文献核验与精读台账

- 生成时间 (UTC): `2026-12-07T12:40:57.176171+00:00` | 核验通过文献: **`32`** 篇（`0` 篇编造 DOI/引用）
- **阅读深度诚实声明 (§4)**：
  - **`FULL_OA_HTML_READ` (`3` 篇全文抓取精读，严格 TLS 无绕过)**：`Almeida, Grith, Miftachov & Wang (2024, arXiv:2410.15195)` (`127,198` 字符)、`Zulfiqar & Gulzar (2021, 10.1186/s40854-021-00280-y)` (`94,767` 字符)、`Woebbeking (2021, 10.1007/s42521-021-00037-3)` (`61,858` 字符)。
  - **`FORMULA_THEOREM_VERIFIED` (`11` 篇核心公式/定理核验)**：Chow (1970)、El-Yaniv & Wiener (2010)、Corsi (2009)、BNS (2004)、ABD (2007)、Patton (2011)、Carr & Wu (2009)、Bekaert & Hoerova (2014)、Wang (2000)、Hansen & Sargent (2001)、Chernozhukov et al. (2018)、Hansen (2005)。
  - **`METADATA_ABSTRACT_VERIFIED` (其余背景文献)**：仅核验 OpenAlex DOI、标题、作者、年份、引用数与摘要，**绝不冒充已读全文 PDF**。
- **全文精读直接纠正的二次摘要错误**：
  1. Web 搜索摘要曾将 `arXiv:2410.15195` (*Risk Premia in the Bitcoin Market*) 误归于 Alexander & Imeraj；下载 `arXiv` 原始 HTML 核对确认真实作者为 **Caio Almeida (Princeton), Maria Grith, Ratmir Miftachov & Zijin Wang (2024)**。
  2. OpenAlex 标题精确核验拦截并修正了 `8` 个初稿 DOI 错配（`wang_2000`, `todorov_2019`, `andersen_fusari_todorov_2017`, `hou_wang_chen_hardle_2020`, `scaillet_treccani_trevisan_2020`, `broadie_chernov_johannes_2009`, `barone_adesi_1999`, `dupire_1994`［已剔除］）。

## 2.1 三篇全文精读核心实证摘录与 BTC R16 迁移检验

1. **Almeida, Grith, Miftachov & Wang (2024, `arXiv:2410.15195`, Table 5 Panel B, `n=505/482` 日)**：
   - 定义 $\widehat{\mathrm{VRP}} = \hat\sigma_{\mathbb{Q}}^2 - \hat\sigma_{\mathbb{P}}^2$（Eq. 19）。
   - 基于 $\mathbb{Q}$ 密度：**总体 `0.07`（高波 `HV=0.04` [0.80−0.76] vs 低波 `LV=0.10` [0.43−0.33]）**；基于 `BVIX`：**总体 `0.14`（`HV=0.12` vs `LV=0.17`）**。
   - **关键启示**：(a) `BVIX` 方差比 $\mathbb{Q}$ 密度高 `0.08`（两翼凸性/截断误差）；(b) **低波状态 BTC VRP 显著高于高波状态**，与本轮及 E1 发现“高波拒绝优于低波拒绝”完全一致；(c) 脚注 17 警示改用平滑无条件 $\mathbb{P}$ 密度后 VRP 骤降至 `0.05`（甚至 `-0.02`），证明 VRP 对 $\mathbb{P}$ 估计高度敏感！
2. **Woebbeking (2021, `10.1007/s42521-021-00037-3`, *Digital Finance*)**：
   - Deribit 2020-02 至 2021-07 5 分钟快照对比无模型 `CVX` 与 `Black-76` `CVX76`，证明稀疏尾部报价下需要 IDW 期限插值，且 30D 波动率指数无法直接代表超短期 16h 局部波动。
3. **Zulfiqar & Gulzar (2021, `10.1186/s40854-021-00280-y`, *Financial Innovation*)**：
   - 短期 BTC 期权临近到期时存在显著波动微笑与类商品买压特征，禁止把美股 SPX 单边崩盘偏度经验直接移植至 BTC R16。

## 2.2 四类认识论分层与完整文献表

| Key | 年份 | 标题 | 期刊/来源 | DOI / 链接 | 引用 | 阅读深度 | 认识论分类 | 与 E2 关系 / 实证检验 |
| --- | ---: | --- | --- | --- | ---: | --- | --- | --- |
| `woebbeking_2021_cvx` | 2021 | Cryptocurrency volatility markets | Digital Finance (Vol. 3, p | https://doi.org/10.1007/s42521-021-00037-3 | 58 | `FULL_OA_HTML_READ` | `REGIME_DEPENDENT_EMPIRICAL` | 基于 Deribit 2020-02 至 2021-07 的 5m 快照构建 CVX（无模型）与 CVX76（Black-76 ATM），对比 2–60D 期权流动性稀疏下的 IDW 插值与 |
| `kim_2021_btc_iv` | 2021 | Implied volatility estimation of bitcoin options and the s | Financial Innovation | https://doi.org/10.1186/s40854-021-00280-y | 47 | `FULL_OA_HTML_READ` | `REGIME_DEPENDENT_EMPIRICAL` | Zulfiqar & Gulzar (2021, Financial Innovation): 14D BTC 期权微笑与短期临近到期买压，将 BTC 期权归类为类商品波动形态（非美股单边负 |
| `almeida_2024_btc_vrp` | 2024 | Risk Premia in the Bitcoin Market | RePEc: Research Papers in  | https://doi.org/10.48550/arxiv.2410.15195 | 11 | `FULL_OA_HTML_READ` | `REGIME_DEPENDENT_EMPIRICAL` | Caio Almeida (Princeton), Maria Grith, Ratmir Miftachov, Zijin Wang (2024). Table 5 Panel B: BT |
| `chernozhukov_2018` | 2018 | Double/debiased machine learning for treatment and structu | Econometrics Journal | https://doi.org/10.1111/ectj.12097 | 5635 | `FORMULA_THEOREM_VERIFIED` | `PROVEN_MATH_THEOREM` | 交叉拟合正交残差化（Robinson partialling-out），用于 APE-3 检验控制现有证据 A 后 APE 的独立边际解释力。 |
| `corsi_2009` | 2008 | A Simple Approximate Long-Memory Model of Realized Volatil | Journal of Financial Econo | https://doi.org/10.1093/jjfinec/nbp001 | 3006 | `FORMULA_THEOREM_VERIFIED` | `HISTORICAL_EMPIRICAL_REGULARITY` | 异质自回归 HAR-RV(1d,5d/7d,22d/28d) 近似长记忆；本轮在 BTC 24/7 市场实证 log-HAR-RV+DOW 将 16h QLIKE 从 RV14 的 0.64 |
| `bns_2004` | 2004 | Power and Bipower Variation with Stochastic Volatility and | Journal of Financial Econo | https://doi.org/10.1093/jjfinec/nbh001 | 2247 | `FORMULA_THEOREM_VERIFIED` | `PROVEN_MATH_THEOREM` | 双幂次变差 BV 在半鞅跳跃扩散下一致估计连续积分方差，μ_1^{-2}=π/2；分离 RV 与 BV 构造跳跃占比 jump_share_1d。 |
| `abd_2007` | 2007 | Roughing It Up: Including Jump Components in the Measureme | The Review of Economics an | https://doi.org/10.1162/rest.89.4.701 | 1747 | `FORMULA_THEOREM_VERIFIED` | `UNVERIFIED_OR_REJECTED_TRANSFER` | 股票/外汇中跳跃成分不如连续成分持久；但在 BTC R16 上 `HAR-CJ-DOW` (QLIKE 0.3661) 未优于 `HAR-RV-DOW` (0.3339)，且 `jump_s |
| `chow_1970` | 1970 | On optimum recognition error and reject tradeoff | IEEE Transactions on Infor | https://doi.org/10.1109/tit.1970.1054406 | 1735 | `FORMULA_THEOREM_VERIFIED` | `PROVEN_MATH_THEOREM` | 最优拒绝规则 m(v) < 1-t 及精确 Stieltjes 积分 E(t)=∫t(R)dR, dE/dR=-t。迁移至连续现金流承保即为选择性风险-覆盖前沿与边际拒绝阈值理论。 |
| `patton_2011` | 2010 | Volatility forecast comparison using imperfect volatility  | Journal of Econometrics | https://doi.org/10.1016/j.jeconom.2010.03.034 | 1644 | `FORMULA_THEOREM_VERIFIED` | `PROVEN_MATH_THEOREM` | 证明 QLIKE(h,P)=P/h - log(P/h) - 1 在噪声无偏方差代理下保持排序一致性，且重罚低估风险（适配卖方承保损失不对称）。 |
| `hansen_sargent_2001` | 2001 | Robust Control and Model Uncertainty | American Economic Review | https://doi.org/10.1257/aer.91.2.60 | 1602 | `FORMULA_THEOREM_VERIFIED` | `PROVEN_MATH_THEOREM` | 相对熵球 KL(Q||P)≤η 下最坏期望的对偶 min_{θ>0} θ(log E_P[exp(L/θ)]+η)，用于 APE-2 量化 VolSpike 模型不确定性附加成本。 |
| `carr_wu_2009` | 2008 | Variance Risk Premiums | Review of Financial Studie | https://doi.org/10.1093/rfs/hhn038 | 1538 | `FORMULA_THEOREM_VERIFIED` | `PROVEN_MATH_THEOREM` | 无模型隐含方差 ∫(P/K² + C/K²)dK 受微笑两翼凸性与离散截断影响，解释为何 30D DVOL / BVIX 系统性高于同期限 ATM IV（Almeida 2024: 0.71 |
| `hansen_2005` | 2005 | A Test for Superior Predictive Ability | Journal of Business and Ec | https://doi.org/10.1198/073500105000000063 | 1482 | `FORMULA_THEOREM_VERIFIED` | `PROVEN_MATH_THEOREM` | 多重检验 Superior Predictive Ability，严格保持 p_lower ≤ p_consistent ≤ p_upper 检验 K=11 核心拒绝规则。 |
| `el_yaniv_wiener_2010` | 2010 | On the Foundations of Noise-free Selective Classification | Journal of Machine Learnin | N/A (JMLR 11:1605-1641) | 1002 | `FORMULA_THEOREM_VERIFIED` | `PROVEN_MATH_THEOREM` | Risk-Coverage (RC) 曲线与 AURC 理论；本轮将其推广为相对同等拒绝率随机拒绝的超额面积 E-AUSEC。 |
| `bekaert_hoerova_2014` | 2014 | The VIX, the variance premium and stock market volatility | Journal of Econometrics | https://doi.org/10.1016/j.jeconom.2014.05.008 | 942 | `FORMULA_THEOREM_VERIFIED` | `PROVEN_MATH_THEOREM` | 严格区分风险中性方差 VIX² = E_t[RV²](CV) + VP_t；禁止将 IV−RV_past 直接称为真实 VRP。 |
| `wang_2000` | 2000 | A Class of Distortion Operators for Pricing Financial and  | Journal of Risk & Insuranc | https://doi.org/10.2307/253675 | 811 | `FORMULA_THEOREM_VERIFIED` | `PROVEN_MATH_THEOREM` | 保单/金融统一扭曲算子，满足单调性、风险附加 λ>0 且对数正态下退化为 Black-Scholes；用于 APE-1 到期静态风险附加参考 E_{g_0.2}[L_exp]。 |
| `diebold_mariano_1995` | 1995 | Comparing Predictive Accuracy | Journal of Business and Ec | https://doi.org/10.1080/07350015.1995.10524599 | 7879 | `METADATA_ABSTRACT_VERIFIED` | `HISTORICAL_EMPIRICAL_REGULARITY` | 背景对照文献（非核心公式直接依赖）。 |
| `geifman_el_yaniv_2017` | 2017 | Selective Classification for Deep Neural Networks | neural information process | https://doi.org/10.48550/arxiv.1705.08500 | 2307 | `METADATA_ABSTRACT_VERIFIED` | `HISTORICAL_EMPIRICAL_REGULARITY` | 背景对照文献（非核心公式直接依赖）。 |
| `btz_2009` | 2009 | Expected Stock Returns and Variance Risk Premia | Review of Financial Studie | https://doi.org/10.1093/rfs/hhp008 | 1930 | `METADATA_ABSTRACT_VERIFIED` | `HISTORICAL_EMPIRICAL_REGULARITY` | 背景对照文献（非核心公式直接依赖）。 |
| `bollerslev_todorov_2011` | 2011 | Tails, Fears, and Risk Premia | The Journal of Finance | https://doi.org/10.1111/j.1540-6261.2011.01695.x | 897 | `METADATA_ABSTRACT_VERIFIED` | `HISTORICAL_EMPIRICAL_REGULARITY` | 背景对照文献（非核心公式直接依赖）。 |
| `yi_2018_crypto_vol_connectedness` | 2018 | Volatility connectedness in the cryptocurrency market: Is  | International Review of Fi | https://doi.org/10.1016/j.irfa.2018.08.012 | 505 | `METADATA_ABSTRACT_VERIFIED` | `HISTORICAL_EMPIRICAL_REGULARITY` | 背景对照文献（非核心公式直接依赖）。 |
| `barone_adesi_1999` | 1999 | VaR without correlations for portfolios of derivative secu | Journal of Futures Markets | https://doi.org/10.1002/(sici)1096-9934(199908)19:5<583::aid-fut5>3.0.co;2-s | 441 | `METADATA_ABSTRACT_VERIFIED` | `HISTORICAL_EMPIRICAL_REGULARITY` | Filtered Historical Simulation (FHS) 起源；本轮将其从终端 16h 收益拓展为竞争风险 5m 路径模拟 `FHPS`。 |
| `broadie_chernov_johannes_2009` | 2009 | Understanding Index Option Returns | Review of Financial Studie | https://doi.org/10.1093/rfs/hhp032 | 327 | `METADATA_ABSTRACT_VERIFIED` | `HISTORICAL_EMPIRICAL_REGULARITY` | 背景对照文献（非核心公式直接依赖）。 |
| `scaillet_treccani_trevisan_2020` | 2018 | High-Frequency Jump Analysis of the Bitcoin Market* | Journal of Financial Econo | https://doi.org/10.1093/jjfinec/nby013 | 186 | `METADATA_ABSTRACT_VERIFIED` | `HISTORICAL_EMPIRICAL_REGULARITY` | 背景对照文献（非核心公式直接依赖）。 |
| `andersen_fusari_todorov_2017` | 2017 | Short‐Term Market Risks Implied by Weekly Options | The Journal of Finance | https://doi.org/10.1111/jofi.12486 | 156 | `METADATA_ABSTRACT_VERIFIED` | `HISTORICAL_EMPIRICAL_REGULARITY` | 背景对照文献（非核心公式直接依赖）。 |
| `net_buying_pressure_btc_2022` | 2022 | Net buying pressure and the information in bitcoin option  | Journal of Financial Marke | https://doi.org/10.1016/j.finmar.2022.100764 | 60 | `METADATA_ABSTRACT_VERIFIED` | `HISTORICAL_EMPIRICAL_REGULARITY` | 背景对照文献（非核心公式直接依赖）。 |
| `todorov_2019` | 2019 | Nonparametric spot volatility from options | The Annals of Applied Prob | https://doi.org/10.1214/19-aap1488 | 54 | `METADATA_ABSTRACT_VERIFIED` | `HISTORICAL_EMPIRICAL_REGULARITY` | 背景对照文献（非核心公式直接依赖）。 |
| `hou_wang_chen_hardle_2020` | 2018 | Pricing Cryptocurrency Options: The Case of CRIX and Bitco | SSRN Electronic Journal | https://doi.org/10.2139/ssrn.3159130 | 48 | `METADATA_ABSTRACT_VERIFIED` | `HISTORICAL_EMPIRICAL_REGULARITY` | 背景对照文献（非核心公式直接依赖）。 |
| `alexander_imeraj_2023_bvin` | 2020 | The Bitcoin VIX and Its Variance Risk Premium | The Journal of Alternative | https://doi.org/10.3905/jai.2020.1.112 | 37 | `METADATA_ABSTRACT_VERIFIED` | `REGIME_DEPENDENT_EMPIRICAL` | 首个基于 Deribit 数据的 Bitcoin VIX (BVIN) 与方差风险溢价研究；提示 BTC 反向期权 1/S_T 凸性与反杠杆效应。 |
| `delta_hedging_btc_2023` | 2023 | Delta hedging bitcoin options with a smile | Quantitative Finance | https://doi.org/10.1080/14697688.2023.2181205 | 35 | `METADATA_ABSTRACT_VERIFIED` | `HISTORICAL_EMPIRICAL_REGULARITY` | 背景对照文献（非核心公式直接依赖）。 |
| `beckmeyer_branger_gayda_2023` | 2023 | Retail Traders Love 0DTE Options... But Should They? | SSRN Electronic Journal | https://doi.org/10.2139/ssrn.4404704 | 32 | `METADATA_ABSTRACT_VERIFIED` | `HISTORICAL_EMPIRICAL_REGULARITY` | 背景对照文献（非核心公式直接依赖）。 |
| `bandi_fusari_reno_2024` | 2023 | 0DTE Option Pricing | SSRN Electronic Journal | https://doi.org/10.2139/ssrn.4503344 | 24 | `METADATA_ABSTRACT_VERIFIED` | `HISTORICAL_EMPIRICAL_REGULARITY` | 背景对照文献（非核心公式直接依赖）。 |
| `vix1d_2025` | 2025 | A New Star Is Born: Does the VIX1D Render Common Volatilit | Journal of Futures Markets | https://doi.org/10.1002/fut.70023 | 7 | `METADATA_ABSTRACT_VERIFIED` | `HISTORICAL_EMPIRICAL_REGULARITY` | 背景对照文献（非核心公式直接依赖）。 |
