# T1_SCIENTIFIC_METHODS_AND_TOOLCHAIN

- **阶段**：T1（科学方法论深度调查、工具选型、数据与标签修补设计、正式研究空间初稿）
- **状态**：**T1_REVIEW_REQUIRED**
- **授权**：仅 T1；未进入 T2/T3/T4/F/V/B；未下载历史行情、未安装依赖、未调用云算力、未运行实质数据搜索、未读取任何真实 Confirm/Holdout/Embargo 结果或结果缓存、未修改旧源码与冻结账本。
- **实际研究根目录**：C:/Users/Xu/Documents/因子工程
- **T1-Preflight 时间**：2026-11-29（Asia/Shanghai）
- **主 Agent**：DeepSeek Harness lead
- **本文件用途**：T1 主报告；配套 T1_EVIDENCE_AND_PLAN.json 与 T1_REVIEW_SINGLE_FILE.md。

---

## 0. 执行摘要与关键决策

### 0.1 一句话结论

T1 已把“要研究什么、用什么估计对象与观察时钟、哪些方法能发现哪类知识、如何避免把搜索噪声当发现、需要哪些数据与工具、T2/T3 如何验证”整理成可执行的研究能力方案；但方法选择仍是**待 T3 微实验验证的候选决策**，不是已实装能力。T1 不产生任何新市场结论。

### 0.2 关键决策

| 决策 | 结论 | 理由 |
|---|---|---|
| 研究组织方式 | 以“研究族 → estimand → 观察时钟/风险集 → 特征 → 对照 → 方法 → 反证”组织，不按算法清单组织 | 避免算法百科；同一算法在不同 estimand 下有效性不同 |
| 主要发现方法 | 条件分位数/分位数森林、GAM、离散时间 hazard + landmark、竞争风险/多状态、局部投影/事件研究、POT/GPD、变点、子群发现、GBDT 交互提案、符号回归 | 覆盖分布、路径、尾部、状态、未知局部结构；均有成熟实现候选 |
| 主要统计反证 | 簇/块重采样 + 预注册 SESOI + 等效性/置信区间 + Romano-Wolf/BY + 全流程零假设复演 + 选择后推断 | T0 的 F-09 表明“bootstrap 尾部 p 值”不能直接当精确 p 值；必须校准实际统计量 |
| 基线 | 原 M0、M0+因果可得状态（weekend/session/regime）、M0+非线性 三层并列；旧 M0 不覆盖 | F-05 的基线表达能力不足；但不得用已暴露结果反向调参 |
| 工具策略 | 复用 Polars/DuckDB/PyArrow/NumPy/SciPy/statsmodels/scikit-learn；新增工具按“最小组合”分主/备选，T3 才安装 | 不为了先进扩大工具链；T1 不安装 |
| 数据策略 | 现有 1m 现货/1h 指数/交割/TWAP 足够启动一般行为与交割风险研究；全跨度 1m 指数继续 SUSPENDED；aggTrades 为可选 | 类别 4 的连续 1m 指数不可得；成交重建只是代理；aggTrades 成本高且非全局前提 |
| 隔离 | R1 设计为 Dev-only 派生包 + 独立进程/受限身份 + 只读挂载 + 无跨分区归档；T2 前半段实装并做负例测试 | T0 证明当前只有应用层门控；T1 文献调查不需要真实数据，但真实 T2 测试前必须解决 |
| 停止 | T1_REVIEW_REQUIRED | 等待 G1；不自动进入 T2 |

### 0.3 本轮实际执行边界

- 已切换 CWD 到真实研究根目录；已复制 01/02/T1 任务书到 docs/preparation/，不覆盖旧文件；Hash 已记录。
- 仅检索公开论文、官方软件文档、官方仓库、公开数据目录；未下载任何历史行情内容，未安装任何包，未调用云。
- 未运行 A2/A3、未读取 a3_confirm_results.json / a3_holdout_results.json、未读取任何封存结果行。
- 未修改 src/、configs/、manifests/、原 outputs/ 中的既有文件；本轮只新增 docs/preparation/ 与 outputs/preparation/ 下的文件。
- 文献证据分“已读全文/已读摘要或方法节/仅元数据/仅搜索快照/未取得”五级；见第 9 节与附录 A。

---

## 1. T1-Preflight：工作区、权限与最小接管修正

### 1.1 工作区核验

| 项 | 实测 | 结论 |
|---|---|---|
| 原 CWD | C:/Users/Xu/Downloads/因子挖掘 | 空目录，不是研究根 |
| 现 CWD | C:/Users/Xu/Documents/因子工程 | 已切换；Get-Location 与文件工具一致 |
| 研究根 | C:/Users/Xu/Documents/因子工程 | 存在；总纲 Hash 匹配 |
| docs/preparation | 本轮新建 | 已复制 01/02/T1 任务书 |
| outputs/preparation | 已存在 | 保留 T0 三文件；本轮新增 T1 文件 |
| Git | 不存在 .git | 无法用提交历史证明未改旧代码；依赖 Hash/清单/账本 |
| 文件策略 | danger-full-access（用户本轮调整） | 可写研究根；仍遵守“不修改旧资产”的自律边界 |

### 1.2 任务书 Hash

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| docs/preparation/01_正式研究准备总任务书.md | 13,632 | 7DB52A99D85D2F33A9B865689039CED182FC3C7490E42DE8A5FECC59BD147AAD |
| docs/preparation/02_分阶段任务书与验收Prompt.md | 20,962 | 369E6FA020959EFB837561CD8BE7CCDF34902F6C5BD7A8C300203D85EC2B4A08 |
| docs/preparation/T1_科学方法论深度调查与研究工具选型_任务书.md | 24,605 | AFCF9E9AC2DB4F4FDE33F0F5CFE2A796582B6D5BEC62808B825A43522E29DADC |
| xxproject_v1_0.md | 52,908 | D198E0E8FCD0C01D5284377AAE88B760D03572E105A3A993994BA34952FE851D |
| T0_BASELINE_AUDIT_SINGLE_FILE.md | 61,115 | B4D98583E812DE52F20823A6F9112EEBEF8F7D9152DD8CBFED8951D46BE38FDB |

### 1.3 R1 隔离设计（可执行，T2 前半段实装）

**目标**：让研究执行者只能看到“Dev 派生包 + 合成数据”，看不到原始跨分区归档、旧结果缓存、Confirm/Holdout/Embargo 数据。

最小设计：

1. **数据层**：由获授权的隔离准备者生成 Dev-only 派生包。包内只含 Dev 时间窗的 Parquet/NumPy、特征字典、标签、manifest 与 Hash；不含原始 zip、原始跨分区 Parquet、A3 结果 JSON、知识库缓存、任何 Confirm/Holdout 行。
2. **身份层**：独立 OS 用户/受限令牌运行研究进程；对原始 data_vault、outputs 中的结果缓存、manifests、logs 设置拒绝读取/写入的 ACL；研究进程只读挂载 Dev 派生包。
3. **进程层**：研究入口只接受 Dev 派生包路径与配置；启动时校验包 manifest、时间上界、文件集合；任何路径指向原始跨分区归档或结果缓存则拒绝启动。
4. **网络层**：研究进程默认无出网；如需公共文档，使用单独的非数据进程；云端包只含 Dev 派生数据，不含密钥。
5. **审计层**：每次运行记录 manifest、输入 Hash、代码 Hash、环境 Hash、随机种子、输出 Hash；日志追加写；不接受覆盖写。
6. **负例测试**：尝试读取 Confirm/Holdout 原始文件、读取 a3_*_results.json、写入 manifests/A3_UNSEAL_LEDGER.json、修改候选清单、启动时伪造 Dev 上界，全部必须被拒绝；测试结果写入 T2 回执。
7. **不可实现时**：人工保管 + 物理分离机器 + 只读离线卷可作为补偿控制，但必须独立批准，且不得称“已实现强隔离”。

T1 文献调查不依赖真实数据，因此 R1 不阻断本轮；但 **T2 任何真实数据结果性测试之前必须通过上述负例测试**。若无法实现，T2 只能做合成测试与文档设计。

### 1.4 本轮未执行

未执行 download-a0-sample、freeze-raw、freeze-split、run-probe1/2/3、freeze-a1、run-a2、a3-preflight、run-a3-confirm、run-a3-holdout、build-stage-a-repo、training-readiness-audit；未执行 uv sync 或任何 pip install；未调用云；未读取原始 Parquet 行情值。

---

## 2. W1：科学问题、估计对象与研究目标空间

### 2.1 设计原则

- **先定义 estimand，再选方法**：描述事实、条件预测、先验反证是三种不同目标，不能用同一套 p 值/阈值。
- **观察时钟必须显式**：交割周期时钟（08:00 UTC）、日历/时段时钟、事件时钟（冲击/触界/恢复）、Landmark 时钟（剩余 τ）、滚动锚时钟。
- **风险集必须显式**：S0/S1/S2/S3a/S3b/UNKNOWN；已越界/已恢复/竞争事件/删失；不能把“未触及”当“安全”。
- **路径与结局分离**：触界、持续驻留、首次回归、任意回归、期末指数、官方交割分别定义；不能用一个“安全/不安全”标签吞掉。
- **不预设 P5 槽位**：研究族开放；阶段 B 才做槽位映射与减法收束。
- **不虚构数据**：没有逐笔就不做逐笔结论；没有连续 1m 指数就不做盘中指数触界；没有期权盘口就不做期权错价。

### 2.2 研究族矩阵（R1–R10）

| ID | 研究族 | 核心问题 | 典型 estimand | 主要数据/时钟 | 主要风险/缺口 | 状态 |
|---|---|---|---|---|---|---|
| R1 | 分布与尾部 | 何时、何尺度风险分布变形、不对称、厚尾？ | 条件分位数 Qτ、尾概率 P(|r|>q)、ES、尾指数 ξ、上下尾差 | 现货 1m/1h；1h/4h/24h 与事件时钟 | 厚尾、波动聚集、少簇；1m 聚合非逐笔 | READY |
| R2 | 时区/日历 | DST、周末、交易时段、时段交接、结算时钟有何稳定/反转关系？ | 时段均值/比率、条件尾概率、交互效应 | 现货 1m/1h；本地 IANA 时钟 + 08:00 交割时钟 | 时段定义人为；周末定义多义；F-05 | READY_AFTER_F05 |
| R3 | 行为/冲击 | 急涨跌、放量、回撤/恢复的历史统计结构？ | 多尺度响应、反转/延续概率、回撤深度、持续时间 | 现货 1m/1h；事件时钟 | 事件重叠、状态混杂；不能写因果冲击 | READY_WITH_CAVEAT |
| R4 | 回归/延续 | 什么条件下偏离修复或延续？ | 条件收益分布、路径响应、适用域 | 现货 1m/1h；滚动/事件时钟 | 非平稳；指数半衰期不成立时不能强套 | READY |
| R5 | 路径与条件风险 | 同距离、同剩余期，路径是否改变未来风险？ | 首次触界时间、驻留、首次/任意回归、期末/交割安全、竞争风险 | 现货 + 交割 + 1h 指数；Landmark/固定边界/滚动 | F-03 锚点、F-04 close-only、R6 状态机 | READY_AFTER_REPAIR |
| R6 | 成交与主动流 | 1m 聚合主动流与价格变化的关系何时有效/失效？ | 条件方向概率、ΔLogLoss/ΔBrier、量价背离 | 现货 1m 的 taker_buy_base | 零费率断层；1m 聚合非逐笔；F-04 | READY_WITH_REGIME_CAVEAT |
| R7 | 状态与跨尺度 | 波动传导、状态转换、异质性与结构漂移？ | 变点位置、状态概率、跨尺度 RV 关系 | 现货/1h 指数；1h/4h/24h | 状态标签 ex-post；1h 指数非连续；非平稳 | READY_WITH_CAVEAT |
| R8 | 未知知识发现 | 未预设的稳健条件组合/紧凑关系？ | 子群效应、交互、符号表达式、反例 | 全 Dev；多时钟 | 搜索自由度、过拟合、多重检验 | READY_WITH_SEARCH_BUDGET |
| R9 | 交割/TWAP 路径 | 边界、驻留、TWAP 收敛与官方交割的关系？ | 交割安全概率、首次触界、TWAP 残差 | 交割价、1h 指数、48 个月初 TWAP、4 日 1m 样本 | 类别 4 连续 1m 指数缺失；TWAP 部分信息 | PARTIAL / SUSPENDED |
| R10 | 稳健性与负面知识 | 结论对定义、窗口、阈值、分区、模型是否稳定？ | 规格曲线、稳定性频率、负对照、反例 | 全 Dev；多规格 | 组合爆炸；事后选择；不可辨识 | READY |

### 2.3 观察时钟与风险集

