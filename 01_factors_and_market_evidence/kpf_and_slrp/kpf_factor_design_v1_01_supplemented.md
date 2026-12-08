# KPF-F v1.01 本地程序版设计定稿补充稿  
## Key Price Field / 再均衡目标点位因子  
## 补充版：明确未完成落地细节、计划轮要求与工程边界

> 文档状态：v1.01-supplemented  
> 基础版本：KPF-F v1.01 本地程序版设计稿  
> 本轮补充目标：在不把设计稿写成事无巨细工程实现说明的前提下，明确当前设计文档尚未覆盖的落地细节，并要求下一步工作模型在 plan 计划轮补齐这些内容后再进入实现。  
> 重要定位：本文档是 **设计基准文档**，不是完整代码级接口规格。后续 Codex 计划轮必须基于本文档补齐工程实现计划、模块边界、接口契约、验收样例和失败路径。  

---

# 0. KPF v1.01 核心定位

KPF-F v1.01 是一个**本地运行的独立空间目标模块**。

它基于 Binance BTCUSDT 历史 `aggTrades / trades` 文件，自动规划并补齐最近 90 天历史成交数据，在完成 checksum、schema、覆盖率和去重校验后，构造 volume-bar 归一化的成交接受密度地形；再通过峰值凸显度、超额成交质量和 60 天证据类型标注，输出当前价格上下吸附到 250 USD 档位的候选再均衡目标点位，并生成完整 JSON、Markdown、CSV 和数据审计报告。

KPF 不参与方向判断，不触发交易，不进入主模型硬评分。

---

# 1. 第一性边界

KPF 只回答：

> 如果价格已经或正在发生再定价，那么当前价格上下哪些历史成交接受区域最值得作为下一轮再均衡停留目标观察？

KPF 不回答：

```text
1. 价格会不会上涨；
2. 价格会不会下跌；
3. 是否应该交易；
4. 是否突破；
5. 是否反转；
6. 某点位是否支撑或压力；
7. 到达概率；
8. 胜率；
9. 当前是否处于接受区；
10. 当前是否处于真空区；
11. 当前是否应该开仓、平仓、止盈或止损。
```

KPF 的输出只能被主模型只读引用为**空间语境**。

---

# 2. 不可变设计约束

后续落地必须遵守：

```text
1. KPF 保持独立模块边界；
2. KPF 不进入方向判断；
3. KPF 不进入交易触发；
4. KPF 不参与主模型硬评分；
5. KPF 主输出点位必须吸附到 250 USD 档；
6. raw_center 只允许进入 debug，不允许作为主点位；
7. 不使用支撑/压力命名；
8. 不输出概率或胜率；
9. 不引入 GEX、Gamma、strike、整数位、盘口挂单墙、斐波那契或主观画线；
10. 数据质量不足时必须降级或不输出主目标；
11. RECENT_ONLY 最高只能 B 级；
12. 60d fresh window 只做证据类型标注，不得过滤 90d 强 MEMORY_VALID 点；
13. C 级默认 debug only，只有该侧没有 A/B 时才允许输出最近一个 C 并标记 weak_only=true。
```

---

# 3. 本地程序职责

KPF v1.01 不在 FMZ 上运行。  
它是一个本地历史成交数据分析程序。

本地程序负责：

```text
1. 根据 as_of_time 与配置计算所需历史成交文件范围；
2. 扫描本地已有文件；
3. 识别缺失、损坏、未校验文件；
4. 自动从 Binance Vision 下载缺失文件；
5. 校验 zip 和 .CHECKSUM；
6. 解析 aggTrades / trades；
7. 做 schema 校验、timestamp 单位识别、去重和覆盖率审计；
8. 构建 90d 主成交接受密度；
9. 构建 60d 证据类型窗口；
10. 提取 KPF 目标点位；
11. 生成 JSON / Markdown / CSV / debug / audit 报告；
12. 输出 data_quality_state 与 warnings。
```

本地程序不负责：

```text
1. 自动交易；
2. 账户连接；
3. 下单；
4. 主模型方向判断；
5. 仓位管理；
6. 风险预算；
7. 持仓后管理。
```

---

# 4. 默认输入源与数据范围

默认市场：

```text
market = BINANCE_USD_M_FUTURES
symbol = BTCUSDT
data_type = aggTrades
```

默认历史窗口：

```text
history_days = 90
fresh_confirm_days = 60
```

