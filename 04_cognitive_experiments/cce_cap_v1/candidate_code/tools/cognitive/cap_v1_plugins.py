"""Isolated 2x2 Factorial CognitivePlugins for CCE-CAP-V1 (Arms A, B, C, D).

  - Arm A (`cap_v1_static_econ`): Static 1-turn contract economic facts (shared economics, NO MRE).
  - Arm B (`cap_v1_static_mre`):  Static 1-turn exact Arm A + minimal MRE expiry financial outcomes.
  - Arm C (`cap_v1_tool_econ`):   Clean `default_v1` board + 2-turn read-only `query_frozen_contract_economics`.
  - Arm D (`cap_v1_tool_mre`):    Clean `default_v1` board + 2-turn read-only `query_frozen_mre_underwriting_outcomes`.

`deploy/cognitive/active.json` stays untouched (`default_v1`).
"""
from __future__ import annotations

import hashlib
from pathlib import Path
import threading
from typing import Any, Mapping

from . import register_plugin
from .cap_v1_protocol import capability_tool_name
from .cap_v1_semantics import (
    EXPECTED_CORE_SHA256,
    EXPECTED_POOL_BINARY_SHA256,
    EXPECTED_POOL_N,
    build_capability_payload,
    format_static_section_6,
    format_tool_output_json,
    inject_sections,
)
from .default_v1 import DefaultCognitivePlugin

_CAP_DIR = Path(__file__).resolve().parents[2] / "deploy" / "cognitive" / "cap_v1"
_MRE_ASSET_DIR = _CAP_DIR / "mre_frozen"

CAP_ECON_RECENCY_NOTE = (
    "\n经济提示：c₀（0.1 BTC/腿）为非成交盘口参考（已扣保护腿与入场费），结合路径与盈亏线衡量补偿，勿改 Accept/Reject/Unknown 规则。"
)
CAP_MRE_ONLY_RECENCY_NOTE = (
    "\nMRE 提示：到期三态与净亏强度仅作持有至到期反事实参考（不含 M1/TP85 退出），不作 Reject/退出触发，禁写入条件 C。"
)


class _CapV1BasePlugin(DefaultCognitivePlugin):
    include_mre: bool = False
    delivery_mode: str = "static"  # "static" | "tool_2turn"
    include_cognitive_notes: bool = True

    def __init__(
        self,
        prompt_path: Path | None = None,
        asset_dir: Path | None = None,
        *,
        allow_research_override: bool = False,
    ) -> None:
        super().__init__(prompt_path=prompt_path)
        self._asset_dir = asset_dir or _MRE_ASSET_DIR
        self._allow_research_override = bool(allow_research_override)
        self._local = threading.local()

    @property
    def last_capability_payload(self) -> dict[str, Any] | None:
        return getattr(self._local, "last_capability_payload", None)

    @last_capability_payload.setter
    def last_capability_payload(self, value: dict[str, Any] | None) -> None:
        self._local.last_capability_payload = value

    def capability_tool(self) -> str | None:
        return capability_tool_name(self.include_mre) if self.delivery_mode == "tool_2turn" else None

    def compute_capability_payload(self, source: Mapping[str, Any], context: Mapping[str, Any] | None = None) -> dict[str, Any]:
        payload = build_capability_payload(
            source,
            context,
            include_mre=self.include_mre,
            asset_dir=self._asset_dir,
            allow_research_override=self._allow_research_override,
        )
        self.last_capability_payload = payload
        return payload

    def execute_readonly_capability(
        self,
        source: Mapping[str, Any],
        context: Mapping[str, Any] | None,
        *,
        hand_id: str,
        packet_hash: str,
    ) -> tuple[dict[str, Any], str]:
        """Deterministic read-only capability execution for Arms C/D (zero LLM, zero mutation)."""
        payload = self.compute_capability_payload(source, context)
        return payload, format_tool_output_json(payload, hand_id=hand_id, packet_hash=packet_hash)

    def provenance(self) -> dict[str, Any]:
        prov = super().provenance()
        prov["render_version"] = self.render_version
        prov["delivery_mode"] = self.delivery_mode
        prov["capability_tool"] = self.capability_tool()
        for fname in ("cap_v1_plugins.py", "cap_v1_semantics.py", "cap_v1_protocol.py", "mre_index_1h_v1.py"):
            p = Path(__file__).with_name(fname)
            if p.is_file():
                prov["generator"][fname] = hashlib.sha256(p.read_bytes()).hexdigest()
        if self.include_mre:
            prov["mre_asset"] = {
                "asset_id": "MRE_FHS_HAR_1H_DOW_V1",
                "contract_version": "mre_fhs_har_1h_dow@1.0.0",
                "expected_core_sha256": EXPECTED_CORE_SHA256,
                "expected_pool_binary_sha256": EXPECTED_POOL_BINARY_SHA256,
                "expected_pool_n": EXPECTED_POOL_N,
            }
        return prov