| 时钟 | 定义 | 用途 | 关键陷阱 |
|---|---|---|---|
| 交割周期 | T_d = 08:00 UTC；周期 (T_{d-1}, T_d] | 所有跨日/交割研究的主时钟 | 08:00 边界必须用决策时可得信息；08:01 只能敏感性 |
| 日历/时段 | IANA 本地时段（NY/London/Tokyo），含 DST | 时段、周末、交接 | 时段窗口人为；周末定义多义 |
| 事件 | 冲击、触界、恢复、再越界、放量 | 行为/路径响应 | 事件重叠、未来窗口重叠 |
| Landmark | 在 τ = T_settle − t_LM 处观察 | 条件风险/动态预测 | 不能使用 τ 之后信息；landmark 选择影响结论 |
| 滚动锚 | 任意因果整点 t 重新定锚 [t, t+H] | 通用条件预测 | 锚点与边界随时间变化；重叠窗口 |
| 结算 | 08:00 官方交割/TWAP 窗口 | 类别 3/4 | 不得用结算后信息回填特征 |

**风险集**：S0_Untouched、S1_Newly_Breached、S2_Sustained_Out、S3a_Currently_Recovered、S3b_Re_Breached、UNKNOWN；必须互斥穷尽；缺失不记安全；复发从本次事件起算；竞争事件（回归、交割、删失）分开。

### 2.4 目标/标签字典（初稿）

| 目标 | 定义 | 观察时钟 | 备注 |
|---|---|---|---|
| y_deliv_safe | 官方交割价在边界安全侧 | 交割 | 主目标之一；不能用期末指数替代 |
| y_term_safe | 期末现货/指数在边界安全侧 | 08:00 | 与官方交割分开 |
| T_first_passage | 首次触界时间 | 1m/事件 | 区间删失；同分钟双向不可辨识 |
| T_first_reentry | 首次回归时间 | 1m/事件 | 与任意回归分开 |
| y_any_reentry | 交割前任意回归 | 交割 | 不能替代首次回归 |
| residence | 连续驻留时长 | 1m | 缺失/UNKNOWN；右删失 |
| recurrence | 复发次数/间隔 | 事件 | 从本次事件起算；竞争风险 |
| forward return | h 期对数收益 | 1h/4h/24h | 分布/分位数/尾部，不只均值 |
| tail event | |r| ≥ q 或 2σ | 多尺度 | 阈值敏感性；波动条件化 |
| TFI | (2*taker_buy − volume)/volume | 1m/1h/4h | 零费率断层；非逐笔 |
| TWAP_t | 07:30–t 已实现 TWAP | 决策时 | 只用已公布信息；不足则 UNKNOWN |

---

## 3. W2：先进科学方法论深度调查与方法竞争

### 3.1 选择原则

- 每个研究族至少一个**透明简单参照**（经验分位数、线性回归、Kaplan-Meier、固定窗口事件研究、经验尾率）。
- 进一步方法必须说明：能发现简单方法不易发现的什么知识；在 BTC 数据上的关键假设与失败方式；需要多少支持度；如何在全流程零假设下校准。
- 不以“新/复杂/GPU”排序；不以论文数量或工具数量作为成果。
- 方法选择分 **PRIMARY / ALTERNATIVE / DEFER / REJECT**；T3 用已知真值合成实验和少量 Dev（隔离后）验证。

### 3.2 方法竞争矩阵

说明：表中“支持/复杂度”是定性估计；“T3 验证”是必须在 T3 做的能力实验，不是 T1 已完成的验证。证据 ID 见附录 A。

| ID | 用途/estimand | 关键假设与 BTC 风险 | 证据 | 简单基线 | 缺失/尾部 | 发现力 | 失败模式 | 支持/复杂度 | 计算瓶颈 | 工具 | T3 验证 | 决策 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M01 | 经验条件分位数/尾率（分层） | 分层内可交换；分层过细会稀疏 | 教科书/经验 | 自身 | 缺失层 UNKNOWN；尾率需精确上界 | 低-中 | 维度灾难；分层人为 | 低/低 | 分组聚合 | Polars/NumPy | 分层覆盖/尾率校准 | PRIMARY 基线 |
| M02 | 线性分位数回归 | 线性条件分位数；分位数交叉；尾部外推弱 | [S01] | M01 | 缺失删失；尾部分位数不稳 | 中 | 误设；交叉；高维过拟合 | 中/低 | QR 求解 | statsmodels | 合成非线性/厚尾；覆盖 | PRIMARY |
| M03 | 分位数回归森林 | 局部可交换；森林近似条件分布；外推不保 | [S02][S67] | M01/M02 | 缺失需插补/指示；尾部依赖样本 | 中-高 | 过拟合；外推；少簇 | 中/中 | 树数×样本 | quantile-forest | 合成非线性/异方差；OOB 覆盖 | PRIMARY |
| M04 | GAM/GAMLSS | 可加平滑；分布参数模型；concurvity | [S04][S05][S68] | M01/M02 | 缺失可加指示；尾部参数模型需检验 | 中-高 | 平滑过拟合；分布误设；外推 | 中/中 | 基函数/优化 | pyGAM/statsmodels；R gamlss | 合成非线性/交互；残差/校准 | PRIMARY |
| M05 | NGBoost/分布提升 | 条件分布族；自然梯度；尾部参数不稳 | [S73] | M02/M04 | 缺失需预处理；尾部重尾 | 中-高 | 分布误设；训练不稳；外推 | 中/中 | 多参数提升 | ngboost | 合成厚尾/异方差；CRPS/覆盖 | ALTERNATIVE |
| M06 | 离散时间 hazard / landmark | 区间 hazard；landmark 条件；无未观测混杂假设仅描述 | [S06][S09] | KM/经验 hazard | 区间删失；竞争事件；landmark 选择 | 中-高 |  immortal time；landmark 后信息；非马尔可夫 | 中/中 | 行展开/GLM | statsmodels/lifelines | 合成删失/竞争；校准 | PRIMARY |
| M07 | 竞争风险/多状态 | 竞争事件互斥；Markov/半Markov；可识别 | [S07][S08] | 单独 KM/逻辑 | 竞争定义；少事件；非马尔可夫 | 中-高 | 竞争事件误定义；状态不可观测 | 高/高 | 转移/伪观测 | lifelines/scikit-survival | 合成竞争/多状态；CIF 校准 | PRIMARY |
| M08 | 事件研究/局部投影 | 线性/可加响应；无遗漏共同冲击；HAC/簇 | [S10][S11][S12][S13] | 固定窗口均值 | 重叠事件；缺失；尾部 | 中-高 | 重叠；混杂；把关联当因果 | 中/中 | 多 horizon 回归 | statsmodels/scikit-learn | 合成脉冲/重叠；覆盖 | PRIMARY（描述） |
| M09 | POT/GPD 极值 | 阈值以上近似 GPD；独立/弱依赖；阈值稳定 | [S14][S15][S16][S17][S18] | 经验尾率 | 阈值选择；聚类；少超越 | 中-高 | 阈值不稳；依赖；外推 | 中/高 | 阈值搜索/拟合 | pyextremes/scipy | 合成 GPD/厚尾；阈值敏感性 | PRIMARY |
| M10 | 变点检测 | 分段平稳；惩罚/最小段长 | [S19][S20] | 滚动均值/方差 | 缺失；多个变点；非平稳 | 中 | 过/欠分割；事后标签 | 中/中 | 动态规划 | ruptures | 合成变点/缺失；F1 | PRIMARY |
| M11 | Markov 切换/HMM | 潜状态；转移同质；可识别 | [S21] | 滚动波动分层 | 缺失；标签切换；非平稳 | 中 | 标签不可识别；过拟合 | 高/高 | EM/滤波 | statsmodels | 合成 regime；滤波因果性 | ALTERNATIVE |
| M12 | 子群发现/EMM | 局部子群；搜索空间；质量函数 | [S22][S64] | 单变量分组 | 缺失；稀有子群；多重搜索 | 高 | 过拟合；多重检验；不稳定 | 中/高 | 候选枚举 | pysubgroup | 合成子群/零效应；FPR/稳定性 | PRIMARY |
| M13 | GBDT 交互提案 | 树可加；局部交互；外推不保 | [S23][S24][S65] | M02/M04 | 缺失原生；尾部 | 高 | 过拟合；外推；黑箱 | 中/中 | 树数×样本 | LightGBM/XGBoost | 合成交互/负例；校准 | PRIMARY（提案） |
| M14 | 符号回归/GP | 表达式可发现；搜索偏置；外推 | [S27][S28][S29][S30][S31][S69][S70] | 线性/低阶 | 缺失需预处理；尾部 | 高 | 过拟合；搜索偏置；不稳定 | 高/高 | 进化搜索 | PySR/EvoGP/gplearn | 合成已知公式/负例；恢复率 | PRIMARY（探索） |
| M15 | Conformal/区间 | 可交换；时间序列需块/加权 | [S41][S42] | 经验分位数 | 缺失；分布漂移 | 中 | 交换性破坏；覆盖不足 | 中/低 | 校准集 | MAPIE | 合成漂移/覆盖 | ALTERNATIVE |
| M16 | 全流程零假设/选择后推断 | 零模型可生成；搜索可复演 | [S33][S43][S44][S45] | 单次 p 值 | 零模型误设 | 高 | 零模型不对；计算大 | 高/高 | 重跑搜索 | 自研 + 现有 | 合成零/真效应；FPR/功效 | PRIMARY（反证） |
| M17 | 多层/部分池化 | 交换/层次结构；先验 | [S74] | 分组均值 | 缺失；少组 | 中 | 先验敏感；计算 | 高/高 | MCMC/VI | PyMC/NumPyro | 合成层次；收缩 | DEFER |
| M18 | 因果森林/DML | 无混杂/重叠；时间序列弱 | [S25][S26] | 回归调整 | 缺失；尾部 | 中 | 未观测混杂；时间依赖 | 高/高 | 森林/正交化 | econml | 合成混杂；敏感性 | DEFER |
| M19 | Hawkes/点过程 | 事件到达自激发；需要逐笔 | 文献 | Poisson | 缺失；聚合 | 中 | 1m 聚合不可识别 | 高/高 | 点过程拟合 | tick/自研 | 逐笔数据后 | DEFER |
| M20 | 深度序列模型 | 大样本；平稳/可迁移 | 文献 | M02/M13 | 缺失；尾部 | 高 | 过拟合；不可解释；算力 | 高/高 | GPU | PyTorch | 合成/大样本 | REJECT（阶段A） |

### 3.3 主要方法卡（PRIMARY）

**M01 经验条件分位数/尾率（基线）**
- 用途：R1/R2/R6 的低维分层基线；按 session、weekend、vol tertile、TFI 分位分层。
- 估计：分层内经验分位数/尾率；簇 bootstrap 或精确二项 CI；零事件给精确上界。
- 失败：分层过多导致稀疏；不能外推；不能控制连续协变量。
- 结论：所有复杂方法必须先超过它；否则复杂方法没有发现价值。

**M02 线性分位数回归**
- 用途：R1/R4 的条件分位数；R6 的条件方向/尾概率（配合 GLM）。
- 估计：$Q_τ(Y|X)=Xβ(τ)$；分位数交叉检查；簇稳健/块 bootstrap。
- 失败：线性误设、尾部外推、分位数交叉；高维需惩罚。
- 工具：statsmodels QuantReg [S62]；T3 用合成非线性/异方差检查覆盖与交叉。

**M03 分位数回归森林**
- 用途：R1/R4 的非线性条件分位数；高维交互。
- 估计：Meinshausen 权重；任意 τ 预测；OOB/校准集；单调约束可选。
- 失败：外推不保；少簇/厚尾不稳；树数/叶大小敏感。
- 工具：quantile-forest 1.5.0 [S67]；T3 用合成异方差/非线性检查覆盖与稳定性。

**M04 GAM/GAMLSS**
- 用途：R2/R4/R5 的可解释非线性平滑；分布参数（位置/尺度/形状）。
- 估计：$g(μ)=s_1(x_1)+...$；GAMLSS 对 μ/σ/ν/τ 建模；concurvity/EDF 检查。
- 失败：平滑过拟合、分布误设、外推；GAMLSS Python 实现不成熟。
- 工具：pyGAM 0.12.0 [S68]、statsmodels GLMGAM；R gamlss 作为备选（需 R，T3 评估）。

**M06 离散时间 hazard + landmark**
- 用途：R5 的首次触界/回归/交割安全；区间删失与竞争风险。
- 估计：$h(t|X)=P(T=t|T≥t,X)$；landmark 在 τ 处重设；伪观测/竞争风险。
- 失败：landmark 选择、immortal time、区间删失、非马尔可夫。
- 工具：statsmodels GLM/PHReg、lifelines [S63]；T3 用合成删失/竞争检查校准。

**M07 竞争风险/多状态**
- 用途：R5 的回归 vs 交割 vs 删失；驻留/复发。
- 估计：CIF、Fine-Gray、Aalen-Johansen、多状态转移概率。
- 失败：竞争事件定义、少事件、非马尔可夫、状态不可观测。
- 工具：lifelines（基础）、scikit-survival 0.28.0（GPL-3；备选）；T3 用合成竞争检查 CIF。

