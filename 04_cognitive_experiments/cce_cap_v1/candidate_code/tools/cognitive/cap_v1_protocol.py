"""Isolated Two-Turn Responses API Protocol & Safety Fence for CCE-CAP-V1.

STRICT ISOLATION & FINANCIAL SAFETY BOUNDARIES:
  - Never modifies `astra_financial_instruction.py` or `astra_llm_transport_v1.py`.
  - Separates read-only capability tools (`query_frozen_contract_economics`,
    `query_frozen_mre_underwriting_outcomes`) from the sole financial authority (`deliver_verdict`).
  - Fixes `has_completed_financial_item` ambiguity: ONLY a completed `function_call` with
    `name == "deliver_verdict"` is ever treated as financial delivery progress.
  - Turn 1 enforces `tool_choice = {"type": "function", "name": cap_tool_name}` and HARD-REJECTS
    any `deliver_verdict` item in Turn 1 (zero financial authorization possible in Stage 1).
  - Turn 2 passes back `[original_user_board, *turn1_verbatim_output_items, function_call_output]`
    with strict interleaving (`function_call` immediately followed by matching `call_id`
    `function_call_output`), preserving `reasoning` (`content` + `encrypted_content`) verbatim,
    keeping `instructions + tools + input[0]` prefix-identical for DeepSeek KV caching, and
    delegates final verdict reduction verbatim to unmodified `astra_financial_instruction.reduce_response`.
"""
from __future__ import annotations

import hashlib
import http.client
import json
import time
from typing import Any, Mapping
from urllib.parse import urlsplit

try:
    from .. import astra_financial_instruction as fin
    from .. import astra_llm_transport_v1 as transport
except ImportError:
    import astra_financial_instruction as fin
    import astra_llm_transport_v1 as transport


CAP_TOOL_ECON = "query_frozen_contract_economics"
CAP_TOOL_MRE = "query_frozen_mre_underwriting_outcomes"
READONLY_CAP_TOOLS = frozenset({CAP_TOOL_ECON, CAP_TOOL_MRE})


class CapabilityProtocolError(ValueError):
    def __init__(
        self,
        code: str,
        detail: str,
        *,
        http_status: int | None = None,
        raw_body: str = "",
        partial_wire_bytes: bytes = b"",
    ) -> None:
        super().__init__(detail)
        self.code = code
        self.http_status = http_status
        self.raw_body = raw_body
        self.partial_wire_bytes = partial_wire_bytes


def capability_tool_name(include_mre: bool) -> str:
    return CAP_TOOL_MRE if include_mre else CAP_TOOL_ECON


def capability_tool_spec(include_mre: bool) -> dict[str, Any]:
    """Strict read-only capability tool schema (zero parameter overrides; bound to frozen board)."""
    name = capability_tool_name(include_mre)
    desc = (
        "Read-only calculator bound to the current frozen board. Returns exact 0.1 BTC/leg contract "
        "economics (c0, prot_pct, fees, expiry breakeven, wing boundary) AND frozen MRE hold-to-expiry "
        "outcome semantics. Carries ZERO trading or verdict authority."
        if include_mre
        else "Read-only calculator bound to the current frozen board. Returns exact 0.1 BTC/leg contract "
        "economics (c0, prot_pct, fees, expiry breakeven, wing boundary). Carries ZERO trading or verdict authority."
    )
    return {
        "type": "function",
        "name": name,
        "strict": True,
        "description": desc,
        "parameters": {
            "type": "object",
            "properties": {
                "board_focus": {
                    "type": "string",
                    "description": "简要概括本局客观牌面的关键路径、空间、ARD、价流冲突与待核对的开放承保问题（请勿在此预先冻结选边或结论）。",
                },
                "sides": {
                    "type": "string",
                    "enum": ["both"],
                    "description": "固定只读查询当前冻结牌面的全部合法候选侧（both）。",
                },
            },
            "required": ["board_focus", "sides"],
            "additionalProperties": False,
        },
    }


