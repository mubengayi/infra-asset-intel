# %% [markdown]
# nb_ontario_match_and_enrich
# Toronto-complete Ontario matching (Verified = manual only) + real inspections/rehab.
#
# %%
import json
import sys
from datetime import datetime

from pyspark.sql import SparkSession

spark = SparkSession.builder.getOrCreate()
MODULES = "/lakehouse/default/Files/modules"
if MODULES not in sys.path:
    sys.path.append(MODULES)

from column_names import build_column_rename_map  # noqa: E402
from condition_utils import bci_to_condition_category, parse_optional_int  # noqa: E402
from geo_utils import parse_float  # noqa: E402
from ingestion_meta import resolve_pipeline_run_id, utc_now_iso  # noqa: E402
from matching import match_ontario_to_toronto  # noqa: E402
from paths import (  # noqa: E402
    TABLE_BRONZE_ONTARIO,
    TABLE_BRONZE_PROFILE,
    TABLE_SILVER_ASSET,
    TABLE_SILVER_ASSET_SOURCE_MAP,
    TABLE_SILVER_INSPECTION,
    TABLE_SILVER_MAINTENANCE,
)
from spark_typed import to_date, write_typed_table  # noqa: E402
from table_schemas import (  # noqa: E402
    SILVER_ASSET_SOURCE_MAP,
    SILVER_INSPECTION,
    SILVER_MAINTENANCE,
)

try:
    pipeline_run_id  # type: ignore[name-defined]
except NameError:
    pipeline_run_id = ""

run_id = resolve_pipeline_run_id(pipeline_run_id)
ts = utc_now_iso()
print("PipelineRunId:", run_id)

# %%
ORIGINAL_COLS = [
    "ID (SITE N°)",
    "STRUCTURE NAME",
    "LATITUDE",
    "LONGITUDE",
    "OWNER",
    "CURRENT BCI",
    "LAST MAJOR REHAB",
    "LAST MINOR REHAB",
    "LAST INSPECTION DATE",
    "YEAR BUILT",
    "CATEGORY",
    "TYPE 1",
    "MATERIAL 1",
] + [str(y) for y in range(2000, 2021)]

rename_map = build_column_rename_map(ORIGINAL_COLS)
try:
    prof = (
        spark.table(TABLE_BRONZE_PROFILE)
        .filter("SourceId = 'SRC-ON-BCI-001'")
        .orderBy("PipelineRunId", ascending=False)
        .limit(1)
        .toPandas()
    )
    if len(prof) and str(prof.iloc[0].get("SourceColumnRenameMapJson") or "").strip():
        rename_map = json.loads(prof.iloc[0]["SourceColumnRenameMapJson"])
        print("Loaded rename map from bronze_source_profile")
except Exception as exc:  # noqa: BLE001
    print("Using rebuilt rename map; profile load note:", exc)

col = {orig: rename_map[orig] for orig in ORIGINAL_COLS if orig in rename_map}

ontario_pdf = spark.table(TABLE_BRONZE_ONTARIO).toPandas()
print("Ontario bronze rows:", len(ontario_pdf))

ontario_rows = []
for _, r in ontario_pdf.iterrows():
    ontario_rows.append(
        {
            "OntarioSiteId": str(r.get(col["ID (SITE N°)"]) or "").strip() or None,
            "StructureName": str(r.get(col["STRUCTURE NAME"]) or "").strip() or None,
            "Latitude": r.get(col["LATITUDE"]),
            "Longitude": r.get(col["LONGITUDE"]),
            "Owner": str(r.get(col["OWNER"]) if "OWNER" in col else r.get("OWNER") or "").strip()
            or None,
            "CurrentBCI": parse_float(r.get(col["CURRENT BCI"])),
            "LastMajorRehab": str(r.get(col["LAST MAJOR REHAB"]) or "").strip() or None,
            "LastMinorRehab": str(r.get(col["LAST MINOR REHAB"]) or "").strip() or None,
            "LastInspectionDate": r.get(col["LAST INSPECTION DATE"]),
            "YearBuilt": str(r.get(col["YEAR BUILT"]) or "").strip() or None,
            "Category": str(r.get(col["CATEGORY"]) or "").strip() or None,
            "Type1": str(r.get(col["TYPE 1"]) or "").strip() or None if "TYPE 1" in col else None,
            "Material1": str(r.get(col["MATERIAL 1"]) or "").strip() or None
            if "MATERIAL 1" in col
            else None,
            "_raw": r,
        }
    )

