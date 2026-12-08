# KPF-F v1.03 Local History File Analysis

KPF-F is a local, auditable history-file analysis program. It reads Binance
USD-M futures BTCUSDT `aggTrades` daily files, validates local data quality,
builds volume-normalized trade acceptance density, and emits 250 USD bucketed
candidate rebalancing target areas.

KPF-F is not a trading system, not a direction model, not an account connector,
and not an FMZ or WebSocket program. A/B/C grades describe local evidence
strength only.

## Run

```bash
python kpf_runner.py --config config/kpf_config.yaml --as-of now
python kpf_runner.py --config config/kpf_config.yaml --as-of 2026-05-25T00:00:00Z
python kpf_runner.py --config config/kpf_config.yaml --as-of 2026-05-25T00:00:00Z --no-download --current-price 68420
```

By default the program plans the latest closed daily file before `as_of` and
uses a 90 day history window plus a 60 day fresh evidence window.

## 中文本地工作流入口

Windows 上优先使用 PowerShell 向导：

```powershell
.\run_kpf_cn.ps1
.\run_kpf_cn.ps1 -Mode auto
.\run_kpf_cn.ps1 -Mode status
.\run_kpf_cn.ps1 -AsOf now -DownloadBatchSize 14 -CacheBatchSize 7
```

无参数启动 `.\run_kpf_cn.ps1` 会进入 1/2/3 中文菜单，并在流程结束后
自动等待 Enter，适合双击或从新 PowerShell 窗口启动。命令模式默认不暂停；
需要保留窗口时可加 `-Pause`，不希望菜单模式暂停时可加 `-NoPause`。

也可以直接使用 Python 菜单应用：

```bash
python kpf_operator.py
python kpf_operator.py --mode auto --config config/kpf_config.yaml --as-of now
python kpf_operator.py --mode status --config config/kpf_config.yaml --as-of now
python kpf_operator.py --mode quick-test --history-days 3 --fresh-confirm-days 3 --skip-remote-probe
```

`auto` 会按中文流程自动闭环：判断最新日期、探测 Binance Vision
最新发布截至、检查本地数据目录、分批补齐 90 天窗口、分批构建日级
解析缓存、按窗口重切成交量柱、运行模型并生成交付物，同时生成中文全量分析
HTML/PDF。默认每轮下载 14 天、每轮缓存 7 天，每轮后都会复验剩余文件与缓存状态；
若外部源尚未发布最新 closed day，会记录发布截至日并使用最新完整可用窗口。

`status` 只检查外部源、本地 verified/raw 文件、90 天窗口、日级解析缓存和窗口成交量柱缓存，
不会下载或生成模型交付物。`quick-test` 使用小窗口验证同一条数据处理链路
和交付物结构，适合确认本地程序可运行。

标准交付物包含主输出、审计文件和 v1.03 关键价位证据轴：

```text
kpf_snapshot.json
kpf_report.md
kpf_targets.csv
kpf_key_price_axis.json
kpf_key_price_axis.csv
kpf_data_audit.json
kpf_debug_candidates.csv
kpf_debug_density.csv
kpf_full_analysis_zh_<REPORT_ID>.html
kpf_full_analysis_zh_<REPORT_ID>.pdf
```

中文入口会额外在同一个报告目录生成：

```text
kpf_operator_summary_zh.md
```

并在 `kpf_workspace/logs/` 写入 `kpf_operator_workflow_<REPORT_ID>.json`。
中文摘要只解释本地闭环和“再均衡目标观察区域”的证据强弱，不改变标准
JSON / Markdown / CSV 的模型语义。

For large real-data verification, prepare files in small resumable batches:

```bash
python kpf_runner.py --config config/kpf_config.yaml --mode prepare --as-of 2024-04-01T00:00:00Z --download-batch-size 7
python kpf_runner.py --config config/kpf_config.yaml --mode prepare --as-of now --download-batch-size 3 --download-order latest
python kpf_runner.py --config config/kpf_config.yaml --as-of 2026-05-25T00:00:00Z --history-days 3 --fresh-confirm-days 3 --no-download
python kpf_runner.py --config config/kpf_config.yaml --mode build-cache --as-of 2024-04-01T00:00:00Z --cache-batch-size 3
python kpf_runner.py --config config/kpf_config.yaml --mode status --as-of 2024-04-01T00:00:00Z
python kpf_runner.py --config config/kpf_config.yaml --as-of 2024-04-01T00:00:00Z --no-download
```