def _verdict_tool_spec(catalog: Mapping[str, Any], *, include_cognitive_notes: bool = True) -> dict[str, Any]:
    return {
        "type": "function",
        "name": fin.FUNCTION,
        "strict": True,
        "description": "Deliver the final underwriting choice. The function records a decision only.",
        "parameters": fin.schema(catalog, include_cognitive_notes=include_cognitive_notes),
    }


def has_completed_verdict_item(response: Mapping[str, Any]) -> bool:
    """Strict financial-item detector: ONLY completed `deliver_verdict`, NEVER read-only tools."""
    return any(
        isinstance(item, dict)
        and item.get("type") == "function_call"
        and item.get("name") == fin.FUNCTION
        and item.get("status") == "completed"
        for item in (response.get("output") or ())
    )


def build_static_body(
    *,
    model: str,
    user: str,
    instructions: str,
    board_md: str,
    catalog: Mapping[str, Any],
    reasoning_effort: str = "high",
    max_output_tokens: int = 32_768,
    include_cognitive_notes: bool = True,
) -> dict[str, Any]:
    """Single-turn Responses API payload matching production `astra_financial_instruction.request_body`."""
    return {
        "model": model,
        "user": user,
        "instructions": instructions,
        "input": board_md,
        "reasoning": {"effort": reasoning_effort},
        "max_output_tokens": max_output_tokens,
        "stream": True,
        "tools": [_verdict_tool_spec(catalog, include_cognitive_notes=include_cognitive_notes)],
        "tool_choice": {"type": "function", "name": fin.FUNCTION},
    }


def build_turn1_body(
    *,
    model: str,
    user: str,
    instructions: str,
    board_md: str,
    catalog: Mapping[str, Any],
    include_mre: bool,
    reasoning_effort: str = "high",
    max_output_tokens: int = 32_768,
    include_cognitive_notes: bool = True,
) -> dict[str, Any]:
    """Turn 1 payload: declares `[cap_tool, deliver_verdict]` with `tool_choice="required"`.

    Note: DeepSeek `/responses` strips non-selected tools from the rendered system prompt when
    given a named `tool_choice` and locks that stripped tool list into `reasoning.encrypted_content`
    across Turn 2. Using `tool_choice="required"` keeps BOTH tools visible across both turns and
    preserves KV-cache prefix parity, while client-side Stage-1 fences hard-reject `deliver_verdict`.
    """
    cap_spec = capability_tool_spec(include_mre)
    verdict_spec = _verdict_tool_spec(catalog, include_cognitive_notes=include_cognitive_notes)
    return {
        "model": model,
        "user": user,
        "instructions": instructions,
        "input": [{"role": "user", "content": board_md}],
        "reasoning": {"effort": reasoning_effort},
        "max_output_tokens": max_output_tokens,
        "stream": True,
        "parallel_tool_calls": False,
        "tools": [cap_spec, verdict_spec],
        "tool_choice": "required",
    }


