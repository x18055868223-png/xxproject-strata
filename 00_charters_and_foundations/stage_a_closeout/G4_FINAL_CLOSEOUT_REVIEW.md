# G4_FINAL_CLOSEOUT_REVIEW

- 阶段：G4 最终本地收口（F01–F04 + A/C/D）
- 状态：**G4_PARTIAL_BLOCKED_ON_USER_ACTION**
- 权威：G4_final_closeout_DS.md；冲突时以 GPT-6.2 最新裁决与统一契约为准。
- 结论：F01–F04 已用代码/合成反例修复；Neon 设计已补齐为随机多变量/重叠/门控/GARCH/竞争风险/缺失场景；S5 独立 2000 seeds 已复现 11.45%；S4 仅诊断 rank，不给确认 p；但真实 Dev 仍被隔离/保管者动作阻断，Colab 未授权未实跑。故本地可复核，但不能申请 DISCOVERY_ELIGIBLE。

## 0. 基线（未重复实施）

- Dev-only 导出器：32 源文件；19 个 post-Dev 排除；上界 59,269,987 B；6 个合成负例通过；真实 dev_v2 未生成。
- 隔离：当前 raw 可读可写、sealed cache 可读；NOT_READY。
- 数据资格：Binance 本地非商业有条件；Deribit/Tardis 未许可/未核验；0 下载/云/上传。
- Foundation：59 passed；T3 工具链/Colab 包保留；本轮 pytest 9.2.0 仅测试用。

## 1. F01：统一数据合同进入调用链

- evaluate_rule 现在先校验 risk_set（非空 bool）并过滤；有 clock 列时要求显式 feature_availability，逐特征校验 available_ts<=decision_ts，不再统一映射；支持 label_cutoff；formal scope 缺 map/contract 直接拒绝；空暴露/对照拒绝。 Hazard 的 fit 同样要求 feature_availability。
- 精确反例：z=0×30+1×30、y=0×30+10×30、risk_set=True×30+False×30；旧实现 effect=10、n_exposed=30；新实现过滤后暴露为 0，抛 ContractError。
- 测试：test_risk_set_is_applied_before_exposure_count、test_clock_rejects_late_feature、test_permutation_failure_rejects_inference。
- 未完成：完整逐字段 lineage 审计仍需真实数据合同；S6 由 F04 另行校验。

## 2. F02：EMM 估计与提案

- 斜率：reference 使用严格共同层权重；exposed 等行；bootstrap 使用实际重复簇（不再 np.isin 去重）；paired loss 使用加权 reference 与 joint scores。
- 尾率：显式 tail_threshold 与 >=；support_slice 分离 n_support 与 n_events；缺失不入支持。
- Rule ID：全精度 canonical SHA-256；页面仅显示 4 位。
- Beam：逐层固定预算扩展，不再先枚举全部；保留 rare/negative 多样性；每候选规则 ID 去重。
- S1（Neon 随机多变量）：3/3 恢复；effect 1.534/1.593/1.731；全局边际斜率 |max|=0.242；规则形态 x1>=q & x2>=q。
- S2（稀有+重叠+反向）：EMM 规则 x1>=1.48/1.57 & x3>=0.04/0.06，support 155/153，effect 1.207/1.124；真实 rule effect 1.496/1.461（support 160/239）。pysubgroup 2.0 top 为 x3 区间，quality 4.16/6.70，未捕捉稀有组合；说明 EMM 更好但仍非完美。
- 限制：score 不是 p 值；权重不确定性未完整传播；S2 仍有小样本/阈值偏差。

## 3. F03：零模型、SESOI、缓存

