"""Comprehensive offline test suite for CCE-CAP-V1 isolated capability, semantics, and 2-turn protocol."""
from __future__ import annotations

import copy
import http.server
import json
import math
from pathlib import Path
import socketserver
import threading
from typing import Any

import pytest

from tools import astra_financial_instruction as fin
from tools.cognitive import get_plugin
from tools.cognitive import cap_v1_plugins  # noqa: F401 - registers plugins
from tools.cognitive import cap_v1_protocol as proto
from tools.cognitive import cap_v1_semantics as sem
from tools.cognitive.default_v1 import DefaultCognitivePlugin


REPO_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_1201 = (
    REPO_ROOT
    / "tests"
    / "fixtures"
    / "historical_dossiers_20261129_1201"
    / "Deribit_BTC_20261201T080000Z"
    / "hands"
    / "hand_7bf30380911b46f2aa3023c9"
    / "evidence"
    / "source.json"
)


def _make_synthetic_1h_series(cutoff_ms: int, base_price: float = 59000.0, n_pts: int = 680) -> dict[str, Any]:
    """Generate a valid strictly causal 1h Deribit btc_usd index series ending <= cutoff_ms."""
    last_hour = (cutoff_ms // 3_600_000) * 3_600_000
    if last_hour > cutoff_ms:
        last_hour -= 3_600_000
    pts = []
    px = base_price
    for i in range(n_pts):
        ts = last_hour - (n_pts - 1 - i) * 3_600_000
        # Deterministic gentle oscillation (~50% annualized vol)
        step = 0.0052 * (1.0 if (i % 2 == 0) else -1.0) + 0.0011 * math.sin(i * 0.37)
        px = px * math.exp(step)
        pts.append([ts, round(px, 2)])
    return {
        "schema": "deribit_btc_usd_index_1h@1.0",
        "venue": "Deribit",
        "index_name": "btc_usd",
        "fetched_at_ms": cutoff_ms,
        "points": pts,
    }


def _load_clean_fixture_source(*, settlement_period: str = "day", with_1h: bool = True, future_shift_days: int = 10) -> dict[str, Any]:
    """Load real 2026-12-01 fixture, prune legacy future history rows, and optionally shift post-pool-cutoff."""
    src = json.loads(FIXTURE_1201.read_text(encoding="utf-8"))
    # Shift timestamps forward past 2026-12-02 pool cutoff when testing LIVE_ONLINE_ASOF offline
    shift_ms = future_shift_days * 86_400_000 if future_shift_days else 0
    if shift_ms:
        for cd in src["cards"]:
            cd["read_at_ms"] += shift_ms
            cd["expiry_ms"] += shift_ms
        for cs in src["cases"]:
            if isinstance(cs.get("asof_ms"), int):
                cs["asof_ms"] += shift_ms
            bld = cs.get("build")
            if isinstance(bld, dict) and isinstance(bld.get("built_at_ms"), int):
                bld["built_at_ms"] += shift_ms
            for bucket in (cs.get("layers") or {}).values():
                if isinstance(bucket, list):
                    for row in bucket:
                        if isinstance(row, dict):
                            if isinstance(row.get("asof_ms"), int):
                                row["asof_ms"] += shift_ms
                            vals = row.get("values")
                            if isinstance(vals, dict):
                                for k in list(vals.keys()):
                                    if k.endswith("_ms") and isinstance(vals[k], int):
                                        vals[k] += shift_ms
        ip = src["index_path"]
        ip["expiry_ms"] += shift_ms
        if isinstance(ip.get("fetched_at_ms"), int):
            ip["fetched_at_ms"] += shift_ms
        ip["points"] = [[int(t) + shift_ms, p] for t, p in ip["points"]]
        for row in src.get("history") or []:
            if isinstance(row, dict):
                for k in ("expiry_ms", "at_ms", "available_at_ms"):
                    if isinstance(row.get(k), int):
                        row[k] += shift_ms
        bs = src.get("band_snapshot")
        if isinstance(bs, dict):
            for k in ("source_available_at_ms", "snapshot_exported_ms", "ingested_at_ms"):
                if isinstance(bs.get(k), int):
                    bs[k] += shift_ms
            anc = ((bs.get("factor_snapshot") or {}).get("anchor") or {})
            if isinstance(anc, dict) and isinstance(anc.get("gex_source_ts_ms"), int):
                anc["gex_source_ts_ms"] += shift_ms
    max_read = max(int(cd["read_at_ms"]) for cd in src["cards"])
    src["history"] = [
        r for r in (src.get("history") or [])
        if isinstance(r, dict) and int(r.get("at_ms", 0)) <= max_read
        and (r.get("available_at_ms") is None or int(r["available_at_ms"]) <= max_read)
    ]
    if "ard_history" in src:
        src["ard_history"] = list(src["history"])
    for inst in src.get("instruments") or []:
        if isinstance(inst, dict) and "settlement_period" in inst:
            inst["settlement_period"] = settlement_period
    if with_1h:
        cutoff_ms = min(int(cd["read_at_ms"]) for cd in src["cards"])
        src["mre_input_1h"] = _make_synthetic_1h_series(cutoff_ms, base_price=float(src["cards"][0]["index_usd"]))
    return src


def test_frozen_mre_asset_integrity_and_exact_breakeven_math() -> None:
    core, cfg, pool_doc, err = sem._load_frozen_core()
    assert err is None
    assert core is not None and cfg is not None and pool_doc is not None
    assert len(pool_doc["z_residuals"]) == sem.EXPECTED_POOL_N

    # Analytical Put & Call breakeven residual < 1e-11 BTC for both day and week options
    for sp in ("day", "week", "month"):
        be_p = sem.solve_expiry_breakeven_usd("put", 62000.0, 60000.0, 0.00020625, sp, qty_btc=0.1)
        assert be_p is not None and 60000.0 < be_p < 62000.0
        assert abs(sem.total_expiry_outflow_btc_scalar("put", 62000.0, 60000.0, be_p, sp, 0.1) - 0.00020625) < 1e-11

        be_c = sem.solve_expiry_breakeven_usd("call", 63500.0, 65500.0, 0.00041625, sp, qty_btc=0.1)
        assert be_c is not None and 63500.0 < be_c < 65500.0
        assert abs(sem.total_expiry_outflow_btc_scalar("call", 63500.0, 65500.0, be_c, sp, 0.1) - 0.00041625) < 1e-11

    # Weekly Call peak outflow occurs slightly above K_l due to long-leg ITM delivery fee ramp
    out_day, st_day = sem.call_exact_max_outflow_btc(63500.0, 65500.0, "day", 0.1)
    out_wk, st_wk = sem.call_exact_max_outflow_btc(63500.0, 65500.0, "week", 0.1)
    assert st_day == 65500.0
    assert st_wk > 65500.0
    assert out_wk > out_day + 0.000020  # adds short (15u) + long (15u) minus tiny inverse decay


def test_triad_rounding_sums_to_100_and_static_tool_numeric_parity() -> None:
    src = _load_clean_fixture_source(settlement_period="week", with_1h=True, future_shift_days=10)
    ctx = {"expiry_ms": int(src["cards"][0]["expiry_ms"])}

    pa = get_plugin("cap_v1_static_econ")
    pb = get_plugin("cap_v1_static_mre")
    pc = get_plugin("cap_v1_tool_econ")
    pd = get_plugin("cap_v1_tool_mre")
    base_md = DefaultCognitivePlugin().render_evidence(src, ctx)

    md_a = pa.render_evidence(src, ctx)
    md_b = pb.render_evidence(src, ctx)
    md_c = pc.render_evidence(src, ctx)
    md_d = pd.render_evidence(src, ctx)

    # Arms C and D render byte-identical clean default_v1 objective board (no section 6 bloat in Turn 1!)
    assert md_c == base_md
    assert md_d == base_md
    # Arms A and B preserve items 1..5 verbatim and inject section 6
    assert "6. **合同责任、参考补偿与到期盈亏线" in md_a
    assert "MRE 到期经济结果参考" not in md_a
    assert "MRE 到期经济结果参考" in md_b
    # No legacy P/D/R or HAR-IV mispricing trap in Arm B
    assert "R=P×D" not in md_b
    assert "HAR−IV=" not in md_b

    # Strict numeric parity between Static (A/B) and Tool (C/D)
    pay_a = pa.last_capability_payload
    pay_b = pb.last_capability_payload
    pay_c, json_c = pc.execute_readonly_capability(src, ctx, hand_id="h1", packet_hash="ph1")
    pay_d, json_d = pd.execute_readonly_capability(src, ctx, hand_id="h1", packet_hash="ph1")
    assert pay_a is not None and pay_b is not None
    assert pay_a["economics"] == pay_c["economics"]
    assert pay_b["economics"] == pay_d["economics"]
    assert pay_b["mre_outcomes"]["sides"] == pay_d["mre_outcomes"]["sides"]

    doc_d = json.loads(json_d)
    # M4: mre_meta appears BEFORE sides in tool output JSON
    keys_d = list(doc_d.keys())
    assert keys_d.index("mre_meta") < keys_d.index("sides")
    assert doc_d["mre_meta"]["quality_status"] in ("VALID", "LIMITED")
    for side in ("put", "call"):
        mo = doc_d["sides"][side]["mre_expiry_outcomes"]
        total_pct = round(
            mo["p_full_credit_kept_pct"] + mo["p_partial_payout_still_net_credit_pct"] + mo["p_expiry_net_loss_pct"],
            1,
        )
        assert total_pct == 100.0
        assert mo["delivery_fee_mode"] == "conditional_itm_included"
    assert "mre_meta" not in json.loads(json_c)


def test_redteam_regressions_tail5_triad_and_protocol_hardening() -> None:
    # H2 & L7: zero-loss / far-OTM scenarios must NEVER emit negative tail5_net_loss_ubtc; non-zero buckets floor >= 0.1%
    t_nz = sem._round_triad_pct1(2497 / 2500, 2 / 2500, 1 / 2500, nonzero_flags=(True, True, True))
    assert round(sum(t_nz), 1) == 100.0 and t_nz[2] >= 0.1

    src_far = _load_clean_fixture_source(settlement_period="day", with_1h=True, future_shift_days=10)
    # Set Put strikes far OTM (20k/18k vs ~59k spot) -> n_loss == 0
    for cs, cd in zip(src_far["cases"], src_far["cards"]):
        if str(cd["side"]).lower() == "put":
            l1 = sem._case_entry(cs, "L1.contract")["values"]
            l1["short_strike_usd"] = 20000.0
            l1["long_strike_usd"] = 18000.0
    pay_far = sem.build_capability_payload(src_far, {}, include_mre=True)
    put_mre = pay_far["mre_outcomes"]["sides"]["put"]
    assert put_mre["n_loss_scenarios"] == 0
    assert put_mre["cond_net_loss_ubtc"] is None
    assert put_mre["tail5_net_loss_ubtc"] is None
    assert put_mre["delivery_fee_mode"] == "exempt_zero"
    sec6_far = sem.format_static_section_6(pay_far)
    assert "≈-" not in sec6_far

    # L8: invalid strike ordering rejected
    with pytest.raises(ValueError):
        sem.spread_gross_payout_btc_scalar("put", 50000.0, 52000.0, 51000.0)
    with pytest.raises(ValueError):
        sem.spread_gross_payout_btc_scalar("call", 52000.0, 50000.0, 51000.0)

    # M3: trailing assistant message after function_call in Turn 1 MUST be rejected
    bad_t1 = {
        "status": "completed",
        "output": [
            {"type": "reasoning", "id": "r1", "status": "completed", "content": []},
            {"type": "function_call", "id": "f1", "status": "completed", "call_id": "c1", "name": proto.CAP_TOOL_ECON, "arguments": '{"board_focus":"ok","sides":"both"}'},
            {"type": "message", "id": "m1", "status": "completed", "content": []},
        ],
    }
    with pytest.raises(proto.CapabilityProtocolError) as e_trail:
        proto.validate_turn1_capability_response(bad_t1, expected_tool_name=proto.CAP_TOOL_ECON)
    assert e_trail.value.code == "TURN1_TRAILING_ITEM_AFTER_CALL"


def test_prompt_parity_and_edge_cases_fail_closed() -> None:
    cap_dir = REPO_ROOT / "deploy" / "cognitive" / "cap_v1"
    pa = json.loads((cap_dir / "prompt_cap_v1_static_econ.json").read_text(encoding="utf-8"))
    pb = json.loads((cap_dir / "prompt_cap_v1_static_mre.json").read_text(encoding="utf-8"))
    pc = json.loads((cap_dir / "prompt_cap_v1_tool_econ.json").read_text(encoding="utf-8"))
    pd = json.loads((cap_dir / "prompt_cap_v1_tool_mre.json").read_text(encoding="utf-8"))
    assert pb["based_on"] == pa["prompt_version"]
    assert pd["based_on"] == pc["prompt_version"]
    # Verify NO HAR-IV mispricing prompt text
    for p in (pa, pb, pc, pd):
        assert "HAR 与 ATM IV" not in p["system_prompt"]

    # Edge 1: Missing 1h series -> MRE UNAVAILABLE, blocks_player_decision=False, economics still intact
    src_no1h = _load_clean_fixture_source(with_1h=False, future_shift_days=10)
    pay = sem.build_capability_payload(src_no1h, {}, include_mre=True)
    assert pay["mre_outcomes"]["quality_status"] == "UNAVAILABLE"
    assert pay["mre_outcomes"]["blocks_player_decision"] is False
    assert pay["economics"]["put"]["net_credit_c0_ubtc"] is not None

    # Edge 2: Production override disabled by default
    src_ok = _load_clean_fixture_source(with_1h=True, future_shift_days=10)
    pay_ov = sem.build_capability_payload(
        src_ok, {"mre_override_params_pool": {"causality_mode": "RESEARCH_14D_PURGE"}}, include_mre=True, allow_research_override=False
    )
    assert pay_ov["mre_outcomes"]["quality_status"] == "UNAVAILABLE"
    assert "research_override_disabled_in_production" in pay_ov["mre_outcomes"]["unavailable_reasons"]

    # Edge 3: Unknown quote -> no fabricated breakeven or credit-coupled MRE probabilities
    src_noq = copy.deepcopy(src_ok)
    l2q = sem._case_entry(src_noq["cases"][0], "L2.quote")
    l2q["values"]["credit_btc"] = None
    pay_noq = sem.build_capability_payload(src_noq, {}, include_mre=True)
    first_side = str(src_noq["cards"][0]["side"]).lower()
    assert pay_noq["economics"][first_side]["quote_status"] == "UNKNOWN"
    assert pay_noq["economics"][first_side]["breakeven_usd"] is None
    assert pay_noq["mre_outcomes"]["sides"][first_side]["credit_coupled_status"] == "UNAVAILABLE_MISSING_OR_NONPOSITIVE_C0"
    assert pay_noq["mre_outcomes"]["sides"][first_side]["p_loss_pct"] is None

    # Edge 4: Single-side board -> never fabricates missing side
    src_single = copy.deepcopy(src_ok)
    src_single["cases"] = [src_single["cases"][0]]
    src_single["cards"] = [src_single["cards"][0]]
    src_single["absent_sides"] = {("call" if src_single["cards"][0]["side"].lower() == "put" else "put"): {"reason": "test"}}
    pay_s = sem.build_capability_payload(src_single, {}, include_mre=True)
    assert len(pay_s["economics"]) == 1
    assert pay_s["mre_outcomes"]["quality_status"] == "UNAVAILABLE"


def test_two_turn_protocol_loopback_sse_and_safety_fences() -> None:
    """Full local HTTP SSE loopback test verifying Turn 1 -> Cap Tool -> Turn 2 -> upstream reduce_response."""
    src = _load_clean_fixture_source(settlement_period="week", with_1h=True, future_shift_days=10)
    ctx = {"expiry_ms": int(src["cards"][0]["expiry_ms"])}
    plugin = get_plugin("cap_v1_tool_mre")
    board_md = plugin.render_evidence(src, ctx)
    sys_prompt = plugin.system_prompt(ctx)

    pair = {}
    for cs, cd in zip(src["cases"], src["cards"]):
        side = str(cd["side"]).lower()
        l1 = sem._case_entry(cs, "L1.contract")["values"]
        pair[side] = dict(l1, side=side, expiry_ms=int(cd["expiry_ms"]))
    catalog = fin.candidates(pair, "pkt_loopback_1", "hand_loopback_1")
    chosen_cand = sorted(catalog)[0]

    captured_bodies: list[dict[str, Any]] = []
    mode_flag = {"inject_illegal_verdict_turn1": False}

    class _Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args: Any) -> None:
            pass

        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            captured_bodies.append(body)
            is_turn1 = isinstance(body.get("input"), list) and len(body["input"]) == 1

            if is_turn1:
                fc_name = fin.FUNCTION if mode_flag["inject_illegal_verdict_turn1"] else proto.CAP_TOOL_MRE
                fc_args = (
                    json.dumps({"verdict": {"action": "Reject", "rationale": "illegal"}}, ensure_ascii=False)
                    if mode_flag["inject_illegal_verdict_turn1"]
                    else json.dumps({"board_focus": "核对 Put/Call 路径、ARD 与对齐卖流冲突", "sides": "both"}, ensure_ascii=False)
                )
                resp = {
                    "id": "resp_t1_001",
                    "object": "response",
                    "status": "completed",
                    "model": body["model"],
                    "store": False,
                    "previous_response_id": None,
                    "output": [
                        {
                            "type": "reasoning",
                            "id": "rs_001",
                            "status": "completed",
                            "content": [{"type": "reasoning_text", "text": "Stage 1 board reading trace."}],
                            "summary": [],
                            "encrypted_content": "resp_t1_001-0",
                        },
                        {
                            "type": "function_call",
                            "id": "fc_001",
                            "status": "completed",
                            "call_id": "call_cap_001",
                            "name": fc_name,
                            "arguments": fc_args,
                        },
                    ],
                    "usage": {"input_tokens": 6000, "input_tokens_details": {"cached_tokens": 0}, "output_tokens": 500, "output_tokens_details": {"reasoning_tokens": 420}},
                }
            else:
                # Verify strict interleaving on Turn 2!
                inp = body["input"]
                assert isinstance(inp, list) and len(inp) == 4
                assert inp[1]["type"] == "reasoning" and inp[1]["encrypted_content"] == "resp_t1_001-0"
                assert inp[2]["type"] == "function_call" and inp[2]["call_id"] == "call_cap_001"
                assert inp[3]["type"] == "function_call_output" and inp[3]["call_id"] == "call_cap_001"
                verdict_args = json.dumps({
                    "verdict": {
                        "action": "Accept",
                        "candidate": chosen_cand,
                        "m1": "new_entry",
                        "ard": {"depends": False},
                        "conditions": "（1）测试最强已知不利；（2）测试承担理由；（3）测试来源不确定性；（4）测试独立可观测证伪事实。",
                        "strongest_counter": "测试所选侧最强反证。",
                        "rationale": "结合客观牌面与只读工具返回的到期经济结果，选择风险补偿更均衡的一侧。",
                        "cognitive_notes": "loopback ok",
                    }
                }, ensure_ascii=False)
                resp = {
                    "id": "resp_t2_002",
                    "object": "response",
                    "status": "completed",
                    "model": body["model"],
                    "store": False,
                    "previous_response_id": None,
                    "output": [
                        {
                            "type": "reasoning",
                            "id": "rs_002",
                            "status": "completed",
                            "content": [{"type": "reasoning_text", "text": "Stage 2 continuation trace."}],
                            "summary": [],
                            "encrypted_content": "resp_t2_002-0",
                        },
                        {
                            "type": "function_call",
                            "id": "fc_002",
                            "status": "completed",
                            "call_id": "call_verdict_002",
                            "name": fin.FUNCTION,
                            "arguments": verdict_args,
                        },
                    ],
                    "usage": {"input_tokens": 7100, "input_tokens_details": {"cached_tokens": 5900}, "output_tokens": 800, "output_tokens_details": {"reasoning_tokens": 550}},
                }

            events = [
                {"type": "response.created", "response": {"id": resp["id"], "status": "in_progress", "model": resp["model"]}},
                {"type": "response.output_item.added", "output_index": 1, "item": {**resp["output"][1], "status": "in_progress", "arguments": ""}},
                {"type": "response.function_call_arguments.done", "output_index": 1, "item_id": resp["output"][1]["id"], "arguments": resp["output"][1]["arguments"]},
                {"type": "response.output_item.done", "output_index": 1, "item": resp["output"][1]},
                {"type": "response.completed", "response": resp},
            ]
            wire = "".join(f"data: {json.dumps(e, ensure_ascii=False)}\n\n" for e in events) + "data: [DONE]\n\n"
            raw = wire.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

    with socketserver.TCPServer(("127.0.0.1", 0), _Handler) as srv:
        port = srv.server_address[1]
        th = threading.Thread(target=srv.serve_forever, daemon=True)
        th.start()
        try:
            ep = f"http://127.0.0.1:{port}/responses"
            b1 = proto.build_turn1_body(
                model="deepseek-v4-pro",
                user="loopback_u1",
                instructions=sys_prompt,
                board_md=board_md,
                catalog=catalog,
                include_mre=True,
            )
            r1 = proto.stream_responses_isolated(endpoint=ep, api_key="test-key", body=b1, timeout=10.0, expect_financial_verdict=False)
            assert r1["completed_financial_item"] is False
            v1 = proto.validate_turn1_capability_response(r1["terminal_event"], expected_tool_name=proto.CAP_TOOL_MRE)
            assert v1["has_reasoning_item"] and v1["has_encrypted_content"]

            _, tool_out_json = plugin.execute_readonly_capability(src, ctx, hand_id="hand_loopback_1", packet_hash="pkt_loopback_1")
            b2 = proto.build_turn2_body(turn1_body=b1, turn1_validated=v1, tool_output_json=tool_out_json)

            # Verify KV-cache prefix parity & parallel_tool_calls=False between Turn 1 and Turn 2
            assert b1["parallel_tool_calls"] is False
            assert b2["parallel_tool_calls"] is False
            assert b2["instructions"] == b1["instructions"]
            assert b2["tools"] == b1["tools"]
            assert b2["input"][0] == b1["input"][0]

            r2 = proto.stream_responses_isolated(endpoint=ep, api_key="test-key", body=b2, timeout=10.0, expect_financial_verdict=True)
            assert r2["completed_financial_item"] is True
            judgment, plan = proto.reduce_turn2_verdict(r2["terminal_event"], catalog)
            assert judgment["action"] == "Accept" and plan is not None

            # Safety fence: Turn 1 illegally emitting deliver_verdict MUST fail closed AND preserve partial wire bytes!
            mode_flag["inject_illegal_verdict_turn1"] = True
            with pytest.raises(proto.CapabilityProtocolError) as exc_info:
                proto.stream_responses_isolated(endpoint=ep, api_key="test-key", body=b1, timeout=10.0, expect_financial_verdict=False)
            assert exc_info.value.code == "UNEXPECTED_FINANCIAL_AUTHORIZATION_IN_STAGE1"
            assert len(exc_info.value.partial_wire_bytes) > 0
        finally:
            srv.shutdown()
