# SLRP 因子全量说明

> SLRP = Short-Leg Range Protection，中文名：卖方腿路径保护因子。  
> 本文是 SLRP v0.3 经济性审计稿，基于本地 KPF 资产、`KPF_INVALIDITY_REPORT.md` 的结论、56 个 as-of 点、24/48/72h、合计 3696 个候选腿历史案例、Deribit `BTC-4JUN26` 实时期权链的真实 IV/delta 横截面审计，以及含权利金 EV 的配对检验。  
> 最新结论：**SLRP 的路径风险解释成立，但“RV>IV 时加宽”没有证明能在含权利金 EV 上赢过纯 fixed delta/IV。因此 SLRP 当前不应作为独立理论因子接入执行层。**

---

## 0. 一句话结论

卖方腿选择真正要解决的问题，不是“前方有没有历史高成交量层”，也不是“动态 RV 区间是否比 static range 好看”，而是：

**候选 short leg 是否已经在期权市场自己隐含的波动距离之外，并且在真实价格路径上没有过高的 touch、breach、dwell 风险。**

因此，当前理论最优的最短路径是：

```text
候选 short leg
-> 用 expiry/horizon 对齐的 IV 与 delta 建立头闸
-> 用 RV 动态区间检查路径风险和尾部加宽需求
-> 用真实 walk-forward 路径验证 touch / breach / dwell
-> 只输出 LOW / MEDIUM / HIGH 诊断，不输出新的交易接受规则
```

EV 审计后的封版形态更保守：**固定 delta/IV 是当前最短有效路径；SLRP 只保留为解释性路径风险工具，不作为放宽、加宽或替代 fixed delta 的理论因子。**

---

## 1. 前因：为什么要放弃 KPF

KPF 的设计初衷是合理的：在卖方腿选择时给执行层一个空间参考，让 short leg 不要裸露地贴近现价；如果价格出现不利移动，最好在不利边界之前还有一层高流动性区域，提供缓冲、停顿或回拉。

这个需求本身不是伪命题。它对应的是卖方期权的真实风险链条：

```text
价格不利移动
-> 触达 short leg 附近
-> 穿越 strike 或危险区
-> 停留或继续扩散
-> 调仓成本、保证金压力、浮亏凸性上升
```

KPF 失效的原因在于，它把这个需求翻译成了另一条未被验证的链条：

```text
历史成交量密集区
-> 未来承接或吸附
-> short leg 前方存在保护层
-> 卖方腿更安全
```

本地无效性分析显示，KPF 的核心可证伪命题没有成立：

- A/B/C 等级不能稳定排序未来承接或吸附。
- `volume_share` 与 `grade_score` 没有提供可执行的增量预测。
- 控制距离之后，成交量信息不再稳定增加保护效果。
- 唯一稳定的信息主要来自离现价远近，这不是 KPF 的独有能力。

所以 KPF 不应继续承担“卖方腿前方保护层”的系统职责。保留它会带来语义污染：下游容易把 A/B/C、volume shelf、liquidity wall 重新理解成安全边际，但这些并没有通过验证。

---

## 2. 需求成立，但原翻译错误

用户最初提出的需求可以拆成两层：

1. 找到一个空间参考。
2. 在价格到达不利边界前，最好有一层可以给执行层反应时间的保护。

第一层成立。卖方腿选择必须有空间参考，否则选腿会退化成主观“够远”。

第二层也成立，但不能直接等同于“历史高成交量层”。对卖方腿更直接的保护不是某个历史成交价位，而是：

- 期权市场当前给出的 forward-looking 波动距离。
- 候选 leg 到现价的 delta/IV implied distance。
- 持仓窗口内真实路径触达、穿越、停留的历史可校准频率。
- 当 RV 与 IV 出现背离时，是否需要更宽的 strike。

因此，需求不是伪命题，KPF 的代理变量才是伪路径。

---

## 3. 关键修正：SLRP 要打败的基线不是 static range

这轮自迭代里最重要的修正是：**SLRP 真正要打败的基线不是 static range，而是期权自己的 delta/IV。**

原因很简单：

- 固定 delta 选腿本身已经使用 IV implied distance。
- IV 可以比 RV 更前瞻，特别是在波动率扩张和事件风险前。
- RV dynamic range 在波动率尖峰中天然滞后。
- range 与 path-risk 都来自同一个 H-horizon 价格分布，不能把它们包装成两份独立证据。
- 风险层单调性只是健康检查，不是有效性证明。

