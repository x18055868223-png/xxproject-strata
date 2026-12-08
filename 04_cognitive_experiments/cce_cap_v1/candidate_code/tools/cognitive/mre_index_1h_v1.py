"""Minimal pure-Deribit `btc_usd` 1h closed index series validator & RV helper for MRE-V1.

Matches `MEBO-MRE V1` (`mre_fhs_har_1h_dow@1.0.0`) data-feed contract verbatim:
  - Venue / index: Deribit `btc_usd` hourly closed index points (no external exchange).
  - Official public endpoint: `public/get_funding_rate_history?instrument_name=BTC-PERPETUAL`
    (`item["timestamp"]` exact UTC hour ms, `item["index_price"]` official `btc_usd` index).
  - Window: 28 days = 672 consecutive hourly return intervals (673 hourly timestamps).
  - Realized vol formula (uncentered 2nd moment, annualized):
      RV_H = sqrt((365 * 24 / H) * sum_{k=1}^{H} (ln(I_k / I_{k-1}))^2),  H in {24, 168, 336, 672}.
  - Strictly fail-closed on gaps, conflicts, future leakage, or stale trailing bar.
"""
from __future__ import annotations

import http.client
import json
import math
import ssl
import time
from typing import Any, Mapping, Sequence
from urllib.parse import urlencode, urlparse

HOUR_MS = 3_600_000
YEAR_HOURS = 365.0 * 24.0
REQUIRED_INTERVALS = 672
REQUIRED_POINTS = REQUIRED_INTERVALS + 1  # 673 consecutive exact UTC hourly timestamps
HORIZONS = (24, 168, 336, 672)
MAINNET_BASE_URL = "https://www.deribit.com"
INDEX_1H_SCHEMA = "deribit_btc_usd_index_1h@1.0"
FUNDING_CHUNK_DAYS = 10  # Deribit caps single query at ~720 rows; 10d = 240 rows safely.


def _strict_int_ms(val: Any) -> int | None:
    if isinstance(val, bool):
        return None
    if isinstance(val, int):
        return val if val > 0 else None
    if isinstance(val, float) and math.isfinite(val) and val.is_integer() and val > 0:
        return int(val)
    return None


def _strict_pos_float(val: Any) -> float | None:
    if isinstance(val, (bool, str)) or val is None:
        return None
    try:
        f = float(val)
    except (TypeError, ValueError):
        return None
    return f if (math.isfinite(f) and f > 0.0) else None


def compute_mre_rvs_from_bars(
    bars: Sequence[Any],
    *,
    cutoff_ms: int,
    reject_future: bool = True,
    max_trailing_age_ms: int = HOUR_MS - 1,
) -> dict[str, Any]:
    """Validate 673 consecutive closed UTC 1h `btc_usd` index points <= `cutoff_ms` and compute RV_H.

    At a `16:00:14Z` decision clock, `max_trailing_age_ms = 3_599_999` requires the `16:00:00Z`
    closed hourly index point (`I_672`), matching the exact MEBO-MRE V1 `16:00:00Z` cutoff without
    silently shifting the window backward by an hour.
    """
    if not isinstance(cutoff_ms, int) or isinstance(cutoff_ms, bool) or cutoff_ms <= 0:
        return {"ok": False, "reason": "invalid_cutoff_ms"}
    if not isinstance(bars, Sequence) or isinstance(bars, (str, bytes)):
        return {"ok": False, "reason": "invalid_bars_container"}

    by_ts: dict[int, float] = {}
    for row in bars:
        if isinstance(row, Mapping):
            t_raw = row.get("ts_ms", row.get("timestamp"))
            p_raw = row.get("index_price", row.get("price"))
        elif isinstance(row, (list, tuple)) and len(row) >= 2:
            t_raw, p_raw = row[0], row[1]
        else:
            return {"ok": False, "reason": "malformed_1h_bar_row"}
        ts = _strict_int_ms(t_raw)
        px = _strict_pos_float(p_raw)
        if ts is None or px is None:
            return {"ok": False, "reason": "non_finite_or_non_positive_1h_bar"}
        if ts % HOUR_MS != 0:
            return {"ok": False, "reason": f"non_hour_aligned_ts:{ts}"}
        if ts > cutoff_ms:
            if reject_future:
                return {"ok": False, "reason": f"future_1h_bar_leak:{ts}>{cutoff_ms}"}
            continue
        prev = by_ts.get(ts)
        if prev is not None and abs(prev - px) > 1e-9:
            return {"ok": False, "reason": f"conflicting_duplicate_1h_bar:{ts}"}
        by_ts[ts] = px

    if len(by_ts) < REQUIRED_POINTS:
        return {"ok": False, "reason": f"insufficient_1h_bars:{len(by_ts)}<{REQUIRED_POINTS}"}

    ordered = sorted(by_ts.items())
    window = ordered[-REQUIRED_POINTS:]
    last_ts, last_px = window[-1]
    age_ms = cutoff_ms - last_ts
    if age_ms > max_trailing_age_ms:
        return {"ok": False, "reason": f"stale_last_1h_bar_age_ms:{age_ms}>{max_trailing_age_ms}"}

    for k in range(1, len(window)):
        gap = window[k][0] - window[k - 1][0]
        if gap != HOUR_MS:
            return {"ok": False, "reason": f"missing_1h_bar_gap_ms:{gap}@ts={window[k - 1][0]}"}

    sq_rets = [math.log(window[k][1] / window[k - 1][1]) ** 2 for k in range(1, len(window))]
    rvs: dict[str, float] = {}
    for h, key in ((24, "rv1h_1d_ann"), (168, "rv1h_7d_ann"), (336, "rv1h_14d_ann"), (672, "rv1h_28d_ann")):
        rvs[key] = math.sqrt((YEAR_HOURS / h) * sum(sq_rets[-h:]))

    return {
        "ok": True,
        "reason": None,
        "first_ts_ms": window[0][0],
        "last_ts_ms": last_ts,
        "last_index_price_usd": last_px,
        "trailing_age_ms": age_ms,
        "interval_count": REQUIRED_INTERVALS,
        "point_count": REQUIRED_POINTS,
        **rvs,
    }