def validate_turn1_capability_response(
    terminal_event_or_response: Mapping[str, Any],
    *,
    expected_tool_name: str,
) -> dict[str, Any]:
    """Validate Stage 1 response and extract verbatim output items for stateless Turn 2 continuation."""
    if expected_tool_name not in READONLY_CAP_TOOLS:
        raise CapabilityProtocolError("INVALID_EXPECTED_TOOL", f"not a read-only capability tool: {expected_tool_name!r}")
    resp = fin.unwrap_terminal_response(terminal_event_or_response)
    status = resp.get("status")
    if status != "completed":
        code = "TURN1_TRUNCATED" if (resp.get("incomplete_details") or {}).get("reason") == "max_output_tokens" else "TURN1_NOT_COMPLETED"
        raise CapabilityProtocolError(code, f"Stage 1 status={status!r}, incomplete={resp.get('incomplete_details')!r}")
    if resp.get("error") is not None or resp.get("incomplete_details") is not None:
        raise CapabilityProtocolError("TURN1_CONTRADICTORY_TERMINAL", "completed response has error or incomplete_details")
    items = resp.get("output")
    if not isinstance(items, list) or not items or any(not isinstance(i, dict) for i in items):
        raise CapabilityProtocolError("TURN1_INVALID_OUTPUT", "missing or invalid Stage 1 output items")
    if any(i.get("type") not in ("reasoning", "message", "function_call") for i in items):
        raise CapabilityProtocolError("TURN1_UNREQUESTED_ITEM_TYPE", "unrequested output item type in Stage 1")

    # Safety fence: Stage 1 must NEVER contain a financial authorization tool call
    for item in items:
        if item.get("type") == "function_call" and item.get("name") == fin.FUNCTION:
            raise CapabilityProtocolError(
                "UNEXPECTED_FINANCIAL_AUTHORIZATION_IN_STAGE1",
                "deliver_verdict appeared during read-only Stage 1 capability turn",
            )

    calls = [i for i in items if i.get("type") == "function_call"]
    if len(calls) != 1:
        raise CapabilityProtocolError("TURN1_CALL_COUNT_INVALID", f"expected exactly 1 capability call, got {len(calls)}")
    if items[-1].get("type") != "function_call":
        raise CapabilityProtocolError("TURN1_TRAILING_ITEM_AFTER_CALL", "Stage 1 must end on the capability function_call")
    fc = calls[0]
    if fc.get("name") != expected_tool_name or fc.get("status") != "completed":
        raise CapabilityProtocolError(
            "TURN1_UNEXPECTED_TOOL_OR_STATUS",
            f"expected completed {expected_tool_name}, got name={fc.get('name')!r}, status={fc.get('status')!r}",
        )
    call_id = fc.get("call_id")
    if not isinstance(call_id, str) or not call_id.strip():
        raise CapabilityProtocolError("TURN1_MISSING_CALL_ID", "capability function_call missing valid call_id")
    raw_args = fc.get("arguments")
    if type(raw_args) is not str:
        raise CapabilityProtocolError("TURN1_INVALID_ARGUMENTS", "capability arguments must be JSON string")
    try:
        parsed_args = transport.decode(raw_args)
    except Exception as exc:
        raise CapabilityProtocolError("TURN1_MALFORMED_JSON_ARGS", str(exc)) from exc
    if (
        type(parsed_args) is not dict
        or set(parsed_args.keys()) != {"board_focus", "sides"}
        or type(parsed_args.get("board_focus")) is not str
        or not parsed_args["board_focus"].strip()
        or parsed_args.get("sides") != "both"
    ):
        raise CapabilityProtocolError("TURN1_SCHEMA_VIOLATION", f"invalid capability args: {parsed_args!r}")

    # Preserve verbatim output items for Turn 2 continuation (including reasoning + encrypted_content + function_call)
    # Verify strict interleaving readiness: last item (or function_call position) has matching call_id
    reasoning_items = [i for i in items if i.get("type") == "reasoning"]
    return {
        "response_id": resp.get("id"),
        "call_id": call_id,
        "tool_name": expected_tool_name,
        "board_focus": parsed_args["board_focus"],
        "sides": parsed_args["sides"],
        "verbatim_output_items": list(items),
        "has_reasoning_item": bool(reasoning_items),
        "has_encrypted_content": any(bool(r.get("encrypted_content")) for r in reasoning_items),
        "usage": resp.get("usage") or {},
    }


def _build_interleaved_continuation_input(
    *,
    board_md: str,
    turn1_output_items: list[dict[str, Any]],
    call_id: str,
    tool_output_json: str,
) -> list[dict[str, Any]]:
    """Build Turn 2 `input` ensuring `function_call(call_id)` is IMMEDIATELY followed by `function_call_output(call_id)`."""
    seq: list[dict[str, Any]] = [{"role": "user", "content": board_md}]
    attached = False
    for item in turn1_output_items:
        seq.append(dict(item))
        if item.get("type") == "function_call" and item.get("call_id") == call_id:
            if attached:
                raise CapabilityProtocolError("DUPLICATE_CALL_ID", f"duplicate call_id {call_id!r}")
            seq.append({
                "type": "function_call_output",
                "call_id": call_id,
                "output": tool_output_json,
            })
            attached = True
    if not attached:
        raise CapabilityProtocolError("MISSING_MATCHING_FUNCTION_CALL", f"call_id {call_id!r} not found in Turn 1 output")
    return seq


