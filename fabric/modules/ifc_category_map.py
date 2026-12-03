"""BIM mapping helpers.

- Ontario TYPE/MATERIAL/CATEGORY text -> IFC ComponentCategory.
- IFC component classification (IfcType first, name text only as fallback).
- Ontario span-count parsing and span-aware, deterministic component selection.

The IFC link is a demonstrative typology match against one public sample model,
not an as-built Toronto GlobalId mapping.
"""

from __future__ import annotations

import re
import zlib
from typing import Any, Optional


DEFAULT_RULES = [
    {"match_any": ["deck", "slab"], "component_category": "DECK"},
    {"match_any": ["girder", "beam", "steel beam", "box girder"], "component_category": "GIRD"},
    {"match_any": ["pier", "column", "bent"], "component_category": "PIER"},
    {"match_any": ["abutment", "abut"], "component_category": "ABUT"},
    {"match_any": ["bearing"], "component_category": "BEAR"},
    {"match_any": ["foundation", "footing", "pile"], "component_category": "FNDN"},
    {"match_any": ["culvert", "rigid frame", "box culvert"], "component_category": "OTHER"},
    {"match_any": ["concrete", "steel", "timber", "truss", "arch"], "component_category": "OTHER"},
]

# IfcType-first rules (first match wins). Standard IFC entity names only.
# `name_contains` (optional) is matched against the component Name + ObjectType.
# Mirrors the `ifc_type_rules` in config/ifc_mapping.yaml, which overrides these.
DEFAULT_IFC_TYPE_RULES = [
    {"ifc_type": "IfcBeam", "name_contains": ["diaphragm", "crossbeam"], "maps_to": "OTHER"},
    {"ifc_type": "IfcBeam", "name_contains": ["predalle", "slab", "deck"], "maps_to": "DECK"},
    {"ifc_type": "IfcBeam", "maps_to": "GIRD"},
    {"ifc_type": "IfcSlab", "maps_to": "DECK"},
    {"ifc_type": "IfcColumn", "maps_to": "PIER"},
    {"ifc_type": "IfcPile", "maps_to": "FNDN"},
    {"ifc_type": "IfcFooting", "maps_to": "FNDN"},
    {"ifc_type": "IfcBearing", "maps_to": "BEAR"},
    {"ifc_type": "IfcMechanicalFastener", "maps_to": "OTHER"},
    {"ifc_type": "IfcFastener", "maps_to": "OTHER"},
    {"ifc_type": "IfcReinforcingBar", "maps_to": "OTHER"},
]


def load_rules() -> tuple[list[dict[str, Any]], str]:
    try:
        from config_loader import load_yaml

        cfg = load_yaml("ifc_type_material_map.yaml")
        rules = cfg.get("rules") or DEFAULT_RULES
        default = cfg.get("default_component_category") or "OTHER"
        return rules, default
    except Exception:  # noqa: BLE001
        return DEFAULT_RULES, "OTHER"


def load_ifc_type_rules() -> list[dict[str, Any]]:
    try:
        from config_loader import load_yaml

        cfg = load_yaml("ifc_mapping.yaml")
        rules = cfg.get("ifc_type_rules")
        if rules:
            return rules
    except Exception:  # noqa: BLE001
        pass
    return DEFAULT_IFC_TYPE_RULES


def map_ontario_to_component_category(
    type1: Optional[str] = None,
    material1: Optional[str] = None,
    category: Optional[str] = None,
) -> str:
    blob = f"{type1 or ''} {material1 or ''} {category or ''}".lower()
    rules, default = load_rules()
    for rule in rules:
        for token in rule.get("match_any") or []:
            if token.lower() in blob:
                return str(rule.get("component_category") or default)
    return default


def is_culvert(*values: Any) -> bool:
    """True if any value (e.g. Ontario CATEGORY, Toronto AssetType) says culvert."""
    return any("culvert" in str(v).lower() for v in values if v is not None)


