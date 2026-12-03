# %% [markdown]
# nb_bronze_ifc_inventory
# Verify IFC sample landing under Bronze Files and optionally smoke-test IfcOpenShell.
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

from ingestion_meta import (  # noqa: E402
    build_ingestion_record,
    resolve_pipeline_run_id,
)
from paths import BRONZE_IFC, TABLE_BRONZE_INGESTION_LOG, TABLE_BRONZE_PROFILE  # noqa: E402

try:
    pipeline_run_id  # type: ignore[name-defined]
except NameError:
    pipeline_run_id = ""

run_id = resolve_pipeline_run_id(pipeline_run_id)
print("PipelineRunId:", run_id)
print("IFC folder:", BRONZE_IFC)

# %%
root = Path(BRONZE_IFC)
root.mkdir(parents=True, exist_ok=True)

ifc_files = sorted([p for p in root.rglob("*") if p.suffix.lower() in {".ifc", ".ifczip"}])
zip_files = sorted([p for p in root.rglob("*.zip")])

listing = {
    "PipelineRunId": run_id,
    "IfcFileCount": len(ifc_files),
    "ZipFileCount": len(zip_files),
    "IfcFilesJson": json.dumps([str(p) for p in ifc_files]),
    "ZipFilesJson": json.dumps([str(p) for p in zip_files]),
}
print(json.dumps(listing, indent=2))

if not ifc_files and not zip_files:
    raise RuntimeError(
        f"No IFC/zip found under {BRONZE_IFC}. Upload Viadotto Acerno sample and re-run."
    )

# %%
schema_version = ""
product_count = 0
open_error = ""
sample_path = str(ifc_files[0]) if ifc_files else ""

if sample_path:
    try:
        import ifcopenshell

        model = ifcopenshell.open(sample_path)
        schema_version = str(model.schema)
        product_count = int(len(model.by_type("IfcProduct")))
        print("IfcOpenShell OK", schema_version, "IfcProduct count:", product_count)
    except Exception as exc:  # noqa: BLE001 — capture spike failure for ADR/fallback
        open_error = str(exc)
        print("IfcOpenShell open failed:", open_error)
else:
    print(
        "Only zip present — extract .ifc into Files/bronze/ifc/ "
        "then re-run for IfcOpenShell smoke test."
    )

# NOTE: bronze_source_profile and bronze_ingestion_log are shared with the Toronto and
# Ontario ingest notebooks, which write numbers as numbers (RowCount, ColumnCount,
# RecordCount = long; IsSyntheticSource = boolean). Do NOT stringify these rows with
# spark_safe_row — Delta cannot merge string with long (DELTA_FAILED_TO_MERGE_FIELDS).
# Every value below is a real int or a non-null str, so Spark infers stable types.
profile = {
    "SourceId": "SRC-IFC-SAMPLE-001",
    "PipelineRunId": run_id,
    "RowCount": int(product_count),
    "ColumnCount": 0,
    "ColumnNamesJson": "[]",
    "IfcSchemaVersion": schema_version or "",
    "IfcSamplePath": sample_path or "",
    "IfcOpenError": open_error or "",
    "IfcFileCount": int(listing["IfcFileCount"]),
    "ZipFileCount": int(listing["ZipFileCount"]),
    "IfcFilesJson": listing["IfcFilesJson"],
    "ZipFilesJson": listing["ZipFilesJson"],
}
spark.createDataFrame([profile]).write.format("delta").mode("append").option(
    "mergeSchema", "true"
).saveAsTable(TABLE_BRONZE_PROFILE)

# Same builder (and therefore the same column types) as the Toronto/Ontario log rows.
log_row = build_ingestion_record(
    source_id="SRC-IFC-SAMPLE-001",
    source_name="IFC sample (Viadotto Acerno / bridge sample)",
    source_url_or_path=sample_path or BRONZE_IFC,
    pipeline_run_id=run_id,
    record_count=int(product_count),
    target_path=BRONZE_IFC,
    target_table="",
    status="Succeeded" if (ifc_files or zip_files) else "Failed",
    notes="Inventory only on Day 1; full extract is Day 2 nb_extract_ifc_metadata",
    extra={"IfcSchemaVersion": schema_version, "IfcOpenError": open_error},
)
spark.createDataFrame([log_row]).write.format("delta").mode("append").option(
    "mergeSchema", "true"
).saveAsTable(TABLE_BRONZE_INGESTION_LOG)

print("DONE nb_bronze_ifc_inventory")
