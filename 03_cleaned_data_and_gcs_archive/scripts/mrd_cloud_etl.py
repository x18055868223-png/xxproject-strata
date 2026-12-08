"""MRD v1 D2: Idempotent Binance Vision 6y Cloud Shell ETL (fetch, checksum, canonicalize, GCS)."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import shutil
import subprocess
import tempfile
import time
import urllib.request
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

VISION_BASE = "https://data.binance.vision/data/spot/monthly/klines/BTCUSDT/1m"
ALL_72_MONTHS = [
    f"{y:04d}-{m:02d}"
    for y in range(2020, 2027)
    for m in range(1, 13)
    if ("2020-11" <= f"{y:04d}-{m:02d}" <= "2026-10")
]
MISSING_24_MONTHS = [ym for ym in ALL_72_MONTHS if ym <= "2022-10"]


def normalize_ts_us(raw_ts: int) -> int:
    """Convert Binance integer timestamp (13-digit ms or 16-digit us) to UTC microseconds."""
    if raw_ts >= 1_000_000_000_000_000:
        return raw_ts
    if raw_ts >= 1_000_000_000_000:
        return raw_ts * 1_000
    raise ValueError(f"Unexpected timestamp magnitude: {raw_ts}")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def parse_and_validate_zip_rows(zip_path: Path, ym: str) -> tuple[list[tuple], dict[str, Any]]:
    """Parse Binance 1m ZIP CSV, validate OHLC/taker/duplicates/gaps, return canonical rows + stats."""
    rows: list[tuple] = []
    seen: set[int] = set()
    dup_count = 0
    bad_rows = 0
    with zipfile.ZipFile(zip_path, "r") as zf:
        csv_name = next(n for n in zf.namelist() if n.endswith(".csv"))
        with zf.open(csv_name, "r") as raw_fh:
            for rec in csv.reader(io.TextIOWrapper(raw_fh, encoding="utf-8")):
                if not rec or not rec[0].strip().lstrip("-").isdigit():
                    continue
                open_us = normalize_ts_us(int(rec[0]))
                if open_us in seen:
                    dup_count += 1
                    continue
                seen.add(open_us)
                avail_us = open_us + 60_000_000
                o, h, l, c = float(rec[1]), float(rec[2]), float(rec[3]), float(rec[4])
                vol, qvol, ntr = float(rec[5]), float(rec[7]), int(rec[8])
                tb, tq = float(rec[9]), float(rec[10])
                if (
                    min(o, h, l, c) <= 0
                    or l > min(o, c)
                    or h < max(o, c)
                    or vol < 0
                    or qvol < 0
                    or ntr < 0
                    or tb < 0
                    or tb > vol + 1e-12
                    or tq < 0
                    or tq > qvol + 1e-9
                ):
                    bad_rows += 1
                rows.append((open_us, avail_us, o, h, l, c, vol, qvol, ntr, tb, tq))
    rows.sort(key=lambda r: r[1])
    if dup_count or bad_rows or not rows:
        raise ValueError(f"{ym}: validation failed dup={dup_count} bad={bad_rows} rows={len(rows)}")
    gaps = sum(1 for i in range(1, len(rows)) if rows[i][1] - rows[i - 1][1] > 60_000_000)
    min_dt = datetime.fromtimestamp(rows[0][1] / 1e6, tz=timezone.utc)
    max_dt = datetime.fromtimestamp(rows[-1][1] / 1e6, tz=timezone.utc)
    return rows, {
        "month": ym,
        "rows": len(rows),
        "duplicates": dup_count,
        "bad_rows": bad_rows,
        "gap_events": gaps,
        "min_available_utc": min_dt.isoformat(),
        "max_available_utc": max_dt.isoformat(),
    }


def write_canonical_parquet(rows: list[tuple], out_path: Path) -> None:
    import pyarrow as pa
    import pyarrow.parquet as pq

    cols = list(zip(*rows))
    ts_type = pa.timestamp("us", tz="UTC")
    table = pa.table(
        {
            "open_time_utc": pa.array(cols[0], type=ts_type),
            "available_ts_utc": pa.array(cols[1], type=ts_type),
            "open": pa.array(cols[2], type=pa.float64()),
            "high": pa.array(cols[3], type=pa.float64()),
            "low": pa.array(cols[4], type=pa.float64()),
            "close": pa.array(cols[5], type=pa.float64()),
            "volume": pa.array(cols[6], type=pa.float64()),
            "quote_asset_volume": pa.array(cols[7], type=pa.float64()),
            "num_trades": pa.array(cols[8], type=pa.int64()),
            "taker_buy_base_asset_volume": pa.array(cols[9], type=pa.float64()),
            "taker_buy_quote_asset_volume": pa.array(cols[10], type=pa.float64()),
        }
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, out_path, compression="zstd")


def _http_download(url: str, dest: Path, retries: int = 3) -> int:
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "xxproject-mrd-v1/1.0"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = resp.read()
            dest.write_bytes(data)
            return len(data)
        except Exception:
            if attempt == retries - 1:
                raise
            time.sleep(2.0 * (attempt + 1))
    return 0


def gcs_object_info(uri: str) -> dict[str, Any] | None:
    res = subprocess.run(
        ["gcloud", "storage", "ls", "--json", uri],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0 or not res.stdout.strip():
        return None
    items = json.loads(res.stdout)
    return items[0] if items else None


def idempotent_upload(local_path: Path, uri: str, local_sha256: str) -> dict[str, Any]:
    """Skip upload if identical md5/crc32c/size already exists; raise on conflicting object."""
    import base64

    info = gcs_object_info(uri)
    local_md5 = base64.b64encode(hashlib.md5(local_path.read_bytes()).digest()).decode("ascii")
    if info is not None:
        meta = info.get("metadata", {})
        remote_md5 = meta.get("md5Hash")
        if remote_md5 == local_md5 and int(meta.get("size", -1)) == local_path.stat().st_size:
            return {
                "uri": uri,
                "action": "SKIPPED_IDENTICAL",
                "generation": meta.get("generation"),
                "bytes": local_path.stat().st_size,
                "sha256": local_sha256,
            }
        raise RuntimeError(f"GCS object conflict at {uri}: remote md5={remote_md5} != local md5={local_md5}")
    subprocess.run(["gcloud", "storage", "cp", str(local_path), uri], check=True)
    after = gcs_object_info(uri)
    meta = (after or {}).get("metadata", {})
    return {
        "uri": uri,
        "action": "UPLOADED",
        "generation": meta.get("generation"),
        "bytes": local_path.stat().st_size,
        "sha256": local_sha256,
    }


def fetch_missing_24m(bucket: str, out_json: Path, months: list[str] | None = None) -> dict:
    target_months = months or MISSING_24_MONTHS
    results = []
    http_requests = 0
    downloaded_bytes = 0
    for i in range(0, len(target_months), 4):
        batch = target_months[i : i + 4]
        with tempfile.TemporaryDirectory(prefix="mrd_d2_") as td:
            work = Path(td)
            for ym in batch:
                zname = f"BTCUSDT-1m-{ym}.zip"
                cname = f"{zname}.CHECKSUM"
                zpath = work / zname
                cpath = work / cname
                pqname = f"BTCUSDT-1m-{ym}.parquet"
                pqpath = work / pqname
                downloaded_bytes += _http_download(f"{VISION_BASE}/{cname}", cpath)
                downloaded_bytes += _http_download(f"{VISION_BASE}/{zname}", zpath)
                http_requests += 2

                expected_sha = cpath.read_text(encoding="utf-8").strip().split()[0].upper()
                actual_zip_sha = sha256_file(zpath)
                if actual_zip_sha != expected_sha:
                    raise RuntimeError(f"CHECKSUM MISMATCH {ym}: {actual_zip_sha} != {expected_sha}")

                rows, qstats = parse_and_validate_zip_rows(zpath, ym)
                write_canonical_parquet(rows, pqpath)
                pq_sha = sha256_file(pqpath)
                c_sha = sha256_file(cpath)

                u_c = idempotent_upload(cpath, f"gs://{bucket}/raw/binance_vision_spot_1m/mrd-v1/{cname}", c_sha)
                u_z = idempotent_upload(zpath, f"gs://{bucket}/raw/binance_vision_spot_1m/mrd-v1/{zname}", actual_zip_sha)
                u_p = idempotent_upload(pqpath, f"gs://{bucket}/canonical/mrd-v1/binance_spot_1m/{pqname}", pq_sha)
                results.append({"quality": qstats, "checksum_obj": u_c, "zip_obj": u_z, "parquet_obj": u_p})
    summary = {
        "schema_version": "1.0",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "months_processed": len(results),
        "http_requests": http_requests,
        "downloaded_bytes": downloaded_bytes,
        "records": results,
    }
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def self_test() -> None:
    assert normalize_ts_us(1667260800000) == 1667260800000000
    assert normalize_ts_us(1735689600000000) == 1735689600000000
    assert len(ALL_72_MONTHS) == 72 and len(MISSING_24_MONTHS) == 24
    with tempfile.TemporaryDirectory() as td:
        zp = Path(td) / "test.zip"
        with zipfile.ZipFile(zp, "w") as zf:
            zf.writestr(
                "t.csv",
                "1667260800000,20000,20100,19900,20050,10.0,1667260859999,200500,50,5.0,100250,0\n"
                "1735689600000000,90000,90100,89900,90050,2.0,1735689659999999,180100,10,1.0,90050,0\n",
            )
        rows, st = parse_and_validate_zip_rows(zp, "2022-11")
        assert st["rows"] == 2 and st["duplicates"] == 0 and st["bad_rows"] == 0
        assert rows[0][1] - rows[0][0] == 60_000_000
    print(json.dumps({"self_test": "PASS", "all_months": len(ALL_72_MONTHS), "missing_months": len(MISSING_24_MONTHS)}))


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--self-test", action="store_true")
    p.add_argument("--fetch-missing-on-cloudshell", action="store_true")
    p.add_argument("--bucket", default="xxproject")
    p.add_argument("--out", type=Path, default=Path("/tmp/d2_missing_24m_summary.json"))
    args = p.parse_args()
    if args.self_test:
        self_test()
        return 0
    if args.fetch_missing_on_cloudshell:
        res = fetch_missing_24m(args.bucket, args.out)
        print(json.dumps({"status": "OK", "months": res["months_processed"], "http_requests": res["http_requests"], "downloaded_bytes": res["downloaded_bytes"]}))
        return 0
    raise SystemExit("Specify --self-test or --fetch-missing-on-cloudshell")


if __name__ == "__main__":
    raise SystemExit(main())