默认权重：

```text
0 ~ 7 天      = 1.00
7 ~ 30 天     = 0.75
30 ~ 90 天    = 0.35
90 天以上     = 不进入主输出模型
```

默认文件获取方式：

```text
Binance Vision / Binance Public Data daily files
```

不建议通过 REST 从零拉取 90 天历史成交数据。

---

# 5. 本地目录结构建议

```text
kpf_workspace/
  config/
    kpf_config.yaml

  data/
    raw/
      binance/
        futures_um/
          aggTrades/
            BTCUSDT/
              daily/
              monthly/

    verified/
      binance/
        futures_um/
          aggTrades/
            BTCUSDT/

    cache/
      density/
      manifest/
      parsed/

  output/
    reports/
      YYYYMMDD_HHMMSS/
        kpf_report.md
        kpf_snapshot.json
        kpf_targets.csv
        kpf_data_audit.json
        kpf_debug_candidates.csv
        kpf_debug_density.csv

  logs/
    kpf_run.jsonl
    download.jsonl
    validation.jsonl
```

该目录结构是推荐方案。  
落地计划轮可以根据实际工程环境细化，但不得改变输出文件语义。

---

# 6. 推荐配置字段

`config/kpf_config.yaml` 推荐包含：

```yaml
symbol: "BTCUSDT"
market: "BINANCE_USD_M_FUTURES"
data_type: "aggTrades"

workspace_root: "./kpf_workspace"
data_source_base_url: "https://data.binance.vision"

history_days: 90
fresh_confirm_days: 60

internal_bin_width_usd: 50
output_price_step_usd: 250
display_band_half_width_usd: 125

volume_bar_size_btc: 100

time_weights:
  fresh_0_7d: 1.00
  mid_7_30d: 0.75
  memory_30_90d: 0.35

smooth_kernel: [0.25, 0.50, 0.25]

max_targets_each_side: 3

basin_width:
  hard_min_usd: 100
  preferred_max_usd: 500
  hard_max_usd: 750

thresholds:
  base:
    prominence_norm: 0.25
    excess_mass_norm: 0.25
    participating_volume_bars: 8
  A:
    prominence_norm: 0.55
    excess_mass_norm: 0.60
    participating_volume_bars: 25
  B:
    prominence_norm: 0.35
    excess_mass_norm: 0.40
    participating_volume_bars: 12
  C:
    prominence_norm: 0.25
    excess_mass_norm: 0.25
    participating_volume_bars: 8

report:
  include_debug_density: true
  include_debug_candidates: true
  include_raw_center_debug: true
```

---

# 7. 核心算法定稿

## 7.1 Volume-bar 归一化

默认：

```text
volume_bar_size_btc = 100
```

构造方式：

```text
1. 按时间顺序读取成交；
2. 累积 qty；
3. 达到 100 BTC 后关闭一根 volume bar；
4. bar 内统计 price_bin 成交量；
5. 归一化为 bar_internal_share；
6. 根据 bar 时间赋予 time_weight；
7. 加入 A[p]。
```

若单笔成交跨过多个 volume bar：

```text
按剩余 bar 容量切分该笔成交的 qty；
保持价格不变；
分配到多个 volume bar。
```

---

## 7.2 价格桶

```text
price_bin = round(price / 50) * 50
```

内部计算桶宽：

```text
internal_bin_width_usd = 50
```

---

## 7.3 时间权重

```text
0 ~ 7d      = 1.00
7 ~ 30d     = 0.75
30 ~ 90d    = 0.35
```

权重按成交所属 volume bar 的结束时间计算。

---

## 7.4 成交接受密度

```text
A[p] += time_weight(bar) × bar_internal_share[p]
```

---

## 7.5 轻平滑

```text
A_smooth[i] =
0.25 × A[i-1]
+ 0.50 × A[i]
+ 0.25 × A[i+1]
```

只做一轮平滑。

---

## 7.6 峰值、盆地与证据

峰值识别：

```text
A_smooth[i] > A_smooth[i-1]
A_smooth[i] >= A_smooth[i+1]
```

左右低谷：

```text
left_valley
right_valley
saddle_level = max(left_valley_density, right_valley_density)
```

峰值凸显度：

```text
prominence_raw = peak_density - saddle_level
prominence_norm = prominence_raw / max_peak_density
```

超额成交质量：

