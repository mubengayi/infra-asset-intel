"""Sanitize column names for Delta tables while preserving original-name mappings.

Delta rejects characters among: space , ; { } ( ) \\n \\t =
Ontario open data headers include spaces, parentheses, '/', and '°'.
"""

from __future__ import annotations

import re
from typing import Iterable


_INVALID = re.compile(r"[ ,;{}()\n\t=]+")
_MULTI_UNDERSCORE = re.compile(r"_+")


def sanitize_delta_column_name(name: str, *, used: set[str] | None = None) -> str:
    """Return a Delta-safe column name; ensure uniqueness within `used` if provided."""
    raw = str(name)
    # Normalize common problematic glyphs before stripping
    cleaned = (
        raw.replace("°", "")
        .replace("/", "_")
        .replace("-", "_")
        .replace(".", "_")
        .strip()
    )
    cleaned = _INVALID.sub("_", cleaned)
    cleaned = _MULTI_UNDERSCORE.sub("_", cleaned).strip("_")
    if not cleaned:
        cleaned = "col"
    if cleaned[0].isdigit():
        cleaned = f"c_{cleaned}"

    if used is None:
        return cleaned

    candidate = cleaned
    i = 2
    while candidate in used:
        candidate = f"{cleaned}_{i}"
        i += 1
    used.add(candidate)
    return candidate


def build_column_rename_map(columns: Iterable[str]) -> dict[str, str]:
    """Map original source column name -> Delta-safe name."""
    used: set[str] = set()
    mapping: dict[str, str] = {}
    for col in columns:
        mapping[str(col)] = sanitize_delta_column_name(str(col), used=used)
    return mapping