所以 v0.1 中“动态 RV 区间 + path-risk 就是最短路径”的说法被撤销。RV-only SLRP 不封版。EV 审计前，SLRP v0.2 的风险层成立条件曾是：

```text
固定 delta/IV 头闸先通过
RV 动态区间只负责路径审计、异常提醒、以及必要时要求更远 strike
真实路径回放证明该规则相对常用 delta 规则有风险解释
```

但 EV 审计后，这只能保留为风险解释，不再构成经济因子成立条件。

---

## 4. 本轮模拟与自迭代证据

本轮验证分为两层。

第一层是历史 walk-forward 大样本：

- 本地 KPF replay 价格路径。
- Deribit BTC DVOL 1D close 作为可审计 IV 代理。
- 24h、48h、72h 三个持仓窗口。
- 56 个 as-of 点。
- call/put 双侧候选。
- 合计 3696 条 case record。
- 输出文件：`kpf_workspace/slrp/slrp_simulation_report.md`、`kpf_workspace/slrp/slrp_case_records.json`、`kpf_workspace/slrp/slrp_simulation_summary.json`。

第二层是 Deribit 实时真实链横截面：

- Deribit `BTC-4JUN26` 当前期权链。
- 抓取 `get_instruments` 与每个 instrument 的 `get_order_book`。
- 使用真实 `mark_iv` 与 `greeks.delta`。
- 当前链共 50 个合约，25 个 OTM 合约进入审计。
- 到期剩余约 68.71 小时，近似对应 72h horizon。
- 用本地历史 24/48/72h 路径形态重采样并缩放到实时 underlying，形成 scenario replay。
- 输出文件：`kpf_workspace/slrp/slrp_deribit_snapshot_report.md`、`kpf_workspace/slrp/slrp_deribit_snapshot_summary.json`、`kpf_workspace/slrp/deribit_btc_4jun26_chain.json`。

注意：DVOL 1D 是历史 walk-forward 的 IV 代理；Deribit `BTC-4JUN26` 是当前真实链快照。当前快照能验证真实 IV/delta 的执行边界，但不能替代历史期权链 walk-forward。因此本文是阶段性研究封版，不是生产统计封版。

### 4.1 Dynamic RV 区间覆盖率

| horizon | dynamic 50% | dynamic 68% | dynamic 80% | dynamic 90% | mean 90% width |
|---:|---:|---:|---:|---:|---:|
| 24h | 0.464 | 0.643 | 0.804 | 0.929 | 6.14% |
| 48h | 0.464 | 0.643 | 0.786 | 0.929 | 8.05% |
| 72h | 0.446 | 0.607 | 0.804 | 0.893 | 9.29% |

结论：dynamic RV range 可以作为路径审计工具。80% 与 90% 档有可解释性，但它不能单独证明 SLRP 有效，因为真正的主基线是 IV/delta。

### 4.2 与 IV/delta 基线的路径风险对照

| horizon | strategy | touch | breach | dwell | mean distance |
|---:|---|---:|---:|---:|---:|
| 24h | IV_DELTA_10 | 0.223 | 0.125 | 0.134 | 0.028 |
| 24h | IV_DELTA_15 | 0.339 | 0.223 | 0.250 | 0.022 |
| 24h | RV_DYNAMIC_80 | 0.312 | 0.214 | 0.205 | 0.024 |
| 24h | RV_DYNAMIC_90 | 0.214 | 0.125 | 0.134 | 0.031 |
| 24h | HYBRID_D15_RV90 | 0.214 | 0.125 | 0.134 | 0.031 |
| 48h | IV_DELTA_10 | 0.170 | 0.134 | 0.089 | 0.039 |
| 48h | IV_DELTA_15 | 0.312 | 0.232 | 0.188 | 0.032 |
| 48h | RV_DYNAMIC_80 | 0.330 | 0.277 | 0.205 | 0.031 |
| 48h | RV_DYNAMIC_90 | 0.205 | 0.143 | 0.107 | 0.040 |
| 48h | HYBRID_D15_RV90 | 0.205 | 0.143 | 0.107 | 0.040 |
| 72h | IV_DELTA_10 | 0.143 | 0.107 | 0.045 | 0.048 |
| 72h | IV_DELTA_15 | 0.268 | 0.214 | 0.161 | 0.039 |
| 72h | RV_DYNAMIC_80 | 0.348 | 0.241 | 0.205 | 0.036 |
| 72h | RV_DYNAMIC_90 | 0.170 | 0.143 | 0.116 | 0.046 |
| 72h | HYBRID_D15_RV90 | 0.170 | 0.143 | 0.098 | 0.047 |

