"""Map Ontario type/material/category text → IFC ComponentCategory."""

from __future__ import annotations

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


def load_rules() -> tuple[list[dict[str, Any]], str]:
    try:
        from config_loader import load_yaml

        cfg = load_yaml("ifc_type_material_map.yaml")
        rules = cfg.get("rules") or DEFAULT_RULES
        default = cfg.get("default_component_category") or "OTHER"
        return rules, default
    except Exception:  # noqa: BLE001
        return DEFAULT_RULES, "OTHER"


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
