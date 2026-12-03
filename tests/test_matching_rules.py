"""Unit tests for Toronto–Ontario multi-signal 1:1 matching."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "fabric" / "modules"))

from matching import (  # noqa: E402
    extract_lat_lon,
    fill_missing_construction_year,
    geographic_score,
    match_ontario_to_toronto,
    name_similarity,
    normalize_name,
    normalize_structure_type,
    structure_type_score,
    year_built_score,
)


def test_name_similarity_identity_and_reordered():
    assert name_similarity("King Street Bridge", "King Street Bridge") == 1.0
    reordered = name_similarity(
        "DVP OVER EGLINTON AVE",
        "EGLINTON AVE BRIDGE OVER DON VALLEY PARKWAY",
    )
    assert reordered >= 0.90


def test_name_normalization_preserves_direction_and_strips_accents():
    assert "NORTHBOUND" in normalize_name("401 MILNER AVE OVERPASS, NBL")
    assert "SOUTHBOUND" in normalize_name("401 MILNER AVE OVERPASS, SBL")
    assert "OVERPASS" in normalize_name("401 EB @ Martin Grove Rd. O'Pass Bri. 4")
    assert normalize_name("Pont Saint-Émile") == normalize_name("Pont Saint-Emile")


def test_name_similarity_short_contained_in_long():
    sim = name_similarity("SHEPPARD AVE", "SHEPPARD AVE EAST BRIDGE OVER CNR")
    assert sim >= 0.60


def test_no_blind_id_equality_required():
    toronto = [
        {
            "AssetID": "ON-TOR-BRG-A1",
            "SourceAssetID": "A1",
            "AssetName": "Example Bridge",
            "AssetType": "Bridge",
            "Latitude": "43.65",
            "Longitude": "-79.38",
        }
    ]
    ontario = [
        {
            "OntarioSiteId": "A1",
            "StructureName": "Unrelated Far Away",
            "Category": "Bridge",
            "Latitude": "42.0",
            "Longitude": "-82.0",
            "Owner": "Provincial",
        }
    ]
    mappings = match_ontario_to_toronto(toronto, ontario)
    assert len(mappings) == 1
    assert mappings[0]["MappingStatus"] == "Unmatched"
    assert all(m["MappingStatus"] != "Verified" for m in mappings)


def test_multi_signal_candidate_and_audit_notes():
    toronto = [
        {
            "AssetID": "ON-TOR-BRG-B1",
            "SourceAssetID": "B1",
            "AssetName": "Harbour Structure",
            "AssetType": "Bridge",
            "ConstructionYear": 1985,
            "Latitude": "43.6400",
            "Longitude": "-79.3800",
        }
    ]
    ontario = [
        {
            "OntarioSiteId": "99X-0001",
            "StructureName": "Harbour Structure",
            "Category": "Bridge",
            "YearBuilt": "1986",
            "Latitude": "43.6401",
            "Longitude": "-79.3801",
            "Owner": "Provincial",
        }
    ]
    mappings = match_ontario_to_toronto(toronto, ontario)
    assert mappings[0]["MappingStatus"] == "Candidate"
    assert mappings[0]["MappingMethod"] == "MultiSignal_MutualBest"
    assert mappings[0]["MappingConfidence"] >= 0.95
    assert "geo=" in mappings[0]["Notes"]
    assert "yr=1.00(d=1)" in mappings[0]["Notes"]


def test_name_only_far_apart_rejected():
    """Accuracy-first: same name kilometres apart must NOT auto-match."""
    toronto = [
        {
            "AssetID": "ON-TOR-BRG-E1",
            "SourceAssetID": "E1",
            "AssetName": "SHEPPARD AVE",
            "AssetType": "Bridge",
            "Latitude": "43.78",
            "Longitude": "-79.25",
        }
    ]
    ontario = [
        {
            "OntarioSiteId": "99X-WEST",
            "StructureName": "SHEPPARD AVE EAST BRIDGE OVER CNR",
            "Category": "Bridge",
            "Latitude": "43.65",
            "Longitude": "-79.55",
            "Owner": "Provincial",
        }
    ]
    mappings = match_ontario_to_toronto(toronto, ontario)
    assert mappings[0]["MappingStatus"] == "Unmatched"


def test_bridge_vs_culvert_conflict_rejected():
    toronto = [
        {
            "AssetID": "ON-TOR-BRG-T1",
            "SourceAssetID": "T1",
            "AssetName": "Hwy 401 Creek Crossing",
            "AssetType": "Bridge",
            "ConstructionYear": 1990,
            "Latitude": "43.7500",
            "Longitude": "-79.3000",
        }
    ]
    ontario = [
        {
            "OntarioSiteId": "99X-CULV",
            "StructureName": "Hwy 401 Creek Crossing",
            "Category": "Culvert",
            "YearBuilt": "1990",
            "Latitude": "43.75005",
            "Longitude": "-79.30005",
            "Owner": "Provincial",
        }
    ]
    mappings = match_ontario_to_toronto(toronto, ontario)
    assert mappings[0]["MappingStatus"] == "Unmatched"


def test_one_to_one_mutual_best_prevents_duplicate_ontario():
    """Two Toronto bridges competing for one Ontario bridge: at most one wins."""
    toronto = [
        {
            "AssetID": "ON-TOR-BRG-M1",
            "SourceAssetID": "M1",
            "AssetName": "401 MILNER AVE OVERPASS, NBL",
            "AssetType": "Bridge",
            "ConstructionYear": 1970,
            "Latitude": "43.7800",
            "Longitude": "-79.2300",
        },
        {
            "AssetID": "ON-TOR-BRG-M2",
            "SourceAssetID": "M2",
            "AssetName": "401 MILNER AVE OVERPASS, SBL",
            "AssetType": "Bridge",
            "ConstructionYear": 1970,
            "Latitude": "43.7804",
            "Longitude": "-79.2304",
        },
    ]
    ontario = [
        {
            "OntarioSiteId": "37X-0100",
            "StructureName": "HWY 401 MILNER AVE OVERPASS NBL",
            "Category": "Bridge",
            "YearBuilt": "1970",
            "Latitude": "43.78005",
            "Longitude": "-79.23005",
            "Owner": "Provincial",
        }
    ]
    mappings = match_ontario_to_toronto(toronto, ontario)
    by_id = {m["AssetID"]: m for m in mappings}
    assert by_id["ON-TOR-BRG-M1"]["MappingStatus"] == "Candidate"
    assert by_id["ON-TOR-BRG-M1"]["SourceAssetID_Ontario"] == "37X-0100"
    assert by_id["ON-TOR-BRG-M2"]["MappingStatus"] == "Unmatched"
    assert "Not mutual best" in by_id["ON-TOR-BRG-M2"]["Notes"]


def test_ambiguous_competing_ontario_candidates_rejected():
    """Two nearly identical Ontario candidates for one Toronto bridge -> Unmatched."""
    toronto = [
        {
            "AssetID": "ON-TOR-BRG-AMB",
            "SourceAssetID": "AMB",
            "AssetName": "401 YONGE ST OVERPASS",
            "AssetType": "Bridge",
            "ConstructionYear": 1968,
            "Latitude": "43.7500",
            "Longitude": "-79.4100",
        }
    ]
    ontario = [
        {
            "OntarioSiteId": "37X-A",
            "StructureName": "401 YONGE ST OVERPASS",
            "Category": "Bridge",
            "YearBuilt": "1968",
            "Latitude": "43.7501",
            "Longitude": "-79.4100",
            "Owner": "Provincial",
        },
        {
            "OntarioSiteId": "37X-B",
            "StructureName": "401 YONGE ST OVERPASS",
            "Category": "Bridge",
            "YearBuilt": "1968",
            "Latitude": "43.7499",
            "Longitude": "-79.4100",
            "Owner": "Provincial",
        },
    ]
    mappings = match_ontario_to_toronto(toronto, ontario, min_score_margin=0.05)
    assert mappings[0]["MappingStatus"] == "Unmatched"
    assert "Ambiguous" in mappings[0]["Notes"]


def test_missing_year_redistributes_weight_not_zero():
    """Missing YearBuilt must not penalize an otherwise strong match."""
    toronto = [
        {
            "AssetID": "ON-TOR-BRG-NY",
            "SourceAssetID": "NY",
            "AssetName": "Eglinton Ave Overpass",
            "AssetType": "Bridge",
            "ConstructionYear": None,
            "Latitude": "43.7200",
            "Longitude": "-79.3500",
        }
    ]
    ontario = [
        {
            "OntarioSiteId": "37X-NY",
            "StructureName": "Eglinton Avenue Overpass",
            "Category": "Bridge",
            "YearBuilt": None,
            "Latitude": "43.7202",
            "Longitude": "-79.3500",
            "Owner": "Provincial",
        }
    ]
    mappings = match_ontario_to_toronto(toronto, ontario)
    assert mappings[0]["MappingStatus"] == "Candidate"
    assert mappings[0]["MappingConfidence"] >= 0.95
    assert "yr=na" in mappings[0]["Notes"]


def test_outside_toronto_bbox_excluded():
    toronto = [
        {
            "AssetID": "ON-TOR-BRG-F1",
            "SourceAssetID": "F1",
            "AssetName": "SHEPPARD AVE",
            "AssetType": "Bridge",
            "Latitude": "43.78",
            "Longitude": "-79.25",
        }
    ]
    ontario = [
        {
            "OntarioSiteId": "99X-OTTAWA",
            "StructureName": "SHEPPARD AVE",
            "Category": "Bridge",
            "Latitude": "45.42",
            "Longitude": "-75.70",
            "Owner": "Provincial",
        }
    ]
    mappings = match_ontario_to_toronto(toronto, ontario)
    assert mappings[0]["MappingStatus"] == "Unmatched"


def test_wkt_fallback_coords():
    lat, lon = extract_lat_lon(
        {"Latitude": None, "Longitude": None, "GeometryWKT": "POINT (-79.38 43.65)"}
    )
    assert abs(lat - 43.65) < 1e-6
    assert abs(lon - (-79.38)) < 1e-6


def test_verified_override_and_reserves_ontario_site():
    """Manual Verified takes precedence and blocks auto-matching the same Ontario site."""
    toronto = [
        {
            "AssetID": "ON-TOR-BRG-C1",
            "SourceAssetID": "C1",
            "AssetName": "Verified Bridge",
            "AssetType": "Bridge",
            "Latitude": "43.6500",
            "Longitude": "-79.3800",
        },
        {
            "AssetID": "ON-TOR-BRG-C2",
            "SourceAssetID": "C2",
            "AssetName": "Exact Name Match",
            "AssetType": "Bridge",
            "Latitude": "43.65001",
            "Longitude": "-79.38001",
        },
    ]
    ontario = [
        {
            "OntarioSiteId": "01X-0099",
            "StructureName": "Exact Name Match",
            "Category": "Bridge",
            "Latitude": "43.65001",
            "Longitude": "-79.38001",
            "Owner": "Provincial",
            "CurrentBCI": 72,
        }
    ]
    mappings = match_ontario_to_toronto(
        toronto,
        ontario,
        verified_overrides=[
            {
                "toronto_source_asset_id": "C1",
                "ontario_site_id": "01X-0099",
                "mapping_confidence": 1.0,
                "notes": "manual demo",
            }
        ],
    )
    by_id = {m["AssetID"]: m for m in mappings}
    assert by_id["ON-TOR-BRG-C1"]["MappingStatus"] == "Verified"
    assert by_id["ON-TOR-BRG-C2"]["MappingStatus"] == "Unmatched"


def test_toronto_complete_unmatched_when_no_coords():
    toronto = [
        {
            "AssetID": "ON-TOR-BRG-D1",
            "SourceAssetID": "D1",
            "AssetName": "No Geo Bridge",
            "Latitude": None,
            "Longitude": None,
        }
    ]
    mappings = match_ontario_to_toronto(toronto, [])
    assert len(mappings) == 1
    assert mappings[0]["MappingStatus"] == "Unmatched"


def test_component_scoring_helpers():
    assert geographic_score(10.0) == 1.0
    assert geographic_score(40.0) == 0.9
    assert geographic_score(80.0) == 0.75
    assert geographic_score(150.0) == 0.5
    assert geographic_score(250.0) == 0.25
    assert geographic_score(350.0) == 0.0

    assert normalize_structure_type("ElevatedRoadway") == "BRIDGE"
    assert structure_type_score("BRIDGE", "CULVERT") == 0.0
    assert structure_type_score("UNKNOWN", "BRIDGE") == 0.5

    assert year_built_score(1980, 1982) == (1.0, 2)
    assert year_built_score(1980, 1985) == (0.85, 5)
    assert year_built_score(1980, 1990) == (0.60, 10)
    assert year_built_score(1980, 2000) == (0.30, 20)
    assert year_built_score(1980, 2005) == (0.0, 25)
    assert year_built_score(None, 1980) == (None, None)


def _year_fill_fixture(toronto_year):
    toronto = [
        {
            "AssetID": "ON-TOR-BRG-Y1",
            "SourceAssetID": "Y1",
            "AssetName": "Harbour Structure",
            "AssetType": "Bridge",
            "ConstructionYear": toronto_year,
            "Latitude": "43.6400",
            "Longitude": "-79.3800",
        }
    ]
    ontario = [
        {
            "OntarioSiteId": "99X-0001",
            "StructureName": "Harbour Structure",
            "Category": "Bridge",
            "YearBuilt": "1986",
            "Latitude": "43.6401",
            "Longitude": "-79.3801",
            "Owner": "Provincial",
        }
    ]
    mappings = match_ontario_to_toronto(toronto, ontario)
    return toronto, ontario, mappings


def test_fill_missing_year_from_matched_ontario():
    for missing in (None, float("nan"), "", "nan"):
        toronto, ontario, mappings = _year_fill_fixture(missing)
        assert mappings[0]["MappingStatus"] == "Candidate"
        filled = fill_missing_construction_year(toronto, mappings, ontario)
        assert filled == 1
        assert toronto[0]["ConstructionYear"] == 1986
        assert "ConstructionYear 1986 filled from Ontario 99X-0001" in mappings[0]["Notes"]
        assert "geo=" in mappings[0]["Notes"]  # audit text preserved


def test_fill_never_overwrites_existing_toronto_year():
    toronto, ontario, mappings = _year_fill_fixture(1980)
    assert fill_missing_construction_year(toronto, mappings, ontario) == 0
    assert toronto[0]["ConstructionYear"] == 1980
    assert "filled from Ontario" not in mappings[0]["Notes"]


def test_fill_skips_unmatched_and_invalid_ontario_year():
    # Unmatched Toronto asset (no Ontario in range) stays missing
    toronto = [
        {
            "AssetID": "ON-TOR-BRG-Y2",
            "SourceAssetID": "Y2",
            "AssetName": "Lonely Bridge",
            "AssetType": "Bridge",
            "ConstructionYear": None,
            "Latitude": "43.70",
            "Longitude": "-79.40",
        }
    ]
    mappings = match_ontario_to_toronto(toronto, [])
    assert fill_missing_construction_year(toronto, mappings, []) == 0
    assert toronto[0]["ConstructionYear"] is None

    # Matched, but Ontario YearBuilt is not a plausible year -> not filled
    toronto, ontario, mappings = _year_fill_fixture(None)
    for bad in ("0", "nan", "", "9999", "N/A"):
        ontario[0]["YearBuilt"] = bad
        t_copy = [dict(toronto[0])]
        assert fill_missing_construction_year(t_copy, mappings, ontario) == 0
        assert t_copy[0]["ConstructionYear"] is None


def test_year_fill_does_not_change_matching_decision():
    """Match is decided on Toronto's source year; fill happens afterwards."""
    toronto, ontario, mappings_before = _year_fill_fixture(None)
    status_before = mappings_before[0]["MappingStatus"]
    conf_before = mappings_before[0]["MappingConfidence"]
    fill_missing_construction_year(toronto, mappings_before, ontario)
    assert mappings_before[0]["MappingStatus"] == status_before
    assert mappings_before[0]["MappingConfidence"] == conf_before