### 4.3 自迭代结论

第一轮假设：

```text
RV_DYNAMIC_80 可以作为卖方腿安全边界
```

结果：不成立。`RV_DYNAMIC_80` 在 48h 和 72h 的 touch/breach/dwell 表现并不稳定优于 `IV_DELTA_15`，也明显不能替代 `IV_DELTA_10`。

第二轮假设：

```text
RV_DYNAMIC_90 或 HYBRID_D15_RV90 可以作为更保守边界
```

结果：部分成立。`RV_DYNAMIC_90` 与 `HYBRID_D15_RV90` 相对常见的 `IV_DELTA_15` 有改善，但在 48h/72h 不支配更保守的 `IV_DELTA_10`。

风险层 v0.2 结论（EV 审计前）：

```text
LOW 风险不能由 RV-only 给出。
LOW 风险必须要求 outside IV_DELTA_10。
MEDIUM 可以使用 outside max(IV_DELTA_15, RV_DYNAMIC_90)。
HIGH 诊断包括 inside IV_DELTA_15 或 inside RV_DYNAMIC_80。
```

### 4.4 Deribit BTC-4JUN26 真实链审计

Deribit 当前链给出的 underlying 约为 72603.93，RV overlay 按本地最近 90 天路径缩放到实时 underlying 后：

| horizon | RV80 lower | RV80 upper | RV90 lower | RV90 upper | vol_scale |
|---:|---:|---:|---:|---:|---:|
| 24h | 71075.36 | 74340.19 | 70614.12 | 74978.69 | 0.8542 |
| 48h | 70649.14 | 74871.25 | 69721.29 | 75389.97 | 0.8542 |
| 72h | 70104.18 | 75173.67 | 69323.68 | 75908.21 | 0.8542 |

真实链选腿后的 scenario replay 聚合结果：

| horizon | strategy | mean abs delta | mean dist | touch | breach | dwell |
|---:|---|---:|---:|---:|---:|---:|
| 24h | REAL_DELTA_10 | 0.093 | 0.045 | 0.081 | 0.056 | 0.050 |
| 24h | REAL_DELTA_15 | 0.143 | 0.034 | 0.157 | 0.108 | 0.103 |
| 24h | REAL_RV_DYNAMIC_80 | 0.221 | 0.024 | 0.331 | 0.237 | 0.223 |
| 24h | REAL_RV_DYNAMIC_90 | 0.166 | 0.031 | 0.205 | 0.144 | 0.137 |
| 48h | REAL_DELTA_10 | 0.093 | 0.045 | 0.188 | 0.148 | 0.126 |
| 48h | REAL_DELTA_15 | 0.143 | 0.034 | 0.298 | 0.236 | 0.215 |
| 48h | REAL_RV_DYNAMIC_80 | 0.166 | 0.031 | 0.370 | 0.286 | 0.258 |
| 48h | REAL_RV_DYNAMIC_90 | 0.093 | 0.045 | 0.188 | 0.148 | 0.126 |
| 72h | REAL_DELTA_10 | 0.093 | 0.045 | 0.273 | 0.220 | 0.178 |
| 72h | REAL_DELTA_15 | 0.143 | 0.034 | 0.391 | 0.328 | 0.281 |
| 72h | REAL_RV_DYNAMIC_80 | 0.122 | 0.038 | 0.349 | 0.287 | 0.233 |
| 72h | REAL_RV_DYNAMIC_90 | 0.078 | 0.048 | 0.226 | 0.178 | 0.136 |
| 72h | REAL_HYBRID_D15_RV90 | 0.078 | 0.048 | 0.226 | 0.178 | 0.136 |

这组真实链结果强化了三个结论：

