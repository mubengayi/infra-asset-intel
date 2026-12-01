"""Toronto ↔ Ontario candidate matching (no blind ID equality).

Verified = manual overrides only. Automatic rules emit Candidate only.
Output is Toronto-complete: one mapping row per Toronto asset.

Match yield strategy (chosen after reviewing all prior versions):
- V1 (Ontario-centric) produced ~610 *map rows* (= Ontario sites in Toronto bbox,
  Candidate+Unmatched), not 610 Toronto Candidates. It scored well because it
  (1) restricted Ontario to the Toronto bbox and (2) allowed spatial / name
  matches without a tight name-only distance cap.
- Later Toronto-complete rewrites kept the right grain (1 row per Toronto asset)
  but progressively cut Candidates (esp. the 500 m name-only guardrail).
- This version keeps Toronto-complete output and restores V1's high-yield
  bbox-scoped rules, plus the user's SpatialAndName / improved_name_similarity.
"""

from __future__ import annotations

import re
from typing import Any, Optional, Tuple

from geo_utils import haversine_metres, in_toronto_bbox, parse_float


_STOP_WORDS = {
    "OVER",
    "UNDER",
    "AT",
    "THE",
    "OF",
    "BRIDGE",
    "STRUCTURE",
    "CULVERT",
    "NO",
    "STR",
}
_ABBREV_MAP = {
    "DVP": "DON VALLEY PARKWAY",
    "QEW": "QUEEN ELIZABETH WAY",
    "PKWY": "PARKWAY",
    "EXPY": "EXPRESSWAY",
    "HWY": "HIGHWAY",
    "RD": "ROAD",
    "ST": "STREET",
    "AVE": "AVENUE",
    "BLVD": "BOULEVARD",
    "CRES": "CRESCENT",
    "N": "NORTH",
    "S": "SOUTH",
    "E": "EAST",
    "W": "WEST",
    "EB": "EASTBOUND",
    "WB": "WESTBOUND",
    "NB": "NORTHBOUND",
    "SB": "SOUTHBOUND",
}

_POINT_WKT_RE = re.compile(
    r"POINT\s*\(\s*([+-]?\d+(?:\.\d+)?)\s+([+-]?\d+(?:\.\d+)?)\s*\)",
    re.IGNORECASE,
)


def clean_bridge_tokens(name: Optional[str]) -> set[str]:
    text = re.sub(r"[^A-Z0-9\s]", " ", str(name or "").upper())
    expanded: list[str] = []
    for tok in text.split():
        mapped = _ABBREV_MAP.get(tok, tok)
        expanded.extend(mapped.split())
    return {t for t in expanded if t not in _STOP_WORDS and len(t) > 1}


def improved_name_similarity(a: Optional[str], b: Optional[str]) -> float:
    """Jaccard + overlap blend (user-suggested) for short⊂long names."""
    ta, tb = clean_bridge_tokens(a), clean_bridge_tokens(b)
    if not ta or not tb:
        return 0.0
    inter = len(ta & tb)
    if inter == 0:
        return 0.0
    jaccard = inter / len(ta | tb)
    overlap = inter / min(len(ta), len(tb))
    return 0.5 * jaccard + 0.5 * overlap


def name_similarity(a: Optional[str], b: Optional[str]) -> float:
    return improved_name_similarity(a, b)


def owner_is_provincial(owner: Optional[str], needles: list[str]) -> bool:
    text = str(owner or "").lower()
    return any(n.lower() in text for n in needles)


def extract_lat_lon(row: dict[str, Any]) -> Tuple[Optional[float], Optional[float]]:
    lat = parse_float(row.get("Latitude"))
    lon = parse_float(row.get("Longitude"))
    if lat is not None and lon is not None:
        return lat, lon
    wkt = row.get("GeometryWKT")
    if wkt:
        m = _POINT_WKT_RE.search(str(wkt))
        if m:
            return parse_float(m.group(2)), parse_float(m.group(1))
    return None, None