**M08 事件研究/局部投影**
- 用途：R3/R4 的多尺度冲击响应；R5 的路径响应。
- 估计：$y_{t+h}=α_h+β_h shock_t+Γ_h X_t+ε$；HAC/簇；placebo/预趋势。
- 失败：重叠事件、遗漏共同冲击、把关联当因果；horizon 多重检验。
- 工具：statsmodels/scikit-learn；T3 用合成脉冲/重叠检查覆盖与偏差。

**M09 POT/GPD 极值**
- 用途：R1 的尾部厚度、尾概率、ES；条件尾风险。
- 估计：阈值 u 以上 $GPD(ξ,σ)$；阈值稳定性； extremal index；条件参数模型。
- 失败：阈值选择、聚类、少超越、外推；不能把 GPD 当全局分布。
- 工具：pyextremes 2.7.0 [S66]、scipy.stats.genpareto；T3 用合成 GPD/厚尾检查阈值敏感性与覆盖。

**M10 变点/状态**
- 用途：R7 的结构漂移、波动状态；R2 的时段结构变化。
- 估计：PELT/Bai-Perron 变点；滚动/在线滤波；避免未来状态标签。
- 失败：过/欠分割、缺失、非平稳；事后标签不能用于历史预测。
- 工具：ruptures 1.1.10；statsmodels MarkovRegression（M11）；T3 用合成变点检查 F1/延迟。

**M12 子群发现/EMM**
- 用途：R8 的未预设局部结构；R2/R6 的条件异质性。
- 估计：最大化质量函数的子群规则；支持度/覆盖/复杂度约束；稳定性选择。
- 失败：多重搜索、过拟合、稀有子群、质量函数选择。
- 工具：pysubgroup 2.0.0 [S64]；注意 v2 重写且大量 AI 生成代码，必须独立测试/固定版本；T3 用合成子群/零效应检查 FPR/恢复率。

**M13 GBDT 交互提案**
- 用途：R8 的非线性/交互提案；R1/R6 的条件分布（分位数目标）。
- 估计：LightGBM/XGBoost；SHAP/EBM 解释；嵌套 CV；单调约束。
- 失败：过拟合、外推、黑箱、类别不平衡；不能把特征重要性当因果。
- 工具：LightGBM 4.7.0 [S65]、XGBoost 3.4.1；T3 用合成交互/负例检查校准与稳定性。

**M14 符号回归/GP**
- 用途：R8 的紧凑数学关系；R1/R3 的非线性响应。
- 估计：PySR 多群体进化 + 简化/优化；复杂度/外推/稳定性约束；全流程零假设。
- 失败：搜索偏置、过拟合、不稳定、外推；不能只报最佳表达式。
- 工具：PySR 2.7.3 [S69]（Julia 后端，CPU 多线程；warm_start 支持续跑）；EvoGP [S70]（GPU/CUDA，GPL-3，无 PyPI，T3 候选）；gplearn 作为简单基线。
- T3：合成已知公式（含噪声/负例）恢复率、复杂度/外推、运行时间；只有稳定超过 M0 才进入正式搜索。

**M15 Conformal/区间**
- 用途：R1/R4/R5 的预测区间/覆盖；不是点预测替代。
- 估计：split/block conformal；时间序列用块/加权；覆盖率诊断。
- 失败：可交换性破坏、分布漂移、块选择；覆盖不是条件覆盖。
- 工具：MAPIE 1.6.0；T3 用合成漂移/依赖检查覆盖。

**M16 全流程零假设/选择后推断**
- 用途：R8 的子群/符号/GBDT 搜索；任何数据驱动发现。
- 估计：在零模型下重跑完整搜索（特征构造→候选→选择→评分），记录 max 统计量；Romano-Wolf/BY/Holm；选择后推断。
- 失败：零模型不对、计算大、搜索不可复演；不能只用普通 block bootstrap。
- 工具：自研编排 + 现有方法；T3 用合成零/真效应检查 FPR/功效。

### 3.4 明确拒绝/延后的方法

| 方法/做法 | 决策 | 理由 |
|---|---|---|
| 把 percentile bootstrap 尾部概率当精确 p 值 | REJECT | T0 F-09；必须用 CI/studentized/randomization 或校准 |
| 固定 3 日块、VIF=1.25、EPV≥10 作为普适事实 | REJECT | 依赖结构随数据/任务变化；改为敏感性/模拟 |
| 未校正的 62 次浅层搜索结论“已证冗余” | REJECT | 未做等效性/全流程零假设；只能写“未达 SESOI” |
| 用单所现货替代 Deribit 盘中指数 | REJECT | T0 基差尾部 -73 bps；类别 4 继续 SUSPENDED |
| 把成交触发的 index_price 重建称为官方连续 1m 指数 | REJECT | 采样触发、无成交空档、极值遗漏；只能称代理 |
| 深度序列模型/Transformer 作为阶段 A 主方法 | REJECT（阶段A） | 845 周期/少事件/可解释性/算力；可作后续探索 |
| 从事件研究直接写因果冲击效应 | REJECT | 观测数据、共同冲击、重叠；只能写条件关联/响应 |
| Hawkes/点过程用于 1m 聚合 | DEFER | 1m 聚合不可识别事件到达；需 aggTrades |
| 因果森林/DML 作为主确认方法 | DEFER | 无混杂/重叠假设在时间序列中难成立；可作异质性探索 |
| 多层贝叶斯全量 | DEFER | 计算/先验敏感；先用 GAM/混合模型；T3 视需要 |

---

## 4. W3：统计科学性专项反审与可执行设计

### 4.1 F-09 诊断：T0 的校准与 Confirm 实际检验不匹配

T0 已确认：

- A3 预检的 P1 校准是“循环移位零假设下，比率是否 >1.00 的 FPR”，名义 α=0.05，实测 0.07；P2 是“符号翻转零假设下，差值是否为 0 的 FPR”，实测 0.04。
- Confirm 实际使用的 P1 是“bootstrap 比率分布相对 SESOI 的尾部概率/单侧下界”；P2 是“bootstrap 差值分布相对 ±0.015 的百分位 TOST”；两者都不是预检校准的统计量。
- 因此 0.07/0.04 只能说明两个替代统计量大致可控，不能直接给 Confirm 的 p 值/CI 背书。
- 百分位 bootstrap 尾部概率不是精确 p 值；它依赖 bootstrap 分布对真实抽样分布的近似，在少簇、厚尾、零事件时可能严重偏离。

修复原则：

1. 每个命题先写清 estimand、H0、H1、SESOI、检验统计量、依赖单位、零假设 DGP、决策规则。
2. 能用置信区间 + SESOI 的，不用“bootstrap 尾部 p 值”硬造 p 值；报告 CI 与误差预算。
3. 需要 p 值的，用随机化/参数 bootstrap/全流程零假设生成零分布，并证明零模型保留了除目标关系外的关键结构。
4. 预检必须校准实际使用的统计量，而不是替代统计量；校准通过标准用二项精确 CI，不用 0.12 这种宽松阈值。
5. T3 只做合成/小样本校准；不在 T1 运行真实数据。

### 4.2 各研究族的检验设计

| 族 | estimand | H0 / H1 | 统计量与区间 | 零假设 DGP/重采样 | 依赖单位 | 决策规则 | 主要有限样本风险 |
|---|---|---|---|---|---|---|---|
| R1 分布/尾部 | 条件分位数/尾概率/ES/ξ | H0: 尾率≤基准 或 ξ=0；H1: 超出 SESOI | 经验/模型尾率、GPD ξ、profile CI、簇 bootstrap | 参数 bootstrap（拟合基准分布）；阈值以上重采样；block bootstrap | 周期/事件簇 | CI 下界 > SESOI 或等效带 | 少超越、阈值不稳、厚尾 |
| R2 日历 | 时段比率/尾率差 | H0: 比率≤SESOI 或差=0；H1: 超出 | 簇比率 CI、block bootstrap、随机化 | 周期内循环移位（仅辅助）；SESOI 零模型 | 周期 | 单侧 CI 下界 > SESOI；等效性用 TOST | 时段定义、周末多义、少簇 |
| R3 冲击 | 多 horizon 响应/反转率 | H0: 响应=0 或反转率=0.5；H1: 超出 SESOI | 局部投影 β_h、HAC/簇 CI、placebo | 事件时间置换/块 bootstrap；保留波动/重叠结构 | 事件簇 | 联合 horizon 的 max-stat 或 Holm | 重叠事件、遗漏共同冲击、尾部 |
| R4 回归/延续 | 条件分位数/方向概率 | H0: 无增量/无偏离；H1: 有 | QR/QRF/GAM、ΔLogLoss/ΔBrier、CI | 预注册 CV；配对簇 bootstrap；零模型 | 周期 | Δ 的 CI 上界 < -SESOI（按方向） | 非平稳、过拟合、外推 |
| R5 路径/风险 | 首次触界/回归/交割安全/CIF | H0: 无差异/未超 SESOI；H1: 有 | 离散 hazard、CIF、Fine-Gray、landmark、伪观测 | 竞争风险 bootstrap；状态保持的零模型 | 周期/事件 | CI/SESOI；竞争风险校准 | 区间删失、landmark、少事件 |
| R6 主动流 | 条件方向/ΔLogLoss | H0: 无增量；H1: 有 | GAM/GBDT/子群、ΔLogLoss/ΔBrier | 块 bootstrap；后零费率分层；零模型 | 周期/日 | CI 上界 < -SESOI；后零费率同向 | 制度断层、1m 聚合、自相关 |
| R7 状态 | 变点/状态概率/跨尺度关系 | H0: 无变点/无关系；H1: 有 | PELT/Bai-Perron、HMM 滤波、GAM | 变点惩罚 bootstrap；状态保持的零模型 | 周期/日 | 惩罚后显著 + 稳定性 | 事后状态、非平稳、少状态 |
| R8 未知 | 子群/表达式/交互 | H0: 无子群/无增量；H1: 有 | max 质量、复杂度惩罚、全流程零假设 | 目标置换/块置换，重跑完整搜索 | 周期/事件 | 全流程 p + 稳定性 + 外推 | 搜索自由度、过拟合、多重 |
| R9 交割/TWAP | 交割安全/首次触界/TWAP 残差 | H0: 无增量/无关系；H1: 有 | 条件分布、hazard、TWAP 残差 | 交割簇 bootstrap；部分信息零模型 | 周期 | CI/SESOI；类别 4 仅代理 | 连续 1m 指数缺失、TWAP 部分信息 |
| R10 稳健性 | 规格曲线/稳定性 | 不适用（描述） | 规格曲线、选择频率、负对照 | 多规格/多分区（仅 Dev） | 规格/周期 | 结论方向和显著性稳定 | 组合爆炸、事后选择 |

### 4.3 校准模拟网格（T3 执行）

DGP 维度：

| 维度 | 取值 | 目的 |
|---|---|---|
| 周期数 | 50, 100, 286, 845 | 少簇/现实/充足 |
| 每周期观测 | 24（1h）或 1,440（1m 聚合） | 时钟粒度 |
| 效应 | 0、0.5×SESOI、SESOI、1.5×SESOI | 零/边界/低于/真实 |
| 尾部 | Gaussian、t5、GARCH-t、POT-GPD | 厚尾/波动聚集 |
| 自相关 | AR(1) 0, 0.2, 0.5；块 1/3/5/10/14 | 依赖/块长 |
| 缺失 | 0%、5%、10% MCAR/MAR | 缺失处理 |
| 状态 | 无/有周末/时段/变点 | 基线/状态 |
| 事件数 | 0、5、20、50、100 | 稀有事件/零事件 |

指标：

- 误报率 FPR（名义 0.05/0.005）；用二项精确 CI 判断是否在 [0.025, 0.075] / [0.001, 0.009]。
- 功效 power（在 SESOI/1.5×SESOI）。
- 覆盖率 coverage（95%/99% CI）。
- 偏差 bias、RMSE、CI 宽度。
- p 值均匀性（KS）；校准 ECE/reliability；区间分数（Winkler）。
- 搜索场景：max-stat 的 FPR、恢复率、稳定性频率、复杂度。

判定：

- 若 FPR 超出精确 CI、覆盖率 < 0.93、或 SESOI 处功效 < 0.8，方法不得进入正式确认；只能作为探索/提案。
- 若全流程零假设 FPR 失控，必须改为 max-stat/Romano-Wolf/选择后推断，或降低搜索空间。
- 所有模拟固定种子、预注册 DGP 网格、记录代码/环境 Hash。

样本量/支持度：

- 不以固定 EPV≥10 作为普适规则；EPV 只作工程警戒线。
- 报告每个风险集的正/负事件、簇数、覆盖、SESOI、MDE、CI 半宽。
- 稀有事件用精确上界；零事件不等于零风险。
- 块长/等待期用敏感性网格，不固定 3 日/VIF=1.25。

### 4.4 844/845/850/851 逐级分母审计

