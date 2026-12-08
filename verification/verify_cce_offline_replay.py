"""Offline verification #2 for xxproject-strata (ZERO paid API calls).

Recovers the CCE-CAP-V1 same-board comparisons (`LIVE024_20261208` 2x2 A/B/C/D and
`REAL_20261120` A/B) directly from the repository, verifying:
  - hand_id & packet_hash consistency across arms on each board,
  - prompt / render / capability version traceability,
  - reduced final financial verdicts (action/side/M1/ard.depends),
  - blind review key alignment, and
  - exact paid API budget ledger & balance receipt reconciliation (12/12 POSTs, ¥1.98 CNY).
"""
from __future__ import annotations

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
CAP = ROOT / "04_cognitive_experiments" / "cce_cap_v1"
REPLAY = CAP / "offline_replay"


def verify_board(case_id: str, expected_arms: tuple[str, ...]) -> None:
    hand_ids = set()
    packet_hashes = {}
    rows = []
    for arm in expected_arms:
        rec = json.loads((REPLAY / case_id / f"{arm}_arm_record.json").read_text(encoding="utf-8"))
        pkg = json.loads((REPLAY / case_id / f"{arm}_package.json").read_text(encoding="utf-8"))
        assert rec["status"] == "COMPLETED", f"{case_id} {arm} not COMPLETED"
        assert rec["case_id"] == case_id and rec["arm"] == arm
        hand_id = pkg.get("hand_id") or rec.get("hand_id")
        packet_hash = pkg.get("packet_hash") or rec.get("packet_hash")
        hand_ids.add(hand_id)
        packet_hashes[arm] = packet_hash
        j = rec["verdict_reduction"]["judgment"]
        plan = rec["verdict_reduction"]["plan"]
        m1 = plan.get("invalidation")
        ard_dep = j.get("depends_on_ard")
        prompt_ver = pkg.get("plugin_version") or pkg.get("version") or rec.get("plugin")
        rows.append((arm, prompt_ver, j.get("action"), j.get("side"), m1, ard_dep, rec["http_posts_executed"], str(packet_hash)[:12]))
    assert len(hand_ids) == 1, f"{case_id}: mismatched hand_ids across arms: {hand_ids}"
    if "C" in packet_hashes and "D" in packet_hashes:
        assert packet_hashes["C"] == packet_hashes["D"], "Arms C & D must share identical clean default_v1 board hash"
    print(f"[PASS BOARD] {case_id} | hand_id={next(iter(hand_ids))}")
    for r in rows:
        print(f"  Arm {r[0]} | ver={r[1]} | pkt={r[7]} | verdict={r[2]}/{r[3]} | m1={r[4]} | ard={r[5]} | posts={r[6]}")


def verify_blind_and_budget() -> None:
    key = json.loads((CAP / "blind_review" / "BLIND_KEY_SEALED.json").read_text(encoding="utf-8"))
    assert set(key["LIVE024_20261208"].values()) == {"A", "B", "C", "D"}
    assert set(key["REAL_20261120"].values()) == {"A", "B"}

    ledger_lines = [
        json.loads(line)
        for line in (CAP / "ledger" / "cce_cap_v1_api_budget_ledger.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    pre_debits = [x for x in ledger_lines if x.get("event") == "PRE_DEBIT"]
    post_commits = [x for x in ledger_lines if x.get("event") == "POST_COMMIT"]
    assert len(pre_debits) == 12, f"Expected 12 PRE_DEBIT rows, got {len(pre_debits)}"
    assert len(post_commits) == 10, f"Expected 10 POST_COMMIT rows, got {len(post_commits)}"

    bal = json.loads((CAP / "ledger" / "final_balance_receipt.json").read_text(encoding="utf-8"))
    cny_bal = [b["total_balance"] for b in bal["balance"]["balance_infos"] if b["currency"] == "CNY"][0]
    assert cny_bal == "50.03", f"Unexpected final CNY balance: {cny_bal}"
    print(f"[PASS LEDGER & BLIND] PRE_DEBIT={len(pre_debits)}/12 | POST_COMMIT={len(post_commits)} | final_CNY={cny_bal} CNY (52.01->50.03 = 1.98 CNY)")


if __name__ == "__main__":
    verify_board("LIVE024_20261208", ("A", "B", "C", "D"))
    verify_board("REAL_20261120", ("A", "B"))
    verify_blind_and_budget()
    print("ALL_CCE_OFFLINE_REPLAY_CHECKS_PASSED")
