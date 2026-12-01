# %% [markdown]
# nb_ingest_ontario_bridge_conditions
# Land + profile Ontario Bridge Conditions CSV into Bronze.
#
# Fabric setup: attach `env-infra-geo-bim`; modules in `Files/modules/`.
# Optional parameter: `pipeline_run_id`
#
# Notes:
# - Download with Python → pandas → spark.createDataFrame (avoid Spark OneLake HEAD 400).
# - Delta rejects spaces/special chars in column names — sanitize for the table and
#   keep original→sanitized mapping in bronze_source_profile (+ raw CSV keeps originals).
#
# %%
import json
import sys
import urllib.request
from pathlib import Path

import pandas as pd
from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.getOrCreate()

MODULES = "/lakehouse/default/Files/modules"
if MODULES not in sys.path:
    sys.path.append(MODULES)

from column_names import build_column_rename_map  # noqa: E402
from ingestion_meta import build_ingestion_record, resolve_pipeline_run_id  # noqa: E402
from paths import (  # noqa: E402
    BRONZE_ONTARIO,
    ONTARIO_CSV_URL,
    TABLE_BRONZE_INGESTION_LOG,
    TABLE_BRONZE_ONTARIO,
    TABLE_BRONZE_PROFILE,
)

try:
    pipeline_run_id  # type: ignore[name-defined]
except NameError:
    pipeline_run_id = ""

run_id = resolve_pipeline_run_id(pipeline_run_id)
print("PipelineRunId:", run_id)

# %%
bronze_dir = Path(BRONZE_ONTARIO)
bronze_dir.mkdir(parents=True, exist_ok=True)
csv_path = bronze_dir / "bridge_condition_open_data_2020_en.csv"

print("Downloading Ontario Bridge Conditions CSV...")
print("URL:", ONTARIO_CSV_URL)

with urllib.request.urlopen(ONTARIO_CSV_URL, timeout=180) as resp:
    content_type = resp.headers.get("Content-Type", "")
    data = resp.read()

if not data or len(data) < 1000:
    raise RuntimeError(f"Download too small ({len(data)} bytes). Check URL / network egress.")

head = data[:200].lstrip().lower()
if head.startswith(b"<!doctype") or head.startswith(b"<html") or b"text/html" in content_type.encode():
    raise RuntimeError(
        f"Download does not look like CSV (Content-Type={content_type!r}). First bytes: {data[:120]!r}"
    )

csv_path.write_bytes(data)
print(f"Wrote {csv_path} ({csv_path.stat().st_size:,} bytes)")

# %%
pdf = pd.read_csv(csv_path, dtype=str, keep_default_na=False, na_filter=False)
print("Pandas rows:", len(pdf), "cols:", len(pdf.columns))
print("Original columns:", list(pdf.columns))

if pdf.empty:
    raise RuntimeError("Ontario CSV parsed to zero rows.")

# Delta-safe rename; originals preserved in CSV file + mapping JSON on profile row
rename_map = build_column_rename_map(pdf.columns)
pdf = pdf.rename(columns=rename_map)
print("Sanitized columns:", list(pdf.columns))

ingest_ts = build_ingestion_record(
    source_id="SRC-ON-BCI-001",
    source_name="Ontario Bridge Conditions",
    source_url_or_path=ONTARIO_CSV_URL,
    pipeline_run_id=run_id,
    record_count=len(pdf),
    target_path=str(csv_path),
    target_table=TABLE_BRONZE_ONTARIO,
)["IngestionTimestamp"]

pdf = pdf.copy()
pdf["PipelineRunId"] = run_id
pdf["SourceSystem"] = "SRC-ON-BCI-001"
pdf["IngestionTimestamp"] = ingest_ts

for col in pdf.columns:
    pdf[col] = pdf[col].astype(str)

df = spark.createDataFrame(pdf)
df.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(
    TABLE_BRONZE_ONTARIO
)
row_count = df.count()
print("Wrote table:", TABLE_BRONZE_ONTARIO, "rows:", row_count)

# %%
# Expected *original* source headers → look up sanitized names via rename_map
required_original = [
    "ID (SITE N°)",
    "STRUCTURE NAME",
    "LATITUDE",
    "LONGITUDE",
    "CURRENT BCI",
    "LAST MAJOR REHAB",
    "LAST MINOR REHAB",
    "LAST INSPECTION DATE",
]
missing_required = [c for c in required_original if c not in rename_map]

year_cols_orig = [str(y) for y in range(2000, 2021)]
year_cols_sanitized = [rename_map[y] for y in year_cols_orig if y in rename_map]

site_orig = "ID (SITE N°)"
site_col = rename_map.get(site_orig)
null_site = (
    df.filter(F.col(site_col).isNull() | (F.col(site_col) == "")).count()
    if site_col and site_col in df.columns
    else -1
)

profile = {
    "SourceId": "SRC-ON-BCI-001",
    "PipelineRunId": run_id,
    "RowCount": row_count,
    "ColumnCount": len(df.columns),
    "ColumnNamesJson": json.dumps(df.columns),
    "SourceColumnRenameMapJson": json.dumps(rename_map, ensure_ascii=False),
    "YearBciColumnCount": len(year_cols_sanitized),
    "YearBciColumnsJson": json.dumps(year_cols_sanitized),
    "MissingExpectedColumnsJson": json.dumps(missing_required),
    "NullSiteId": null_site,
    "RawCsvPath": str(csv_path),
}
print(json.dumps(profile, indent=2, ensure_ascii=False))
if missing_required:
    print("WARNING: missing expected original columns:", missing_required)

spark.createDataFrame([profile]).write.format("delta").mode("append").option(
    "mergeSchema", "true"
).saveAsTable(TABLE_BRONZE_PROFILE)

log_row = build_ingestion_record(
    source_id="SRC-ON-BCI-001",
    source_name="Ontario Bridge Conditions",
    source_url_or_path=ONTARIO_CSV_URL,
    pipeline_run_id=run_id,
    record_count=row_count,
    target_path=str(csv_path),
    target_table=TABLE_BRONZE_ONTARIO,
    notes=(
        "Bronze via pandas→Spark; Delta columns sanitized; "
        "original headers in RawCsvPath + SourceColumnRenameMapJson"
    ),
)
spark.createDataFrame([log_row]).write.format("delta").mode("append").option(
    "mergeSchema", "true"
).saveAsTable(TABLE_BRONZE_INGESTION_LOG)

display(df.limit(10))
# %%
print("DONE nb_ingest_ontario_bridge_conditions")