| 标签 | 定义 | 数量 | 来源 | 用途/问题 |
|---|---|---:|---|---|
| N_partition | Dev 分区完整周期 | 859 | SPLIT_MANIFEST | 分区总量 |
| N_post_warmup | 去掉 14 周期因果预热 | 845 | A1/A2 | P1/P2 的 1h 簇数 |
| N_landmark | landmark 表可用周期（去掉 2023-03-24 缺口周期） | 844 | A2 dev_cycles_evaluated | P5/P6 的 landmark 支持 |
| N_readiness_1m | readiness 的 1m 完整周期（含部分预热） | 850 | readiness JSON | 标签敏感性审计，不是 post-warmup |
| N_anchor | readiness 的 08:01+08:00+index+sigma 对齐周期（含预热） | 851 | readiness JSON | 锚点基差审计 |

结论：844/845/850/851 不是四套互相矛盾的样本，而是四个不同任务级分母；但旧报告把它们都写成 Dev/post-warmup，造成口径混淆。T2 必须建立统一 support_table，每个结果行强制带 N_partition/N_post_warmup/N_task/N_events/N_clusters。

### 4.5 基线公平性设计（M0 原版 / 状态增强 / 非线性）

| 基线 | 特征 | 用途 | 风险 |
|---|---|---|---|
| M0_orig | z_dist, tau_hours, ln_sigma_14d, direction_s, k；越界加 breach_depth_d, sojourn_minutes_u | 旧结果对照 | 缺 weekend/session/regime；F-05 |
| M0_state | M0_orig + is_weekend_bar、is_weekend_cycle、dst_session one-hot、is_post_zero_fee、hour_sin/cos、rv_ratio_1d_14d | 公平状态基线 | 周末定义必须分开；已暴露信息需标注 |
| M0_nonlinear | M0_state + s(z_dist)、s(tau_hours)、s(ln_sigma_14d)、k×session 交互；或 GBDT（仅提案） | 非线性基线 | 过拟合；外推；不能与候选共享未来信息 |

公平性规则：

- 同一信息集、同一时间切分、同一评分、同一校准/覆盖评估；候选不得使用基线没有的未来信息。
- 预注册特征集与调参预算；不得看过 Confirm/Holdout 后改基线。
- 旧 ΔLL/ΔBrier 双门槛保留作历史对照，但不得当作普适最优；增加局部覆盖、分群校准、区间分数。
- 未达 SESOI ≠ 等效 ≠ 无增量已证；等效性需 TOST/CI；无增量需全流程零假设/功效。
- 周末项是已暴露后验修复，不能改称“未见先验”；记录 exposure ledger。

### 4.6 选择、验证与历史暴露

- 预注册：所有假设、estimand、SESOI、方法、特征、搜索预算、停止规则、排除规则、多重性策略；时间戳 + Hash；T1 不冻结最终版本。
- 旧评级：P1/P2 标 LEGACY_REPORTED / NOT_RECERTIFIED；周末为已暴露后验；P4–P6/F_DM 为“先导未达 SESOI”；24h 为“未披露/待指定验证者”；不重新认证、不新启封。
- Confirm/Holdout：112.7 秒间隔不是独立性不成立的充分依据；真正风险是共享信息、选择、时间依赖。独立性需从信息流/选择流程/执行者/样本资格判断，不由墙钟时间单独判断。
- 新样本：最早合法新盲测起点 2026-11-14T08:00Z；当前快照止于 2026-11-01；没有新样本。开发探索可继续，不需等待新盲测；V 独立裁决。
- 历史二次评估：若复用旧分区，只能标 HISTORICAL_SECONDARY_EVALUATION，不能称未见终测；需 V 批准。
- 选择控制：记录所有尝试；Romano-Wolf/BY/Holm；全流程零假设；选择后推断；样本分割/稳定性选择；不要只报最佳结果。

### 4.7 工程证据与科学冻结设计

RunManifest 字段：

    run_id, stage, hypothesis_ids, data_snapshot_sha256, dev_time_bounds,
    feature_config_sha256, candidate_list_sha256, analysis_code_sha256,
    environment_lock_sha256, python_version, os, package_versions,
    random_seeds, search_budget, start/end, hardware, output_sha256, approvals

门控：

- A3 Confirm 必须有 preflight_artifact，且 preflight.status=PASS、preflight.code_sha256/candidates_sha256/a1_freeze_sha256 与当前输入一致；否则拒绝启封。
- Holdout 门控必须绑定 confirm_result_sha256 与 validated_finding_ids 的签名清单，而不是只读可编辑 JSON 字段。
- 候选/输入/统计程序/确认结果用 manifest 绑定；任何不一致拒绝运行。

日志：

- JSONL 追加写；每行含 prev_hash、event、timestamp、actor、payload_sha256；fsync；日志轮转不覆盖。
- 哈希链只能提供篡改证据，不是防篡改；需外部锚定（只读存储/独立 Reviewer 签名/RFC 3161 时间戳）至少其一。
- 不宣称普通可写 JSON 的 Hash 已防篡改。

快照：

- uv.lock/pyproject.toml/Python/OS/包列表/源码树 Hash/数据 manifest/配置；存 outputs/preparation/snapshots/ 与外部只读归档。
- 无 Git 不要求初始化；用源码树 Hash + 文件清单 + 外部保存校验。

负例测试：

- 读取 Confirm/Holdout/结果缓存 → 拒绝；
- 写 manifests/logs → 拒绝；
- 伪造 Dev 上界/数据包 → 拒绝；
- 跳过 preflight → 拒绝；
- 修改 confirm result → Holdout 拒绝；
- 断点重启 → 不重复候选/不重复记账/不丢日志。

### 4.8 证据标签与 knowledge_asof

- P1/P2：LEGACY_REPORTED / NOT_RECERTIFIED；保留原 REPLICATED / DESCRIPTIVE_STRUCTURE / NOT_EVALUATED，但附加“同流水线时间后验、非独立确认”。
- 周末：POST_HOC_EXPOSED；不得作为先验证据。
- P4–P6/F_DM：PILOT_BELOW_SESOI；不得写“已证冗余/增量=0”。
- 24h：NOT_DISCLOSED；由指定验证者在合规条件下处理，T1 不读旧结果缓存。
- knowledge_asof 分字段：discovery_data_end、selection_data_end、confirm_data_end、replication_data_end、final_adjudication_data_end、knowledge_frozen_at；不得机械统一成一个日期。

---

## 5. W4：成熟科学工具、模型与计算后端选型

### 5.1 现有工具栈与 F-17

- 现有核心：Polars 1.44.2、DuckDB 1.5.6、PyArrow 26.0.1、NumPy 2.5.5、SciPy 1.18.1、statsmodels 0.15.0、PyYAML 6.0.4、httpx 0.28.1、tzdata 2026.6；Python 3.12.10。
- pyproject 的 a2-explore 只列 scikit-learn、lightgbm、lifelines、pysubgroup、numba；Readiness 报告多列 xgboost/torch，属文档漂移（F-17）。T1 不安装；T3 以实际锁文件为准。
- 现有测试/环境已验证；T1 不重复安装或改环境。

### 5.2 工具矩阵（版本/许可证/兼容性）

版本为 2026-11-29 访问 PyPI/GitHub 的当前版本；Win/Colab 是静态兼容性判断，T3 必须实装验证。

| 工具 | 版本 | 许可证 | Python | Win/Colab | CPU/GPU | 角色 | 决策 | 官方 URL |
|---|---|---|---|---|---|---|---|---|
| statsmodels | 0.15.0 | BSD-3 | ≥3.10 | 是/是 | CPU | QR/GLM/GAM/PHReg/Markov | PRIMARY | https://www.statsmodels.org/stable/ |
| scikit-learn | 1.9.1 | BSD-3 | ≥3.11 | 是/是 | CPU | 预处理/CV/模型 | PRIMARY | https://scikit-learn.org/stable/ |
| pyGAM | 0.12.0 | Apache-2.0 | ≥3.10 | 是/是 | CPU | GAM | PRIMARY/ALT | https://pygam.readthedocs.io/ |
| quantile-forest | 1.5.0 | Apache-2.0 | ≥3.11 | 是/是 | CPU | 分位数森林 | PRIMARY | https://zillow.github.io/quantile-forest/ |
| lifelines | 0.30.3 | MIT | ≥3.11 | 是/是 | CPU | KM/Cox/参数生存 | PRIMARY | https://lifelines.readthedocs.io/ |
| scikit-survival | 0.28.0 | GPL-3.0 | ≥3.11 | 是/是 | CPU | 生存森林/竞争风险 | ALT（GPL） | https://scikit-survival.readthedocs.io/ |
| pysubgroup | 2.0.0 | Apache-2.0 | ≥3.11,<3.15 | 是/是 | CPU | 子群/EMM | PRIMARY（需独立测试） | https://pysubgroup.readthedocs.io/ |
| LightGBM | 4.7.0 | MIT | ≥3.10 | 是/是 | CPU/GPU | GBDT/分位数 | PRIMARY | https://lightgbm.readthedocs.io/ |
| XGBoost | 3.4.1 | Apache-2.0 | ≥3.12 | 是/是 | CPU/GPU | GBDT 备选 | ALT | https://xgboost.readthedocs.io/ |
| PySR | 2.7.3 | Apache-2.0 | ≥3.10 | 需 Julia/是 | CPU（Julia 多线程） | 符号回归 | PRIMARY（T3 验证） | https://pysr.ai/ |
| EvoGP | GitHub 源码 | GPL-3.0 | 未确认 | 未确认/Linux CUDA | GPU | GPU 符号回归 | ALT/DEFER | https://github.com/EMI-Group/evogp |
| gplearn | 0.4.3 | BSD-3 | ≥3.11 | 是/是 | CPU | GP 简单基线 | ALT | https://gplearn.readthedocs.io/ |
| ruptures | 1.1.10 | BSD-2 | ≥3.9,<3.14 | 是/是 | CPU | 变点 | PRIMARY | https://github.com/deepcharles/ruptures |
| pyextremes | 2.7.0 | MIT | ≥3.9 | 是/是 | CPU | POT/GPD | PRIMARY | https://georgebv.github.io/pyextremes/ |
| arch | 9.0.0 | NCSA | ≥3.10 | 是/是 | CPU | GARCH/波动 | ALT | https://arch.readthedocs.io/ |
| MAPIE | 1.6.0 | BSD-3 | ≥3.10 | 是/是 | CPU | Conformal | ALT | https://mapie.readthedocs.io/ |
| NGBoost | 0.6.1 | Apache-2.0 | ≥3.10 | 是/是 | CPU | 分布提升 | ALT | https://stanfordmlgroup.github.io/ngboost/ |
| SHAP | 0.54.1 | MIT | ≥3.12 | 是/是 | CPU | 解释 | ALT | https://shap.readthedocs.io/ |
| imodels | 3.0.4 | MIT | ≥3.9 | 是/是 | CPU | 可解释模型 | ALT | https://csinva.io/imodels/ |
| interpret | 0.7.8 | MIT | 未确认 | 是/是 | CPU | EBM | ALT | https://interpret.ml/ |
| NumPyro | 0.22.0 | Apache-2.0 | ≥3.11 | 是/是 | CPU/GPU | 贝叶斯层次 | DEFER | https://num.pyro.ai/ |
| PyMC | 6.4.0 | Apache-2.0? | ≥3.12,<3.15 | 是/是 | CPU/GPU | 贝叶斯 | DEFER | https://www.pymc.io/ |
| statsforecast | 2.1.1 | Apache-2.0 | ≥3.10 | 是/是 | CPU | 统计预测 | DEFER | https://nixtlaverse.nixtla.io/statsforecast/ |
| sktime | 1.3.0 | BSD-3 | ≥3.11,<3.16 | 是/是 | CPU | 时间序列 CV | ALT | https://www.sktime.net/ |
| tsfresh | 0.21.2 | MIT | ≥3.9 | 是/是 | CPU | 特征提取 | DEFER | https://tsfresh.readthedocs.io/ |
| catch22 | 0.2.1 | GPL-3.0 | 未确认 | 是/是 | CPU | 特征 | DEFER（GPL） | https://github.com/chlubba/catch22 |
| numba | 0.68.1 | BSD | ≥3.10 | 是/是 | CPU | 加速 | ALT | https://numba.readthedocs.io/ |
| optuna | 5.1.0 | MIT | ≥3.10 | 是/是 | CPU | 调参 | ALT（嵌套 CV） | https://optuna.readthedocs.io/ |

说明：

- PySR 的 Julia 依赖在首次 import 安装；Windows/Colab 需 T3 实测；warm_start=True 支持续跑。
- EvoGP 是 GPU/CUDA、PyTorch、GPL-3，且无 PyPI 稳定包；只能作为 T3 候选，需源码安装与 CUDA 验证；不默认纳入。
- pysubgroup v2 是重写版，README 明确说明大量代码由 AI 工具生成（设计/评审由人）；虽有 1,900+ 测试，仍必须固定版本、独立测试、与 legacy 分支对照。
- scikit-survival/catch22/EvoGP 为 GPL-3；内部研究可用，但若要分发/产品化需法律评估；优先 permissive 替代。
- XGBoost 3.4.1 要求 Python ≥3.12，与本项目一致；但旧环境/Colab 镜像可能低于 3.12，T3 需锁 Python。

### 5.3 最小工具组合与 T3 安装计划