- `RV_DYNAMIC_80` 明确不能做接受边界。24h 下它会选到约 0.20 call / 0.25 put 的腿，明显比 `REAL_DELTA_15` 更激进。
- `RV_DYNAMIC_90` 在 48h/72h 会把腿推到接近或远于 `REAL_DELTA_10`，此时它适合作为加宽 overlay。
- `REAL_HYBRID_D15_RV90` 在 72h 会选出 76000 call 与 69000 put，平均 delta 约 0.078，路径风险低于 `REAL_DELTA_10`，说明“delta 头闸 + RV90 加宽”有真实链上的执行意义。

所以，在路径风险口径下，真实 IV/delta 审计没有推翻 v0.2，反而进一步否定了 RV-only，并支持 IV-first SLRP。下一节的 EV 审计补上权利金后，会把这个结论降级为“风险解释成立、经济因子不成立”。

### 4.5 含权利金 EV 内核审计

进一步测试后，上一节的“支持 IV-first SLRP”需要降级：路径风险降低不等于经济价值提高。卖方腿最终必须回答的是：

```text
少收的权利金
是否被少赔的 terminal payoff 抵消
```

因此，本轮把 SLRP 最核心的经济命题单独拎出来：

```text
baseline: IV_DELTA_15 short strangle
kernel:   当 annualized RV > IV 时，改用 RV90 加宽后的 short strangle
EV:       premium received - terminal intrinsic payoff
单位:     spot 百分比，strangle 双腿合计
```

历史配对 EV 结果来自 `tools/slrp_ev_experiment.py`，输出为 `kpf_workspace/slrp/slrp_ev_kernel_report.md` 与 `kpf_workspace/slrp/slrp_ev_kernel_summary.json`。

| horizon | RV>IV 样本数 | delta15 EV | RV>IV 加宽 EV | EV 差值 | 权利金差值 | payoff 差值 |
|---:|---:|---:|---:|---:|---:|---:|
| 24h | 5 | 0.358 | 0.085 | -0.273 | -0.273 | 0.000 |
| 48h | 5 | 0.506 | 0.156 | -0.350 | -0.350 | 0.000 |
| 72h | 5 | 0.620 | 0.226 | -0.394 | -0.394 | 0.000 |

这张表是最关键的刀口：在真正 `RV>IV` 的样本里，加宽没有减少 terminal payoff，全部损失来自少收权利金。也就是说，在这批样本中，RV>IV 的风险并没有转化成 delta/IV 没有定价的赔付改善。

作为补充，本轮还用 Deribit `BTC-4JUN26` 当前真实 `mark_price` 做了横截面 scenario EV，输出为 `kpf_workspace/slrp/slrp_deribit_ev_report.md` 与 `kpf_workspace/slrp/slrp_deribit_ev_summary.json`。

| horizon | delta15 EV | hybrid EV | EV 差值 | 权利金差值 | 结论 |
|---:|---:|---:|---:|---:|---|
| 24h | 0.359 | 0.328 | -0.030 | -0.070 | 不支持加宽 |
| 48h | 0.178 | 0.143 | -0.035 | -0.190 | 不支持加宽 |
| 72h | -0.018 | 0.041 | 0.059 | -0.230 | 局部支持 |

当前链 mark-premium 版本只在 72h 给出局部正例，24h/48h 仍不支持；而且它只是当前快照 scenario replay，不是历史期权链 walk-forward。因此它不能推翻历史配对 EV 的失败结论。

最终经济性结论：

```text
RV>IV 加宽内核未通过 EV 检验。
SLRP 不能被封为经济因子。
执行层无需因为该理论引入新的卖方腿因子。
```

---

## 5. SLRP 风险解释层定义

SLRP 是一个只读的卖方腿路径风险过滤因子。它不产生方向信号，不触发交易，不替代主策略，不输出胜率，不承诺价格会到哪里。

SLRP 只回答一个问题：

**候选 short leg 是否位于期权市场隐含的安全距离之外，并且在计划持仓窗口内的路径触达、穿越、停留风险是否可接受。**

形式化地，对每个 as-of 时点 T、每个候选 short leg K、每个持仓窗口 H：

```text
1. 使用 T 时点可见的 IV/delta，计算 delta-based head gate。
2. 使用 T 及以前的价格路径，计算 RV dynamic range。
3. 使用 T 之后 H 窗口真实路径，walk-forward 验证 touch / breach / dwell。
4. 将候选 K 标记为 LOW / MEDIUM / HIGH。
5. 输出 LOW / MEDIUM / HIGH 诊断。
```