assets = spark.table(TABLE_SILVER_ASSET).toPandas()
toronto_rows = assets.to_dict(orient="records")
print("Silver assets:", len(toronto_rows))

from matching import extract_lat_lon  # noqa: E402
from geo_utils import in_toronto_bbox  # noqa: E402

n_coords = sum(1 for t in toronto_rows if extract_lat_lon(t)[0] is not None)
ont_in_bbox = sum(
    1
    for o in ontario_rows
    if (lambda p: p[0] is not None and in_toronto_bbox(p[0], p[1]))(extract_lat_lon(o))
)
print(f"Silver coords usable: {n_coords}/{len(toronto_rows)}")
print(f"Ontario sites in Toronto bbox (V1 scope): {ont_in_bbox}/{len(ontario_rows)}")

# %%
# High-yield Toronto-complete matching (V1 bbox scope + user SpatialAndName bands)
match_cfg = {
    "max_distance_metres": 100.0,
    "owner_distance_metres": 150.0,
    "min_name_similarity": 0.55,
    "restrict_ontario_to_toronto_bbox": True,
}
verified_overrides = []
try:
    from config_loader import load_yaml

    cfg = load_yaml("toronto_ontario_matching.yaml")
    match_cfg.update(cfg.get("matching") or {})
    verified_overrides = cfg.get("verified_overrides") or []
    print("Loaded matching config:", match_cfg)
except Exception as exc:  # noqa: BLE001
    print("Using default matching thresholds; config load note:", exc)

import inspect

_match_kwargs = {
    "max_distance_m": float(match_cfg["max_distance_metres"]),
    "owner_distance_m": float(match_cfg["owner_distance_metres"]),
    "min_name_similarity": float(match_cfg["min_name_similarity"]),
    "owner_needles": ["Provincial", "MTO"],
    "verified_overrides": verified_overrides,
    "restrict_ontario_to_toronto_bbox": bool(
        match_cfg.get("restrict_ontario_to_toronto_bbox", True)
    ),
}
_supported = set(inspect.signature(match_ontario_to_toronto).parameters)
_dropped = [k for k in list(_match_kwargs) if k not in _supported]
for k in _dropped:
    _match_kwargs.pop(k)
if _dropped:
    print(
        "WARNING: Lakehouse matching.py is outdated; ignored kwargs:",
        _dropped,
        "— overwrite Files/modules/matching.py from the repo and re-run.",
    )

mappings = match_ontario_to_toronto(toronto_rows, ontario_rows, **_match_kwargs)

map_rows = []
for m in mappings:
    map_rows.append(
        {
            **m,
            "OntarioCurrentBCI": parse_float(m.get("OntarioCurrentBCI")),
            "OntarioLastInspectionDate": to_date(m.get("OntarioLastInspectionDate")),
            "PipelineRunId": run_id,
            "CreatedDate": ts,
        }
    )

status_counts = {}
method_counts = {}
for m in map_rows:
    status_counts[m["MappingStatus"]] = status_counts.get(m["MappingStatus"], 0) + 1
    method_counts[m["MappingMethod"]] = method_counts.get(m["MappingMethod"], 0) + 1
matched_n = status_counts.get("Candidate", 0) + status_counts.get("Verified", 0)
print("Toronto-complete mappings:", len(map_rows), status_counts)
print("Candidate+Verified (Toronto assets with Ontario link):", matched_n)
print("MappingMethod breakdown:", method_counts)
print(
    "Note: the historic '~610' figure was Ontario-in-bbox map rows "
    "(Candidate+Unmatched), not Toronto Candidate count."
)

assert len(map_rows) == len(toronto_rows), "Map must include every Toronto asset"

write_typed_table(spark, map_rows, SILVER_ASSET_SOURCE_MAP, TABLE_SILVER_ASSET_SOURCE_MAP)

# %%
inspection_rows = []