PRIMARY 最小组合：

    core: polars, duckdb, pyarrow, numpy, scipy, statsmodels, scikit-learn
    gam: pygam
    quantile: quantile-forest
    survival: lifelines
    subgroup: pysubgroup
    gbdt: lightgbm
    evt: pyextremes + scipy
    changepoint: ruptures
    symbolic: pysr
    inference: 自研编排 + statsmodels/scikit-learn

ALTERNATIVE：xgboost, scikit-survival, ngboost, mapie, shap, imodels, interpret, arch, gplearn, numpyro（按需）。

DEFER：EvoGP、PyMC、statsforecast、sktime、tsfresh、catch22、因果森林/DML、Hawkes/点过程、深度模型。

T3 安装草案（T1 不执行）：

    1. 复制现有环境到独立研究环境；不修改旧 .venv/uv.lock。
    2. 新增 research extra/独立 lock，固定上述 PRIMARY 版本；先 Windows CPU 安装测试。
    3. 每个工具跑最小 import + API smoke + 合成数据能力测试；记录 wheel/编译耗时。
    4. PySR 单独验证 Julia 安装/首次 import/Windows 路径；失败则降级为 gplearn 或仅 Colab。
    5. 只有通过能力测试的工具进入 Colab 包；GPL 工具单独标注。

### 5.4 兼容性与许可证风险

| 风险 | 影响 | 缓解 |
|---|---|---|
| PySR Julia 后端在 Windows/Colab 首次安装失败 | 符号回归不可用 | T3 先验证；备选 gplearn；Colab 单独镜像 |
| EvoGP CUDA 编译/驱动不匹配 | GPU 符号回归不可用 | 仅 T3 候选；不默认；失败则 CPU PySR |
| scikit-survival/catch22/EvoGP GPL-3 | 分发/产品化受限 | 研究内部使用；不分发；法律评估；优先 permissive |
| pysubgroup v2 AI 生成代码 | 可信度/维护风险 | 固定 2.0.0；独立测试；与 legacy 对照；不盲信测试数 |
| XGBoost 需要 Python ≥3.12 | 旧 Colab 镜像不兼容 | 锁 Python 3.12；或 LightGBM 主选 |
| LightGBM/XGBoost GPU 非默认 | GPU 加速可能不可用 | CPU 主选；GPU 仅 benchmark 后 |
| 依赖冲突（NumPy 2/Python 3.12/JAX） | 环境不可复现 | 独立 lock；T3 从零环境安装；记录 Hash |
| 数据许可：Binance CC BY-NC-SA 4.0 | 商业使用/分发受限 | 研究用途；不商业化；Stage B 前法律评估/替代数据 |
| Deribit 数据条款未验证 | 未来产品化风险 | T2 查官方条款；不默认可商用 |

### 5.5 Colab 架构与 T3 基准

官方资料可达性：research.google.com/colaboratory/faq、colab.research.google.com、developers.google.com/colab 在当前 Harness 直接 fetch 失败；只能取得搜索快照/第三方说明。因此以下限制/价格均标 VENDOR_SNIPPET / UNVERIFIED，T3 必须在实际账户中复核，不作为承诺：

- 免费/付费 runtime 有时长与空闲断开限制；常见说法 12h 上限、90min 空闲；Pro+ 后台执行另有规则；硬件不保证。
- 100 CU = $9.99、500 CU = $49.99 的公开价格来自搜索快照；实际 CU/h 随负载/实例变化，不能假定 H100/A100/L4 可用或固定费率。
- Drive 挂载/持久化可用于检查点，但 I/O 慢、可能断开；不能把 Drive 当唯一副本。

T3 Colab 设计：

1. 本地优先：数据构建、统计、GAM/QR/生存分析用本地 CPU；只有 GBDT/符号回归/大规模零假设复演在 benchmark 证明 >3x 且成本合理时才用 GPU/Colab。
2. Dev-only 包：dev_research_pack/ 只含 Dev 派生 Parquet/NumPy、特征字典、标签、manifest、配置、lock；校验器拒绝任何 Confirm/Holdout 日期、结果缓存、原始跨分区文件、密钥。
3. 检查点：每 N 个候选/每次 bootstrap 批次写 Parquet/JSONL 到 Drive；记录 run_id、candidate_id、seed、输入 Hash；重启时跳过已完成候选，不重复记账。
4. 断点测试：人为中断 10min 后重启；验证候选不重复、日志不丢、输出 Hash 一致（容差内）。
5. 基准任务：见 5.6；所有结果写 benchmark_results.parquet 与 run_manifest.json。
6. 安全：不上传原始 Confirm/Holdout、不上传密钥、不上传生产卷宗；公共数据也遵守许可；运行后删除临时数据/清空 Drive 临时目录。

### 5.6 T3 基准矩阵

| 任务 | 数据 | 方法 | 本地 CPU/3070Ti | Colab CPU/GPU | 指标 | 通过标准 |
|---|---|---|---|---|---|---|
| B1 特征构建 | 1.2M 行 1m，100 特征 | Polars/DuckDB | 是 | 是 | 时间、峰值 RAM、I/O | 可重复；内存 < 可用 80% |
| B2 分位数森林 | 20K 行×50 特征 | quantile-forest | 是 | 是 | 时间、覆盖率 | 覆盖 ≥0.93；时间可接受 |
| B3 GAM | 20K 行×20 特征 | pyGAM | 是 | 是 | 时间、EDF、校准 | 合成真值恢复；无过拟合 |
| B4 LightGBM | 1M 行×50 特征 | 分位数/二分类 | 是 | 是 | 时间、峰值 RAM、AUC/LL | 与 CPU 结果一致（容差） |
| B5 PySR | 20K 行×10 特征 | 符号回归 | 是（Julia） | 是 | 恢复率、时间 | 合成公式恢复；稳定 |
| B6 EvoGP | 20K 行×10 | GPU GP | 3070Ti 可试 | 是（如可用） | 时间、恢复率 | 仅在可用时；不默认 |
| B7 全流程零假设 | 20K 行×100 候选 | 自研编排 | 是 | 是 | 100 次耗时、FPR | FPR 校准；可断点 |
| B8 重启恢复 | B7 子集 | 检查点 | 是 | 是 | 重复/丢失 | 0 重复、0 丢失 |

结果一致性容差：固定种子/版本；数值差异 <1e-6（浮点）或事前定义的 1e-3；候选集合/日志完全一致；不一致则不得声称可复现。

---

## 6. W5：数据可得性、语义、许可与 T2 修补设计

### 6.1 数据源总表

| 源 | 官方 URL/入口 | 访问状态 | 语义/字段 | 当前覆盖/粒度 | 体积/成本 | 许可/条款 | 当前状态 | 边际价值 |
|---|---|---|---|---|---|---|---|---|
| Binance Spot 1m Klines | https://github.com/binance/binance-public-data ；https://data.binance.vision/ | README 全文经 GitHub API 读取；数据站未直接下载 | OHLCV、quote volume、num_trades、taker_buy_base/quote；open/close time；2025-01-01 起微秒时间戳 | 当前快照 2022-11..2026-10；2,103,760 行；1 处 4,860s 缺口 | 已落盘约 200MB；每月约 2MB parquet/2.2MB zip | 代码 MIT；数据 CC BY-NC-SA 4.0（Vision Dataset Terms v1.0, 2026-08-26） | 已拥有；可用 | 通用行为/分布/时区/路径的底座 |
| Binance aggTrades | 同上 | 未下载 | 聚合成交：price、qty、first/last tradeId、timestamp、isBuyerMaker、isBestMatch | 官方称全 symbol；T0 未取得；估算 48 个月 15-45GB zip / 8-22GB parquet | 高 | 同上；非商业 | 可选/未取得 | 亚分钟 OFI、大单/散户拆分；非阶段 A 全局前提 |
| Deribit BTC Index 1h | https://docs.deribit.com/api-reference/market-data/public-get_funding_rate_history （官方文档直连失败） | T0 数据已拥有；官方文档仅 URL/搜索快照 | available_ts_utc、index_price、prev_index_price、interest_1h/8h；1h 采样 | 2022-11-01..2026-11-01；35,064 行；0 缺口 | 已落盘约 0.9MB | 公开 API；条款未验证 | 已拥有；1h 辅助 | 整点基线/跨尺度；不能替代连续 1m 指数 |
| Deribit 官方交割价 | https://docs.deribit.com/api-reference/market-data/public-get_delivery_prices （直连失败） | T0 数据已拥有；T0 实测 count 上限 100、2,681 行 | delivery_date、delivery_ts_utc、delivery_price；08:00 UTC 官方交割 | 2016-03-18..2026-11-26；2,681 行；目标期日度连续为文档报告 | 已落盘 26KB | 公开 API；条款未验证 | 已拥有；核心 | 类别 3 的主结局 |
| Deribit 1m 指数样本 | T0 历史成交重建样本（history.deribit.com） | 已拥有 4 周期样本；官方连续 1m 全跨度未取得 | 1m OHLC/index_price/trade_count/max_gap_s；88 处无成交间隔 | 2024-03-01..2024-03-05；5,657 行；4 周期 | 已落盘 160KB | 公开 API；条款未验证 | 仅 PoC；类别 4 SUSPENDED | 验证代理偏差；不能做全跨度盘中触界 |
| Deribit 成交内 index_price | https://docs.deribit.com/api-reference/market-data/public-get_last_trades_by_instrument_and_time （直连失败）；第三方验证文档 S60 | 未下载；第三方文档经 GitHub API 读取 | 每笔成交附 index_price（成交时指数）；trade_seq/timestamp/amount | BTC-PERPETUAL 全历史；逐笔 | T0 4 天 1m 样本解码约 249MB（1m 样本口径；原始逐笔另计）；全 Dev 845 天按 62MB/天粗估约 52GB 解码（1m 样本口径；逐笔原始更大） | 公开 API；条款未验证 | 仅代理候选；不称官方连续指数 | 可做 4 天代理验证；全量不可行 |
| Deribit 07:30-08:00 TWAP | 官方交割规范/历史指数 | 已拥有 48 个月初窗口 | 1m index_open/high/low/price、trade_count、max_gap_s | 2022-11..2026-10；1,436 行；49 个窗口间隔 | 已落盘 48KB | 公开 API；条款未验证 | 已拥有；部分信息 | 结算前路径/TWAP 残差；不能未来回填 |
| Binance Futures/永续/期权/其他交易所 | 各自官方 | 未取得 | funding/mark/premium、期权 IV/Greeks、跨所现货 | 未覆盖 | 高/付费 | 各自条款 | DEFER | 跨市场/期权错价是阶段 B 议题，不是阶段 A 全局前提 |
| Google Colab | https://research.google.com/colaboratory/faq.html （直连失败） | 仅搜索快照/第三方说明 | 运行时、GPU、RAM、Drive、后台执行 | 未实测 | 未授权 | Google 条款；未验证 | T3 才实测 | 扩大计算的候选环境，不是数据源 |

### 6.2 关键语义结论

1. Binance 1m Klines 是聚合 OHLCV + 聚合 Taker，不是逐笔；taker_buy_base_asset_volume 是主动买量，主动卖量 = volume − taker_buy。可在 1m 及以上做无量纲 TFI；不能还原成交次序、大单/散户、毫秒冲击。官方 README 明确时间戳自 2025-01-01 起为微秒，T0 代码已兼容；每月文件有 .CHECKSUM。
2. Deribit 1h index 是 1h 采样，不是连续指数；可用于整点基线和跨尺度，但不能用于盘中 1m 触界/驻留。1h bar 的 available_ts 是否在 08:00 决策时可得，官方文档直连失败，T2 必须核验发布时间/延迟；未核验前，08:00 锚点只能用“官方 1h index（若 causal）或 08:00 现货 close 代理”，并显式标 proxy。
3. Deribit 官方交割价是 08:00 UTC 的官方结算值，由 07:30-08:00 约 30 分钟 TWAP 生成（官方/支持页搜索快照；未读全文）。交割价与期末指数必须分开；不能用期末现货替代官方交割。
4. Deribit 成交内 index_price 是成交触发采样：有成交才有样本；无成交分钟缺失；极值可能被漏采；它不是连续官方指数。第三方验证文档明确 index_price 每笔成交“at time of fetch”；T0 4 天样本 88 处无成交间隔支持这一点。用它重建 1m 指数只能称“成交触发代理”，必须与既有 4 天官方 1m 样本做偏差验证。
5. 全跨度 1m 指数重建的成本不可行：T0 4 天 1m 样本解码 248.9MB；按 62MB/天粗估 845 天约 52GB 解码（1m 样本口径；逐笔原始更大），远超旧账剩余 604MB；且逐笔下载/限速/存储更大。类别 4 继续 SUSPENDED；T2 最多做 4 天代理验证，不做全量重建。
6. Binance 数据许可不是 MIT 全覆盖：代码仓库 MIT，但 Datasets 受 Vision Dataset Terms v1.0（2026-08-26）约束，数据为 CC BY-NC-SA 4.0；商业使用需单独书面许可；衍生作品需 attribution + 相同许可。研究阶段可用；Stage B/生产前必须法律评估或换授权数据。
7. Deribit 数据条款未验证：官方文档/支持页直连失败；T2 必须查 API 条款、再分发/商用限制；不得默认可商用。