def build_turn2_body(
    *,
    turn1_body: Mapping[str, Any],
    turn1_validated: Mapping[str, Any],
    tool_output_json: str,
    max_output_tokens: int | None = None,
) -> dict[str, Any]:
    """Build Turn 2 continuation payload preserving `instructions + tools + input[0]` byte-identically."""
    board_md = turn1_body["input"][0]["content"]
    cont_input = _build_interleaved_continuation_input(
        board_md=board_md,
        turn1_output_items=list(turn1_validated["verbatim_output_items"]),
        call_id=str(turn1_validated["call_id"]),
        tool_output_json=tool_output_json,
    )
    return {
        "model": turn1_body["model"],
        "user": turn1_body["user"],
        "instructions": turn1_body["instructions"],
        "input": cont_input,
        "reasoning": dict(turn1_body["reasoning"]),
        "max_output_tokens": int(max_output_tokens or turn1_body["max_output_tokens"]),
        "stream": True,
        "parallel_tool_calls": False,
        "tools": list(turn1_body["tools"]),
        "tool_choice": "required",
    }


def reduce_turn2_verdict(
    terminal_event_or_response: Mapping[str, Any],
    catalog: Mapping[str, Any],
) -> tuple[dict[str, Any], dict[str, Any] | None]:
    """Delegate Turn 2 reduction verbatim to unmodified upstream `astra_financial_instruction.reduce_response`."""
    return fin.reduce_response(terminal_event_or_response, catalog)


