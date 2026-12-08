# 3. MRE_ACADEMIC_AND_MATHEMATICAL_FOUNDATION — 学术基础与 RV → 终点收益尺度解构

**核心文献核验**：`20/20` 篇全部通过 OpenAlex / Crossref 标题词重叠与作者实测校验（`0` 失败、`0` 编造）；已直读下载的开放获取原文 **`arXiv:1503.08123`（Fissler & Ziegel 2015/2016 全文 `133,550` 字符，Corollary 5.5 Eq. 5.5）**，并复用 E2 已核验 OA 全文（`Almeida et al. 2024 arXiv:2410.15195`、`Woebbeking 2021`、`SpringerOpen 2021`）。研究过程中自查发现 2 个误配 arXiv ID（`1707.01564` 与 `1909.09299` 非金融论文）已立即删除并剔除。

## 3.1 核心数学问题：为何不能假设 `HAR(RV_16h) == SD_t(r_16h)`？

对 R16 终端对数收益 `r_t = ln(S_T^{TWAP30} / S_0^{16Z})`，建立精确**正态方差混合恒等式**（ABDL 2001/2003）：
$$z_t^{\text{ex-ante}} = \frac{r_t - m_t}{s_t} = \underbrace{\frac{r_t - m_t}{\sqrt{RV_t}}}_{\xi_t\text{ (事后标准化收益)}} \times \underbrace{\frac{\sqrt{RV_t}}{s_t}}_{u_t = e^{\eta_t/2}\text{ (波动率预测误差)}}$$

五项实证量化差异（`Dev-844`, `n=844` 完整 1m 周期）：

1. **事后近高斯性与日内负自相关（Signature Plot）**：
   - `5m` 事后 `ξ_t = (r_t - μ) / √RV_5m` 超额峰度 **`-0.0828`**（`OOF-590`: **`-0.1740`**），**高度近似高斯**！
   - 但 5m 一阶自相关 **`-0.02346`**（轻度微结构反弹/均值回归），导致 **`E[r_der²] / E[RV]` 方差比**：`1m = 0.8562`, `5m = 0.8514`, `15m = 0.8666`, `30m = 0.8916`, `60m = 0.8991`, `240m = 0.9189`（`std(ξ_5m) = 0.8008 < 1.0`）。直接将 `√RV` 代入 `N(0, RV)` 会系统性高估中间档位违约概率。
2. **波动率预测误差 `η_t = ln(RV_t / s_t²)` 决定事前残差厚尾峰度（`OOF-590`）**：
   - `fhs_rv14_1h`: `var(η) = 0.8279` → **`z_ex_kurt = 7.972`**（`z_std=1.0196`）
   - `rv5m_1d`: `var(η) = 0.7423` → **`z_ex_kurt = 9.086`**（`z_std=1.2115` — 周六低波除以周一跳变！）
   - `har_rv_dow_5m`: **`var(η) = 0.4645`**（降 `44%`）→ **`z_ex_kurt = 3.405`**（降 **`57%`**！`corr(ξ, log u) = -0.0153` 几乎无杠杆偏度）。
   - **直接推论**：(a) 即使采用 `HAR-RV-DOW`，不可预测的 `var(η)=0.465` 仍使 `z` 显著厚尾（`ex_kurt=3.41`），故**不能退化为高斯分布**；(b) **盲目将 `HAR` 尺度乘以 `RV14` 残差会双重计入波动率预测误差峰度（`7.97` 替代 `3.41`）**，这正是 §7.1 禁止混配的根本数学原因；(c) 逆向 Put 赔付含 `1/S_T = exp(-s_t Z)`，任何连续 **Student-$t$ 分布矩母函数 `E[exp(-s_t Z)] = +∞` 发散**，而经验有限池 FHS 天然保持有限可复算与可审计性（同时须声明历史最大值非真实责任上界）。
3. **日内波动率季节性（`16:00Z–08:00Z ≠ 16/24`）**：
   - 平滑假设 `16/24 = 0.66667`（`√ = 0.81650`）vs 实证 5m 方差占比 **`0.64892`**（`√ = 0.80556`，尺度比 `0.9866`，`−1.34%`；工作日 `0.6360` vs 周末 `0.7340`，因剔除了 12:30–16:00Z 欧美宏观数据窗口）。直接以 `RV_16h_fwd` 为目标的 HAR 自动吸收该比例。
4. **官方 30 分钟 TWAP 交割平滑（Working 1960）**：
   - 连续布朗运动理论方差比 `(960 - 20)/960 = 0.979167`（SD 比 `0.989529`），离散 30 点 `0.980197`；因 `07:30–08:00Z` 相对方差密度仅 **`0.5092`**，日内修正理论值 `0.989391`，实证 Binance TWAP30 比 **`0.994272`**、官方 Deribit 交割价比 **`0.995344`**（SD 仅缩减 `−0.23%`）。
5. **漂移对方差 vs 位置的不对称影响**：
   - `Dev-844` 均值 `+12.97 bps`、SD `191.09 bps`；漂移占二阶矩仅 **`0.46%`**（对方差可忽略），但位置偏移 `μ/σ = +0.0679` 足以扭曲 OTM Put/Call 违约率 `3–5pp`，必须零均值去漂移。