### 6.3 T2 数据试探方案（未授权、未执行）

预算原则：旧账剩余 604,058,782 B 只是旧账差额，不是本轮或 T2 授权；T2 必须由用户另批字节上限；未批为 0。先小样本，后决定是否扩容；任何超预算停止，不静默扩容。

| 探针 | 源/窗口 | 预期规模 | 字节上界（建议） | 停止条件 | 验证指标 | 依赖 |
|---|---|---|---|---|---|---|
| D1 1m 指数代理验证 | Deribit BTC-PERPETUAL 逐笔，2024-03-01..05（与既有 4 天官方 1m 样本重叠） | 4 天；约 5,657 个 1m bar；逐笔请求按 trade_seq 分页 | 解码 ≤300MB；wire ≤30MB；请求 ≤150 | 超任一上限立即停；限速 10028 退避 ≤5 次 | 1m 重建覆盖率、无成交空档、极值捕获、与官方样本的基差/触界差异、时间戳语义 | 用户批 T2；隔离环境 |
| D2 1h 指数锚点可得性 | Deribit 1h index，选 30 个 Dev 日；官方 API/文档 | 30×24=720 行；极小 | 解码 ≤5MB | 超限停 | 08:00 bar 的 available_ts 与决策时关系、发布延迟、是否可用作锚点 | 用户批 T2；官方条款 |
| D3 Binance aggTrades 小样本 | 后零费率 1 周（如 2024-01-01..07） | 7 个日度 zip；约 2-5M 逐笔 | wire ≤250MB；解码 ≤1GB | 超限停；不重试下载超 2 次 | 与 1m volume/taker_buy 守恒、TFI 一致性、亚分钟 OFI 可行性 | 用户批 T2；可选 |
| D4 交割/TWAP 语义 | 既有 48 个月初 TWAP + 交割价 | 无新下载 | 0 | 不适用 | TWAP 残差、部分窗口、交割 vs 期末差异 | 无 |
| D5 新独立盲测 | 2026-11-14 之后的新数据 | 未取得 | 0（T2 不授权） | 不适用 | 未来 V 独立裁决 | V 单独授权 |

T2 数据快照：新数据不得覆盖旧 data_vault；新快照放 data_vault/derived/dev_v2/（或等价新目录），附 manifest_v2（源 Hash、派生 Hash、行数、时间边界、字段、缺失、许可）；与旧 Confirm/Holdout 重叠的新数据不能自动划入 Dev，需 V 资格审查。

### 6.4 T2 标签修补设计（模块/函数/数学/夹具）

原则：新增模块与测试；旧源码不覆盖；新模块通过测试后再考虑薄适配。以下为设计，不是本轮实现。

| 项 | 模块/函数（建议） | 输入/输出 | 数学/规则 | 合成夹具 | 验收 |
|---|---|---|---|---|---|
| F-03 08:00 锚点 | src/factor_lab/prep/anchor.py::build_anchor | spot 1m、index 1h、delivery；输出 anchor_row(decision_ts, S0, source, is_proxy, available_ts, quality) | 决策时 08:00；仅用 available_ts ≤ 08:00；官方 index 若 causal 则 primary；否则 08:00 现货 close proxy；08:01 仅敏感性；不可得 UNKNOWN | 08:00 边界、08:01 偏移、index 缺失、发布延迟、DST | 锚点时间/来源/代理标记 100% 可追溯；08:01 不进入 primary |
| F-04 close/high-low/区间 | prep/labels.py::first_passage / first_reentry / any_reentry / residence / recurrence | 1m OHLC、边界、side、start/end；输出 close/wick/interval 三套标签 + UNKNOWN | close: close 越界；wick: high/low 越界；interval: [low,high] 交边界；同分钟双向/顺序不可辨识 -> UNKNOWN；缺失 -> UNKNOWN；结算/期末分开 | 同分钟双向穿越、插针后收回、缺失、再越界、交割≠期末 | 三套标签可并列；UNKNOWN 不记安全；状态互斥穷尽 |
| F-05 基线 | prep/baseline.py::M0_ORIG / M0_STATE / M0_NONLINEAR | 特征表；输出固定特征集与信息集断言 | 原 M0 不覆盖；M0_STATE 加 is_weekend_bar、is_weekend_cycle、dst_session、is_post_zero_fee、hour_sin/cos、rv_ratio；M0_NONLINEAR 加平滑/交互 | 周末两种定义、DST、制度切换、同信息集 | 同折/同评分/同信息集；周末定义不混用 |
| R6 动态风险集 | prep/state.py::classify_state | 1m 路径、边界、lm_idx、debounce；输出 S0/S1/S2/S3a/S3b/UNKNOWN | S0 未触；S1 近 Δt 内首次触界；S2 持续在外；S3a 已回归；S3b 再越界；缺失 UNKNOWN；debounce 参数化 | 新触、持续、回归、再触、缺失、同分钟双向 | 互斥穷尽；复发从本次起算；缺失不记安全 |
| 结算部分 TWAP | prep/twap.py::partial_twap | 1m index/spot、决策 t、07:30 起点；输出 TWAP_t、theta、coverage、UNKNOWN | 只用 ≤t 的已公布采样；theta=(t-07:30)/30；缺失/不足 -> UNKNOWN；禁止未来结算信息 | 07:30 边界、部分窗口、缺失、08:00 | 无未来信息；覆盖/theta 可追溯 |
| 支撑/分母 | prep/support.py::support_table | 结果行/风险集；输出 N_partition/N_post_warmup/N_task/N_events/N_clusters/coverage | 每行强制分母；零事件精确上界；EPV 警戒线 | 零事件、少簇、缺口周期 | 每个结果可追溯分母；844/845/850/851 不混 |
| Taker 守恒/语义 | prep/flow.py::assert_taker_conservation | 1m volume/taker_buy；输出守恒误差、零费率标记 | Buy+Sell=Total；误差 <1e-9；主动买占比；制度分段 | 破坏守恒、零费率边界 | 守恒不合格拒绝；制度标记 |
| DST/因果时点 | prep/time.py::assert_causal_utc | 时间戳/开盘时间；输出 offset、session、DST 标记 | available_ts = open_time+60s；min offset≥60s；IANA 本地时段；DST 转换 | DST 春/秋、微秒/毫秒、未来时间戳 | 无前视；DST 正确 |
| 跨分区未来窗口 | prep/purge.py::purge_cross_boundary | 标签/分区边界；输出截断/UNKNOWN | 标签窗口跨 Dev 末尾则 purge；不得用 Confirm/Holdout | 边界前 1m/1h/24h | 无跨分区标签泄漏 |

T2 测试文件建议：tests/test_prep_anchor.py、test_prep_labels.py、test_prep_state.py、test_prep_baseline.py、test_prep_support.py、test_prep_twap.py、test_prep_flow.py、test_prep_time.py、test_prep_purge.py。全部合成夹具；不读真实封存结果。

### 6.5 T2 依赖、权限与最小改动

T2 顺序：

1. 用户批准 T2 范围、数据字节上限、隔离方案；R1 负例测试通过。
2. 新增 prep 模块与测试（不改旧源码）；合成测试全绿。
3. D1/D2 数据小样本（如批准）；生成 dev_v2 派生包与 manifest；不含 Confirm/Holdout。
4. 用 Dev 小切片做标签/基线/守恒/因果时点验证；不进行全量候选搜索。
5. 生成 T2 回执、差异证据、未决项；停在 T2_REVIEW_REQUIRED。

需要用户批准：T2 数据字节上限（未填=0）、是否允许 D1/D2/D3、隔离方案、是否允许新增 prep 模块/测试（不覆盖旧源码）。不允许：改旧源码/冻结清单/账本、读封存结果、下载超预算、安装未批准工具、云。

---

## 7. W6：正式研究空间初稿与计算规划

### 7.1 正式研究矩阵草案

| ID | 研究族 | 数据/跨度 | 观察时钟 | 特征族（候选） | 目标/风险集 | 方法竞争 | 基准 | 计算热点 | 支持度待测 | 反证 | 优先级 | 状态 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F1 | 分布/尾部 | 现货 1m/1h，Dev 845 周期 | 1h/4h/24h、事件 | 多尺度收益、RV、session、weekend、TFI | 条件分位数、尾率、ES、ξ | M01-M04、M09 | 经验分层 | 1h 20K×100 特征；QRF/EVT | 尾事件数、阈值稳定性 | 阈值/块长/分区敏感性；零模型 | P0 | READY |
| F2 | 时区/日历 | 现货 1m/1h | 本地时段 + 08:00 | DST session、weekend 两定义、hour、结算临近 | 时段比率、尾率、交互 | M04、M12、M13 | 经验分层 | 24×286/845 | 每时段簇数 | 定义多规格；placebo 时段 | P0 | READY_AFTER_F05 |
| F3 | 冲击/行为 | 现货 1m/1h | 事件时钟 | shock z、volume、TFI、drawdown、path | 多 horizon 响应、反转率、持续时间 | M08、M06、M04 | 固定窗口均值 | 事件数×horizon | 重叠事件、少事件 | placebo shock；预趋势；块长 | P0 | READY_WITH_CAVEAT |
| F4 | 回归/延续 | 现货 1m/1h | 1h/4h/24h、滚动 | 多尺度收益、RV、path、session | 条件收益分布、方向概率、适用域 | M02-M04、M08 | M01/M0 | 20K×100×候选 | 非平稳、外推 | 时间外/域内稳定性；负对照 | P0 | READY |
| F5 | 路径/条件风险 | 现货+交割+1h 指数 | 固定 A / Landmark B / 滚动 C | z_dist、tau、sigma、d/u、path、state | 首次触界/回归、驻留、CIF、交割安全 | M06、M07、M04 | KM/逻辑/M0 | 事件×状态×k×tau | 少事件、竞争风险 | 锚点/标签/状态敏感性；竞争校准 | P0 | READY_AFTER_REPAIR |
| F6 | 主动流 | 现货 1m | 1h/4h | TFI、volume z、vp_div、制度 | 方向/ΔLL/ΔBrier、尾率 | M04、M12、M13 | M0_state | 20K×50 | 后零费率簇数 | 制度分段；负对照；1m 聚合限制 | P1 | READY_WITH_REGIME_CAVEAT |
| F7 | 状态/跨尺度 | 现货/1h 指数 | 1h/4h/24h | 多尺度 RV、变点、HMM 滤波、session | 变点、状态概率、跨尺度关系 | M10、M11、M04 | 滚动分层 | 35K×20 | 状态数/变点数 | 变点惩罚/最小段长；在线滤波 | P1 | READY_WITH_CAVEAT |
| F8 | 未知发现 | 全 Dev | 多时钟 | 广泛特征、交互、符号 | 子群、表达式、交互、反例 | M12、M13、M14、M16 | M01/M0_state | 搜索 1e3-1e5 候选 | 搜索自由度、稳定性 | 全流程零假设；稳定性；外推 | P0 | READY_WITH_SEARCH_BUDGET |
| F9 | 交割/TWAP | 交割/TWAP/1m 样本 | 08:00/部分 TWAP | 边界、tau、TWAP_t、残差 | 交割安全、首次触界、TWAP 残差 | M04、M06、M07 | 经验/逻辑 | 小样本 | TWAP 覆盖、类别 4 | 代理偏差；部分信息零模型 | P1 | PARTIAL/SUSPENDED |
| F10 | 稳健性/负面 | 全 Dev | 多规格 | 规格曲线、分区、窗口、阈值 | 估计分布、稳定性、反例 | M15、M16、multiverse | 主规格 | 组合爆炸 | 规格数 | 规格曲线；负对照；选择频率 | P0 | READY |

### 7.2 计算规模数量级（假设，不是实测）

设：Dev 1m 行 N1≈1.24M；1h 行 N2≈20K；特征 F=50–200；候选 C=1e3–1e5；bootstrap B=1e3–5e3；horizon H=5–10；零假设复演 R=500–2,000。

- 特征构建：N1×F ≈ 6e7–2.5e8 单元；Polars/DuckDB 本地秒-分钟级。
- 1h 模型：N2×F×C ≈ 1e9–4e11 单元；CPU 分钟-小时；QRF/GAM/GBDT 主瓶颈。
- 全流程零假设：R×C×N2 ≈ 1e10–2e13；CPU 小时-天；需批处理/检查点/并行。
- 1m 聚合/事件：N1×事件窗口 ≈ 1e8–1e9；内存 4–16GB；Polars 流式。
- 存储：派生特征/标签 5–50GB；中间结果 10–100GB；Colab 包只带 Dev 子集，建议 <5GB。
- GPU：只有 GBDT/符号回归/大规模零假设在 T3 证明 >3x 且成本合理时使用；不强制 GPU；CPU 仍是主力。

这些是规划假设；T3 benchmark 后更新，T4 冻结最终预算。

