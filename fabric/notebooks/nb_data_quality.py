# %% [markdown]
# nb_data_quality
# Validation + quality scores. Quarantine = Critical/High only.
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

from geo_utils import coords_valid_ontario_envelope, parse_float  # noqa: E402
from ingestion_meta import resolve_pipeline_run_id, spark_safe_row, utc_now_iso  # noqa: E402
from paths import (  # noqa: E402
    TABLE_ASSET_QUALITY_SCORE,
    TABLE_DATA_QUALITY_LOG,
    TABLE_DATA_QUARANTINE,
    TABLE_SILVER_ASSET,
    TABLE_SILVER_BIM_COMPONENT,
    TABLE_SILVER_BIM_MAPPING,
    TABLE_SILVER_MAINTENANCE,
)

try:
    pipeline_run_id  # type: ignore[name-defined]
except NameError:
    pipeline_run_id = ""

run_id = resolve_pipeline_run_id(pipeline_run_id)
ts = utc_now_iso()
year_now = datetime.utcnow().year
print("PipelineRunId:", run_id)

# %%
assets = spark.table(TABLE_SILVER_ASSET).toPandas()
maintenance = spark.table(TABLE_SILVER_MAINTENANCE).toPandas()
try:
    bim_comps = spark.table(TABLE_SILVER_BIM_COMPONENT).toPandas()
except Exception:  # noqa: BLE001
    bim_comps = None
try:
    bim_maps = spark.table(TABLE_SILVER_BIM_MAPPING).toPandas()
except Exception:  # noqa: BLE001
    bim_maps = None

qlog = []
quarantine = []
scores = []
TORONTO_CONDITIONS = {"good", "fair", "poor"}


def log_issue(asset_id, source_system, source_record_id, rule, severity, desc, stage="DataQuality"):
    row = spark_safe_row(
        {
            "SourceSystem": source_system,
            "SourceRecordID": source_record_id,
            "AssetID": asset_id,
            "ValidationRule": rule,
            "Severity": severity,
            "ErrorDescription": desc,
            "ProcessingStage": stage,
            "DetectedDate": ts,
            "ResolutionStatus": "Open",
            "PipelineRunId": run_id,
        }
    )
    qlog.append(row)
    if severity in {"Critical", "High"}:
        quarantine.append({**row, "PayloadJson": ""})


for _, a in assets.iterrows():
    asset_id = str(a["AssetID"])
    source_id = str(a["SourceAssetID"])
    points = 0.0

    if source_id and str(a.get("IsDuplicateSourceId")).lower() != "true":
        points += 25.0
    else:
        log_issue(asset_id, "SRC-TOR-BRG-001", source_id, "UNQ_SOURCE_ASSET_ID", "High", "Missing or duplicate source id")

    lat = parse_float(a.get("Latitude"))
    lon = parse_float(a.get("Longitude"))
    if coords_valid_ontario_envelope(lat, lon):
        points += 20.0
    else:
        log_issue(asset_id, "SRC-TOR-BRG-001", source_id, "VAL_COORDINATES", "High", "Invalid coordinates")

    year = a.get("ConstructionYear")
    try:
        year_i = int(year) if year is not None else None
    except (TypeError, ValueError):
        year_i = None
    if year_i and 1800 <= year_i <= year_now + 1:
        points += 15.0
    else:
        log_issue(asset_id, "SRC-TOR-BRG-001", source_id, "RNG_YEAR_BUILT", "Medium", f"Year invalid: {year}")

    cond = str(a.get("Condition") or "").strip()
    if cond:
        points += 20.0
        if cond.lower() not in TORONTO_CONDITIONS:
            log_issue(
                asset_id,
                "SRC-TOR-BRG-001",
                source_id,
                "DOM_TORONTO_CONDITION",
                "Medium",
                f"Unexpected CONDITION value: {cond}",
            )
    else:
        log_issue(asset_id, "SRC-TOR-BRG-001", source_id, "REQ_CONDITION", "Medium", "Missing Toronto Condition")

    last_y = a.get("LastInspectionYear")
    try:
        last_i = int(last_y) if last_y is not None else None
    except (TypeError, ValueError):
        last_i = None
    if last_i and 1900 <= last_i <= year_now + 1:
        points += 20.0
    else:
        log_issue(asset_id, "SRC-TOR-BRG-001", source_id, "VAL_INSPECTION_DATE", "Medium", f"Invalid LAST_INSP: {last_y}")

    scores.append(
        spark_safe_row(
            {
                "AssetID": asset_id,
                "SourceAssetID": source_id,
                "QualityScore": str(round(points, 2)),
                "CompletenessScore": str(round(points, 2)),
                "ValidityScore": str(round(points, 2)),
                "ConsistencyScore": "",
                "TraceabilityScore": "100",
                "EvaluationDate": ts,
                "PipelineRunId": run_id,
                "MissingFieldsJson": json.dumps(
                    [
                        k
                        for k, v in {
                            "SourceAssetID": source_id,
                            "Condition": cond,
                            "ConstructionYear": year,
                            "LastInspectionYear": last_y,
                            "Latitude": a.get("Latitude"),
                            "Longitude": a.get("Longitude"),
                        }.items()
                        if v is None or str(v).strip() == ""
                    ]
                ),
            }
        )
    )

