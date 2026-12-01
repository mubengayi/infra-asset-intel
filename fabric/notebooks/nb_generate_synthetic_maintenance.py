# %% [markdown]
# nb_generate_synthetic_maintenance
# Enrich REAL rehab rows only with synthetic attribute columns (*_SYN). No standalone fake WOs.
#
# %%
import hashlib
import random
import sys

from pyspark.sql import SparkSession

spark = SparkSession.builder.getOrCreate()
MODULES = "/lakehouse/default/Files/modules"
if MODULES not in sys.path:
    sys.path.append(MODULES)

from ingestion_meta import resolve_pipeline_run_id  # noqa: E402
from paths import TABLE_SILVER_MAINTENANCE  # noqa: E402
from spark_typed import write_typed_table  # noqa: E402
from table_schemas import SILVER_MAINTENANCE  # noqa: E402

try:
    pipeline_run_id  # type: ignore[name-defined]
except NameError:
    pipeline_run_id = ""

run_id = resolve_pipeline_run_id(pipeline_run_id)
print("PipelineRunId:", run_id)

CONTRACTORS = [
    "NorthShore Civil",
    "Lakeview Structures",
    "Paramount Rehab Co",
    "CivicWorks Ltd",
    "Metro Bridge Services",
]
URGENCY = {"MajorRehab": "High", "MinorRehab": "Medium"}
COST_RANGES = {
    "MajorRehab": (75000.0, 450000.0),
    "MinorRehab": (8000.0, 75000.0),
}

# %%
existing = spark.table(TABLE_SILVER_MAINTENANCE).toPandas()
print("Existing maintenance rows:", len(existing))

rows = []
for _, r in existing.iterrows():
    activity = str(r.get("Activity") or "")
    seed = hashlib.md5(str(r.get("MaintenanceID") or "").encode()).hexdigest()
    rng = random.Random(seed)
    lo, hi = COST_RANGES.get(activity, (10000.0, 100000.0))
    cost = round(rng.uniform(lo, hi), 2)
    rows.append(
        {
            "MaintenanceID": r.get("MaintenanceID"),
            "AssetID": r.get("AssetID"),
            "BIMComponentID": r.get("BIMComponentID"),
            "MaintenanceDate": r.get("MaintenanceDate"),
            "Activity": r.get("Activity"),
            "MaintenanceRecordType": r.get("MaintenanceRecordType") or "RehabAttribute",
            "SourceRecordID": r.get("SourceRecordID"),
            "InspectionSource": r.get("InspectionSource"),
            "MappingStatus": r.get("MappingStatus"),
            "PipelineRunId": run_id,
            "WorkOrderID_SYN": f"WO-{seed[:10].upper()}",
            "Cost_SYN": cost,
            "Contractor_SYN": rng.choice(CONTRACTORS),
            "Urgency_SYN": URGENCY.get(activity, "Medium"),
            "Status_SYN": "Completed",
        }
    )

write_typed_table(spark, rows, SILVER_MAINTENANCE, TABLE_SILVER_MAINTENANCE)
display(spark.table(TABLE_SILVER_MAINTENANCE).limit(10))
print("Enriched rehab rows with *_SYN columns:", len(rows))
print("DONE nb_generate_synthetic_maintenance")