def classify_ifc_component(
    ifc_type: Optional[str],
    name: Optional[str] = None,
    object_type: Optional[str] = None,
    material: Optional[str] = None,
    rules: Optional[list[dict[str, Any]]] = None,
) -> str:
    """Component category from IfcType first; name/material text only as a fallback."""
    rules = rules if rules is not None else load_ifc_type_rules()
    type_key = str(ifc_type or "").strip().lower()
    text = f"{name or ''} {object_type or ''}".lower()

    for rule in rules:
        if str(rule.get("ifc_type") or "").strip().lower() != type_key:
            continue
        tokens = rule.get("name_contains")
        if tokens and not any(str(tok).lower() in text for tok in tokens):
            continue
        category = rule.get("maps_to")
        if category:
            return str(category)

    # Fallback for IfcTypes without a rule: keyword heuristics on all text.
    blob = f"{ifc_type or ''} {name or ''} {object_type or ''} {material or ''}".lower()
    if "deck" in blob or "slab" in blob:
        return "DECK"
    if "pier" in blob or "column" in blob:
        return "PIER"
    if "abut" in blob:
        return "ABUT"
    if "bearing" in blob:
        return "BEAR"
    if "beam" in blob or "girder" in blob:
        return "GIRD"
    if "foundation" in blob or "footing" in blob:
        return "FNDN"
    return "OTHER"


# "(1)=20.5 (2)=24.2" style span listings in Ontario SPAN DETAILS (m)
_SPAN_LISTING_RE = re.compile(r"\(\s*(\d+)\s*\)\s*=")
_MAX_PLAUSIBLE_SPANS = 200


def parse_ontario_span_count(
    number_of_spans: Any = None, span_details: Any = None
) -> Optional[int]:
    """Best-effort span count from NUMBER OF SPAN / CELLS, else SPAN DETAILS (m)."""
    if number_of_spans is not None:
        match = re.search(r"\d+", str(number_of_spans))
        if match:
            n = int(match.group())
            if 1 <= n <= _MAX_PLAUSIBLE_SPANS:
                return n

    if span_details is not None:
        indices = [int(x) for x in _SPAN_LISTING_RE.findall(str(span_details))]
        indices = [i for i in indices if 1 <= i <= _MAX_PLAUSIBLE_SPANS]
        if indices:
            return max(indices)
    return None


# Span index tokens in IFC names, e.g. "Diaphragm_SP18_P01_RC02", "Predalle_Span06_RC01"
_IFC_SPAN_RE = re.compile(r"(?:^|[^A-Za-z0-9])SP(?:AN)?[\s_\-]*0*(\d{1,3})(?![0-9])", re.IGNORECASE)


def ifc_span_index(*texts: Any) -> Optional[int]:
    """Span number encoded in an IFC component name/ObjectType, if any."""
    joined = " ".join(str(t) for t in texts if t)
    match = _IFC_SPAN_RE.search(joined)
    return int(match.group(1)) if match else None


def select_component(
    pool: list[dict[str, Any]],
    asset_id: str,
    span_count: Optional[int] = None,
) -> tuple[dict[str, Any], str]:
    """Deterministically pick a component from `pool` for `asset_id`.

    When the asset's span count is known, components whose encoded span index
    exceeds it are excluded (a 3-span bridge should not link to span 18).
    Components without a span index are always eligible. Returns
    (component, basis note).
    """
    ordered = sorted(pool, key=lambda c: str(c.get("GlobalId") or ""))
    basis = "span count unknown; no span filter"

    if span_count is not None:
        eligible = []
        for comp in ordered:
            idx = ifc_span_index(comp.get("ComponentName"), comp.get("ObjectType"))
            if idx is None or idx <= span_count:
                eligible.append(comp)
        if eligible:
            ordered = eligible
            basis = f"span-aware (Ontario spans={span_count})"
        else:
            basis = f"span filter empty (Ontario spans={span_count}); unfiltered"

    pick = zlib.crc32(str(asset_id).encode("utf-8")) % len(ordered)
    return ordered[pick], basis
