# %% [markdown]
# nb_gold_kpi_validation
# Reconcile Gold KPIs to table counts (Power BI spot-check companion).
# Risk screening removed — no FactAssetRiskScreen.
#
# %%
import sys
from datetime import datetime

from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.getOrCreate()
MODULES = "/lakehouse/default/Files/modules"
if MODULES not in sys.path:
    sys.path.append(MODULES)

from paths import (  # noqa: E402
    TABLE_BRIDGE_ASSET_BIM_MAPPING,
    TABLE_BRIDGE_ASSET_SOURCE_MAPPING,
    TABLE_DATA_QUARANTINE,
    TABLE_DIM_ASSET,
    TABLE_DIM_BIM_COMPONENT,
    TABLE_FACT_ASSET_QUALITY,
    TABLE_FACT_CONDITION_HISTORY,
    TABLE_FACT_INSPECTION,
    TABLE_FACT_MAINTENANCE,
    TABLE_FACT_PIPELINE_RECONCILIATION,
    UNKNOWN_KEY,
)

# %%
dim_asset = spark.table(TABLE_DIM_ASSET).filter(F.col("AssetKey") != UNKNOWN_KEY)
total_assets = dim_asset.select("AssetID").distinct().count()

insp_rows = spark.table(TABLE_FACT_INSPECTION).count()
bci_hist = spark.table(TABLE_FACT_CONDITION_HISTORY).count()

maint = spark.table(TABLE_FACT_MAINTENANCE)
spend_total = (
    maint.select(F.sum(F.col("Cost").cast("double")).alias("s")).collect()[0]["s"]
)
spend_syn = (
    maint.filter(F.col("CostIsSynthetic") == "true")
    .select(F.sum(F.col("Cost").cast("double")).alias("s"))
    .collect()[0]["s"]
)
avg_quality = (
    spark.table(TABLE_FACT_ASSET_QUALITY)
    .select(F.avg(F.col("QualityScore").cast("double")).alias("a"))
    .collect()[0]["a"]
)
bim_comps = (
    spark.table(TABLE_DIM_BIM_COMPONENT)
    .filter(F.col("BIMComponentKey") != UNKNOWN_KEY)
    .select("GlobalId")
    .distinct()
    .count()
)
bim_mapped = (
    spark.table(TABLE_BRIDGE_ASSET_BIM_MAPPING)
    .filter(F.col("MappingStatus").isin("Candidate", "Verified"))
    .select("AssetID")
    .distinct()
    .count()
)
ontario_matched = (
    spark.table(TABLE_BRIDGE_ASSET_SOURCE_MAPPING)
    .filter(F.col("MappingStatus").isin("Candidate", "Verified"))
    .count()
)
ontario_unmatched = (
    spark.table(TABLE_BRIDGE_ASSET_SOURCE_MAPPING)
    .filter(F.col("MappingStatus") == "Unmatched")
    .count()
)
try:
    quarantine = spark.table(TABLE_DATA_QUARANTINE).count()
except Exception:  # noqa: BLE001
    quarantine = -1

recon = spark.table(TABLE_FACT_PIPELINE_RECONCILIATION).orderBy("ReconciliationKey")
display(recon)

year = datetime.utcnow().year
overdue = (
    dim_asset.filter(
        F.col("NextInspectionYear").isNotNull()
        & (F.col("NextInspectionYear").cast("int") < year)
    )
    .select("AssetID")
    .distinct()
    .count()
)

cond_counts = {
    r["ConditionCategory"]: r["count"]
    for r in dim_asset.groupBy("ConditionCategory").count().collect()
}

summary = {
    "TotalAssets": total_assets,
    "OverdueInspections": overdue,
    "InspectionRows": insp_rows,
    "OntarioBCIHistoryRows": bci_hist,
    "MaintenanceSpend": spend_total,
    "MaintenanceSpendSyntheticAttributes": spend_syn,
    "AvgQualityScore": avg_quality,
    "BIMComponents": bim_comps,
    "BIMMappedAssets": bim_mapped,
    "BIMMappedPct": (bim_mapped / total_assets) if total_assets else None,
    "OntarioMatched": ontario_matched,
    "OntarioUnmatched": ontario_unmatched,
    "QuarantineCount": quarantine,
    "ConditionCategoryCounts": cond_counts,
}

assert summary["TotalAssets"] > 0, "DimAsset empty (excluding Unknown)"
assert (
    ontario_matched + ontario_unmatched
    == spark.table(TABLE_BRIDGE_ASSET_SOURCE_MAPPING).count()
), "Ontario mapping statuses must cover all source map rows"

print("KPI validation summary (compare to Power BI cards):")
for k, v in summary.items():
    print(f"  {k}: {v}")

print("DONE nb_gold_kpi_validation")