---

## 6. v0.2 为什么曾经看起来最短，以及 v0.3 为什么撤回因子化

“最短路径”不是代码最短，而是假设层最少、验证目标最直接。

KPF 的路径有两次关键跳跃：

```text
历史成交量密集
-> 推断未来承接或吸附
-> 推断 short leg 前方有保护
```

RV-only SLRP 也有一个危险跳跃：

```text
历史实现波动率
-> 推断未来波动距离
-> 忽略期权市场已经通过 IV 给出的前瞻定价
```

从风险解释角度看，SLRP v0.2 的路径更短：

```text
期权 IV/delta
-> 当前市场隐含的 forward distance
-> 候选 short leg 是否足够远
-> 真实路径 touch / breach / dwell 验证
```

它短在四点：

- 直接使用期权市场自己的距离语言，delta 与 IV，而不是另造“高流动性保护层”叙事。
- 直接校准卖方腿实际受伤事件，touch、breach、dwell。
- 失败原因可诊断，IV 失真、RV 滞后、路径尖峰、spread/流动性失效可以分开定位。
- 工程上轻量，不继承 KPF 的 volume bar、basin、A/B/C 等级和重型服务链路。

所以，SLRP v0.2 不是“比 KPF 更会找墙”，而是彻底放弃找墙，改为度量 short leg 与风险路径的距离。

但 v0.3 EV 审计补上权利金以后，结论发生变化：更远的腿确实更少触达，但少收的 premium 没有被少赔的 payoff 稳定抵消。因此，SLRP 可以解释风险路径，却不能证明自己是值得接入的经济因子。

---

## 7. SLRP 不是什么

SLRP 明确不是：

- 方向模型。
- 胜率模型。
- 交易触发器。
- 支撑阻力模型。
- 成交量货架模型。
- 流动性墙识别模型。
- KPF vNext。
- 独立于 IV/delta 的卖方腿安全证明。

SLRP 是 KPF 退役后的替代理论：用期权自身的 IV/delta 与可验证路径事件，替代未被证实的历史成交量空间叙事。

---

## 8. 输入

生产级 SLRP 的必要输入：

```text
as_of_time
underlying_price
candidate_short_legs
side: short_call / short_put
strike
expiry
horizon_h
expiry_matched_iv
option_delta
price_path_before_as_of
```

推荐输入：

```text
realized_vol_short
realized_vol_long
ewma_vol
iv_rv_ratio
bid
ask
spread_pct
liquidity_status
index_mark_basis
```

重要边界：

- IV/delta 是任何卖方腿空间判断的必要条件。
- RV dynamic range 是 overlay，不是头闸。
- 没有期权链 IV/delta 时，只能使用 DVOL 等代理做研究，不允许宣称生产封版。
- KPF 字段不进入 SLRP 输入。

---

## 9. 输出

示例输出：

```json
{
  "factor_name": "SLRP",
  "factor_version": "v0.3",
  "seal_status": "economic_factor_rejected",
  "as_of_time": "2026-06-01T00:00:00Z",
  "underlying_price": 73428.2,
  "horizon_h": 72,
  "leg": {
    "side": "short_call",
    "strike": 82000,
    "abs_delta": 0.10
  },
  "iv_gate": {
    "iv_source": "expiry_matched_option_iv",
    "outside_delta_10": true,
    "outside_delta_15": true
  },
  "rv_overlay": {
    "method": "dynamic",
    "confidence": 0.90,
    "outside_rv90": true,
    "coverage_calibrated": true
  },
  "path_risk": {
    "distance_pct": 0.1167,
    "touch_rate": 0.17,
    "breach_rate": 0.11,
    "dwell_rate": 0.05,
    "risk_tier": "LOW"
  },
  "decision": {
    "action": "DIAGNOSTIC_LOW",
    "reason_codes": [
      "OUTSIDE_IV_DELTA_10",
      "OUTSIDE_RV90_OVERLAY",
      "LOW_PATH_RISK"
    ]
  }
}
```

字段语义：

