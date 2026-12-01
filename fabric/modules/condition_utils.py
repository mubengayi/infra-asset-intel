"""Condition category helpers (BCI bands + Toronto CONDITION normalisation)."""

from __future__ import annotations

import re
from typing import Optional

from geo_utils import parse_float

_STANDARD = ("Good", "Fair", "Poor", "Unknown")
_BAND_RE = re.compile(r"\b(GOOD|FAIR|POOR)\b", re.IGNORECASE)


def bci_to_condition_category(bci) -> str:
    """Good 70–100, Fair 60–69, Poor 0–59, Unknown if missing/invalid."""
    val = parse_float(bci)
    if val is None:
        return "Unknown"
    if val >= 70:
        return "Good"
    if val >= 60:
        return "Fair"
    if val >= 0:
        return "Poor"
    return "Unknown"


def normalize_toronto_condition_category(condition) -> str:
    """Map Toronto published CONDITION text → Good / Fair / Poor / Unknown.

    Keeps only the standard band. Examples:
      "GOOD - Rehabilitated" → "Good"
      "Fair" → "Fair"
      blank / unrecognised → "Unknown"
    """
    if condition is None:
        return "Unknown"
    text = str(condition).strip()
    if not text or text.lower() in {"none", "nan", "null", "unknown", "n/a", "na", "-"}:
        return "Unknown"

    # Exact standard value (any case)
    for band in ("Good", "Fair", "Poor"):
        if text.lower() == band.lower():
            return band

    match = _BAND_RE.search(text)
    if match:
        token = match.group(1).upper()
        return {"GOOD": "Good", "FAIR": "Fair", "POOR": "Poor"}[token]

    return "Unknown"


def resolve_condition_category(bci=None, toronto_condition=None) -> str:
    """Prefer Ontario BCI band; else normalise Toronto Condition; else Unknown."""
    bci_cat = bci_to_condition_category(bci)
    if bci_cat != "Unknown":
        return bci_cat
    return normalize_toronto_condition_category(toronto_condition)


def parse_optional_int(value) -> Optional[int]:
    if value is None:
        return None
    text = str(value).strip()
    if not text or text.lower() in {"none", "nan", "null", ""}:
        return None
    digits = "".join(ch for ch in text if ch.isdigit())
    if len(digits) >= 4 and len(text) <= 6:
        # year-like
        try:
            return int(digits[:4])
        except ValueError:
            return None
    try:
        return int(float(text))
    except ValueError:
        if digits:
            try:
                return int(digits)
            except ValueError:
                return None
        return None
