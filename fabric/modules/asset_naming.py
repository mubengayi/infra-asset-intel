"""Enterprise AssetID helpers (ISO 19650-inspired portfolio convention)."""

from __future__ import annotations

import re
from typing import Optional


_ALNUM = re.compile(r"[^A-Z0-9]+")


def normalize_alnum_upper(value: str) -> str:
    text = str(value or "").strip().upper()
    text = _ALNUM.sub("-", text).strip("-")
    return text or "UNKNOWN"


def classify_asset_type(category: Optional[str], str_type: Optional[str]) -> str:
    blob = f"{category or ''} {str_type or ''}".strip().lower()
    if "culvert" in blob:
        return "Culvert"
    if "gardiner" in blob or "elevated" in blob or "expressway" in blob:
        return "ElevatedRoadway"
    if "bridge" in blob or "span" in blob:
        return "Bridge"
    if str_type and str_type.strip():
        # Toronto STR_TYPE often short codes — default Bridge for structure inventory
        return "Bridge"
    return "OtherStructure"


def asset_class_code(asset_type: str) -> str:
    return {
        "Bridge": "BRG",
        "Culvert": "CUL",
        "ElevatedRoadway": "ELV",
        "OtherStructure": "STR",
    }.get(asset_type, "STR")


def build_asset_id(
    source_asset_id: str,
    asset_type: str,
    *,
    geo: str = "ON",
    org: str = "TOR",
) -> str:
    ref = normalize_alnum_upper(source_asset_id)
    return f"{geo}-{org}-{asset_class_code(asset_type)}-{ref}"