- `iv_gate`: 期权市场 forward distance 头闸。
- `rv_overlay`: RV 动态区间审计与加宽检查。
- `path_risk`: 候选腿的路径触达、穿越、停留风险。
- `risk_tier`: 执行层可读风险层。
- `decision.action`: 腿选择建议。
- `reason_codes`: 可审计解释。

---

## 10. 阶段性数值结论

EV 审计后，以下设置不再是“可接入执行层的因子封版”，而是研究诊断口径。执行层默认应继续使用 fixed delta/IV 规则，不应因为 SLRP 自动加宽或放宽腿。

| tier | rule | action | intended use |
|---|---|---|---|
| LOW | outside IV_DELTA_10 | DIAGNOSTIC_LOW | 只表示路径风险较低，不构成新因子接受条件 |
| MEDIUM | outside max(IV_DELTA_15, RV_DYNAMIC_90) but inside IV_DELTA_10 | DIAGNOSTIC_MEDIUM | 只作为路径解释，不建议因它改变选腿 |
| HIGH | inside IV_DELTA_15 | AVOID_BY_DELTA | 回到 fixed delta/IV 本身即可拒绝 |
| HIGH | inside RV_DYNAMIC_80 | RV_WARNING_ONLY | 只提示路径拥挤，不能单独证明 EV 优势 |

辅助参数：

```text
danger_buffer_frac = 0.005
dwell_tau = 0.05
rv_overlay_confidence = 0.90
rv_reject_confidence = 0.80
primary_low_delta = 0.10
medium_delta = 0.15
aggressive_delta = 0.20 只作对照，不作默认接受档
```

解释：

- `IV_DELTA_10` 是保守 fixed delta 基线，不是 SLRP 新发现。
- `IV_DELTA_15` 是常见卖方腿参考，但不能直接作为 LOW。
- `RV_DYNAMIC_90` 可以解释为什么某些腿路径风险更低，但没有通过含权利金 EV 证明。
- `RV_DYNAMIC_80` 不足以作为接受边界，也不能作为经济因子。

---

## 11. 决策规则

### 11.1 DIAGNOSTIC_LOW

满足：

- candidate 在 `IV_DELTA_10` 外侧。
- candidate 在 `RV_DYNAMIC_90` 外侧，或 RV overlay 未触发额外加宽。
- touch、breach、dwell 历史校准处于 LOW。
- spread、流动性、保证金与组合风险通过执行层过滤。

含义：腿的空间距离已经通过期权市场隐含波动距离的保守头闸，路径审计没有额外拒绝。但这只是诊断，不构成 SLRP 因子接受。

### 11.2 DIAGNOSTIC_MEDIUM

满足：

- candidate 在 `max(IV_DELTA_15, RV_DYNAMIC_90)` 外侧。
- candidate 仍在 `IV_DELTA_10` 内侧。
- 路径风险不是 HIGH。

含义：该腿不够资格被标记为 LOW。是否降低尺寸或等待确认应由主策略和执行层决定，不能由 SLRP 单独决定。

### 11.3 DELTA_OR_EXECUTION_REJECT

任一条件触发：

- candidate 在 `IV_DELTA_15` 内侧。
- candidate 在 `RV_DYNAMIC_80` 内侧。
- touch、breach 或 dwell 进入 HIGH。
- IV/RV ratio 快速异常扩张，且 RV overlay 滞后。
- 执行层 spread、深度、basis、保证金条件不合格。

含义：该腿离风险路径太近。若 fixed delta/IV 或执行层本身已拒绝，不需要再引入 SLRP 因子来重复拒绝。

---

## 12. 校准与验证

SLRP 必须先验证，再接入执行层。

### 12.1 Walk-forward 设计

每个 as-of T：

```text
1. 只使用 T 及以前的数据。
2. 读取或代理 T 时点的 IV/delta。
3. 计算 fixed delta strikes: 10 / 15 / 20。
4. 计算 STATIC 与 DYNAMIC RV ranges: 50 / 68 / 80 / 90。
5. 生成候选 short_call / short_put。
6. 用 T 之后 H 小时真实路径评估 touch / breach / dwell。
7. 聚合比较 IV_DELTA、RV_DYNAMIC、HYBRID 规则。
```

### 12.2 必须比较的基线

优先级从高到低：

1. 固定 delta/IV 规则。
2. HYBRID delta + RV overlay 规则。
3. RV dynamic range。
4. RV static range。
5. 固定百分比距离。

