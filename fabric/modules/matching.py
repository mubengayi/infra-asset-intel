"""Toronto ↔ Ontario multi-signal one-to-one entity resolution.

No blind ID equality (STR_ID != Ontario SITE N°).
Verified = manual overrides only. Automatic rules emit Candidate only.
Output is Toronto-complete: one mapping row per Toronto asset, with at most
one Toronto asset automatically assigned to any Ontario site (mutual-best 1:1).

Signals (default weights, renormalized when year is missing):
- Geographic proximity (Haversine within search radius, default 300 m): 0.40
- Name similarity (tokens + character similarity, directional tokens kept): 0.32
- Structure type compatibility (Bridge / Culvert; conflict rejected): 0.16
- Year built difference (excluded from denominator when missing): 0.12

Zero schema changes: detailed per-signal scores and rejection reasons are
recorded in the existing `Notes` column for auditability.
"""

from __future__ import annotations

from datetime import datetime
from difflib import SequenceMatcher
import re
from typing import Any, Optional, Tuple
import unicodedata

from geo_utils import haversine_metres, in_toronto_bbox, parse_float

try:
    from rapidfuzz import fuzz as _rapidfuzz  # type: ignore[import-not-found]
except ImportError:
    _rapidfuzz = None


_STOP_WORDS = {
    "OVER",
    "UNDER",
    "AT",
    "THE",
    "OF",
    "TO",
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
    "DR": "DRIVE",
    "BRI": "BRIDGE",
    "OPASS": "OVERPASS",
    "UPASS": "UNDERPASS",
    "COL": "COLLECTOR",
    "N": "NORTH",
    "S": "SOUTH",
    "E": "EAST",
    "W": "WEST",
    "EB": "EASTBOUND",
    "WB": "WESTBOUND",
    "NB": "NORTHBOUND",
    "SB": "SOUTHBOUND",
    "EBL": "EASTBOUND",
    "WBL": "WESTBOUND",
    "NBL": "NORTHBOUND",
    "SBL": "SOUTHBOUND",
}

_OPASS_APOSTROPHE_RE = re.compile(r"\bO['’]PASS\b", re.IGNORECASE)
_POINT_WKT_RE = re.compile(
    r"POINT\s*\(\s*([+-]?\d+(?:\.\d+)?)\s+([+-]?\d+(?:\.\d+)?)\s*\)",
    re.IGNORECASE,
)

DEFAULT_WEIGHTS: dict[str, float] = {
    "geo": 0.40,
    "name": 0.32,
    "type": 0.16,
    "year": 0.12,
}


def normalize_name(value: Optional[str]) -> str:
    """Normalize bridge name: NFKD accent strip, expand abbreviations, drop stop words."""
    if value is None:
        return ""
    text = str(value).upper().strip()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = _OPASS_APOSTROPHE_RE.sub("OVERPASS", text)
    text = re.sub(r"[^A-Z0-9\s]", " ", text)

    expanded: list[str] = []
    for tok in text.split():
        mapped = _ABBREV_MAP.get(tok, tok)
        expanded.extend(mapped.split())

    tokens = [t for t in expanded if t not in _STOP_WORDS and len(t) > 1]
    return " ".join(tokens)


def clean_bridge_tokens(name: Optional[str]) -> set[str]:
    norm = normalize_name(name)
    return set(norm.split()) if norm else set()


def _char_ratio(a: str, b: str) -> float:
    if _rapidfuzz is not None:
        return float(_rapidfuzz.ratio(a, b)) / 100.0
    return SequenceMatcher(None, a, b).ratio()


def improved_name_similarity(a: Optional[str], b: Optional[str]) -> float:
    """Blend Jaccard, Dice, containment, and order-tolerant character similarity."""
    na = normalize_name(a)
    nb = normalize_name(b)
    if not na or not nb:
        return 0.0
    if na == nb:
        return 1.0

    ta = set(na.split())
    tb = set(nb.split())
    inter = ta & tb

    sorted_a = " ".join(sorted(ta))
    sorted_b = " ".join(sorted(tb))
    char_sim = max(_char_ratio(na, nb), _char_ratio(sorted_a, sorted_b))

    if not inter:
        # Rescue minor spelling typos without rewarding unrelated strings.
        return round(0.25 * char_sim, 4) if char_sim >= 0.75 else 0.0

    jaccard = len(inter) / len(ta | tb)
    dice = (2.0 * len(inter)) / (len(ta) + len(tb))
    containment = len(inter) / min(len(ta), len(tb))

    score = (
        0.35 * jaccard
        + 0.25 * dice
        + 0.15 * containment
        + 0.25 * char_sim
    )
    return min(1.0, max(0.0, score))