# Toronto published snapshot (years → dates)
for _, a in assets.iterrows():
    cond = a.get("Condition")
    last_y = a.get("LastInspectionYear")
    next_y = a.get("NextInspectionYear")
    if cond is not None or last_y is not None:
        inspection_rows.append(
            {
                "InspectionID": f"TOR-{a['SourceAssetID']}-{last_y or 'NA'}",
                "AssetID": a["AssetID"],
                "InspectionDate": to_date(f"{int(last_y)}-01-01") if last_y is not None else None,
                "NextInspectionDate": to_date(f"{int(next_y)}-01-01") if next_y is not None else None,
                "InspectionType": "RoutinePublished",
                "Condition": cond,
                "BCI": None,
                "InspectionStatus": "Published",
                "InspectionSource": "SRC-TOR-BRG-001",
                "SourceRecordID": a["SourceAssetID"],
                "MappingStatus": None,
                "PipelineRunId": run_id,
            }
        )

matched = [m for m in map_rows if m["MappingStatus"] in {"Candidate", "Verified"} and m.get("SourceAssetID_Ontario")]
ont_by_id = {o["OntarioSiteId"]: o for o in ontario_rows if o.get("OntarioSiteId")}

for m in matched:
    o = ont_by_id.get(m["SourceAssetID_Ontario"])
    if not o:
        continue
    raw = o["_raw"]
    bci = o.get("CurrentBCI")
    inspection_rows.append(
        {
            "InspectionID": f"ON-{o['OntarioSiteId']}-CURRENT",
            "AssetID": m["AssetID"],
            "InspectionDate": to_date(o.get("LastInspectionDate")),
            "NextInspectionDate": None,
            "InspectionType": "OSIM",
            "Condition": bci_to_condition_category(bci),
            "BCI": bci,
            "InspectionStatus": "Published",
            "InspectionSource": "SRC-ON-BCI-001",
            "SourceRecordID": o["OntarioSiteId"],
            "MappingStatus": m["MappingStatus"],
            "PipelineRunId": run_id,
        }
    )
    for year in range(2000, 2021):
        ycol = rename_map.get(str(year))
        if not ycol or ycol not in raw.index:
            continue
        val = parse_float(raw.get(ycol))
        if val is None:
            continue
        inspection_rows.append(
            {
                "InspectionID": f"ON-{o['OntarioSiteId']}-{year}",
                "AssetID": m["AssetID"],
                "InspectionDate": to_date(f"{year}-01-01"),
                "NextInspectionDate": None,
                "InspectionType": "OSIM_AnnualBCI",
                "Condition": bci_to_condition_category(val),
                "BCI": val,
                "InspectionStatus": "Historical",
                "InspectionSource": "SRC-ON-BCI-001",
                "SourceRecordID": f"{o['OntarioSiteId']}:{year}",
                "MappingStatus": m["MappingStatus"],
                "PipelineRunId": run_id,
            }
        )

print("Inspection rows:", len(inspection_rows))
write_typed_table(spark, inspection_rows, SILVER_INSPECTION, TABLE_SILVER_INSPECTION)

# %%
maintenance_rows = []


def _rehab_year(text):
    y = parse_optional_int(text)
    if y is None:
        return None
    if 1800 <= y <= datetime.utcnow().year + 1:
        return y
    return None


for m in matched:
    o = ont_by_id.get(m["SourceAssetID_Ontario"])
    if not o:
        continue
    for kind, field in [("MajorRehab", "LastMajorRehab"), ("MinorRehab", "LastMinorRehab")]:
        raw_val = o.get(field)
        year = _rehab_year(raw_val)
        if year is None:
            continue
        maintenance_rows.append(
            {
                "MaintenanceID": f"ON-{o['OntarioSiteId']}-{kind}-{year}",
                "AssetID": m["AssetID"],
                "BIMComponentID": None,
                "MaintenanceDate": to_date(f"{year}-01-01"),
                "Activity": kind,
                "MaintenanceRecordType": "RehabAttribute",
                "SourceRecordID": f"{o['OntarioSiteId']}:{kind}",
                "InspectionSource": "SRC-ON-BCI-001",
                "MappingStatus": m["MappingStatus"],
                "PipelineRunId": run_id,
                "WorkOrderID_SYN": None,
                "Cost_SYN": None,
                "Contractor_SYN": None,
                "Urgency_SYN": None,
                "Status_SYN": None,
            }
        )

print("Real rehab maintenance rows:", len(maintenance_rows))
write_typed_table(spark, maintenance_rows, SILVER_MAINTENANCE, TABLE_SILVER_MAINTENANCE)

display(spark.table(TABLE_SILVER_ASSET_SOURCE_MAP).groupBy("MappingStatus").count())
print("DONE nb_ontario_match_and_enrich")