如果一个 SLRP 版本只证明自己优于 static range，它不成立。只有在 IV/delta 基线下仍有清楚角色，才允许封版。

### 12.3 风险层单调性

风险层单调性仍要检查：

```text
LOW touch_rate < MEDIUM touch_rate < HIGH touch_rate
LOW breach_rate < MEDIUM breach_rate < HIGH breach_rate
LOW dwell_rate < MEDIUM dwell_rate < HIGH dwell_rate
```

但它只是健康检查，不是独立有效性证明。因为 range 与 path-risk 使用的是同一个未来路径分布，不能把二者当作互相独立的两份证据。

---

## 13. 因子状态机

SLRP 输出状态：

```text
PRODUCTION_SEALED
PHASE_SEALED_RESEARCH
ECONOMIC_FACTOR_REJECTED
EXPLANATORY_ONLY
INVALID
UNCALIBRATED
```

### 13.1 PRODUCTION_SEALED

满足：

- 使用真实 expiry-specific option IV 与 delta 历史。
- 多市场状态覆盖，包括波动率尖峰、趋势扩张、跳空与高 basis。
- 相对 `IV_DELTA_10/15/20` 的比较稳定。
- LOW/MEDIUM/HIGH 在 touch、breach、dwell 上具有可解释分层。
- 所有计算仅使用 as-of 当时可见数据。

### 13.2 PHASE_SEALED_RESEARCH

满足：

- 使用可审计 IV 代理完成历史 walk-forward。
- 使用真实 Deribit 当前链完成 IV/delta 横截面审计。
- 本地样本中完成 RV、delta、hybrid 的路径风险比较。
- 数值设置可以阶段性固定，但必须标记代理性质。

EV 审计前，本文状态曾属于这一档；EV 审计后，不能继续作为经济因子封版。

### 13.3 ECONOMIC_FACTOR_REJECTED

满足：

- 路径风险或 tail risk 有解释力。
- 但含权利金 EV 未证明优于 fixed delta/IV。
- 加宽减少的 payoff 没有覆盖少收的 premium。
- 该规则不应作为独立因子进入执行层。

当前本文状态属于这一档。

### 13.4 EXPLANATORY_ONLY

满足：

- 有价格路径与 RV 校准。
- 缺少 IV/delta 头闸。
- 可用于展示路径风险，但不能用于放宽卖方腿。

### 13.5 INVALID

任一满足：

- RV-only 被用作 LOW 接受条件。
- 相对 IV/delta 没有增量角色。
- 规则在波动率尖峰中系统性滞后且未加保护。
- LOW 实际 touch/breach/dwell 不低。

### 13.6 UNCALIBRATED

样本不足或数据不可审计。默认不允许放宽腿，只能作为研究输出。

---

## 14. 与系统总纲流程的关系

移除 KPF 后，系统总纲不应受到严重结构性影响。EV 审计后，原来由 KPF 承担的“空间参考”职责不应替换为 SLRP 因子，而应回到 fixed delta/IV 与执行层约束。

建议流程：

```text
主策略方向 / 结构判断
-> 候选卖方腿生成
-> fixed delta/IV 选腿
-> 可选 SLRP diagnostic: RV path overlay 只做解释和告警
-> 执行层 spread / depth / basis / margin / portfolio risk
-> 下单或放弃
```

KPF 删除后减少的是一层未验证叙事，不是删除风险控制。真正必须保留的是“候选腿不能离风险路径太近”这个约束；当前证据显示 fixed delta/IV 已经是更短路径，SLRP 只能作为诊断。

---

## 15. 最小实现路径

最小生产实现需要五个组件。

### 15.1 OptionSurfaceReader

读取候选 expiry 的 IV、delta、mark、bid、ask。生产封版必须使用真实期权链，不应长期依赖 DVOL 代理。

### 15.2 DeltaGate

把 `abs_delta = 0.10 / 0.15 / 0.20` 映射成 short_call 与 short_put 的边界 strike。

### 15.3 DynamicRangeOverlay

用历史价格路径生成 50/68/80/90 RV dynamic range。其职责是审计和加宽，不是单独接受。

### 15.4 PathRiskScorer

对候选 leg 计算：

```text
touch
breach
dwell
max_adverse_pct
time_to_touch
```

### 15.5 ShortLegDecision

