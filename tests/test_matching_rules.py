"""Unit tests for Toronto–Ontario matching helpers."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "fabric" / "modules"))

from matching import (  # noqa: E402
    extract_lat_lon,
    match_ontario_to_toronto,
    name_similarity,
)


def test_name_similarity_identity():
    assert name_similarity("King Street Bridge", "King Street Bridge") == 1.0


def test_name_similarity_short_contained_in_long():
    sim = name_similarity("SHEPPARD AVE", "SHEPPARD AVE EAST BRIDGE OVER CNR")
    assert sim >= 0.55


def test_no_blind_id_equality_required():
    toronto = [
        {
            "AssetID": "ON-TOR-BRG-A1",
            "SourceAssetID": "A1",
            "AssetName": "Example Bridge",
            "Latitude": "43.65",
            "Longitude": "-79.38",
        }
    ]
    ontario = [
        {
            "OntarioSiteId": "A1",
            "StructureName": "Unrelated Far Away",
            "Latitude": "42.0",
            "Longitude": "-82.0",
            "Owner": "Provincial",
        }
    ]
    mappings = match_ontario_to_toronto(toronto, ontario)
    assert len(mappings) == 1
    assert mappings[0]["MappingStatus"] == "Unmatched"
    assert all(m["MappingStatus"] != "Verified" for m in mappings)


def test_spatial_candidate_within_tolerance():
    toronto = [
        {
            "AssetID": "ON-TOR-BRG-B1",
            "SourceAssetID": "B1",
            "AssetName": "Harbour Structure",
            "Latitude": "43.640",
            "Longitude": "-79.380",
        }
    ]
    ontario = [
        {
            "OntarioSiteId": "99X-0001",
            "StructureName": "Harbour Structure",
            "Latitude": "43.6401",
            "Longitude": "-79.3801",
            "Owner": "Provincial",
        }
    ]
    mappings = match_ontario_to_toronto(toronto, ontario, max_distance_m=75)
    assert mappings[0]["MappingStatus"] == "Candidate"


def test_name_only_within_toronto_bbox_no_distance_cap():
    """Name-only may match across the city once Ontario is bbox-scoped (V1 behaviour)."""
    toronto = [
        {
            "AssetID": "ON-TOR-BRG-E1",
            "SourceAssetID": "E1",
            "AssetName": "SHEPPARD AVE",
            "Latitude": "43.78",
            "Longitude": "-79.25",
        }
    ]
    ontario = [
        {
            "OntarioSiteId": "99X-WEST",
            "StructureName": "SHEPPARD AVE EAST BRIDGE OVER CNR",
            "Latitude": "43.65",
            "Longitude": "-79.55",  # still inside Toronto bbox, >500m away
            "Owner": "Provincial",
        }
    ]
    mappings = match_ontario_to_toronto(toronto, ontario, min_name_similarity=0.55)
    assert mappings[0]["MappingStatus"] == "Candidate"
    assert mappings[0]["MappingMethod"] == "NameSimilarity"


def test_outside_toronto_bbox_excluded():
    toronto = [
        {
            "AssetID": "ON-TOR-BRG-F1",
            "SourceAssetID": "F1",
            "AssetName": "SHEPPARD AVE",
            "Latitude": "43.78",
            "Longitude": "-79.25",
        }
    ]
    ontario = [
        {
            "OntarioSiteId": "99X-OTTAWA",
            "StructureName": "SHEPPARD AVE EAST BRIDGE OVER CNR",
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


def test_verified_only_via_manual_override():
    toronto = [
        {
            "AssetID": "ON-TOR-BRG-C1",
            "SourceAssetID": "C1",
            "AssetName": "Far Bridge",
            "Latitude": "43.65",
            "Longitude": "-79.38",
        }
    ]
    ontario = [
        {
            "OntarioSiteId": "01X-0099",
            "StructureName": "Completely Different",
            "Latitude": "43.65",
            "Longitude": "-79.38",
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
    assert mappings[0]["MappingStatus"] == "Verified"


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