6. **对数方差逆变换（Duan 1983）**：
   - `E[RV] = exp(μ) * E[exp(ε)]` vs `√E[RV²] = exp(μ) * √E[exp(2ε)]`；在相容 FHS 内部，任何常系数 `c>0` 在 `s_t * (r_i / s_i)` 中精确消去，仅缓慢时变的扩张窗抹平因子与参数分布受其影响。

## 3.2 已核验核心文献清单（`20/20`）

| Key | 作者 (年份) | 标题 | DOI | 词重叠 |
| :--- | :--- | :--- | :--- | ---: |
| `barone_adesi_1999` | Giovanni Barone‐Adesi, Kostas Giannopoulos (1999) | VaR without correlations for portfolios of derivative securities | https://doi.org/10.1002/(sici)1096-9934(199908)19:5<583::aid-fut5>3.0.co;2-s | 1.0 |
| `barone_adesi_2008` | Giovanni Barone‐Adesi, Robert F. Engle (2008) | A GARCH Option Pricing Model with Filtered Historical Simulation | https://doi.org/10.1093/rfs/hhn031 | 0.556 |
| `abdl_2001` | Torben G. Andersen, Tim Bollerslev (2001) | The Distribution of Realized Exchange Rate Volatility | https://doi.org/10.1198/016214501750332965 | 1.0 |
| `abdl_2003` | Torben G. Andersen, Tim Bollerslev (2003) | Modeling and Forecasting Realized Volatility | https://doi.org/10.1111/1468-0262.00418 | 1.0 |
| `corsi_2009` | Fulvio Corsi (2008) | A Simple Approximate Long-Memory Model of Realized Volatility | https://doi.org/10.1093/jjfinec/nbp001 | 1.0 |
| `bns_2004` | Ole Eiler Barndorff-Nielsen (2004) | Power and Bipower Variation with Stochastic Volatility and Jumps | https://doi.org/10.1093/jjfinec/nbh001 | 1.0 |
| `abd_2007` | Torben G. Andersen, Tim Bollerslev (2007) | Roughing It Up: Including Jump Components in the Measurement, Modeling, and Forecasting of Return Volatility | https://doi.org/10.1162/rest.89.4.701 | 1.0 |
| `patton_sheppard_2015` | Andrew J. Patton, Kevin Keith Sheppard (2015) | Good Volatility, Bad Volatility: Signed Jumps and The Persistence of Volatility | https://doi.org/10.1162/rest_a_00503 | 1.0 |
| `duan_1983` | Naihua Duan (1983) | Smearing Estimate: A Nonparametric Retransformation Method | https://doi.org/10.1080/01621459.1983.10478017 | 1.0 |
| `working_1960` | Holbrook Working (1960) | Note on the Correlation of First Differences of Averages in a Random Chain | https://doi.org/10.2307/1907574 | 1.0 |
| `patton_2011` | Andrew J. Patton (2010) | Volatility forecast comparison using imperfect volatility proxies | https://doi.org/10.1016/j.jeconom.2010.03.034 | 1.0 |
| `gneiting_raftery_2007` | Tilmann Gneiting, Adrian E. Raftery (2007) | Strictly Proper Scoring Rules, Prediction, and Estimation | https://doi.org/10.1198/016214506000001437 | 1.0 |
| `berkowitz_2001` | Jeremy Berkowitz (2001) | Testing Density Forecasts, With Applications to Risk Management | https://doi.org/10.1198/07350010152596718 | 1.0 |
| `fissler_ziegel_2016` | Tobias Fissler, Johanna F. Ziegel (2016) | Higher order elicitability and Osband’s principle | https://doi.org/10.1214/16-aos1439 | 1.0 |
| `patton_ziegel_chen_2019` | Andrew J. Patton, Johanna Ziegel (2017) | Dynamic Semiparametric Models for Expected Shortfall (and Value-At-Risk) | https://doi.org/10.2139/ssrn.3000465 | 1.0 |
| `hansen_huang_shek_2012` | Peter Reinhard Hansen, Zhuo Huang (2012) | Realized GARCH: a joint model for returns and realized measures of volatility | https://doi.org/10.1002/jae.1234 | 1.0 |
| `clements_preve_2021` | Adam Clements, Daniel P. A. Preve (2019) | A Practical Guide to Harnessing the HAR Volatility Model | https://doi.org/10.2139/ssrn.3369484 | 1.0 |
| `diebold_mariano_1995` | Francis X. Diebold, Roberto S. Mariano (1995) | Comparing Predictive Accuracy | https://doi.org/10.1080/07350015.1995.10524599 | 1.0 |
| `lazarus_lewis_stock_watson_2018` | Eben Lazarus, Daniel J. Lewis (2018) | HAR Inference: Recommendations for Practice | https://doi.org/10.1080/07350015.2018.1506926 | 1.0 |
| `christoffersen_1998` | Peter F. Christoffersen (1998) | Evaluating Interval Forecasts | https://doi.org/10.2307/2527341 | 1.0 |