def name_similarity(a: Optional[str], b: Optional[str]) -> float:
    return improved_name_similarity(a, b)


def owner_is_provincial(owner: Optional[str], needles: list[str]) -> bool:
    text = str(owner or "").lower()
    return any(n.lower() in text for n in needles)


def extract_lat_lon(row: dict[str, Any]) -> Tuple[Optional[float], Optional[float]]:
    lat = parse_float(row.get("Latitude"))
    lon = parse_float(row.get("Longitude"))
    if lat is not None and lon is not None:
        if -90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0:
            return lat, lon
    wkt = row.get("GeometryWKT")
    if wkt:
        m = _POINT_WKT_RE.search(str(wkt))
        if m:
            w_lat = parse_float(m.group(2))
            w_lon = parse_float(m.group(1))
            if (
                w_lat is not None
                and w_lon is not None
                and -90.0 <= w_lat <= 90.0
                and -180.0 <= w_lon <= 180.0
            ):
                return w_lat, w_lon
    return None, None


def normalize_structure_type(*values: Optional[str]) -> str:
    """Map source type/category strings into BRIDGE, CULVERT, or UNKNOWN."""
    for val in values:
        if val is None:
            continue
        text = str(val).upper().strip()
        if not text or text in {"NONE", "NAN", "NULL", "UNKNOWN"}:
            continue
        if "CULVERT" in text:
            return "CULVERT"
        if any(k in text for k in ("BRIDGE", "ELEVATED", "OVERPASS", "UNDERPASS", "VIADUCT")):
            return "BRIDGE"
    return "UNKNOWN"


def structure_type_score(t_type: str, o_type: str) -> float:
    if t_type == "UNKNOWN" or o_type == "UNKNOWN":
        return 0.5
    return 1.0 if t_type == o_type else 0.0


def geographic_score(distance_m: float) -> float:
    if distance_m <= 25.0:
        return 1.00
    if distance_m <= 50.0:
        return 0.90
    if distance_m <= 100.0:
        return 0.75
    if distance_m <= 200.0:
        return 0.50
    if distance_m <= 300.0:
        return 0.25
    return 0.0


def _parse_year(value: Any) -> Optional[int]:
    if value is None:
        return None
    text = str(value).strip()
    if not text or text.lower() in {"none", "nan", "null"}:
        return None
    try:
        y = int(float(text))
    except (ValueError, TypeError):
        return None
    if 1800 <= y <= datetime.utcnow().year + 1:
        return y
    return None


def _is_blank(value: Any) -> bool:
    """True for None, NaN/NaT, and empty/placeholder strings."""
    if value is None:
        return True
    try:
        if value != value:  # NaN
            return True
    except Exception:  # noqa: BLE001
        pass
    return str(value).strip().lower() in {"", "none", "nan", "nat", "null", "<na>"}


def fill_missing_construction_year(
    toronto_rows: list[dict[str, Any]],
    mappings: list[dict[str, Any]],
    ontario_rows: list[dict[str, Any]],
) -> int:
    """Fill a *missing* Toronto ConstructionYear from the matched Ontario YearBuilt.

    - Only Candidate/Verified rows with an Ontario site are used.
    - Only fills when the Toronto year is blank; an existing (even odd) Toronto
      value is never overwritten.
    - The Ontario year must be a plausible year (1800..current year + 1).
    - Provenance is appended to the mapping row's ``Notes`` (no schema change).

    Mutates ``toronto_rows`` (ConstructionYear) and ``mappings`` (Notes).
    Call AFTER matching so the filled year never feeds back into scoring.
    Returns the number of Toronto rows filled.
    """
    ont_by_id = {
        str(o.get("OntarioSiteId")): o for o in ontario_rows if o.get("OntarioSiteId")
    }
    map_by_aid = {
        str(m["AssetID"]): m
        for m in mappings
        if m.get("MappingStatus") in {"Candidate", "Verified"}
        and m.get("SourceAssetID_Ontario")
    }

    filled = 0
    for t in toronto_rows:
        m = map_by_aid.get(str(t["AssetID"]))
        if m is None or not _is_blank(t.get("ConstructionYear")):
            continue
        o_id = str(m["SourceAssetID_Ontario"])
        o_year = _parse_year((ont_by_id.get(o_id) or {}).get("YearBuilt"))
        if o_year is None:
            continue
        t["ConstructionYear"] = o_year
        note = f"ConstructionYear {o_year} filled from Ontario {o_id}"
        m["Notes"] = f"{m['Notes']}; {note}" if m.get("Notes") else note
        filled += 1
    return filled