class CapV1StaticEconPlugin(_CapV1BasePlugin):
    """Arm A: Static 1-turn shared contract economics (no MRE)."""

    name = "cap_v1_static_econ"
    version = "player_initial_system@3.0-cap-static-econ+render-1.3-cap-econ"
    render_version = "player_input_p0_strict@1.3+cap-static-econ"
    include_mre = False
    delivery_mode = "static"

    def __init__(self, prompt_path: Path | None = None, asset_dir: Path | None = None, *, allow_research_override: bool = False) -> None:
        super().__init__(
            prompt_path=prompt_path or (_CAP_DIR / "prompt_cap_v1_static_econ.json"),
            asset_dir=asset_dir,
            allow_research_override=allow_research_override,
        )

    def render_evidence(self, source: Mapping[str, Any], context: Mapping[str, Any]) -> str:
        base_md = super().render_evidence(source, context)
        payload = self.compute_capability_payload(source, context)
        sec6 = format_static_section_6(payload)
        return inject_sections(base_md, extra_board_blocks=[sec6], extra_closing_note=CAP_ECON_RECENCY_NOTE)


class CapV1StaticMrePlugin(_CapV1BasePlugin):
    """Arm B: Static 1-turn exact Arm A + minimal MRE expiry financial outcomes."""

    name = "cap_v1_static_mre"
    version = "player_initial_system@3.0-cap-static-mre+render-1.3-cap-mre"
    render_version = "player_input_p0_strict@1.3+cap-static-mre"
    include_mre = True
    delivery_mode = "static"

    def __init__(self, prompt_path: Path | None = None, asset_dir: Path | None = None, *, allow_research_override: bool = False) -> None:
        super().__init__(
            prompt_path=prompt_path or (_CAP_DIR / "prompt_cap_v1_static_mre.json"),
            asset_dir=asset_dir,
            allow_research_override=allow_research_override,
        )

    def render_evidence(self, source: Mapping[str, Any], context: Mapping[str, Any]) -> str:
        base_md = super().render_evidence(source, context)
        payload = self.compute_capability_payload(source, context)
        sec6 = format_static_section_6(payload)
        mre_avail = (payload.get("mre_outcomes") or {}).get("quality_status") in ("VALID", "LIMITED")
        note = CAP_ECON_RECENCY_NOTE + (CAP_MRE_ONLY_RECENCY_NOTE if mre_avail else "")
        return inject_sections(base_md, extra_board_blocks=[sec6], extra_closing_note=note)


class CapV1ToolEconPlugin(_CapV1BasePlugin):
    """Arm C: Clean `default_v1` board + 2-turn read-only `query_frozen_contract_economics`."""

    name = "cap_v1_tool_econ"
    version = "player_initial_system@3.0-cap-tool-econ+render-1.3"
    render_version = "player_input_p0_strict@1.3"
    include_mre = False
    delivery_mode = "tool_2turn"

    def __init__(self, prompt_path: Path | None = None, asset_dir: Path | None = None, *, allow_research_override: bool = False) -> None:
        super().__init__(
            prompt_path=prompt_path or (_CAP_DIR / "prompt_cap_v1_tool_econ.json"),
            asset_dir=asset_dir,
            allow_research_override=allow_research_override,
        )

    def render_evidence(self, source: Mapping[str, Any], context: Mapping[str, Any]) -> str:
        # Clean objective board only (items 1..5 verbatim); economic facts delivered dynamically via Turn 1 tool.
        return super().render_evidence(source, context)


class CapV1ToolMrePlugin(_CapV1BasePlugin):
    """Arm D: Clean `default_v1` board + 2-turn read-only `query_frozen_mre_underwriting_outcomes`."""

    name = "cap_v1_tool_mre"
    version = "player_initial_system@3.0-cap-tool-mre+render-1.3"
    render_version = "player_input_p0_strict@1.3"
    include_mre = True
    delivery_mode = "tool_2turn"

    def __init__(self, prompt_path: Path | None = None, asset_dir: Path | None = None, *, allow_research_override: bool = False) -> None:
        super().__init__(
            prompt_path=prompt_path or (_CAP_DIR / "prompt_cap_v1_tool_mre.json"),
            asset_dir=asset_dir,
            allow_research_override=allow_research_override,
        )

    def render_evidence(self, source: Mapping[str, Any], context: Mapping[str, Any]) -> str:
        # Clean objective board only (items 1..5 verbatim); econ + MRE outcomes delivered dynamically via Turn 1 tool.
        return super().render_evidence(source, context)


register_plugin(CapV1StaticEconPlugin())
register_plugin(CapV1StaticMrePlugin())
register_plugin(CapV1ToolEconPlugin())
register_plugin(CapV1ToolMrePlugin())
