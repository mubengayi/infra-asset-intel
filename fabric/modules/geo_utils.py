"""Lightweight geospatial helpers (no GeoPandas required for matching)."""

from __future__ import annotations

import math
from typing import Optional, Tuple


def parse_float(value) -> Optional[float]:
    if value is None:
        return None
    text = str(value).strip()
    if text == "" or text.lower() in {"none", "nan", "null"}:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def haversine_metres(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return 2 * r * math.asin(math.sqrt(min(1.0, a)))


def point_wkt(lon: Optional[float], lat: Optional[float]) -> Optional[str]:
    if lon is None or lat is None:
        return None
    return f"POINT ({lon} {lat})"


def in_toronto_bbox(lat: Optional[float], lon: Optional[float]) -> bool:
    """Loose WGS84 envelope for City of Toronto (+ small buffer)."""
    if lat is None or lon is None:
        return False
    return 43.45 <= lat <= 43.95 and -79.75 <= lon <= -79.05


def coords_valid_ontario_envelope(lat: Optional[float], lon: Optional[float]) -> bool:
    if lat is None or lon is None:
        return False
    return 41.0 <= lat <= 57.0 and -95.0 <= lon <= -74.0