def year_built_score(
    t_year: Optional[int], o_year: Optional[int]
) -> Tuple[Optional[float], Optional[int]]:
    """Return (score, abs_diff); (None, None) when either year is missing."""
    if t_year is None or o_year is None:
        return None, None
    diff = abs(t_year - o_year)
    if diff <= 2:
        return 1.00, diff
    if diff <= 5:
        return 0.85, diff
    if diff <= 10:
        return 0.60, diff
    if diff <= 20:
        return 0.30, diff
    return 0.0, diff


def _weighted_score(
    geo: float,
    name: float,
    typ: float,
    year: Optional[float],
    weights: dict[str, float],
) -> float:
    w_geo = float(weights.get("geo", DEFAULT_WEIGHTS["geo"]))
    w_name = float(weights.get("name", DEFAULT_WEIGHTS["name"]))
    w_type = float(weights.get("type", DEFAULT_WEIGHTS["type"]))
    w_year = float(weights.get("year", DEFAULT_WEIGHTS["year"]))

    num = geo * w_geo + name * w_name + typ * w_type
    den = w_geo + w_name + w_type
    if year is not None:
        num += year * w_year
        den += w_year
    return (num / den) if den > 0 else 0.0


def _format_audit_notes(cand: dict[str, Any], margin: float) -> str:
    yr = cand["year_score"]
    yr_diff = cand["year_diff"]
    yr_str = f"{yr:.2f}(d={yr_diff})" if yr is not None else "na"
    return (
        f"geo={cand['geo_score']:.2f} "
        f"name={cand['name_score']:.2f} "
        f"type={cand['type_score']:.2f} "
        f"yr={yr_str} "
        f"margin={margin:.2f}"
    )