```text
excess_mass_raw =
Σ max(0, A_smooth[p] - saddle_level)
for p inside basin

excess_mass_norm =
excess_mass_raw / max_excess_mass_among_candidates
```

---

# 8. 250 USD 输出吸附

主输出中心：

```text
display_center = round(raw_center / 250) * 250
```

主输出带：

```text
display_band = [display_center - 125, display_center + 125]
```

同档合并：

```text
1. 先按 evidence_grade；
2. 再按 excess_mass_norm；
3. 再按 prominence_norm；
4. 保留最强者；
5. 其余进入 debug_candidates。
```

主输出不得显示：

```text
raw_center
raw_basin_low
raw_basin_high
raw_density_peak
```

这些只允许进入 debug 文件。

---

# 9. 证据等级定稿

## 9.1 基础可输出门槛

```text
prominence_norm >= 0.25
excess_mass_norm >= 0.25
participating_volume_bars >= 8
100 <= basin_width_usd <= 750
distance_from_current >= 250
data_quality_state in [OK, DEGRADED_MINOR]
```

## 9.2 A

```text
prominence_norm >= 0.55
excess_mass_norm >= 0.60
participating_volume_bars >= 25
basin_width_usd <= 500
data_quality_state == OK
evidence_type != RECENT_ONLY
```

## 9.3 B

```text
prominence_norm >= 0.35
excess_mass_norm >= 0.40
participating_volume_bars >= 12
basin_width_usd <= 750
data_quality_state in [OK, DEGRADED_MINOR]
```

## 9.4 C

```text
prominence_norm >= 0.25
excess_mass_norm >= 0.25
participating_volume_bars >= 8
basin_width_usd <= 750
data_quality_state in [OK, DEGRADED_MINOR]
```

C 默认 debug only。  
只有该侧无 A/B 时，允许输出最近一个 C，并标记：

```text
weak_only = true
```

---

# 10. 证据类型定稿

## 10.1 FRESH_CONFIRMED

```text
90d 中存在候选盆地；
60d 中同区域也存在候选盆地；
两者 display_center 相同或 raw_center 差距 <= 250。
```

## 10.2 MEMORY_VALID

```text
90d 中存在至少 B 级强度的候选盆地；
60d 支持较弱或不存在；
不得因 60d 不支持而过滤；
但不能挤掉近处 A/B 点位。
```

## 10.3 RECENT_ONLY

```text
60d 中存在候选盆地；
90d 支持较弱；
最高只能 B；
必须满足 B 级阈值才可主输出。
```

## 10.4 WEAK

```text
证据不足；
只进入 debug；
不进入主输出。
```

---

# 11. 排序与主输出规则

每侧最多：

```text
max_targets_each_side = 3
```

规则：

```text
1. 主输出优先 A/B；
2. 按 distance_usd 从近到远；
3. 同 display_center 只保留一个；
4. C 不得挤掉 A/B；
5. 若该侧没有 A/B，允许输出最近一个 C；
6. RECENT_ONLY 不得给 A；
7. MEMORY_VALID 不因 60d 缺失而过滤，但不能越过近处有效 A/B。
```

---

# 12. Data Quality 定稿

状态：

```text
OK
DEGRADED_MINOR
DEGRADED_MAJOR
INVALID
```

## 12.1 OK

```text
history coverage >= 98%
fresh coverage >= 98%
最近 7 个 closed days 无缺失
checksum_failed = 0
schema_failed = 0
duplicate_conflict = 0
```

允许输出 A/B/C。

## 12.2 DEGRADED_MINOR

```text
history coverage >= 90%
fresh coverage >= 90%
最近 3 个 closed days 无缺失
无 checksum_failed 被使用
schema_failed = 0
缺失非连续或不超过 2 个自然日
```

允许输出 B/C，禁止 A。

## 12.3 DEGRADED_MAJOR

```text
history coverage >= 75%
fresh coverage >= 75%
或最近 3 个 closed days 有缺失
或存在连续 3~5 天缺失
或部分 checksum 缺失但文件可解析
```

主输出 targets 为空，只生成 debug report 与 warnings。

## 12.4 INVALID

```text
history coverage < 75%
fresh coverage < 75%
连续缺失 > 5 天
checksum_failed 文件无法替代
schema_failed 文件无法替代
历史密度库无法构建
```

模型不运行主输出，只输出数据错误与修复建议。

---

# 13. 主输出 JSON

