# %% [markdown]
# nb_silver_conform_assets
# Toronto Bronze → silver_asset (typed years/coords; Condition = published Toronto CONDITION).
#
# %%
import json
import sys
from collections import Counter

from pyspark.sql import SparkSession

spark = SparkSession.builder.getOrCreate()
MODULES = "/lakehouse/default/Files/modules"
if MODULES not in sys.path:
    sys.path.append(MODULES)

from asset_naming import build_asset_id, classify_asset_type  # noqa: E402
from condition_utils import parse_optional_int  # noqa: E402
from geo_utils import coords_valid_ontario_envelope, parse_float, point_wkt  # noqa: E402
from ingestion_meta import resolve_pipeline_run_id, spark_safe_row, utc_now_iso  # noqa: E402
from paths import TABLE_BRONZE_TORONTO, TABLE_DATA_QUARANTINE, TABLE_SILVER_ASSET  # noqa: E402
from spark_typed import write_typed_table  # noqa: E402
from table_schemas import SILVER_ASSET  # noqa: E402

try:
    pipeline_run_id  # type: ignore[name-defined]
except NameError:
    pipeline_run_id = ""

run_id = resolve_pipeline_run_id(pipeline_run_id)
ts = utc_now_iso()
print("PipelineRunId:", run_id)

# %%
bronze = spark.table(TABLE_BRONZE_TORONTO).toPandas()
print("Bronze Toronto rows:", len(bronze))

id_counts = Counter(
    str(v).strip()
    for v in bronze.get("STR_ID", [])
    if str(v).strip() and str(v).strip().lower() not in {"none", "nan", ""}
)

silver_rows = []
quarantine_rows = []

for _, r in bronze.iterrows():
    source_id = str(r.get("STR_ID") or "").strip()
    if not source_id or source_id.lower() in {"none", "nan"}:
        quarantine_rows.append(
            spark_safe_row(
                {
                    "SourceSystem": "SRC-TOR-BRG-001",
                    "SourceRecordID": str(r.get("OBJECTID") or ""),
                    "AssetID": "",
                    "ValidationRule": "REQ_SOURCE_ASSET_ID",
                    "Severity": "Critical",
                    "ErrorDescription": "Missing STR_ID",
                    "ProcessingStage": "SilverAssetConform",
                    "DetectedDate": ts,
                    "ResolutionStatus": "Open",
                    "PipelineRunId": run_id,
                    "PayloadJson": "",
                }
            )
        )
        continue

    lat = parse_float(r.get("LATITUDE"))
    lon = parse_float(r.get("LONGITUDE"))
    asset_type = classify_asset_type(r.get("CATEGORY"), r.get("STR_TYPE"))
    asset_id = build_asset_id(source_id, asset_type)
    year_val = parse_optional_int(r.get("YEAR_BUILT"))
    last_insp = parse_optional_int(r.get("LAST_INSP"))
    next_insp = parse_optional_int(r.get("NEXT_INSP"))
    cond = str(r.get("CONDITION") or "").strip() or None
    if cond and cond.lower() in {"none", "nan"}:
        cond = None

    coords_ok = coords_valid_ontario_envelope(lat, lon)
    is_dup = id_counts[source_id] > 1

    silver_rows.append(
        {
            "AssetID": asset_id,
            "SourceAssetID": source_id,
            "AssetName": str(r.get("LOC_DESC") or source_id),
            "AssetType": asset_type,
            "AssetSubType": str(r.get("STR_TYPE") or "") or None,
            "Category": str(r.get("CATEGORY") or "") or None,
            "Owner": str(r.get("CON_AGENCY") or "") or None,
            "ConstructionYear": year_val,
            "Latitude": lat,
            "Longitude": lon,
            "GeometryWKT": point_wkt(lon, lat),
            "CoordinateReferenceSystem": "EPSG:4326",
            "OriginalCRS": "EPSG:3857/service; source MTM noted in schema docs",
            "Condition": cond,  # Toronto published CONDITION as-is
            "LastInspectionYear": last_insp,
            "NextInspectionYear": next_insp,
            "WardNo": str(r.get("WARD_NO") or "") or None,
            "WardName": str(r.get("WARD_NAME") or "") or None,
            "SourceSystem": "SRC-TOR-BRG-001",
            "PipelineRunId": run_id,
            "CreatedDate": ts,
            "CoordsValid": str(coords_ok),
            "IsDuplicateSourceId": str(is_dup),
        }
    )

    if is_dup:
        quarantine_rows.append(
            spark_safe_row(
                {
                    "SourceSystem": "SRC-TOR-BRG-001",
                    "SourceRecordID": source_id,
                    "AssetID": asset_id,
                    "ValidationRule": "UNQ_SOURCE_ASSET_ID",
                    "Severity": "High",
                    "ErrorDescription": f"Duplicate STR_ID count={id_counts[source_id]}",
                    "ProcessingStage": "SilverAssetConform",
                    "DetectedDate": ts,
                    "ResolutionStatus": "Open",
                    "PipelineRunId": run_id,
                    "PayloadJson": "",
                }
            )
        )
    if not coords_ok:
        quarantine_rows.append(
            spark_safe_row(
                {
                    "SourceSystem": "SRC-TOR-BRG-001",
                    "SourceRecordID": source_id,
                    "AssetID": asset_id,
                    "ValidationRule": "VAL_COORDINATES",
                    "Severity": "High",
                    "ErrorDescription": f"Invalid/missing coordinates lat={lat} lon={lon}",
                    "ProcessingStage": "SilverAssetConform",
                    "DetectedDate": ts,
                    "ResolutionStatus": "Open",
                    "PipelineRunId": run_id,
                    "PayloadJson": "",
                }
            )
        )

print("Silver assets:", len(silver_rows), "quarantine flags:", len(quarantine_rows))
write_typed_table(spark, silver_rows, SILVER_ASSET, TABLE_SILVER_ASSET)

_placeholder = spark_safe_row(
    {
        "SourceSystem": "",
        "SourceRecordID": "",
        "AssetID": "",
        "ValidationRule": "",
        "Severity": "",
        "ErrorDescription": "",
        "ProcessingStage": "",
        "DetectedDate": "",
        "ResolutionStatus": "",
        "PipelineRunId": "",
        "PayloadJson": "",
    }
)
q_rows = quarantine_rows if quarantine_rows else [_placeholder]
spark.createDataFrame(q_rows).write.format("delta").mode("overwrite").option(
    "overwriteSchema", "true"
).saveAsTable(TABLE_DATA_QUARANTINE)
if not quarantine_rows:
    spark.sql(
        f"DELETE FROM {TABLE_DATA_QUARANTINE} WHERE ValidationRule = '' AND SourceSystem = ''"
    )

display(spark.table(TABLE_SILVER_ASSET).limit(10))
print("DONE nb_silver_conform_assets")