def _ontario_in_toronto_bbox(ontario_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Restrict Ontario pool to the Toronto geographic envelope."""
    scoped: list[dict[str, Any]] = []
    for o in ontario_rows:
        lat, lon = extract_lat_lon(o)
        if lat is None or lon is None:
            continue
        if in_toronto_bbox(lat, lon):
            scoped.append(o)
    return scoped


def _unmatched_row(t: dict[str, Any], note: str) -> dict[str, Any]:
    return {
        "AssetID": str(t["AssetID"]),
        "SourceAssetID_Toronto": t.get("SourceAssetID"),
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


def match_ontario_to_toronto(
    toronto_rows: list[dict[str, Any]],
    ontario_rows: list[dict[str, Any]],
    *,
    max_distance_m: float = 300.0,
    min_match_score: float = 0.65,
    min_score_margin: float = 0.05,
    min_name_score_unless_close: float = 0.20,
    close_distance_override_m: float = 50.0,
    weights: Optional[dict[str, float]] = None,
    verified_overrides: Optional[list[dict[str, Any]]] = None,
    restrict_ontario_to_toronto_bbox: bool = True,
) -> list[dict[str, Any]]:
    """
    Return one mapping row per Toronto asset using multi-signal 1:1 resolution.

    Status: Verified (manual overrides only), Candidate (mutual-best passing
    score, margin, and type/name safeguards), or Unmatched.
    """
    active_weights = {**DEFAULT_WEIGHTS, **(weights or {})}
    verified_overrides = verified_overrides or []

    ontario_pool = (
        _ontario_in_toronto_bbox(ontario_rows)
        if restrict_ontario_to_toronto_bbox
        else ontario_rows
    )

    tor_by_source = {str(r.get("SourceAssetID")): r for r in toronto_rows}
    ont_by_id = {
        str(o.get("OntarioSiteId")): o
        for o in ontario_rows
        if o.get("OntarioSiteId")
    }

    verified_toronto: set[str] = set()
    verified_ontario: set[str] = set()
    mappings_by_asset: dict[str, dict[str, Any]] = {}

    # 1. Manual Verified overrides first (and reserve their Ontario sites).
    for ov in verified_overrides:
        t_id = str(ov.get("toronto_source_asset_id") or "")
        o_id = str(ov.get("ontario_site_id") or "")
        t = tor_by_source.get(t_id)
        o = ont_by_id.get(o_id)
        if not t or not o_id:
            continue
        aid = str(t["AssetID"])
        verified_toronto.add(aid)
        verified_ontario.add(o_id)

        t_lat, t_lon = extract_lat_lon(t)
        o_lat, o_lon = extract_lat_lon(o) if o else (None, None)
        dist = (
            round(haversine_metres(t_lat, t_lon, o_lat, o_lon), 2)
            if (t_lat is not None and o_lat is not None)
            else None
        )
        sim = (
            round(improved_name_similarity(t.get("AssetName"), o.get("StructureName")), 4)
            if o
            else None
        )
        mappings_by_asset[aid] = {
            "AssetID": aid,
            "SourceAssetID_Toronto": t_id,
            "SourceAssetID_Ontario": o_id,
            "SourceSystem_Toronto": "SRC-TOR-BRG-001",
            "SourceSystem_Ontario": "SRC-ON-BCI-001",
            "MappingMethod": "ManualConfig",
            "MappingStatus": "Verified",
            "MappingConfidence": float(ov.get("mapping_confidence") or 1.0),
            "DistanceMetres": dist,
            "NameSimilarity": sim,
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

    # 2. Pre-extract Ontario candidate attributes (excluding Verified Ontario sites).
    ont_prepared: list[dict[str, Any]] = []
    for o in ontario_pool:
        o_id = str(o.get("OntarioSiteId") or "").strip()
        if not o_id or o_id in verified_ontario:
            continue
        o_lat, o_lon = extract_lat_lon(o)
        if o_lat is None or o_lon is None:
            continue
        ont_prepared.append(
            {
                "id": o_id,
                "lat": o_lat,
                "lon": o_lon,
                "name": o.get("StructureName"),
                "type": normalize_structure_type(o.get("Category"), o.get("Type1")),
                "year": _parse_year(o.get("YearBuilt")),
                "row": o,
            }
        )

    # Bounding-box pre-filter buffers (slightly wider than exact Haversine radius).
    lat_buf = (max_distance_m / 110540.0) * 1.05
    lon_buf = (max_distance_m / 78000.0) * 1.05

    # 3. Geographic candidate generation + multi-signal scoring + safeguards.
    cands_by_toronto: dict[str, list[dict[str, Any]]] = {}
    cands_by_ontario: dict[str, list[dict[str, Any]]] = {}
    toronto_missing_coords: set[str] = set()

    for t in toronto_rows:
        aid = str(t["AssetID"])
        if aid in verified_toronto:
            continue
        t_lat, t_lon = extract_lat_lon(t)
        if t_lat is None or t_lon is None:
            toronto_missing_coords.add(aid)
            continue

        t_name = t.get("AssetName")
        t_type = normalize_structure_type(
            t.get("AssetType"), t.get("Category"), t.get("AssetSubType")
        )
        t_year = _parse_year(
            t.get("ConstructionYear")
            if t.get("ConstructionYear") is not None
            else t.get("YearBuilt")
        )

        for o in ont_prepared:
            if abs(t_lat - o["lat"]) > lat_buf or abs(t_lon - o["lon"]) > lon_buf:
                continue

            dist = haversine_metres(t_lat, t_lon, o["lat"], o["lon"])
            if dist > max_distance_m:
                continue

            t_score = structure_type_score(t_type, o["type"])
            if t_score <= 0.0:
                # Hard safeguard: reject confirmed Bridge vs. Culvert conflicts.
                continue

            n_score = improved_name_similarity(t_name, o["name"])
            if n_score < min_name_score_unless_close and dist > close_distance_override_m:
                # Hard safeguard: require name signal unless very close.
                continue

            g_score = geographic_score(dist)
            y_score, y_diff = year_built_score(t_year, o["year"])
            score = _weighted_score(g_score, n_score, t_score, y_score, active_weights)

            cand = {
                "t_aid": aid,
                "t_row": t,
                "o_id": o["id"],
                "o_row": o["row"],
                "dist": dist,
                "geo_score": g_score,
                "name_score": n_score,
                "type_score": t_score,
                "year_score": y_score,
                "year_diff": y_diff,
                "match_score": score,
            }
            cands_by_toronto.setdefault(aid, []).append(cand)
            cands_by_ontario.setdefault(o["id"], []).append(cand)

    # 4. Rank in both directions for mutual-best 1:1 assignment.
    best_toronto_for_ontario: dict[str, str] = {}
    for o_id, ocands in cands_by_ontario.items():
        ocands.sort(key=lambda c: (-c["match_score"], c["dist"], c["t_aid"]))
        best_toronto_for_ontario[o_id] = ocands[0]["t_aid"]

    # 5. Build Toronto-complete output.
    for t in toronto_rows:
        aid = str(t["AssetID"])
        if aid in verified_toronto:
            continue

        if aid in toronto_missing_coords:
            mappings_by_asset[aid] = _unmatched_row(
                t, "Missing Toronto coordinates; cannot spatial-match"
            )
            continue

        tcands = cands_by_toronto.get(aid)
        if not tcands:
            note = (
                "No Ontario sites in Toronto bbox"
                if (restrict_ontario_to_toronto_bbox and not ont_prepared)
                else f"No Ontario candidate within {max_distance_m:.0f}m passing safeguards"
            )
            mappings_by_asset[aid] = _unmatched_row(t, note)
            continue

        tcands.sort(key=lambda c: (-c["match_score"], c["dist"], c["o_id"]))
        best = tcands[0]
        second_score = tcands[1]["match_score"] if len(tcands) > 1 else 0.0
        margin = best["match_score"] - second_score
        is_mutual = best_toronto_for_ontario.get(best["o_id"]) == aid

        audit = _format_audit_notes(best, margin)
        if is_mutual and best["match_score"] >= min_match_score and margin >= min_score_margin:
            o_row = best["o_row"]
            mappings_by_asset[aid] = {
                "AssetID": aid,
                "SourceAssetID_Toronto": t.get("SourceAssetID"),
                "SourceAssetID_Ontario": best["o_id"],
                "SourceSystem_Toronto": "SRC-TOR-BRG-001",
                "SourceSystem_Ontario": "SRC-ON-BCI-001",
                "MappingMethod": "MultiSignal_MutualBest",
                "MappingStatus": "Candidate",
                "MappingConfidence": round(best["match_score"], 4),
                "DistanceMetres": round(best["dist"], 2),
                "NameSimilarity": round(best["name_score"], 4),
                "Notes": audit,
                "OntarioCurrentBCI": o_row.get("CurrentBCI"),
                "OntarioLastInspectionDate": o_row.get("LastInspectionDate"),
                "OntarioType1": o_row.get("Type1"),
                "OntarioMaterial1": o_row.get("Material1"),
                "OntarioCategory": o_row.get("Category"),
                "OntarioLastMajorRehab": o_row.get("LastMajorRehab"),
                "OntarioLastMinorRehab": o_row.get("LastMinorRehab"),
                "OntarioStructureName": o_row.get("StructureName"),
            }
        else:
            if not is_mutual:
                reason = "Not mutual best"
            elif best["match_score"] < min_match_score:
                reason = f"Score {best['match_score']:.2f} < {min_match_score:.2f}"
            else:
                reason = f"Ambiguous margin {margin:.2f} < {min_score_margin:.2f}"
            note = (
                f"{reason} (best={best['o_id']} score={best['match_score']:.2f} "
                f"dist={best['dist']:.1f}m; {audit})"
            )
            mappings_by_asset[aid] = _unmatched_row(t, note)

    return [mappings_by_asset[aid] for aid in sorted(mappings_by_asset.keys())]
