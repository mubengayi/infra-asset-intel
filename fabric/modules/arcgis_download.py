"""Download ArcGIS Feature Layer features with pagination (for Fabric notebooks)."""

from __future__ import annotations

import json
from typing import Any, Optional
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def _get_json(url: str, timeout: int = 120) -> dict[str, Any]:
    req = Request(url, headers={"User-Agent": "infra-asset-intel/1.0"})
    with urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_feature_layer(
    layer_url: str,
    *,
    out_sr: int = 4326,
    page_size: int = 1000,
    where: str = "1=1",
    out_fields: str = "*",
    return_geometry: bool = True,
    max_records: Optional[int] = None,
) -> list[dict[str, Any]]:
    """
    Page through a FeatureServer layer query and return GeoJSON-like feature dicts.

    Each feature is: {"attributes": {...}, "geometry": {...}|None}
    """
    features: list[dict[str, Any]] = []
    offset = 0

    while True:
        params = {
            "where": where,
            "outFields": out_fields,
            "returnGeometry": "true" if return_geometry else "false",
            "outSR": out_sr,
            "resultOffset": offset,
            "resultRecordCount": page_size,
            "f": "json",
        }
        url = f"{layer_url.rstrip('/')}/query?{urlencode(params)}"
        payload = _get_json(url)
        if "error" in payload:
            raise RuntimeError(f"ArcGIS query error: {payload['error']}")

        batch = payload.get("features") or []
        features.extend(batch)

        if max_records is not None and len(features) >= max_records:
            return features[:max_records]

        if not batch or len(batch) < page_size or payload.get("exceededTransferLimit") is not True:
            # Some services omit exceededTransferLimit; stop when short page.
            if len(batch) < page_size:
                break
            offset += page_size
            continue

        offset += page_size

    return features


def features_to_records(features: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Flatten attributes and add geometry JSON + lat/lon when present."""
    rows: list[dict[str, Any]] = []
    for feat in features:
        attrs = dict(feat.get("attributes") or {})
        geom = feat.get("geometry")
        attrs["_geometry_json"] = json.dumps(geom) if geom is not None else None
        # Point layers often expose x/y in geometry when outSR=4326
        if isinstance(geom, dict):
            if "x" in geom and "y" in geom:
                attrs.setdefault("LONGITUDE", geom.get("x"))
                attrs.setdefault("LATITUDE", geom.get("y"))
        rows.append(attrs)
    return rows