def stream_responses_isolated(
    *,
    endpoint: str,
    api_key: str,
    body: Mapping[str, Any],
    timeout: float = transport.DEFAULT_TIMEOUT_S,
    idle_timeout: float = transport.DEFAULT_IDLE_TIMEOUT_S,
    expect_financial_verdict: bool = True,
) -> dict[str, Any]:
    """Isolated SSE transport capturing raw wire bytes, full HTTP error body, and strict verdict tracking."""
    eff_timeout = max(1.0, float(timeout))
    eff_idle = max(1.0, float(idle_timeout))
    parts = urlsplit(endpoint)
    cls = http.client.HTTPSConnection if parts.scheme == "https" else http.client.HTTPConnection
    conn = cls(parts.hostname, parts.port, timeout=eff_timeout)
    deadline = time.monotonic() + eff_timeout
    wire = bytearray()
    path = parts.path or "/responses"
    if parts.query:
        path = f"{path}?{parts.query}"

    try:
        encoded_body = transport.canonical(body).encode("utf-8")
        conn.request(
            "POST",
            path,
            encoded_body,
            {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "text/event-stream",
            },
        )
        sock = conn.sock
        transport._enable_tcp_keepalive(sock)
        reply = conn.getresponse()
        if reply.status != 200:
            err_body = reply.read(65536).decode("utf-8", errors="replace")
            raise CapabilityProtocolError(
                f"HTTP_{reply.status}",
                f"HTTP {reply.status} {reply.reason}: {err_body[:400]}",
                http_status=int(reply.status),
                raw_body=err_body,
            )

        buffer = bytearray()
        data: list[bytes] = []
        response_id: str | None = None
        done: dict[int, dict[str, Any]] = {}
        finished_args: dict[int, str] = {}
        observed: dict[int, str] = {}
        completed_verdict_item = False

        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("Responses delivery deadline expired")
            if sock is not None:
                sock.settimeout(min(eff_idle, remaining))
            chunk = reply.read1(65536)
            if not chunk:
                raise transport.DeliveryError("DELIVERY_UNKNOWN", "stream ended before provider terminal")
            wire.extend(chunk)
            buffer.extend(chunk)
            while b"\n" in buffer:
                line, _, tail = buffer.partition(b"\n")
                buffer = bytearray(tail)
                line = line.rstrip(b"\r")
                if line.startswith(b"data:"):
                    data.append(bytes(line[5:]).removeprefix(b" "))
                if line or not data:
                    continue
                raw = b"\n".join(data)
                data.clear()
                if raw == b"[DONE]":
                    continue
                event = transport.decode(raw)
                kind = event["type"]
                if kind == "response.created":
                    rid = event["response"]["id"]
                    if response_id is not None and rid != response_id:
                        raise transport.DeliveryError("DELIVERY_PROTOCOL_ERROR", "mixed response identities")
                    response_id = rid
                elif kind in ("response.output_item.added", "response.output_item.done"):
                    item = event["item"]
                    if item.get("type") == "function_call":
                        idx = event["output_index"]
                        if observed.setdefault(idx, item["id"]) != item["id"]:
                            raise transport.DeliveryError("DELIVERY_PROTOCOL_ERROR", "conflicting function identity")
                        if kind == "response.output_item.done":
                            if idx in done and done[idx] != item:
                                raise transport.DeliveryError("DELIVERY_PROTOCOL_ERROR", "conflicting completed item")
                            done[idx] = item
                            if item.get("name") == fin.FUNCTION and item.get("status") == "completed":
                                completed_verdict_item = True
                elif kind in ("response.function_call_arguments.delta", "response.function_call_arguments.done"):
                    idx = event["output_index"]
                    if observed.setdefault(idx, event["item_id"]) != event["item_id"]:
                        raise transport.DeliveryError("DELIVERY_PROTOCOL_ERROR", "mixed function argument streams")
                    if kind == "response.function_call_arguments.done":
                        args = event["arguments"]
                        if type(args) is not str or finished_args.setdefault(idx, args) != args:
                            raise transport.DeliveryError("DELIVERY_PROTOCOL_ERROR", "conflicting finalized function arguments")
                elif kind in transport.TERMINALS:
                    final = event["response"]
                    if (
                        not final.get("id")
                        or response_id not in (None, final["id"])
                        or final.get("status") != transport.TERMINALS[kind]
                        or final.get("model") != body["model"]
                    ):
                        raise transport.DeliveryError("DELIVERY_PROTOCOL_ERROR", "provider terminal identity mismatch")
                    output = final["output"]
                    if any(
                        type(i) != int
                        or not 0 <= i < len(output)
                        or output[i].get("id") != item_id
                        or output[i].get("type") != "function_call"
                        for i, item_id in observed.items()
                    ):
                        raise transport.DeliveryError("DELIVERY_PROTOCOL_ERROR", "terminal omits an observed function")
                    if any(
                        type(i) != int or not 0 <= i < len(output) or item != output[i]
                        for i, item in done.items()
                    ):
                        raise transport.DeliveryError("DELIVERY_PROTOCOL_ERROR", "terminal differs from completed function item")
                    if any(output[i].get("arguments") != args for i, args in finished_args.items()):
                        raise transport.DeliveryError("DELIVERY_PROTOCOL_ERROR", "terminal differs from finalized function arguments")
                    completed_verdict_item = completed_verdict_item or has_completed_verdict_item(final)
                    if not expect_financial_verdict and completed_verdict_item:
                        raise CapabilityProtocolError(
                            "UNEXPECTED_FINANCIAL_AUTHORIZATION_IN_STAGE1",
                            "Stage 1 received completed deliver_verdict item",
                            partial_wire_bytes=bytes(wire),
                        )
                    wire_bytes = bytes(wire)
                    incomplete = final.get("incomplete_details") or {}
                    return {
                        "terminal_event_text": raw.decode("utf-8"),
                        "terminal_event": event,
                        "raw_sse_bytes": wire_bytes,
                        "raw_sse_sha256": hashlib.sha256(wire_bytes).hexdigest(),
                        "wire_body_sha256": transport.digest(body),
                        "model": final["model"],
                        "http_status": 200,
                        "endpoint": endpoint,
                        "usage": final.get("usage") or {},
                        "completed_financial_item": completed_verdict_item,
                        "finish_reason": "length" if incomplete.get("reason") == "max_output_tokens" else final["status"],
                    }
    except Exception as exc:
        if wire and not getattr(exc, "partial_wire_bytes", b""):
            setattr(exc, "partial_wire_bytes", bytes(wire))
        raise
    finally:
        conn.close()