def validate_index_1h_payload(payload: Any, *, cutoff_ms: int) -> dict[str, Any]:
    """Validate a frozen `deribit_btc_usd_index_1h@1.0` mapping and return computed RV_H."""
    if not isinstance(payload, Mapping):
        return {"ok": False, "reason": "missing_or_invalid_mre_input_1h"}
    if payload.get("schema") != INDEX_1H_SCHEMA:
        return {"ok": False, "reason": f"invalid_index_1h_schema:{payload.get('schema')!r}"}
    if payload.get("venue") != "Deribit" or payload.get("index_name") != "btc_usd":
        return {"ok": False, "reason": "invalid_index_1h_venue_or_index"}
    bars = payload.get("points")
    if not isinstance(bars, list):
        return {"ok": False, "reason": "missing_index_1h_points"}
    fetched_ms = payload.get("fetched_at_ms")
    fetched_int: int | None = None
    if fetched_ms is not None:
        fetched_int = _strict_int_ms(fetched_ms)
        if fetched_int is None:
            return {"ok": False, "reason": "invalid_index_1h_fetched_at_ms"}
    res = compute_mre_rvs_from_bars(bars, cutoff_ms=cutoff_ms, reject_future=True)
    if res.get("ok") and fetched_int is not None and fetched_int < int(res["last_ts_ms"]):
        return {"ok": False, "reason": f"index_1h_fetched_before_last_bar:{fetched_int}<{res['last_ts_ms']}"}
    return res