- permutation_null：失败复演显式计数；max_failures=0 时若失败，返回 INSUFFICIENT_VALID_REPLAYS、p=None、inference_allowed=false；不再用部分失败算 rank p。
- CheckpointStore：get 重新校验 result_sha256、schema、finite statistic；磁盘篡改 1→999 被拒绝；task_id 绑定 data/schema/code/env/spec/seed/fold/engine/fixture/replicate。
- S5 独立 2000 seeds（10000–11999；theta=.005,n=60,rho=.4,noise=.1,a=.2,alpha=.05）：
  - lag1 拒绝 229/2000=11.45%，CP95 [10.09%,12.93%]
  - lag3 9.20%，lag5 8.85%，lag8 9.40%
  - 单 DGP 探索诊断；不选最佳 lag；高成本 ADEMP 留 Colab。
- 旧报告“2.5%”错误已纠正为单侧 5%；30 次 2/30 的 CP95 很宽，不能据此判失准。
- 限制：未做跨场景校准；正式确认仍不可用。

## 4. F04：竞争风险与行为响应

- MultinomialHazard.fit 现执行完整合同：clock/risk_set/subject/cluster/unique interval/termination/cause；缺失 event 只从拟合中排除，不填充；重复 interval、终止后行、非 bool 风险集均拒绝。
- cif_from_hazards 增加 finite/概率质量检查；事件原因 1/2 与 no-event 0 分开；any-event CIF 单独输出。
- S6 使用训练/评估 subject 分割；在固定可得特征上预测完整 8 个 horizon；不再用事件后补 0 的观察行冒充预测 CIF。
- S6 结果（300 subjects，90 eval）：cause1 CIF [0.141,0.260,0.359,0.441,0.509,0.565,0.611,0.648]；any CIF [0.212,0.375,0.506,0.610,0.695,0.762,0.816,0.859]；hazard simplex/CIF 单调通过。
- 缺失情景（200 subjects）：NO_MISSING 的 bounds 严格收敛（low=high=true CIF）；MCAR/MAR/MNAR 的 finite-cohort bounds 均包含隐藏真值；例如 MNAR any true [0.19..0.89] 落在 high 0.235..0.925、low 0.105..0.475 内；cause1 也包含。首次已观察事件按第一个 event_obs>0 行识别，不再误取第一行。
- 限制：bounded 是有限样本识别界，不是 population CI；缺失机制由合成 mask 构造，不是正式 MNAR 模型；未做 Manski 全可行史枚举。
- LP：cycle 必须整数、唯一、连续；按 cycle 排序；仅固定窗口 HAC 关联，不称因果/同时带。

## 5. S1–S6 汇总（SYNTHETIC_ONLY）

| 夹具 | 结果 | 限制 |
|---|---|---|
| S1 | 3/3 恢复；effect 1.53–1.73；边际 0.24 | 规则方向/IoU 仍需正式评估 |
| S2 | EMM 1.21/1.12；真实 1.50/1.46；support 155/153 | pysubgroup 未捕捉稀有组合；非 p 值 |
| S3 | Template R² .572/.478/.547；Sparse .553/.466/.540；gplearn .511/.407/.445 | 噪声/门控强；未跑 PySR/Torch |
| S4 | B=39，5 seeds；p=None、inference_allowed=false；仅输出 diagnostic rank tail | 非可交换零模型，不产生确认 p |
| S5 | 30 smoke substantive 6.7%；2000 lag1 11.45% | HAC 偏激进；不认证 |
| S6 | hazard/CIF 通过；NO_MISSING 界收敛；MCAR/MAR/MNAR 真值均在界内 | 非 population CI；无正式 MNAR 模型 |

CPU benchmark：EMM 1200 0.26s；Template 0.22s（gate 搜索）；Sparse 0.006s；pysubgroup 3000 0.008s；RSS 215MB。无 GPU。

## 6. A 线：实际隔离（BLOCKED_ON_USER_ACTION）

- 未创建独立身份/ACL；当前 raw 可读可写；dev_v2 不存在。Agent 不能替代数据保管者。
- 最短操作：见 G4_USER_ACTION.md。核心：
  1. 保管者 export + verify；
  2. 标准用户/VM 只读 dev_v2，deny raw/cache/manifests/logs；
  3. 研究身份跑 isolation_check，期望 raw_readable=false、writable=false、sealed=false、package exists；
  4. canary/越界/sealed 负例；
  5. 通过后 foundation_dev_micro ≤30 周期。