Repeat the `prepare` command until `remaining_count` is `0`, then run the
`build-cache` command until `remaining_cache_count` is `0`. The cache step
first writes reusable per-day parsed trade files, then re-cuts the requested
window's volume bars from those day caches. The final report command can reuse
that derived window cache and avoids a long one-shot raw zip parse.
During `build-cache`, the program writes live heartbeat data to
`cache_progress.json` inside the active `volume_bars_*` cache directory. The
Chinese status command displays the current processing date, parsed row count,
cached trade count, window re-cut bar count, and latest heartbeat so a long
real-data cache build does not look stalled. Stale `*.tmp` files and stale `cache_build.lock` files
older than one hour are removed at the beginning of a cache batch and recorded
in the batch summary.
When a newest daily file is not yet published by the remote source, `prepare`
records it as `remote_missing` and skips it for
`remote_missing_cooldown_hours` so the next small batch can keep filling older
missing dates instead of repeatedly stalling on the same unavailable day.
For quick structure validation, use a tiny window such as
`--history-days 3 --fresh-confirm-days 3`; this exercises the same parser,
volume-bar, density, target, report, and self-audit path without parsing a full
90 day window.

## Data Layout

```text
kpf_workspace/
  data/raw/binance/futures_um/aggTrades/BTCUSDT/daily/
  data/verified/binance/futures_um/aggTrades/BTCUSDT/
  data/cache/parsed/daily_trades/
  data/cache/parsed/volume_bars_*/
  output/reports/YYYYMMDD_HHMMSS/
  logs/
```

The phase 1 primary source is:

```text
https://data.binance.vision/data/futures/um/daily/aggTrades/{symbol}/{symbol}-aggTrades-{YYYY-MM-DD}.zip
```

The corresponding `.CHECKSUM` file is used when available. Missing checksum
metadata is audited and prevents A-grade output.

## Outputs

Each successful run creates:

```text
kpf_snapshot.json
kpf_report.md
kpf_targets.csv
kpf_key_price_axis.json
kpf_key_price_axis.csv
kpf_data_audit.json
kpf_debug_candidates.csv
kpf_debug_density.csv
```

Main outputs never include raw basin centers. Raw candidate detail is written
only to debug files.

## v1.03 Key Price Evidence Axis

v1.03 does not change the v1.02 EvidenceAssigner grading rules, the 90 day /
60 day windows, the 250 USD public output step, or the local Binance USD-M
futures `aggTrades` source. It adds a structured Key Price Evidence Axis layer
for report reading and downstream PDF generation.

Every run writes:

```text
kpf_key_price_axis.json
kpf_key_price_axis.csv
```

`kpf_key_price_axis.json` is the authoritative axis source for `kpf_report.md`
and the Chinese PDF analysis script. It contains:

- `primary_targets`: exactly the same primary targets as
  `kpf_snapshot.json` `targets_above` / `targets_below`.
- `top_evidence_nodes`: the strongest display nodes for chart reading only.
  It keeps the primary output limit unchanged, removes overly similar nearby
  display prices, then continues down the ranked candidate list until the
  Top10 evidence layer is filled or no qualified nodes remain.
- `secondary_scaffold`: debug-candidate-derived continuity markers inside
  large gaps between primary targets.
- `combined_axis`: primary targets, Top10 evidence nodes, and scaffold sorted
  by `display_center`.
- `axis_audit`: counts for large gaps, filled gaps, unfilled gaps, and
  scaffold / Top10 deduplication.

Secondary Liquidity Scaffold only explains continuity between primary targets.
It does not enter `targets_above` / `targets_below`, does not upgrade weak
candidates into primary output, and does not represent direction, trade
triggers, reachability, or win-rate claims. Scaffold nodes are deduplicated
inside each primary gap with a default minimum spacing of `750` USD, so nearby
debug candidates such as `72750` and `73000` are not both shown when they carry
mostly overlapping local information.

## v1.02 Evidence Rules

v1.02 keeps the existing data source, volume-bar construction, density
calculation, 90 day history window, 60 day fresh window, and 250 USD public
output buckets. The change is limited to evidence assignment and reporting.

The main output `prominence_norm` and `excess_mass_norm` fields now use robust
normalization. Legacy v1.01-style normalization is preserved only in
`kpf_debug_candidates.csv` for audit comparison. `B_STANDARD` and
`B_COMPENSATED` are both public B-grade outputs; `B_COMPENSATED` is a bounded
evidence channel for high excess mass and high participation when prominence
is slightly below the standard B path.

`MEMORY_VALID` is not proven by `B_COMPENSATED` itself. It must come from a
standard non-compensated A/B strength path; compensation can only upgrade a
candidate after its evidence type is already established. None of these fields
represent direction, trade triggers, reachability, or win-rate claims.

## Common Errors

- `config error`: the YAML config violates phase 1 boundaries.
- `current_price_unavailable`: no trade was parsed and no `--current-price`
  override was provided.
- `INVALID`: too little validated data is available for main output.

## Cache And Replay

`kpf/cache.py` and `kpf/replay.py` define the phase boundaries for later work.
Full replay calibration, monthly fallback, multiple symbols, GUI, database
storage, and spot cross-checks are intentionally outside phase 1.
