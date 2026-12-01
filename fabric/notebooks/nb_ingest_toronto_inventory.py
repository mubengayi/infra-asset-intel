# %% [markdown]
# nb_ingest_toronto_inventory
# Land + profile City of Toronto Bridge Structures into Bronze.
#
# Fabric setup:
# 1. Attach Environment `env-infra-geo-bim`
# 2. Upload `fabric/modules/*.py` to `Files/modules/`
# 3. Optional pipeline parameter: `pipeline_run_id`
#
# %%
import json
import sys
from pathlib import Path

from pyspark.sql import SparkSession

spark = SparkSession.builder.getOrCreate()

MODULES = "/lakehouse/default/Files/modules"
if MODULES not in sys.path:
    sys.path.append(MODULES)

from arcgis_download import download_feature_layer, features_to_records  # noqa: E402
from ingestion_meta import build_ingestion_record, resolve_pipeline_run_id  # noqa: E402
from paths import (  # noqa: E402
    BRONZE_TORONTO,
    TABLE_BRONZE_INGESTION_LOG,
    TABLE_BRONZE_PROFILE,
    TABLE_BRONZE_TORONTO,
    TORONTO_LAYER_URL,
)

# Pipeline parameter (Data Factory). For manual runs, leave blank.
try:
    pipeline_run_id  # type: ignore[name-defined]
except NameError:
    pipeline_run_id = ""

run_id = resolve_pipeline_run_id(pipeline_run_id)
print("PipelineRunId:", run_id)

# %%
Path(BRONZE_TORONTO).mkdir(parents=True, exist_ok=True)

print("Downloading Toronto Bridge Structure features...")
features = download_feature_layer(
    TORONTO_LAYER_URL,
    out_sr=4326,
    page_size=1000,
    return_geometry=True,
)
records = features_to_records(features)
print("Feature count:", len(records))
if not records:
    raise RuntimeError("No Toronto features returned. Check network egress / layer availability.")

raw_path = f"{BRONZE_TORONTO}/bridge_structure_raw_{run_id}.json"
with open(raw_path, "w", encoding="utf-8") as f:
    json.dump({"type": "FeatureCollectionLike", "features": features}, f)
print("Wrote raw JSON:", raw_path)

# %%
# Preserve source field names; Spark will infer types from values.
pdf_cols = sorted({k for r in records for k in r.keys()})
# Stable column order: known core fields first
preferred = [
    "OBJECTID",
    "STR_ID",
    "STR_TYPE",
    "STR_USE",
    "LOC_DESC",
    "YEAR_BUILT",
    "CONDITION",
    "LAST_INSP",
    "VALI_YEAR",
    "NEXT_INSP",
    "CON_AGENCY",
    "CON_METHOD",
    "CATEGORY",
    "WARD_NO",
    "WARD_NAME",
    "X",
    "Y",
    "LONGITUDE",
    "LATITUDE",
    "PHOTO_THUM",
    "PHOTO_MAIN",
    "WESS_DIST",
    "VERT_CLEAR",
    "_geometry_json",
]
ordered = [c for c in preferred if c in pdf_cols] + [c for c in pdf_cols if c not in preferred]

# Convert all values to string for true Bronze "as received" preservation where mixed types appear,
# except keep numeric lon/lat when present by casting later in Silver. For Bronze, use stringified map.
bronze_rows = []
for r in records:
    row = {c: (None if r.get(c) is None else str(r.get(c))) for c in ordered}
    row["PipelineRunId"] = run_id
    row["SourceSystem"] = "SRC-TOR-BRG-001"
    row["IngestionTimestamp"] = build_ingestion_record(
        source_id="SRC-TOR-BRG-001",
        source_name="Toronto Bridge Structure",
        source_url_or_path=TORONTO_LAYER_URL,
        pipeline_run_id=run_id,
        record_count=len(records),
        target_path=raw_path,
        target_table=TABLE_BRONZE_TORONTO,
    )["IngestionTimestamp"]
    bronze_rows.append(row)

df = spark.createDataFrame(bronze_rows)
df.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(
    TABLE_BRONZE_TORONTO
)
print("Wrote table:", TABLE_BRONZE_TORONTO, "rows:", df.count())

# %%
# Profiling
from pyspark.sql import functions as F

profile = {
    "SourceId": "SRC-TOR-BRG-001",
    "PipelineRunId": run_id,
    "RowCount": df.count(),
    "ColumnCount": len(df.columns),
    "ColumnNamesJson": json.dumps(df.columns),
    "NullSTR_ID": df.filter(F.col("STR_ID").isNull() | (F.col("STR_ID") == "None")).count(),
    "NullLatLon": df.filter(
        F.col("LATITUDE").isNull()
        | F.col("LONGITUDE").isNull()
        | (F.col("LATITUDE") == "None")
        | (F.col("LONGITUDE") == "None")
    ).count(),
    "DistinctCONDITION": df.select("CONDITION").distinct().count(),
}
print(json.dumps(profile, indent=2))

spark.createDataFrame([profile]).write.format("delta").mode("append").option(
    "mergeSchema", "true"
).saveAsTable(TABLE_BRONZE_PROFILE)

log_row = build_ingestion_record(
    source_id="SRC-TOR-BRG-001",
    source_name="Toronto Bridge Structure",
    source_url_or_path=TORONTO_LAYER_URL,
    pipeline_run_id=run_id,
    record_count=profile["RowCount"],
    target_path=raw_path,
    target_table=TABLE_BRONZE_TORONTO,
    notes="Bronze land + profile; source fields preserved as strings",
)
spark.createDataFrame([log_row]).write.format("delta").mode("append").option(
    "mergeSchema", "true"
).saveAsTable(TABLE_BRONZE_INGESTION_LOG)

display(df.limit(10))
# %%
print("DONE nb_ingest_toronto_inventory")