把 IV gate、RV overlay 与 path-risk 聚合成：

```text
LOW -> DIAGNOSTIC_LOW
MEDIUM -> DIAGNOSTIC_MEDIUM
HIGH -> DELTA_OR_EXECUTION_REJECT
```

---

## 16. 当前本地实现资产

本轮已经落地的研究与验证资产：

- `kpf/slrp.py`: SLRP 路径评分、fixed-delta strike 映射、case 聚合。
- `tools/simulate_slrp.py`: 本地 walk-forward 模拟器，拉取 DVOL 代理并生成对照案例。
- `tools/simulate_slrp_deribit_snapshot.py`: Deribit 实时链抓取与 BTC-4JUN26 真实 IV/delta 横截面 scenario replay。
- `tools/slrp_ev_experiment.py`: 历史配对 EV 实验，检验 `RV>IV -> RV90 加宽` 是否赢过纯 `IV_DELTA_15`。
- `tools/slrp_deribit_ev_experiment.py`: Deribit 当前真实 mark premium 的横截面 scenario EV 实验。
- `tests/test_slrp.py`: 路径评分、聚合、delta strike 行为测试。
- `tests/test_slrp_ev.py`: 权利金、payoff、加宽触发的 EV 基础测试。
- `kpf_workspace/slrp/slrp_simulation_report.md`: 代理封版模拟报告。
- `kpf_workspace/slrp/slrp_case_records.json`: 全量 case records。
- `kpf_workspace/slrp/slrp_simulation_summary.json`: 汇总结果。
- `kpf_workspace/slrp/slrp_deribit_snapshot_report.md`: Deribit 当前真实链审计报告。
- `kpf_workspace/slrp/slrp_deribit_snapshot_summary.json`: Deribit 当前真实链汇总。
- `kpf_workspace/slrp/deribit_btc_4jun26_chain.json`: Deribit 当前链原始抓取缓存。
- `kpf_workspace/slrp/slrp_ev_kernel_report.md`: 历史配对 EV 审计报告。
- `kpf_workspace/slrp/slrp_ev_kernel_summary.json`: 历史配对 EV 明细。
- `kpf_workspace/slrp/slrp_deribit_ev_report.md`: Deribit mark premium 横截面 EV 报告。
- `kpf_workspace/slrp/slrp_deribit_ev_summary.json`: Deribit mark premium 横截面 EV 明细。

这些资产不依赖 KPF 的成交量等级、volume shelf 或 basin 概念。

---

## 17. 未来重启因子化的硬条件

本文给出的结论是经济因子拒绝。若未来要重新尝试生产因子化，必须补齐：

1. expiry-specific option IV/delta 历史，而不是 DVOL 1D 代理。
2. 不同期限、不同 moneyness 的真实期权链回放。
3. 波动率尖峰、跳空、单边趋势扩张、低流动性时段的压力样本。
4. 与实际执行层 spread、depth、basis、margin 的联动回放。
5. 明确每个策略品种使用的默认 horizon 与 delta 档。
6. 对 `IV_DELTA_10` 过保守导致收益牺牲的成本评估。

若这些条件未满足，系统不能使用 SLRP 作为经济因子。即便未来补齐生产封版数据，也必须先重新通过含权利金 EV 检验，而不是只通过 touch/breach/dwell。

---

## 18. 最终结论

KPF 对其原设计用途事实无效，不建议保留在系统化流程中。它的问题不是工程实现不足，而是核心代理变量没有证明能保护卖方腿。

卖方腿空间保护需求成立，但含权利金 EV 审计后，最短有效路径进一步收缩：不是历史成交量，不是 RV-only，也不是“RV>IV 自动加宽”。真正的最短路径是：

```text
继续使用期权市场自己的 fixed delta/IV forward distance
用执行层 spread / depth / margin / portfolio risk 做过滤
把 RV/path-risk 仅作为解释性诊断，不作为新增因子
```

因此，SLRP v0.3 的封版口径是：

**作为经济因子拒绝；作为路径风险解释工具可保留；执行层无需引入新的 SLRP 理论因子。**

这就是当前证据下最克制、最短、最可证伪的结论：如果 fixed delta/IV 已经把风险定价进权利金，而 RV 加宽不能提升 EV，那么系统不需要引入 SLRP 因子。