### 7.3 T4 前必须回答

- 哪些研究族在 Dev 上支持度足够（事件/簇/尾超越）？哪些只能探索/挂起？
- M0_state/M0_nonlinear 是否改变 P4–P6 的结论方向？不能本轮用结果改阈值。
- 全流程零假设的计算预算与并行方案；Colab/本地分工。
- 类别 4 是否值得为 4 天代理验证投入 T2 预算；全量重建是否永远不做。
- 新独立盲测/历史二次评估的资格与预算（V 另批）。
- 正式研究 F 的搜索深度、停止规则、成果归档 schema。

---

## 8. T0 风险映射与 T1 处置

| ID | T0 风险 | T1 处置 | 状态 |
|---|---|---|---|
| F-01 | 隔离仅应用层 | 设计 R1 Dev-only 包/独立身份/只读挂载/负例测试；T2 前半段实装 | DESIGNED，未实装 |
| F-02 | CWD 不是研究根 | 已切换 CWD；复制任务书；Hash 记录 | RESOLVED |
| F-03 | 08:01 锚点 | 设计 prep/anchor.py；官方 index causal 优先，否则 08:00 现货 proxy；08:01 仅敏感性 | DESIGNED，T2 |
| F-04 | close-only | 设计 close/wick/interval 三套标签 + UNKNOWN；合成夹具 | DESIGNED，T2 |
| F-05 | M0 缺 weekend/session | 设计 M0_orig/M0_state/M0_nonlinear；周末两定义 | DESIGNED，T2 |
| F-06 | A3 预检非强制 | 设计 preflight_artifact 强制门控 + Hash 绑定 | DESIGNED，T2/T3 |
| F-07 | Holdout 门控信任可编辑 JSON | 设计 confirm_result_sha256 + 签名清单 | DESIGNED，T2/T3 |
| F-08 | code hash 只覆盖 5 文件 | 设计完整源码/环境/数据 manifest | DESIGNED，T2/T3 |
| F-09 | 校准与实际统计量不匹配 | W3 全节：estimand/H0/DGP/校准网格 | DESIGNED，T3 执行 |
| F-10 | 844/845/850/851 口径 | W3.4 逐级分母表 | DESIGNED，T2 实装 |
| F-11 | knowledge_asof 单一日 | W3.8 分字段 schema | DESIGNED，T2/T4 |
| F-12 | 负面结果写成已证冗余 | 标签改为 PILOT_BELOW_SESOI；全流程零假设 | DESIGNED |
| F-13 | 24h 未披露 | 标 NOT_DISCLOSED；V 指定验证者处理 | OPEN |
| F-14 | 周末后验/定义多义 | 两定义 + POST_HOC_EXPOSED | DESIGNED |
| F-15 | env-check raw_readonly_clean | T2/T3 报告字段修正；不阻塞 | DEFER_FIX |
| F-16 | readiness JSON null | T2/T3 机器清单修正 | DEFER_FIX |
| F-17 | a2-explore extras 漂移 | W4 工具表以实际锁为准 | DESIGNED |
| F-18 | 旧文档过强表述 | 本报告保留旧文，另记准备层状态 | RESOLVED_IN_REPORT |

---

## 9. 证据质量、阅读范围与可达性

### 9.1 证据等级

| 等级 | 含义 | 本轮使用 |
|---|---|---|
| E1 全文/完整文档 | 读取了论文全文或官方文档全文 | Binance README/Terms（GitHub API 全文）；pysubgroup/PySR/quantile-forest/pyGAM/pyextremes README（GitHub API 全文）；部分 ReadTheDocs 页面 |
| E2 摘要/方法节 | 读取摘要、方法、结果或官方 API 页面 | arXiv 摘要；Crossref 元数据；statsmodels/lifelines/LightGBM/quantile-forest 文档页 |
| E3 元数据 | 仅标题/作者/年份/DOI/版本/许可证 | 多数经典论文；PyPI/GitHub 元数据 |
| E4 搜索快照 | 仅搜索摘要/第三方说明，未读原文 | Deribit 支持页/索引构成/TWAP；Colab 限制/价格；部分官方文档直连失败 |
| E5 未取得 | 无法访问或未检索 | Deribit 官方文档全文；Google Colab 官方文档全文；部分付费论文全文 |

### 9.2 可达性与限制

- Crossref API、arXiv API、PyPI JSON、GitHub API、JMLR、ReadTheDocs、PyPI 项目页可访问。
- docs.deribit.com、support.deribit.com、insights.deribit.com、research.google.com、colab.research.google.com、developers.google.com、github.com 网页、raw.githubusercontent.com 在当前 Harness 直接 fetch 失败；GitHub API 可访问，故用 API 读取 README/terms/文件内容。
- 因此 Deribit/Colab 的关键语义不能声称“已读官方全文”；本报告用 T0 实测、GitHub 第三方验证文档、搜索快照三角校验，并明确标 E4/E5。
- 对付费论文，未读全文的只用于“方法存在/标准定义”，不用于“实现已验证/效果已复现”。T3 必须用代码/合成实验验证实现。

### 9.3 不编造声明

- 不编造 DOI、版本、许可证、API 参数、下载覆盖、CU 费率、论文结果。
- 不把搜索摘要当全文证据；不把论文证明的性质直接迁移到 BTC；不把“工具存在”当“能力已验证”。
- 所有版本/许可证为 2026-11-29 访问值；T3 安装时必须重新锁定。

---

## 10. 交付物、变更清单与停止状态

### 10.1 本轮交付

| 文件 | 用途 | 状态 |
|---|---|---|
| outputs/preparation/T1_SCIENTIFIC_METHODS_AND_TOOLCHAIN.md | T1 主报告（本文件） | 已生成；Hash 见 T1_DELIVERY_MANIFEST.json |
| outputs/preparation/T1_EVIDENCE_AND_PLAN.json | 来源证据、方法/研究族决策、待实测、风险映射、预算/权限 | 已生成；Hash 见 T1_DELIVERY_MANIFEST.json |
| outputs/preparation/T1_REVIEW_SINGLE_FILE.md | 外部 G1 自包含复核包 | 已生成；Hash 见 T1_DELIVERY_MANIFEST.json |
| outputs/preparation/T1_DELIVERY_MANIFEST.json | 文件 Hash、变更清单、旧资产不变校验 | 已生成 |

### 10.2 变更清单

- 新增 docs/preparation/01_正式研究准备总任务书.md（复制，Hash 7DB52A...）。
- 新增 docs/preparation/02_分阶段任务书与验收Prompt.md（复制，Hash 369E6F...）。
- 新增 docs/preparation/T1_科学方法论深度调查与研究工具选型_任务书.md（复制，Hash AFCF9E...）。
- 新增 outputs/preparation/T1_SCIENTIFIC_METHODS_AND_TOOLCHAIN.md、T1_EVIDENCE_AND_PLAN.json、T1_REVIEW_SINGLE_FILE.md、T1_DELIVERY_MANIFEST.json。
- 未修改 src/、configs/、manifests/、data_vault/、logs/、旧 outputs/ 文件；未改 T0 三文件。
- 未下载历史行情；未安装依赖；未调用云；未读封存结果。

### 10.3 停止状态

**T1_REVIEW_REQUIRED**。不自动进入 T2；等待 G1 独立验收。若 G1 认为核心文献/推断不足，按 PASS_WITH_REVISIONS/BLOCKED 退回最小补证；执行方不自评通过。

---

## 11. G1 复核重点（执行方建议）

1. 方法是否真正问题驱动：每个研究族是否有简单参照 + 适配方法 + 失败方式 + T3 验证，而非算法百科。
2. W3 是否真正修复 F-09：是否明确 estimand/H0/统计量/DGP/依赖/决策，而不是继续用 bootstrap 尾部 p 值。
3. 基线是否公平：M0/M0_state/M0_nonlinear 是否同信息集/同折/同评分；周末是否标后验。
4. 数据语义是否诚实：Deribit 1m 指数是否仍 SUSPENDED；成交 index_price 是否只称代理；Binance 许可是否标 CC BY-NC-SA 4.0。
5. 工具是否可实装：版本/许可证/Python/Windows/Colab 是否区分已验证/待验证；GPL/PySR/EvoGP 风险是否标出。
6. 研究空间是否开放：是否覆盖分布/尾部/时区/冲击/路径/流/状态/未知/交割/稳健性；是否因旧 M0 负面结果压缩探索。
7. 权限是否严格：是否 0 下载/0 安装/0 云/0 封存读取/0 旧源码修改；CWD/任务书/Hash 是否真实。
8. 是否有过度工程：是否只提必要工具与最小隔离，不建庞大平台。
9. 是否可执行：T2/T3 是否有依赖、权限、预算、停止条件、负例测试、通过标准。
10. 是否停在 T1：是否没有偷跑 T2/T3，没有宣告正式研究完成。

---

## 附录 A：来源证据表（S01–S35）

说明：E1–E5 见 9.1；“对应主张”是该方法在本报告中的用途，不是论文全部结论。

| ID | 来源 | DOI/精确 URL | 阅读范围 | 对应主张/用途 |
|---|---|---|---|---|
| S01 | Koenker & Bassett (1978), Regression Quantiles, Econometrica | 10.2307/1913643 | E3 元数据 | 线性分位数回归基础 |
| S02 | Meinshausen (2006), Quantile Regression Forests, JMLR | https://www.jmlr.org/papers/v7/meinshausen06a.html | E3 元数据 + 方法常识 | 分位数森林基础 |
| S03 | Athey, Tibshirani & Wager (2019), Generalized Random Forests, Ann. Statist. | 10.1214/18-AOS1709 | E3 元数据 | 非线性异质性与 GRF 备选 |
| S04 | Rigby & Stasinopoulos (2005), GAMLSS, JRSS C | 10.1111/j.1467-9876.2005.00510.x | E3 元数据 | 分布参数建模 |
| S05 | Wood (2017), Generalized Additive Models | 10.1201/9781315370279 | E3 元数据 | GAM 理论与实现 |
| S06 | van Houwelingen (2006/2007), Dynamic Prediction by Landmarking, Scand. J. Statist. | 10.1111/j.1467-9469.2006.00529.x | E3 元数据 | Landmark 动态预测 |
| S07 | Putter, Fiocco & Geskus (2006/2007), Competing risks and multi-state models, Stat. Med. | 10.1002/sim.2712 | E3 元数据 | 竞争风险/多状态 |
| S08 | Fine & Gray (1999), Subdistribution hazards, JASA | 10.1080/01621459.1999.10474144 | E3 元数据 | CIF/Fine-Gray |
| S09 | Andersen & Gill (1982), Cox model for counting processes, Ann. Statist. | 10.1214/aos/1176345976 | E3 元数据 | 计数过程/复发事件 |
| S10 | Jordà (2005), Local Projections, AER | 10.1257/0002828053828518 | E3 元数据 | 多 horizon 响应 |
| S11 | Montiel Olea & Plagborg-Møller (2021), LP inference, Econometrica | 10.3982/ECTA18756 | E3 元数据 | LP 推断/HAC |
| S12 | Sun & Abraham (2021), Event studies with heterogeneity, J. Econometrics | 10.1016/j.jeconom.2020.09.006 | E3 元数据 | 事件研究异质性 |
| S13 | Callaway & Sant'Anna (2021), DiD with multiple periods, J. Econometrics | 10.1016/j.jeconom.2020.12.001 | E3 元数据 | 多期/异质处理 |
| S14 | Pickands (1975), Extreme order statistics, Ann. Statist. | 10.1214/aos/1176343003 | E3 元数据 | POT/GPD 基础 |
| S15 | Davison & Smith (1990), Exceedances over thresholds, JRSS B | 10.1111/j.2517-6161.1990.tb01796.x | E3 元数据 | 阈值超越模型 |
| S16 | McNeil & Frey (2000), Tail risk for heteroscedastic series, J. Empirical Finance | 10.1016/S0927-5398(00)00012-8 | E3 元数据 | 条件 EVT/ES |
| S17 | Chavez-Demoulin & Davison (2004/2005), GAM of sample extremes, JRSS C | 10.1111/j.1467-9876.2005.00479.x | E3 元数据 | 条件尾参数模型 |
| S18 | Coles (2001), An Introduction to Statistical Modeling of Extreme Values | 10.1007/978-1-4471-3675-0 | E3 元数据 | EVT 教科书 |
| S19 | Bai & Perron (1998), Multiple structural changes, Econometrica | 10.2307/2998540 | E3 元数据 | 多变点 |
| S20 | Killick, Fearnhead & Eckley (2012), PELT, JASA | 10.1080/01621459.2012.737745 | E3 元数据 | PELT |
| S21 | Hamilton (1989), Markov switching, Econometrica | 10.2307/1912559 | E3 元数据 | 状态转换 |
| S22 | Atzmueller (2015), Subgroup discovery, WIREs DMKD | 10.1002/widm.1144 | E3 元数据 | 子群发现 |
| S23 | Friedman (2001), Gradient boosting, Ann. Statist. | 10.1214/aos/1013203451 | E3 元数据 | GBDT |
| S24 | Chen & Guestrin (2016), XGBoost, KDD | 10.1145/2939672.2939785 | E3 元数据 | GBDT 实现 |
| S25 | Wager & Athey (2018), Causal forests, JASA | 10.1080/01621459.2017.1319839 | E3 元数据 | 异质性/因果备选 |
| S26 | Chernozhukov et al. (2018), Double/debiased ML, Econometrics J. | 10.1111/ectj.12097 | E3 元数据 | 正交化/因果备选 |
| S27 | Schmidt & Lipson (2009), Distilling natural laws, Science | 10.1126/science.1165893 | E3 元数据 | 符号回归 |
| S28 | Udrescu & Tegmark (2020), AI Feynman, Science Advances | 10.1126/sciadv.aay2631 | E3 元数据 | 符号回归/物理启发 |
| S29 | Cranmer (2023), PySR and SymbolicRegression.jl | arXiv:2305.01582 | E2 摘要 | PySR 架构/能力 |
| S30 | La Cava et al. (2021), Contemporary symbolic regression | arXiv:2107.14351 | E2 摘要 | 符号回归基准 |
| S31 | Wu et al. (2025), EvoGP GPU GP | arXiv:2501.17168 | E2 摘要 + GitHub README | GPU 符号回归候选 |
| S32 | Politis & Romano (1994), Stationary bootstrap, JASA | 10.1080/01621459.1994.10476870 | E3 元数据 | 块/平稳 bootstrap |
| S33 | Romano & Wolf (2005), Stepdown multiple testing, JASA | 10.1198/016214504000000539 | E3 元数据 | 多重检验 |
| S34 | Holm (1979), Sequentially rejective test, Scand. J. Statist. | https://www.jstor.org/stable/4615733 | E3 元数据 | Holm |
| S35 | Benjamini & Yekutieli (2001), FDR under dependency, Ann. Statist. | 10.1214/aos/1013699998 | E3 元数据 | BY/FDR |

