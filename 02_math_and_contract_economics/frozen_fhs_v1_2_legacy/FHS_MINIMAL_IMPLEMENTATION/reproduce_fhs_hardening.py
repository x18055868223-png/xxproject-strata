"""Standalone End-to-End Reproduction Entrypoint for FHS-HARDENING v1.2 (Extended 2022-11..2026-12 Pool)."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

IMPL_DIR = Path(__file__).resolve().parent


def main() -> int:
    py = sys.executable
    cli = IMPL_DIR / "fhs_prior_cli.py"
    pool = IMPL_DIR / "frozen_deribit_r16_pool_ext1478.json"
    sample_in = IMPL_DIR / "sample_input_valid.json"
    test_file = IMPL_DIR / "tests" / "test_fhs_hardening.py"

    print("[1/2] Running real CLI single-input evaluation on Ext-1478 frozen pool...")
    proc_cli = subprocess.run(
        [py, str(cli), "--input", str(sample_in), "--pool", str(pool)],
        capture_output=True,
        text=True,
        check=True,
    )
    out = json.loads(proc_cli.stdout)
    assert out["player_facing_prior"]["quality_status"] == "VALID"
    assert out["audit_diagnostics"]["pool_contract"]["n_samples"] == 1478
    print(
        f"  CLI OK: status={out['player_facing_prior']['quality_status']} | pool_n=1478 | "
        f"Put P={out['player_facing_prior']['put']['payout_frequency']:.4f}, "
        f"D={out['player_facing_prior']['put']['conditional_mean_liability_btc']*1e6:.1f} uBTC, "
        f"R={out['player_facing_prior']['put']['expected_liability_btc']*1e6:.1f} uBTC | "
        f"Call P={out['player_facing_prior']['call']['payout_frequency']:.4f}, "
        f"D={out['player_facing_prior']['call']['conditional_mean_liability_btc']*1e6:.1f} uBTC, "
        f"R={out['player_facing_prior']['call']['expected_liability_btc']*1e6:.1f} uBTC"
    )

    if test_file.is_file():
        print("[2/2] Running regression tests...")
        subprocess.run([py, "-m", "pytest", "-v", str(test_file)], check=True)
    else:
        print("[2/2] No bundled test file found; skipping pytest.")
    print("REPRODUCE_FHS_HARDENING_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