if bim_comps is not None:
    for _, c in bim_comps[bim_comps["GlobalId"].isna() | (bim_comps["GlobalId"].astype(str).str.strip() == "")].iterrows():
        log_issue("", "SRC-IFC-SAMPLE-001", str(c.get("BIMComponentID") or ""), "VAL_IFC_GLOBALID", "High", "Missing GlobalId", "BIM")

if bim_maps is not None and bim_comps is not None and len(bim_maps):
    asset_ids = set(assets["AssetID"].astype(str))
    comp_ids = set(bim_comps["BIMComponentID"].astype(str))
    for _, m in bim_maps.iterrows():
        if str(m.get("MappingStatus")) in {"Candidate", "Verified"}:
            if str(m.get("AssetID")) not in asset_ids or str(m.get("BIMComponentID")) not in comp_ids:
                log_issue(
                    str(m.get("AssetID") or ""),
                    "SRC-IFC-SAMPLE-001",
                    str(m.get("GlobalId") or ""),
                    "REF_BIM_MAPPING",
                    "High",
                    "BIM mapping references missing asset or component",
                    "BIM",
                )

for _, m in maintenance.iterrows():
    cost = parse_float(m.get("Cost_SYN"))
    if cost is not None and cost < 0:
        log_issue(
            str(m.get("AssetID") or ""),
            str(m.get("InspectionSource") or ""),
            str(m.get("MaintenanceID") or ""),
            "VAL_MAINTENANCE_COST",
            "Medium",
            f"Negative Cost_SYN {cost}",
            "Maintenance",
        )

print("Quality log:", len(qlog), "quarantine:", len(quarantine), "scores:", len(scores))

# %%
spark.createDataFrame(qlog).write.format("delta").mode("overwrite").option(
    "overwriteSchema", "true"
).saveAsTable(TABLE_DATA_QUALITY_LOG)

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
q_rows = quarantine if quarantine else [_placeholder]
spark.createDataFrame(q_rows).write.format("delta").mode("overwrite").option(
    "overwriteSchema", "true"
).saveAsTable(TABLE_DATA_QUARANTINE)
if not quarantine:
    spark.sql(
        f"DELETE FROM {TABLE_DATA_QUARANTINE} WHERE ValidationRule = '' AND SourceSystem = ''"
    )

spark.createDataFrame(scores).write.format("delta").mode("overwrite").option(
    "overwriteSchema", "true"
).saveAsTable(TABLE_ASSET_QUALITY_SCORE)

display(spark.table(TABLE_ASSET_QUALITY_SCORE).limit(10))
print("DONE nb_data_quality")
