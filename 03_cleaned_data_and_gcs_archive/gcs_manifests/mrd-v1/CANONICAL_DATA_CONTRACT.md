# MRD v1 Canonical Data Contract

Version: `mrd-v1` (2026-12-01). Zero-budget, single-user private non-production research contract.

## 1. GCS Bucket & Prefix Layout
- **Custody (`gs://xxproject`)**:
  - `raw/binance_vision_spot_1m/mrd-v1/BTCUSDT-1m-YYYY-MM.zip` & `.zip.CHECKSUM`
  - `raw/deribit_existing/mrd-v1/deribit_delivery_raw.json`
  - `canonical/mrd-v1/binance_spot_1m/BTCUSDT-1m-YYYY-MM.parquet` (72 months `[2020-11..2026-10]`)
  - `canonical/mrd-v1/deribit_existing/*.parquet`
  - `manifests/mrd-v1/*`
- **Dev (`gs://xxproject-dev-6c995ebf83`)**:
  - `snapshots/dev-mrd-v1/` (strictly Dev `(2022-11-01T08:00:00Z, 2025-03-09T08:00:00Z]`, zero `2020-11..2022-10`, zero Confirm/Holdout/Embargo)
  - `snapshots/synth-canary-20261201/` (synthetic-only canary & code bundle)
- **Runs (`gs://xxproject-runs-6c995ebf83`)**:
  - `runs/<run_id>/` (synthetic & Colab template verification outputs/checkpoints; zero credentials)

## 2. Canonical Schemas & Timestamp Semantics
- **Binance Spot 1m (`binance_spot_1m`)**:
  - Columns: `open_time_utc`, `available_ts_utc`, `open`, `high`, `low`, `close`, `volume`, `quote_asset_volume`, `num_trades`, `taker_buy_base_asset_volume`, `taker_buy_quote_asset_volume`.
  - Unit normalization: Unix integer `>= 1e15` (`2025-01-01+`) decoded as microseconds (`us`), `1e12 <= ts < 1e15` decoded as milliseconds (`ms`); stored as `Datetime(time_unit='us', time_zone='UTC')`.
  - Bar causality: `available_ts_utc = open_time_utc + 60s`. Decision at `T_d = 08:00:00Z` may only read `available_ts_utc <= T_d` (i.e., bar opening `07:59` closing `08:00`). Bar opening `08:00` (`available_ts_utc = 08:01:00Z`) NEVER backfills `08:00`.
  - Quote currency: `USDT` (explicitly NOT USD official index).
  - Integrity invariants: `open,high,low,close > 0`, `low <= min(open,close) <= max(open,close) <= high`, `volume >= 0`, `0 <= taker_buy_base <= volume`, `0 <= taker_buy_quote <= quote_asset_volume`, `num_trades >= 0`, zero duplicate `available_ts_utc`, missing bars left missing (never forward-filled).
- **Deribit Delivery (`deribit_delivery`)**:
  - Columns: `delivery_date`, `delivery_ts_utc`, `delivery_price` (`USD`). Terminal settlement **label only**, never a decision-time feature.
- **Deribit 1h Index (`deribit_index_1h`) & 1m Trade-Triggered Proxy (`deribit_index_1m_sample`) & TWAP Sample (`twap_windows_1m`)**:
  - `deribit_index_1h` `available_ts_utc` is the exchange message timestamp (`UTC`), not an independent ingestion timestamp; 1h aggregation cannot be treated as 1m continuous index.
  - `deribit_index_1m_sample` & `twap_windows_1m` are trade-triggered proxies (`floor(trade_ts) + 60s`), explicitly carrying no-trade gaps (`max_gap_s`, `trade_count`) and never substituting for official 4s index path.

## 3. M0 Proxy & Virtual Boundary Contract
- **M0** = `BTCUSDT` spot proxy (`USDT`-quoted). No M1/M2 multi-exchange synthesis in MRD v1.
- Virtual boundaries (`K = A_t * exp(k * sigma_t * sqrt(tau))` or fixed grids) and intrinsic payoff labels use strictly causal inputs and official delivery `D_T`. They do NOT represent historical option quotes, IV, Skew, OI, Gamma, or net PnL.
- Missing bars during evaluation windows yield `UNKNOWN`, never `"safe"`.