| S36 | White (1980), HAC covariance, Econometrica | 10.2307/1912934 | E3 元数据 | 稳健协方差 |
| S37 | Hansen (2005), Superior predictive ability, JBES | 10.1198/073500105000000063 | E3 元数据 | 数据窥探/多重比较 |
| S38 | Romano & Wolf (2005), Stepwise data snooping, Econometrica | 10.1111/j.1468-0262.2005.00615.x | E3 元数据 | 逐步多重检验 |
| S39 | Gneiting & Raftery (2007), Proper scoring rules, JASA | 10.1198/016214506000001437 | E3 元数据 | LogLoss/Brier/CRPS |
| S40 | Gneiting, Balabdaoui & Raftery (2007), Calibration and sharpness, JRSS B | 10.1111/j.1467-9868.2007.00587.x | E3 元数据 | 校准/锐度 |
| S41 | Vovk et al. (2005), Algorithmic Learning in a Random World | 10.1007/b106715 | E3 元数据 | Conformal 基础 |
| S42 | Angelopoulos & Bates (2021), Gentle introduction to conformal | arXiv:2107.07511 | E2 摘要 | Conformal 设计 |
| S43 | Lee et al. (2016), Exact post-selection inference, Ann. Statist. | 10.1214/15-AOS1371 | E3 元数据 | 选择后推断 |
| S44 | Fithian (2014), Optimal inference after model selection | arXiv:1410.2597 | E2 摘要 | 选择性推断 |
| S45 | Simonsohn, Simmons & Nelson (2020), Specification curve, Nat. Hum. Behav. | 10.1038/s41562-020-0912-z | E3 元数据 | 规格曲线 |
| S46 | Steegen et al. (2016), Multiverse analysis, Perspect. Psychol. Sci. | 10.1177/1745691616658637 | E3 元数据 | 多宇宙 |
| S47 | Nosek et al. (2018), Preregistration revolution, PNAS | 10.1073/pnas.1708274114 | E3 元数据 | 预注册 |
| S48 | Bergmeir & Benítez (2012), CV for time series, Information Sciences | 10.1016/j.ins.2011.12.028 | E3 元数据 | 时间序列 CV |
| S49 | Harvey, Liu & Zhu (2016), Cross-section of expected returns, RFS | 10.1093/rfs/hhv059 | E3 元数据 | 金融多重检验 |
| S50 | Bailey & López de Prado (2014), Deflated Sharpe Ratio, JPM | 10.3905/jpm.2014.40.5.094 | E3 元数据 | 选择偏差/过拟合 |
| S51 | Cameron, Gelbach & Miller (2008), Cluster bootstrap, REStat | 10.1162/rest.90.3.414 | E3 元数据 | 簇 bootstrap |
| S52 | Newey & West (1987), HAC covariance, Econometrica | 10.2307/1913610 | E3 元数据 | HAC |
| S53 | Lakens (2017), Equivalence Tests, SPPS | 10.1177/1948550617697177 | E3 元数据 | TOST/SESOI |
| S54 | Schuirmann (1987), TOST vs power, J. Pharmacokinet. Biopharm. | 10.1007/BF01068419 | E3 元数据 | TOST 原始 |
| S55 | López de Prado (2018), Advances in Financial Machine Learning | ISBN 978-1-119-48208-6；Wiley 页面 403 | E4 元数据 | Purged CV/embargo/多重检验 |
| S56 | Binance Public Data README | https://github.com/binance/binance-public-data/blob/master/README.md；API commit e01e34a0 | E1 全文（GitHub API） | 字段/时间戳/CHECKSUM/月日文件 |
| S57 | Binance Vision Dataset Terms v1.0 (2026-08-26) | https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md | E1 全文（GitHub API） | CC BY-NC-SA 4.0/非商业/衍生 |
| S58 | Deribit API docs: delivery/trades/chart/index | https://docs.deribit.com/api-reference/market-data/public-get_delivery_prices 等 | E5 直连失败；URL/搜索快照 | 端点存在/参数方向；T0 实测补充 |
| S59 | Deribit support: Prices of Virtual Assets / index composition | https://support.deribit.com/hc/en-us/articles/25954416110877-Prices-of-Virtual-Assets | E4 搜索快照 | 指数成分/中间价；TWAP 30min |
| S60 | Deribit historical API verified notes (third-party) | https://github.com/RiveChen/deribit-historical-data/blob/main/docs/api-reference.md | E1 全文（GitHub API） | trade/index_price/trade_seq/count 语义；非官方 |
| S61 | Google Colab FAQ / pricing | https://research.google.com/colaboratory/faq.html；https://colab.research.google.com/ | E5 直连失败；E4 搜索快照 | runtime/GPU/Drive/CU 价格；T3 复核 |
| S62 | statsmodels QuantReg docs | https://www.statsmodels.org/stable/generated/statsmodels.regression.quantile_regression.QuantReg.html | E2 文档页 | 分位数回归 API/版本 |
| S63 | lifelines CoxPHFitter docs | https://lifelines.readthedocs.io/en/latest/fitters/regression/CoxPHFitter.html | E2 文档页 | Cox/生存 API/版本 |
| S64 | pysubgroup README/docs | https://github.com/flemmerich/pysubgroup；https://pysubgroup.readthedocs.io/ | E1 README + E2 docs | 子群/EMM/算法/AI 生成说明 |
| S65 | LightGBM Parameters docs | https://lightgbm.readthedocs.io/en/latest/Parameters.html | E2 文档页 | quantile/alpha/device_type |
| S66 | pyextremes docs | https://georgebv.github.io/pyextremes/ | E2 文档页 | POT/阈值/GPD |
| S67 | quantile-forest docs | https://zillow.github.io/quantile-forest/ | E2 文档页 | QRF API/Meinshausen |
| S68 | pyGAM docs/README | https://pygam.readthedocs.io/；https://github.com/dswah/pyGAM | E1 README + E2 docs | GAM |
| S69 | PySR README/docs | https://github.com/MilesCranmer/PySR；https://pysr.ai/ | E1 README + E2 docs | PySR API/warm_start/Julia |
| S70 | EvoGP GitHub/arXiv | https://github.com/EMI-Group/evogp；arXiv:2501.17168 | E1 README + E2 摘要 | GPU GP/GPL-3/无 PyPI |
| S71 | Colab pricing third-party snapshot | 搜索快照；100 CU $9.99/500 CU $49.99 | E4 | 仅作预算假设；非官方 |
| S72 | PyPI JSON API / GitHub API / Crossref API | https://pypi.org/pypi/...；https://api.github.com/...；https://api.crossref.org/... | E3 元数据 | 版本/许可证/维护/DOI 核验 |
| S73 | Duan et al. (2019/2020), NGBoost: Natural Gradient Boosting for Probabilistic Prediction | arXiv:1910.03225 | E2 摘要 | 分布提升备选 |
| S74 | Gelman et al. (2013), Bayesian Data Analysis, 3rd ed. | ISBN 978-1-4398-4095-5；CRC Press | E3 元数据 | 层次/部分池化备选 |

---

## 附录 B：方法与工具决策摘要

### B.1 研究族 → 主方法

| 族 | 简单参照 | 主方法 | 备选 | 暂缓/拒绝 |
|---|---|---|---|---|
| R1 分布/尾部 | 经验分位数/尾率 | QR + QRF + GAM + POT/GPD | NGBoost、GAMLSS(R) | 深度分布模型 |
| R2 日历 | 分层均值/比率 | GAM + 子群 + GBDT 提案 | QRF、子群稳定性 | 固定时段规则 |
| R3 冲击 | 固定窗口均值 | 局部投影 + 事件研究 | 分布滞后/GAM | 因果断言、Hawkes |
| R4 回归/延续 | 线性回归/经验 | QR/QRF/GAM | GBDT、符号回归 | 深度序列模型 |
| R5 路径/风险 | KM/逻辑 | 离散 hazard + landmark + 竞争风险 | 多状态/生存森林 | 连续时间不可观测模型 |
| R6 主动流 | 分层 TFI | GAM + 子群 + GBDT | NGBoost | 逐笔 OFI（无数据） |
| R7 状态 | 滚动波动分层 | PELT + HMM 滤波 + GAM | 变点集成 | 事后状态标签 |
| R8 未知 | 单变量分组 | 子群/EMM + GBDT + PySR | EvoGP（GPU） | 无约束搜索/深度模型 |
| R9 交割/TWAP | 经验交割率 | 条件分布/hazard | 多状态 | 全跨度 1m 指数（SUSPENDED） |
| R10 稳健性 | 主规格 | 规格曲线/多宇宙/负对照 | 选择频率 | 只报最佳规格 |

### B.2 工具 → 主/备/暂缓

- 主：statsmodels、scikit-learn、pyGAM、quantile-forest、lifelines、pysubgroup、LightGBM、pyextremes、ruptures、PySR。
- 备：XGBoost、scikit-survival（GPL）、NGBoost、MAPIE、SHAP、imodels、interpret、arch、gplearn、NumPyro。
- 暂缓：EvoGP（GPU/GPL/无 PyPI）、PyMC、statsforecast、sktime、tsfresh、catch22（GPL）、因果森林/DML、Hawkes/点过程、深度模型。
- 不安装：T1 全部；T3 才安装。

---

## 附录 C：T2/T3 最小实施清单

### C.1 T2（需用户另批）

1. R1 隔离方案批准 + 负例测试。
2. prep 模块与合成测试（不覆盖旧源码）。
3. D1/D2（可选 D3）数据小样本；manifest_v2；Dev-only 派生包。
4. 标签/基线/守恒/因果时点/分母审计。
5. T2 回执 + 差异证据 + 未决项；停在 T2_REVIEW_REQUIRED。

### C.2 T3（需用户另批）

1. 独立环境 + 固定版本安装（PRIMARY）。
2. 合成已知真值/负例/交互/少簇微实验；方法竞争。
3. Colab Dev-only 包 + benchmark + 断点恢复。
4. 吞吐/内存/成本/一致性报告；能力边界。
5. T3 回执；停在 T3_REVIEW_REQUIRED。

---

## 12. 结论

T1 的核心结论不是“选了某个算法”，而是：

1. **研究必须先定义 estimand、观察时钟、风险集和反证规则**；否则算法只会制造可解释的噪声。
2. **T0 的 F-09 是实质性统计缺陷**；本报告给出按族校准、全流程零假设、选择后推断的可执行设计，T3 必须用合成实验验证。
3. **数据语义必须克制**：Deribit 1m 连续指数仍不可得；成交 index_price 只是代理；Binance 数据是非商业许可；1h index 的 08:00 因果可得性未验证。
4. **工具有主备**：PRIMARY 组合可覆盖大部分研究族；PySR/EvoGP/GPL 工具是 T3 候选，不是默认能力；不为了先进扩大工具链。
5. **隔离必须在 T2 真实数据测试前解决**；T1 只做设计，不假装已实现。
6. **旧 P1/P2 保留但不升级；P4–P6 只写“未达 SESOI”，不写“已证冗余”**；正式研究空间开放，不被旧 M0 负面结果压缩。

**最终状态：T1_REVIEW_REQUIRED。** 不自动进入 T2；等待 G1 独立验收。