def _ontario_in_toronto_bbox(ontario_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Same geographic scope as V1 — do not score Ottawa/Windsor against Toronto assets."""
    scoped: list[dict[str, Any]] = []
    for o in ontario_rows:
        lat, lon = extract_lat_lon(o)
        if lat is None or lon is None:
            continue
        if in_toronto_bbox(lat, lon):
            scoped.append(o)
    return scoped


def _candidate_row(
    t: dict[str, Any],
    o: dict[str, Any],
    *,
    method: str,
    confidence: float,
    dist: float,
    sim: float,
) -> dict[str, Any]:
    return {
        "AssetID": t["AssetID"],
        "SourceAssetID_Toronto": t["SourceAssetID"],
        "SourceAssetID_Ontario": str(o.get("OntarioSiteId") or ""),
        "SourceSystem_Toronto": "SRC-TOR-BRG-001",
        "SourceSystem_Ontario": "SRC-ON-BCI-001",
        "MappingMethod": method,
        "MappingStatus": "Candidate",
        "MappingConfidence": round(confidence, 4),
        "DistanceMetres": round(dist, 2),
        "NameSimilarity": round(sim, 4),
        "Notes": "",
        "OntarioCurrentBCI": o.get("CurrentBCI"),
        "OntarioLastInspectionDate": o.get("LastInspectionDate"),
        "OntarioType1": o.get("Type1"),
        "OntarioMaterial1": o.get("Material1"),
        "OntarioCategory": o.get("Category"),
        "OntarioLastMajorRehab": o.get("LastMajorRehab"),
        "OntarioLastMinorRehab": o.get("LastMinorRehab"),
        "OntarioStructureName": o.get("StructureName"),
    }


def _best_ontario_for_toronto(
    t: dict[str, Any],
    ontario_rows: list[dict[str, Any]],
    *,
    max_distance_m: float,
    owner_distance_m: float,
    min_name_similarity: float,
    owner_needles: list[str],
) -> Optional[dict[str, Any]]:
    t_lat, t_lon = extract_lat_lon(t)
    if t_lat is None or t_lon is None:
        return None

    best: Optional[dict[str, Any]] = None
    for o in ontario_rows:
        o_id = str(o.get("OntarioSiteId") or "")
        if not o_id:
            continue
        o_lat, o_lon = extract_lat_lon(o)
        if o_lat is None or o_lon is None:
            continue

        dist = haversine_metres(t_lat, t_lon, o_lat, o_lon)
        sim = improved_name_similarity(t.get("AssetName"), o.get("StructureName"))
        provincial = owner_is_provincial(o.get("Owner"), owner_needles)

        method = None
        confidence = 0.0

        # User bands (Verified never auto-emitted)
        if dist <= 100.0 and sim >= 0.50:
            method = "SpatialAndNameTight"
            confidence = min(0.95, 0.75 + 0.20 * sim)
        elif dist <= 250.0 and sim >= 0.55:
            method = "SpatialAndNameWide"
            confidence = round(0.65 + 0.20 * sim * (1.0 - dist / 250.0), 4)
        elif provincial and dist <= owner_distance_m:
            method = "OwnerPlusSpatial"
            confidence = max(0.0, 0.75 * (1.0 - dist / max(owner_distance_m, 1.0)))
        elif dist <= max_distance_m:
            method = "SpatialProximity"
            confidence = max(0.0, 0.65 * (1.0 - dist / max(max_distance_m, 1.0)))
        elif sim >= min_name_similarity:
            # V1 behaviour: name-only OK once Ontario is already Toronto-bbox scoped
            # (no extra 500 m cap — that was the main Candidate killer)
            method = "NameSimilarity"
            confidence = min(0.55, sim * 0.55)
        else:
            continue

        cand = _candidate_row(
            t, o, method=method, confidence=confidence, dist=dist, sim=sim
        )
        if best is None or cand["MappingConfidence"] > best["MappingConfidence"]:
            best = cand
    return best


def match_ontario_to_toronto(
    toronto_rows: list[dict[str, Any]],
    ontario_rows: list[dict[str, Any]],
    *,
    max_distance_m: float = 100.0,
    owner_distance_m: float = 150.0,
    min_name_similarity: float = 0.55,
    owner_needles: Optional[list[str]] = None,
    verified_overrides: Optional[list[dict[str, Any]]] = None,
    restrict_ontario_to_toronto_bbox: bool = True,
) -> list[dict[str, Any]]:
    """
    Return one mapping row per Toronto asset.

    Status: Verified (manual overrides only), Candidate, or Unmatched.
    """
    owner_needles = owner_needles or ["Provincial", "MTO"]
    verified_overrides = verified_overrides or []

    ontario_pool = (
        _ontario_in_toronto_bbox(ontario_rows)
        if restrict_ontario_to_toronto_bbox
        else ontario_rows
    )

    tor_by_source = {str(r.get("SourceAssetID")): r for r in toronto_rows}
    ont_by_id = {str(o.get("OntarioSiteId")): o for o in ontario_rows if o.get("OntarioSiteId")}

    verified_toronto: set[str] = set()
    mappings_by_asset: dict[str, dict[str, Any]] = {}

    for ov in verified_overrides:
        t_id = str(ov.get("toronto_source_asset_id") or "")
        o_id = str(ov.get("ontario_site_id") or "")
        t = tor_by_source.get(t_id)
        o = ont_by_id.get(o_id)
        if not t or not o_id:
            continue
        aid = str(t["AssetID"])
        verified_toronto.add(aid)
        mappings_by_asset[aid] = {
            "AssetID": aid,
            "SourceAssetID_Toronto": t_id,
            "SourceAssetID_Ontario": o_id,
            "SourceSystem_Toronto": "SRC-TOR-BRG-001",
            "SourceSystem_Ontario": "SRC-ON-BCI-001",
            "MappingMethod": "ManualConfig",
            "MappingStatus": "Verified",
            "MappingConfidence": float(ov.get("mapping_confidence") or 1.0),
            "DistanceMetres": None,
            "NameSimilarity": None,
            "Notes": str(ov.get("notes") or "verified_overrides"),
            "OntarioCurrentBCI": (o or {}).get("CurrentBCI"),
            "OntarioLastInspectionDate": (o or {}).get("LastInspectionDate"),
            "OntarioType1": (o or {}).get("Type1"),
            "OntarioMaterial1": (o or {}).get("Material1"),
            "OntarioCategory": (o or {}).get("Category"),
            "OntarioLastMajorRehab": (o or {}).get("LastMajorRehab"),
            "OntarioLastMinorRehab": (o or {}).get("LastMinorRehab"),
            "OntarioStructureName": (o or {}).get("StructureName"),
        }

    for t in toronto_rows:
        aid = str(t["AssetID"])
        if aid in verified_toronto:
            continue
        best = _best_ontario_for_toronto(
            t,
            ontario_pool,
            max_distance_m=max_distance_m,
            owner_distance_m=owner_distance_m,
            min_name_similarity=min_name_similarity,
            owner_needles=owner_needles,
        )
        if best:
            mappings_by_asset[aid] = best
        else:
            t_lat, _ = extract_lat_lon(t)
            note = "No Ontario candidate under configured rules"
            if t_lat is None:
                note = "Missing Toronto coordinates; cannot spatial-match"
            elif restrict_ontario_to_toronto_bbox and not ontario_pool:
                note = "No Ontario sites in Toronto bbox"
            mappings_by_asset[aid] = {
                "AssetID": aid,
                "SourceAssetID_Toronto": t["SourceAssetID"],
                "SourceAssetID_Ontario": None,
                "SourceSystem_Toronto": "SRC-TOR-BRG-001",
                "SourceSystem_Ontario": None,
                "MappingMethod": "None",
                "MappingStatus": "Unmatched",
                "MappingConfidence": 0.0,
                "DistanceMetres": None,
                "NameSimilarity": None,
                "Notes": note,
                "OntarioCurrentBCI": None,
                "OntarioLastInspectionDate": None,
                "OntarioType1": None,
                "OntarioMaterial1": None,
                "OntarioCategory": None,
                "OntarioLastMajorRehab": None,
                "OntarioLastMinorRehab": None,
                "OntarioStructureName": None,
            }

    return [mappings_by_asset[aid] for aid in sorted(mappings_by_asset.keys())]
