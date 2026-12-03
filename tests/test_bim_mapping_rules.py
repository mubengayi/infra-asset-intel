"""Unit tests for BIM mapping helpers (IfcType-first classification, spans, selection)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "fabric" / "modules"))

from ifc_category_map import (  # noqa: E402
    DEFAULT_IFC_TYPE_RULES,
    classify_ifc_component,
    ifc_span_index,
    is_culvert,
    parse_ontario_span_count,
    select_component,
)


def _classify(ifc_type, name="", object_type="", material=""):
    return classify_ifc_component(
        ifc_type, name, object_type, material, rules=DEFAULT_IFC_TYPE_RULES
    )


def test_ifc_type_is_primary_signal():
    # Fastener with "Slab" in its name must NOT become DECK (name-only logic did this).
    assert _classify("IfcMechanicalFastener", "Bolt_Slab_03") == "OTHER"
    assert _classify("IfcBeam", "Cornice_SX") == "GIRD"
    assert _classify("IfcSlab", "Slab_01") == "DECK"
    assert _classify("IfcColumn", "P01") == "PIER"
    assert _classify("IfcBearing", "B1") == "BEAR"
    assert _classify("IfcPile", "Pile 1") == "FNDN"


def test_ifc_beam_name_refinement():
    assert _classify("IfcBeam", "Diaphragm_SP18_P01_RC02") == "OTHER"
    assert _classify("IfcBeam", "Predalle_Span06_RC01") == "DECK"
    assert _classify("IfcBeam", "Girder_SP03") == "GIRD"


def test_unknown_ifc_type_falls_back_to_keywords():
    assert _classify("IfcElementAssembly", "Abutment West") == "ABUT"
    assert _classify("IfcMember", "Deck edge") == "DECK"
    assert _classify("IfcSomethingNew", "Unlabelled thing") == "OTHER"


def test_is_culvert():
    assert is_culvert("Culvert", None)
    assert is_culvert(None, "culvert")
    assert not is_culvert("Bridge", "Bridge")
    assert not is_culvert(None, None)


def test_parse_ontario_span_count():
    assert parse_ontario_span_count("3", None) == 3
    assert parse_ontario_span_count(3.0, None) == 3
    assert parse_ontario_span_count(None, "Total=65.2 (1)=20.5 (2)=24.2 (3)=20.5") == 3
    # NUMBER OF SPAN / CELLS wins over the listing
    assert parse_ontario_span_count("2", "Total=65.2 (1)=20.5 (2)=24.2 (3)=20.5") == 2
    # Culvert-style listing with a single cell
    assert parse_ontario_span_count(None, "Total=4 (1)=4") == 1
    # Missing / junk / implausible
    assert parse_ontario_span_count(float("nan"), None) is None
    assert parse_ontario_span_count("", "") is None
    assert parse_ontario_span_count("n/a", "Total=4") is None
    assert parse_ontario_span_count("2020", None) is None


def test_ifc_span_index():
    assert ifc_span_index("Diaphragm_SP18_P01_RC02") == 18
    assert ifc_span_index("Predalle_Span06_RC01") == 6
    assert ifc_span_index("Girder SP3") == 3
    assert ifc_span_index("Cornice_SX") is None
    assert ifc_span_index("Bolt_Slab_03") is None
    assert ifc_span_index("SPLICE_01", None) is None
    assert ifc_span_index(None, None) is None


def _comp(gid, name):
    return {"GlobalId": gid, "BIMComponentID": gid, "ComponentName": name, "ObjectType": None}


def test_select_component_is_deterministic_and_order_independent():
    pool = [_comp(f"G{i:02d}", f"Girder_SP{i:02d}") for i in range(1, 20)]
    first, _ = select_component(pool, "ON-TOR-BRG-X1", None)
    again, _ = select_component(list(reversed(pool)), "ON-TOR-BRG-X1", None)
    assert first["GlobalId"] == again["GlobalId"]


def test_select_component_respects_span_count():
    pool = [_comp(f"G{i:02d}", f"Girder_SP{i:02d}") for i in range(1, 20)]
    pool.append(_comp("G99", "Cornice_SX"))  # no span index: always eligible
    for aid in (f"ON-TOR-BRG-{n}" for n in range(200)):
        comp, basis = select_component(pool, aid, span_count=3)
        idx = ifc_span_index(comp["ComponentName"])
        assert idx is None or idx <= 3
        assert "span-aware" in basis


def test_select_component_falls_back_when_no_component_fits():
    pool = [_comp("G18", "Girder_SP18"), _comp("G19", "Girder_SP19")]
    comp, basis = select_component(pool, "ON-TOR-BRG-Z", span_count=1)
    assert comp["GlobalId"] in {"G18", "G19"}
    assert "unfiltered" in basis


def test_select_component_unknown_span_count_uses_full_pool():
    pool = [_comp("G18", "Girder_SP18")]
    comp, basis = select_component(pool, "ON-TOR-BRG-Q", None)
    assert comp["GlobalId"] == "G18"
    assert "unknown" in basis