def fetch_deribit_index_1h_window(
    *,
    cutoff_ms: int,
    base_url: str = MAINNET_BASE_URL,
    timeout_s: float = 5.0,
    cooldown_path: str | None = None,
    lane: str = "background",
    min_interval_s: float | None = None,
    ssl_context: ssl.SSLContext | None = None,
    lookback_hours: int = REQUIRED_INTERVALS + 2,
) -> dict[str, Any]:
    """Non-throwing chunked Deribit `public/get_funding_rate_history` collector for 28d 1h index bars.

    Uses lane-isolated cooldown (`astra_deribit_cooldown_v1`, default `lane="background"`) so any 429
    never interferes with foreground execution/dealing. Returns `{"ok": False, ...}` on any failure.
    """
    try:
        try:
            from .. import astra_deribit_cooldown_v1 as cooldown
        except ImportError:
            import astra_deribit_cooldown_v1 as cooldown
    except Exception:
        cooldown = None

    parsed = urlparse(base_url.strip())
    scheme = parsed.scheme.lower()
    host = parsed.hostname or "www.deribit.com"
    port = parsed.port or (443 if scheme == "https" else 80)
    base_path = parsed.path.rstrip("/")

    end_hour_ms = (cutoff_ms // HOUR_MS) * HOUR_MS
    start_ms = end_hour_ms - max(REQUIRED_INTERVALS, int(lookback_hours)) * HOUR_MS
    chunk_ms = FUNDING_CHUNK_DAYS * 24 * HOUR_MS
    by_ts: dict[int, float] = {}

    cd_target = cooldown.resolve_path(cooldown_path) if (cooldown is not None and hasattr(cooldown, "resolve_path")) else cooldown_path
    eff_interval_s = (1.05 if lane == "background" else 0.15) if min_interval_s is None else float(min_interval_s)
    fg_active_fn = getattr(cooldown, "foreground_active", None) if cooldown is not None else None

    cur = start_ms
    try:
        while cur <= end_hour_ms:
            nxt = min(cur + chunk_ms, end_hour_ms + 1)
            if cooldown is not None and cd_target:
                now_ms = int(time.time() * 1000)
                if lane == "background" and callable(fg_active_fn) and fg_active_fn(cd_target, now_ms=now_ms):
                    return {"ok": False, "reason": "foreground_active_yield"}
                rem = cooldown.remaining_ms(cd_target, now_ms=now_ms, lane=lane)
                if rem > 0:
                    return {"ok": False, "reason": f"{lane}_cooldown_active:{rem}ms"}
                cooldown.reserve_slot(cd_target, min_interval_s=eff_interval_s, max_wait_s=5.0, priority=lane)
            qs = urlencode({
                "instrument_name": "BTC-PERPETUAL",
                "start_timestamp": cur,
                "end_timestamp": nxt,
            })
            path = f"{base_path}/api/v2/public/get_funding_rate_history?{qs}"
            conn: http.client.HTTPConnection | None = None
            try:
                if scheme == "https":
                    conn = http.client.HTTPSConnection(host, port, timeout=timeout_s, context=ssl_context)
                else:
                    conn = http.client.HTTPConnection(host, port, timeout=timeout_s)
                conn.request("GET", path, headers={"Accept": "application/json", "Connection": "close"})
                resp = conn.getresponse()
                raw = resp.read().decode("utf-8", errors="replace")
                if resp.status == 429:
                    if cooldown is not None and cd_target:
                        cooldown.record_cooldown(
                            cd_target,
                            cooldown_until_ms=int(time.time() * 1000) + 15_000,
                            source="mre_index_1h_v1",
                            reason="DERIBIT_HTTP_429",
                            lane=lane,
                        )
                    return {"ok": False, "reason": "deribit_http_429"}
                if resp.status >= 400:
                    return {"ok": False, "reason": f"deribit_http_{resp.status}"}
                body = json.loads(raw)
                if isinstance(body, Mapping) and body.get("error"):
                    return {"ok": False, "reason": f"deribit_rpc_error:{body['error']}"}
                rows = body.get("result") if isinstance(body, Mapping) else body
                if not isinstance(rows, list):
                    return {"ok": False, "reason": "malformed_funding_history_result"}
                for item in rows:
                    if not isinstance(item, Mapping):
                        continue
                    ts = _strict_int_ms(item.get("timestamp"))
                    px = _strict_pos_float(item.get("index_price"))
                    if ts is None or px is None or ts > cutoff_ms or ts % HOUR_MS != 0:
                        continue
                    prev = by_ts.get(ts)
                    if prev is not None and abs(prev - px) > 1e-9:
                        return {"ok": False, "reason": f"conflicting_duplicate_1h_bar:{ts}"}
                    by_ts[ts] = px
            finally:
                if conn is not None:
                    try:
                        conn.close()
                    except Exception:
                        pass
            cur = nxt
    except Exception as exc:
        return {"ok": False, "reason": f"fetch_error:{type(exc).__name__}:{exc}"}

    points = [[ts, px] for ts, px in sorted(by_ts.items())]
    payload = {
        "schema": INDEX_1H_SCHEMA,
        "venue": "Deribit",
        "index_name": "btc_usd",
        "endpoint": "public/get_funding_rate_history",
        "instrument_name": "BTC-PERPETUAL",
        "fetched_at_ms": max(cutoff_ms, int(time.time() * 1000)),
        "points": points,
    }
    check = validate_index_1h_payload(payload, cutoff_ms=cutoff_ms)
    if not check["ok"]:
        return {"ok": False, "reason": check["reason"], "payload": payload}
    return {"ok": True, "reason": None, "payload": payload, "rvs": check}