```json
{
  "factor_name": "KPF-F",
  "factor_version": "v1.01",
  "run_mode": "LOCAL_HISTORY_FILE_ANALYSIS",
  "symbol": "BTCUSDT",
  "market": "BINANCE_USD_M_FUTURES",
  "data_type": "aggTrades",
  "as_of_time": "2026-05-25T00:00:00Z",
  "effective_end_date": "2026-05-24",
  "current_price": 68420,
  "output_price_step_usd": 250,
  "targets_above": [
    {
      "display_center": 68750,
      "display_band": [68625, 68875],
      "distance_usd": 330,
      "evidence_grade": "A",
      "evidence_type": "FRESH_CONFIRMED",
      "weak_only": false,
      "evidence": {
        "prominence_norm": 0.62,
        "excess_mass_norm": 0.71,
        "participating_volume_bars": 48,
        "basin_width_usd": 300
      }
    }
  ],
  "targets_below": [
    {
      "display_center": 68000,
      "display_band": [67875, 68125],
      "distance_usd": 420,
      "evidence_grade": "B",
      "evidence_type": "MEMORY_VALID",
      "weak_only": false,
      "evidence": {
        "prominence_norm": 0.49,
        "excess_mass_norm": 0.58,
        "participating_volume_bars": 31,
        "basin_width_usd": 250
      }
    }
  ],
  "data_quality": {
    "state": "OK",
    "history_days_required": 90,
    "history_days_verified": 90,
    "fresh_days_required": 60,
    "fresh_days_verified": 60,
    "coverage_ratio_history": 1.0,
    "coverage_ratio_fresh": 1.0,
    "missing_dates": [],
    "checksum_failed_files": [],
    "schema_failed_files": [],
    "duplicate_count": 0,
    "duplicate_conflict_count": 0,
    "timestamp_unit_detected": "milliseconds"
  },
  "warnings": []
}
```

---

# 14. 必需报告文件

每次运行至少生成：

```text
kpf_snapshot.json
kpf_report.md
kpf_targets.csv
kpf_data_audit.json
kpf_debug_candidates.csv
kpf_debug_density.csv
```

报告目录：

```text
output/reports/YYYYMMDD_HHMMSS/
```

---

# 15. 当前 v1.01 设计文档尚未完成的落地细节

本文档不是完整代码级实现规格，因此以下内容**故意不在设计稿内完全展开**。  
下一步 Codex plan 计划轮必须补齐这些内容，然后才能进入 `/goal` 落地执行。

## 15.1 类与函数边界

需要在计划轮补齐：

```text
1. ConfigLoader
2. FilePlanner
3. LocalInventoryScanner
4. BinanceVisionDownloader
5. ChecksumVerifier
6. AggTradesParser
7. ManifestStore
8. CacheManager
9. VolumeBarBuilder
10. DensityBuilder
11. BasinExtractor
12. EvidenceAssigner
13. TargetRanker
14. ReportWriter
15. SelfAuditRunner
16. ReplayEvaluator
```

每个模块需要明确：

```text
输入
输出
异常处理
读写哪些文件
是否允许联网
是否允许覆盖文件
日志字段
最小单元测试
```

---

## 15.2 CSV / ZIP parser 兼容细节

计划轮必须补齐：

```text
1. futures aggTrades 是否有 header；
2. spot aggTrades 是否有 header；
3. 字段数量变化如何兼容；
4. timestamp 毫秒/微秒如何识别；
5. decimal 价格与数量使用 Decimal 还是 float；
6. 大文件是否分块读取；
7. 解析失败时样本行如何输出到 audit。
```

---

## 15.3 current_price 来源

计划轮必须明确：

```text
1. 默认 current_price 来自最新已加载成交记录；
2. 用户可通过 --current-price 覆盖；
3. 若使用 override，report 必须写明 current_price_source = USER_OVERRIDE；
4. 若无成交数据且无 override，不允许运行主输出。
```

---

## 15.4 下载策略

计划轮必须补齐：

```text
1. 最大并发数；
2. 最大重试次数；
3. 超时设置；
4. 临时文件命名；
5. 下载失败隔离；
6. 已校验文件跳过；
7. 是否允许 monthly fallback；
8. HEAD 失败如何处理；
9. .CHECKSUM 缺失如何降级。
```

---

## 15.5 缓存策略

计划轮必须补齐：

