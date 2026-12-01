"""Unit tests for naming, column sanitization, and BCI condition helpers."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "fabric" / "modules"))

from asset_naming import build_asset_id, classify_asset_type  # noqa: E402
from column_names import sanitize_delta_column_name  # noqa: E402
from condition_utils import (  # noqa: E402
    bci_to_condition_category,
    normalize_toronto_condition_category,
    resolve_condition_category,
)


def test_classify_culvert():
    assert classify_asset_type("Culvert", "CUL") == "Culvert"


def test_build_asset_id():
    assert build_asset_id("123-abc", "Bridge").startswith("ON-TOR-BRG-")


def test_sanitize_ontario_site_column():
    assert "(" not in sanitize_delta_column_name("ID (SITE N°)")
    assert " " not in sanitize_delta_column_name("LAST MAJOR REHAB")


def test_bci_bands():
    assert bci_to_condition_category(85) == "Good"
    assert bci_to_condition_category(65) == "Fair"
    assert bci_to_condition_category(40) == "Poor"
    assert bci_to_condition_category(None) == "Unknown"
    assert bci_to_condition_category("") == "Unknown"


def test_normalize_toronto_condition():
    assert normalize_toronto_condition_category("GOOD - Rehabilitated") == "Good"
    assert normalize_toronto_condition_category("Fair") == "Fair"
    assert normalize_toronto_condition_category("poor - needs work") == "Poor"
    assert normalize_toronto_condition_category("") == "Unknown"
    assert normalize_toronto_condition_category(None) == "Unknown"
    assert normalize_toronto_condition_category("Something else") == "Unknown"


def test_resolve_prefers_bci_then_toronto():
    assert resolve_condition_category(bci=80, toronto_condition="Poor") == "Good"
    assert resolve_condition_category(bci=None, toronto_condition="GOOD - Rehabilitated") == "Good"
    assert resolve_condition_category(bci=None, toronto_condition=None) == "Unknown"