- 预计输入上界 59.3MB；建议预留 300MB；回滚只删 dev_v2/ACL。
- 未完成前不得声称真实 Dev 微验证或 DISCOVERY_ELIGIBLE。

## 7. C 线：Colab 可执行包（PACKAGE_READY_CLOUD_UNVERIFIED）

- 新增 probe_colab_env.py、run_pysr_smoke.py、run_torch_template.py、COLAB_BUDGET.md、requirements-colab-advanced.txt；本地 advanced checkpoint S1/S3/S6 通过，3 个 task_id，resume 无重复。
- 本地 Windows 环境 pysr/pyoperon/torch import 失败；Linux/Colab/GPU 未实测；0 云调用。
- 建议上限 10 CU 或 30 分钟，先到者为准；CU 不可程序化观测时由用户 UI 核对/停止；时间上限独立。
- PySR 或 pyoperon 至少一条 Linux 路线、Torch kernel workload 必须在实际授权会话验证；当前不发 READY。

## 8. D 线：T4 计划

- ADVANCED_T4_RESEARCH_PLAN.json v2：R1–R10 分 prior 与 data-mined，四轴 data/execution/discovery/confirmation；R5 拆 spot/index，R9 拆 terminal/TWAP；R8 50k 规则只是初始预算，可自适应追加并记录谱系。
- 状态：R1/R2/R3/R4/R6/R7/R10 DESIGN_ONLY；R5a DESIGN_ONLY_PARTIAL；R5b/R9b SUSPENDED；R8 SYNTHETIC_CAPABILITY；R9a DESIGN_ONLY_PARTIAL。
- READY_FOR_DISCOVERY=false；READY_FOR_CONFIRMATION=false；云 GPU 8h 未授权；预算为规划非实测。

## 9. G4 状态

| 项 | 状态 |
|---|---|
| F01 | PASS_SYNTHETIC |
| F02 | PASS_SYNTHETIC_WITH_LIMITATIONS |
| F03 | PASS_SYNTHETIC |
| F04 | PASS_SYNTHETIC_WITH_LIMITATIONS |
| A | BLOCKED_ON_USER_ACTION |
| C | PACKAGE_READY_CLOUD_UNVERIFIED |
| D | DESIGN_ONLY |
| 总体 | **G4_PARTIAL_BLOCKED_ON_USER_ACTION** |
| DISCOVERY_ELIGIBLE | false |
| CONFIRMATION_ELIGIBLE | false |

## 10. 失败与未覆盖

- 真实 Dev/隔离/许可未闭合；不能做真实微验证。
- 云/GPU/PySR/pyoperon/Torch 未跑；不能给云性能结论。
- EMM 权重不确定性未完整传播；S1/S2 为合成搜索，不是 confirmation。
- S5 HAC 诊断偏激进；未做跨场景 ADEMP。
- S6 bounds 是有限样本识别界，不是 population CI；MNAR 是合成 mask，不是正式模型。
- 原 Neon 六段代码已存于 advanced_research/reference/neon_original 仅作参考，未执行已知错误原码；不要把它当正式实现。

## 11. 交付

- 本报告、G4_RECEIPT.json、G4_GATES.json、G4_P0_FIXES.json、G4_USER_ACTION.md、G4_COLAB_MANIFEST.json
- ADVANCED_EXPERIMENTS.json、ADVANCED_BENCHMARK.json、ADVANCED_T4_RESEARCH_PLAN.json
- advanced_research/ 源码/测试；G4_ADVANCED_TEST_LOG.txt（32 passed）
- G4_DELIVERY_MANIFEST.json（Hash）、ADVANCED_RESEARCH_SOURCE.zip（更新）

停止：**G4_PARTIAL_BLOCKED_ON_USER_ACTION**。不启动 F/T4，不正式市场挖掘，不消耗云 CU。