```text
1. parsed cache 格式；
2. density cache 格式；
3. manifest schema；
4. cache key；
5. cache 失效规则；
6. 参数变化后是否自动重算；
7. 如何避免旧缓存污染新配置。
```

---

## 15.6 错误码和退出码

计划轮必须补齐：

```text
0 = success
1 = data degraded but report generated
2 = invalid data, no targets
3 = download failure
4 = parser failure
5 = config error
```

可调整，但必须有明确规范。

---

## 15.7 最小验收数据与单元测试

计划轮必须设计：

```text
1. toy aggTrades csv；
2. checksum 成功与失败样例；
3. 缺失日期样例；
4. 单桶尖峰样例；
5. 两个候选吸附到同一 250 档样例；
6. DEGRADED_MINOR / DEGRADED_MAJOR / INVALID 样例；
7. 无 A/B 但有 C 的 weak_only 样例。
```

---

## 15.8 Replay 验证实现

设计稿只规定 replay 原则。  
计划轮必须补齐：

```text
1. replay 采样频率；
2. future_eval_bars = 20 的实现方式；
3. NO_REPRICING 样本处理；
4. realized_acceptance_center 计算；
5. VP baseline 对比输出；
6. grade calibration 报告。
```

---

# 16. 下一步工作模型必须完成的 Plan 轮任务

下一步工作模型在 Codex plan 模式中必须输出：

```text
1. 文件结构；
2. 模块拆分；
3. 每个模块输入/输出；
4. 数据类或 schema；
5. CLI 命令设计；
6. 错误处理策略；
7. 缓存策略；
8. 下载策略；
9. 测试策略；
10. 最小可运行版本范围；
11. 第一阶段实现目标；
12. 哪些内容暂不实现；
13. 验收清单。
```

Plan 轮不得直接开始大规模编码。  
Plan 轮需要把 v1.01 设计稿转换为工程可执行计划。

---

# 17. 幻觉审查

## 17.1 不假设数据总是完整

文档明确：

```text
missing_dates
checksum_failed_files
schema_failed_files
coverage_ratio
data_quality_state
```

数据不足时必须降级或不输出。

## 17.2 不假设 REST 能拉 90 天历史

文档明确历史大样本走 Binance Vision 文件。

## 17.3 不把 KPF 输出解释成支撑压力

文档明确禁止支撑/压力命名。

## 17.4 不输出概率

A/B/C 只代表证据强弱，不代表到达概率或胜率。

## 17.5 不伪精确

主输出强制 250 USD 档位。

## 17.6 不引入外源结构

禁止 GEX、Gamma、strike、盘口墙、整数位、斐波那契。

## 17.7 不伪装真实回测已完成

机制模拟成绩不能替代真实 Binance 历史 replay。  
真实 replay 仍是落地后的必要验证任务。

---

# 18. 规则闭合审查

已闭合：

```text
1. 输入闭合；
2. 数据质量闭合；
3. 算法闭合；
4. 输出闭合；
5. 数据缺失失败路径闭合；
6. 证据等级闭合；
7. 证据类型闭合；
8. 250 USD 输出闭合；
9. 独立模块边界闭合。
```

未在本文档内事无巨细展开，但要求下一计划轮补齐：

```text
1. 类/函数接口；
2. parser 兼容细节；
3. cache schema；
4. 下载并发策略；
5. 单元测试样例；
6. replay 工程细节；
7. CLI 与退出码。
```

---

# 19. 最终定义

> **KPF-F v1.01 是一个本地运行的独立空间目标模块。它基于 Binance BTCUSDT 历史 aggTrades/trades 文件，自动规划并补齐最近 90 天历史成交数据，经过 checksum、schema、覆盖率和去重校验后，构造 volume-bar 归一化的成交接受密度地形；再通过峰值凸显度、超额成交质量和 60 天证据类型标注，输出当前价格上下吸附到 250 USD 档位的候选再均衡目标点位，并生成完整 JSON、Markdown、CSV 和数据审计报告。KPF 不参与方向判断、不触发交易、不进入主模型硬评分。**

---

# 20. 文档状态

```text
文档版本：KPF-F v1.01-supplemented
状态：本地程序版设计补充定稿稿
是否改变 v1.0 因子逻辑：否
是否补齐本地数据自动化流程：是
是否明确未完成工程细节：是
是否要求下一 plan 轮补齐落地细节：是
是否可作为 Codex plan 轮输入：是
```
