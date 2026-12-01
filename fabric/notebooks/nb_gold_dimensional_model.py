# %% [markdown]
# nb_gold_dimensional_model
# Gold star schema: typed measures, Unknown dim members, BCI-derived ConditionCategory,
# no risk screening. Verified Ontario links remain manual-only (from Silver map).
#
# %%
import sys
from calendar import month_name
from datetime import date, datetime, timedelta

from pyspark.sql import SparkSession
from pyspark.sql.types import (
    DateType,
    DoubleType,
    IntegerType,
    LongType,
    StringType,
    StructField,
    StructType,
)

spark = SparkSession.builder.getOrCreate()
MODULES = "/lakehouse/default/Files/modules"
if MODULES not in sys.path:
    sys.path.append(MODULES)

from condition_utils import bci_to_condition_category, resolve_condition_category  # noqa: E402
from geo_utils import parse_float  # noqa: E402
from ingestion_meta import resolve_pipeline_run_id, utc_now_iso  # noqa: E402
from paths import *  # noqa: F401,F403,E402
from spark_typed import to_date, write_typed_table  # noqa: E402
from table_schemas import DIM_ASSET, DIM_CONDITION  # noqa: E402

try:
    pipeline_run_id  # type: ignore[name-defined]
except NameError:
    pipeline_run_id = ""

run_id = resolve_pipeline_run_id(pipeline_run_id)
ts = utc_now_iso()
print("PipelineRunId:", run_id)

# %%
assets = spark.table(TABLE_SILVER_ASSET).toPandas()
inspections = spark.table(TABLE_SILVER_INSPECTION).toPandas()
maintenance = spark.table(TABLE_SILVER_MAINTENANCE).toPandas()
quality = spark.table(TABLE_ASSET_QUALITY_SCORE).toPandas()
bim_comps = spark.table(TABLE_SILVER_BIM_COMPONENT).toPandas()
source_maps = spark.table(TABLE_SILVER_ASSET_SOURCE_MAP).toPandas()
try:
    bim_maps = spark.table(TABLE_SILVER_BIM_MAPPING).toPandas()
except Exception:  # noqa: BLE001
    bim_maps = None

print("Loaded", len(assets), "assets,", len(source_maps), "source maps")


def write_rows(name, rows, schema):
    n = write_typed_table(spark, rows, schema, name)
    print(f"Wrote {name}: {n}")


# %%
# DimCondition — single BCI band system + Unknown (no ConditionSystem column)
dim_condition = [
    {
        "ConditionKey": UNKNOWN_KEY,
        "ConditionValue": "Unknown",
        "ConditionDescription": "Unknown / missing BCI",
        "MinimumValue": None,
        "MaximumValue": None,
        "SourceMethodology": "BCI band mapping (Ontario OSIM-aligned)",
    },
    {
        "ConditionKey": 1,
        "ConditionValue": "Good",
        "ConditionDescription": "BCI 70-100",
        "MinimumValue": 70.0,
        "MaximumValue": 100.0,
        "SourceMethodology": "BCI band mapping (Ontario OSIM-aligned)",
    },
    {
        "ConditionKey": 2,
        "ConditionValue": "Fair",
        "ConditionDescription": "BCI 60-69",
        "MinimumValue": 60.0,
        "MaximumValue": 69.0,
        "SourceMethodology": "BCI band mapping (Ontario OSIM-aligned)",
    },
    {
        "ConditionKey": 3,
        "ConditionValue": "Poor",
        "ConditionDescription": "BCI 0-59",
        "MinimumValue": 0.0,
        "MaximumValue": 59.0,
        "SourceMethodology": "BCI band mapping (Ontario OSIM-aligned)",
    },
]
write_rows(TABLE_DIM_CONDITION, dim_condition, DIM_CONDITION)
cond_key = {r["ConditionValue"]: r["ConditionKey"] for r in dim_condition}


def condition_key_for(category: str) -> int:
    return cond_key.get(category or "Unknown", UNKNOWN_KEY)


# %%
# DimDate (compact month starts + Unknown)
all_dates = []
for series in (
    inspections.get("InspectionDate"),
    inspections.get("NextInspectionDate"),
    maintenance.get("MaintenanceDate"),
    source_maps.get("OntarioLastInspectionDate"),
):
    if series is None:
        continue
    for v in series:
        d = to_date(v)
        if d:
            all_dates.append(d)
if not all_dates:
    all_dates = [date(2000, 1, 1), date.today()]
dmin, dmax = min(all_dates), max(max(all_dates), date.today())

DIM_DATE_SCHEMA = StructType(
    [
        StructField("DateKey", IntegerType(), False),
        StructField("Date", DateType(), True),
        StructField("Day", IntegerType(), True),
        StructField("Month", IntegerType(), True),
        StructField("MonthName", StringType(), True),
        StructField("Quarter", IntegerType(), True),
        StructField("Year", IntegerType(), True),
        StructField("FinancialYear", IntegerType(), True),
        StructField("WeekNumber", IntegerType(), True),
    ]
)
dim_date = [
    {
        "DateKey": UNKNOWN_KEY,
        "Date": None,
        "Day": None,
        "Month": None,
        "MonthName": "Unknown",
        "Quarter": None,
        "Year": None,
        "FinancialYear": None,
        "WeekNumber": None,
    }
]
for year in range(dmin.year, dmax.year + 1):
    for month in range(1, 13):
        d = date(year, month, 1)
        dim_date.append(
            {
                "DateKey": int(d.strftime("%Y%m%d")),
                "Date": d,
                "Day": 1,
                "Month": month,
                "MonthName": month_name[month],
                "Quarter": (month - 1) // 3 + 1,
                "Year": year,
                "FinancialYear": year if month >= 4 else year - 1,
                "WeekNumber": int(d.strftime("%U")),
            }
        )
write_rows(TABLE_DIM_DATE, dim_date, DIM_DATE_SCHEMA)
date_keys = {r["DateKey"] for r in dim_date}


def to_date_key(value) -> int:
    d = to_date(value)
    if not d:
        return UNKNOWN_KEY
    mk = int(date(d.year, d.month, 1).strftime("%Y%m%d"))
    return mk if mk in date_keys else UNKNOWN_KEY


# DimLocation + Unknown
DIM_LOC_SCHEMA = StructType(
    [
        StructField("LocationKey", IntegerType(), False),
        StructField("Country", StringType(), True),
        StructField("Province", StringType(), True),
        StructField("Municipality", StringType(), True),
        StructField("Region", StringType(), True),
        StructField("District", StringType(), True),
        StructField("WardNo", StringType(), True),
        StructField("Latitude", DoubleType(), True),
        StructField("Longitude", DoubleType(), True),
        StructField("CoordinateReferenceSystem", StringType(), True),
    ]
)
loc_rows = [
    {
        "LocationKey": UNKNOWN_KEY,
        "Country": "Unknown",
        "Province": "Unknown",
        "Municipality": "Unknown",
        "Region": "Unknown",
        "District": "Unknown",
        "WardNo": None,
        "Latitude": None,
        "Longitude": None,
        "CoordinateReferenceSystem": None,
    }
]
seen_loc = {"Unknown": UNKNOWN_KEY}
for _, a in assets.iterrows():
    ward = str(a.get("WardName") or "Unknown").strip() or "Unknown"
    if ward in seen_loc:
        continue
    key = len(seen_loc)  # 0 reserved
    if key == UNKNOWN_KEY:
        key = 1
    while key in seen_loc.values():
        key += 1
    seen_loc[ward] = key
    loc_rows.append(
        {
            "LocationKey": key,
            "Country": "Canada",
            "Province": "Ontario",
            "Municipality": "Toronto",
            "Region": "GTA",
            "District": ward,
            "WardNo": None if a.get("WardNo") is None else str(a.get("WardNo")),
            "Latitude": parse_float(a.get("Latitude")),
            "Longitude": parse_float(a.get("Longitude")),
            "CoordinateReferenceSystem": "EPSG:4326",
        }
    )
write_rows(TABLE_DIM_LOCATION, loc_rows, DIM_LOC_SCHEMA)

# DimAssetType + Unknown
DIM_TYPE_SCHEMA = StructType(
    [
        StructField("AssetTypeKey", IntegerType(), False),
        StructField("AssetType", StringType(), True),
        StructField("AssetTypeDescription", StringType(), True),
    ]
)
types = sorted({str(a.get("AssetType") or "OtherStructure") for _, a in assets.iterrows()})
dim_types = [{"AssetTypeKey": UNKNOWN_KEY, "AssetType": "Unknown", "AssetTypeDescription": "Unknown"}]
for i, t in enumerate(types, start=1):
    dim_types.append({"AssetTypeKey": i, "AssetType": t, "AssetTypeDescription": t})
type_key = {r["AssetType"]: r["AssetTypeKey"] for r in dim_types}
write_rows(TABLE_DIM_ASSET_TYPE, dim_types, DIM_TYPE_SCHEMA)

# %%
# DimAsset — enrich from Ontario source map
maps_by_asset = {str(r["AssetID"]): r for _, r in source_maps.iterrows()}
assets_sorted = assets.sort_values("AssetID")
dim_asset = [
    {
        "AssetKey": UNKNOWN_KEY,
        "AssetID": "Unknown",
        "SourceAssetID": None,
        "AssetName": "Unknown",
        "AssetType": "Unknown",
        "AssetTypeKey": UNKNOWN_KEY,
        "AssetSubType": None,
        "Owner": None,
        "ConstructionYear": None,
        "Latitude": None,
        "Longitude": None,
        "GeometryWKT": None,
        "CoordinateReferenceSystem": None,
        "LocationKey": UNKNOWN_KEY,
        "Condition": None,
        "ConditionCategory": "Unknown",
        "ConditionKey": UNKNOWN_KEY,
        "CurrentBCI": None,
        "LastInspectionDate": None,
        "LastInspectionYear": None,
        "NextInspectionYear": None,
        "AssetStatus": "Unknown",
        "SourceSystemKey": UNKNOWN_KEY,
        "CreatedDate": ts,
        "ModifiedDate": ts,
    }
]
asset_key_by_id = {"Unknown": UNKNOWN_KEY}
for i, (_, a) in enumerate(assets_sorted.iterrows(), start=1):
    aid = str(a["AssetID"])
    m = maps_by_asset.get(aid, {})
    bci = parse_float(m.get("OntarioCurrentBCI"))
    # Prefer Ontario BCI; else normalise Toronto Condition → Good/Fair/Poor/Unknown
    cat = resolve_condition_category(bci=bci, toronto_condition=a.get("Condition"))
    ward = str(a.get("WardName") or "Unknown").strip() or "Unknown"
    asset_key_by_id[aid] = i
    cy = a.get("ConstructionYear")
    try:
        cy_i = int(cy) if cy is not None else None
    except (TypeError, ValueError):
        cy_i = None
    liy = a.get("LastInspectionYear")
    niy = a.get("NextInspectionYear")
    try:
        liy_i = int(liy) if liy is not None else None
    except (TypeError, ValueError):
        liy_i = None
    try:
        niy_i = int(niy) if niy is not None else None
    except (TypeError, ValueError):
        niy_i = None

    dim_asset.append(
        {
            "AssetKey": i,
            "AssetID": aid,
            "SourceAssetID": a.get("SourceAssetID"),
            "AssetName": a.get("AssetName"),
            "AssetType": a.get("AssetType"),
            "AssetTypeKey": type_key.get(str(a.get("AssetType") or "OtherStructure"), UNKNOWN_KEY),
            "AssetSubType": a.get("AssetSubType"),
            "Owner": a.get("Owner"),
            "ConstructionYear": cy_i,
            "Latitude": parse_float(a.get("Latitude")),
            "Longitude": parse_float(a.get("Longitude")),
            "GeometryWKT": a.get("GeometryWKT"),
            "CoordinateReferenceSystem": a.get("CoordinateReferenceSystem") or "EPSG:4326",
            "LocationKey": seen_loc.get(ward, UNKNOWN_KEY),
            "Condition": a.get("Condition"),  # Toronto published as-is
            "ConditionCategory": cat,  # BCI if matched, else Toronto-normalised
            "ConditionKey": condition_key_for(cat),
            "CurrentBCI": bci,
            "LastInspectionDate": to_date(m.get("OntarioLastInspectionDate")),
            "LastInspectionYear": liy_i,
            "NextInspectionYear": niy_i,
            "AssetStatus": "Active",
            "SourceSystemKey": 1,
            "CreatedDate": a.get("CreatedDate") or ts,
            "ModifiedDate": ts,
        }
    )
write_rows(TABLE_DIM_ASSET, dim_asset, DIM_ASSET)

# DimBIMComponent + Unknown
DIM_BIM_SCHEMA = StructType(
    [
        StructField("BIMComponentKey", IntegerType(), False),
        StructField("GlobalId", StringType(), True),
        StructField("IfcType", StringType(), True),
        StructField("ComponentName", StringType(), True),
        StructField("ComponentCategory", StringType(), True),
        StructField("ComponentDescription", StringType(), True),
        StructField("ObjectType", StringType(), True),
        StructField("MaterialName", StringType(), True),
        StructField("IFCSchemaVersion", StringType(), True),
        StructField("SourceIFCFile", StringType(), True),
        StructField("PropertySetReference", StringType(), True),
        StructField("SourceSystemKey", IntegerType(), True),
    ]
)
dim_bim = [
    {
        "BIMComponentKey": UNKNOWN_KEY,
        "GlobalId": "Unknown",
        "IfcType": "Unknown",
        "ComponentName": "Unknown",
        "ComponentCategory": "OTHER",
        "ComponentDescription": None,
        "ObjectType": None,
        "MaterialName": None,
        "IFCSchemaVersion": None,
        "SourceIFCFile": None,
        "PropertySetReference": None,
        "SourceSystemKey": UNKNOWN_KEY,
    }
]
bim_key_by_gid = {"Unknown": UNKNOWN_KEY}
bim_sorted = bim_comps.sort_values("GlobalId") if len(bim_comps) else bim_comps
for i, (_, c) in enumerate(bim_sorted.iterrows(), start=1):
    gid = str(c.get("GlobalId") or "")
    bim_key_by_gid[gid] = i
    dim_bim.append(
        {
            "BIMComponentKey": i,
            "GlobalId": gid,
            "IfcType": c.get("IfcType"),
            "ComponentName": c.get("ComponentName"),
            "ComponentCategory": c.get("ComponentCategory"),
            "ComponentDescription": c.get("ComponentDescription"),
            "ObjectType": c.get("ObjectType"),
            "MaterialName": c.get("MaterialName"),
            "IFCSchemaVersion": c.get("IFCSchemaVersion"),
            "SourceIFCFile": c.get("SourceIFCFile"),
            "PropertySetReference": c.get("PropertySetReference"),
            "SourceSystemKey": 3,
        }
    )
write_rows(TABLE_DIM_BIM_COMPONENT, dim_bim, DIM_BIM_SCHEMA)

# %%
# Mappings
MAP_SRC_SCHEMA = StructType(
    [
        StructField("AssetSourceMappingKey", IntegerType(), False),
        StructField("AssetKey", IntegerType(), True),
        StructField("AssetID", StringType(), True),
        StructField("SourceAssetID_Toronto", StringType(), True),
        StructField("SourceAssetID_Ontario", StringType(), True),
        StructField("MappingMethod", StringType(), True),
        StructField("MappingStatus", StringType(), True),
        StructField("MappingConfidence", DoubleType(), True),
        StructField("DistanceMetres", DoubleType(), True),
        StructField("PipelineRunId", StringType(), True),
    ]
)
src_map_rows = []
for i, (_, m) in enumerate(source_maps.iterrows(), start=1):
    aid = str(m.get("AssetID") or "")
    src_map_rows.append(
        {
            "AssetSourceMappingKey": i,
            "AssetKey": asset_key_by_id.get(aid, UNKNOWN_KEY),
            "AssetID": aid or None,
            "SourceAssetID_Toronto": m.get("SourceAssetID_Toronto"),
            "SourceAssetID_Ontario": m.get("SourceAssetID_Ontario"),
            "MappingMethod": m.get("MappingMethod"),
            "MappingStatus": m.get("MappingStatus"),
            "MappingConfidence": parse_float(m.get("MappingConfidence")),
            "DistanceMetres": parse_float(m.get("DistanceMetres")),
            "PipelineRunId": run_id,
        }
    )
write_rows(TABLE_BRIDGE_ASSET_SOURCE_MAPPING, src_map_rows, MAP_SRC_SCHEMA)

MAP_BIM_SCHEMA = StructType(
    [
        StructField("AssetBIMMappingKey", IntegerType(), False),
        StructField("AssetKey", IntegerType(), True),
        StructField("AssetID", StringType(), True),
        StructField("BIMComponentKey", IntegerType(), True),
        StructField("GlobalId", StringType(), True),
        StructField("ComponentCategory", StringType(), True),
        StructField("MappingMethod", StringType(), True),
        StructField("MappingStatus", StringType(), True),
        StructField("MappingConfidence", DoubleType(), True),
        StructField("MappingSource", StringType(), True),
        StructField("IsCurrent", StringType(), True),
        StructField("CreatedDate", StringType(), True),
        StructField("PipelineRunId", StringType(), True),
    ]
)
bim_map_rows = []
if bim_maps is not None:
    for i, (_, m) in enumerate(bim_maps.iterrows(), start=1):
        aid = str(m.get("AssetID") or "")
        gid = str(m.get("GlobalId") or "")
        bim_map_rows.append(
            {
                "AssetBIMMappingKey": i,
                "AssetKey": asset_key_by_id.get(aid, UNKNOWN_KEY),
                "AssetID": aid or None,
                "BIMComponentKey": bim_key_by_gid.get(gid, UNKNOWN_KEY),
                "GlobalId": gid or None,
                "ComponentCategory": m.get("ComponentCategory"),
                "MappingMethod": m.get("MappingMethod"),
                "MappingStatus": m.get("MappingStatus"),
                "MappingConfidence": parse_float(m.get("MappingConfidence")),
                "MappingSource": m.get("MappingSource"),
                "IsCurrent": m.get("IsCurrent") or "true",
                "CreatedDate": m.get("CreatedDate") or ts,
                "PipelineRunId": run_id,
            }
        )
write_rows(TABLE_BRIDGE_ASSET_BIM_MAPPING, bim_map_rows, MAP_BIM_SCHEMA)

# %%
FACT_INSP_SCHEMA = StructType(
    [
        StructField("InspectionKey", IntegerType(), False),
        StructField("AssetKey", IntegerType(), True),
        StructField("AssetID", StringType(), True),
        StructField("InspectionDateKey", IntegerType(), True),
        StructField("NextInspectionDateKey", IntegerType(), True),
        StructField("InspectionType", StringType(), True),
        StructField("Condition", StringType(), True),
        StructField("BCI", DoubleType(), True),
        StructField("InspectionStatus", StringType(), True),
        StructField("InspectionSource", StringType(), True),
        StructField("ConditionKey", IntegerType(), True),
        StructField("SourceRecordID", StringType(), True),
        StructField("PipelineRunId", StringType(), True),
    ]
)
fact_insp = []
fact_hist = []
FACT_HIST_SCHEMA = StructType(
    [
        StructField("ConditionHistoryKey", IntegerType(), False),
        StructField("AssetKey", IntegerType(), True),
        StructField("AssetID", StringType(), True),
        StructField("InspectionDateKey", IntegerType(), True),
        StructField("ConditionValue", DoubleType(), True),
        StructField("Condition", StringType(), True),
        StructField("ConditionKey", IntegerType(), True),
        StructField("SourceRecordID", StringType(), True),
        StructField("PipelineRunId", StringType(), True),
    ]
)
for i, (_, r) in enumerate(inspections.iterrows(), start=1):
    aid = str(r.get("AssetID") or "")
    akey = asset_key_by_id.get(aid, UNKNOWN_KEY)
    bci = parse_float(r.get("BCI"))
    cond = r.get("Condition") or bci_to_condition_category(bci)
    ckey = condition_key_for(str(cond))
    row = {
        "InspectionKey": i,
        "AssetKey": akey,
        "AssetID": aid or None,
        "InspectionDateKey": to_date_key(r.get("InspectionDate")),
        "NextInspectionDateKey": to_date_key(r.get("NextInspectionDate")),
        "InspectionType": r.get("InspectionType"),
        "Condition": cond,
        "BCI": bci,
        "InspectionStatus": r.get("InspectionStatus"),
        "InspectionSource": r.get("InspectionSource"),
        "ConditionKey": ckey,
        "SourceRecordID": r.get("SourceRecordID"),
        "PipelineRunId": run_id,
    }
    fact_insp.append(row)
    if str(r.get("InspectionType") or "") == "OSIM_AnnualBCI" and bci is not None:
        fact_hist.append(
            {
                "ConditionHistoryKey": len(fact_hist) + 1,
                "AssetKey": akey,
                "AssetID": aid or None,
                "InspectionDateKey": to_date_key(r.get("InspectionDate")),
                "ConditionValue": bci,
                "Condition": cond,
                "ConditionKey": ckey,
                "SourceRecordID": r.get("SourceRecordID"),
                "PipelineRunId": run_id,
            }
        )
write_rows(TABLE_FACT_INSPECTION, fact_insp, FACT_INSP_SCHEMA)
write_rows(TABLE_FACT_CONDITION_HISTORY, fact_hist, FACT_HIST_SCHEMA)

FACT_MAINT_SCHEMA = StructType(
    [
        StructField("MaintenanceKey", IntegerType(), False),
        StructField("AssetKey", IntegerType(), True),
        StructField("AssetID", StringType(), True),
        StructField("BIMComponentKey", IntegerType(), True),
        StructField("MaintenanceDateKey", IntegerType(), True),
        StructField("Activity", StringType(), True),
        StructField("MaintenanceRecordType", StringType(), True),
        StructField("Cost", DoubleType(), True),  # from Cost_SYN enrichment
        StructField("WorkOrderID", StringType(), True),
        StructField("Contractor", StringType(), True),
        StructField("Urgency", StringType(), True),
        StructField("Status", StringType(), True),
        StructField("CostIsSynthetic", StringType(), True),
        StructField("SourceRecordID", StringType(), True),
        StructField("PipelineRunId", StringType(), True),
    ]
)
fact_maint = []
for i, (_, r) in enumerate(maintenance.iterrows(), start=1):
    aid = str(r.get("AssetID") or "")
    gid = str(r.get("BIMComponentID") or "") or None
    cost = parse_float(r.get("Cost_SYN"))
    fact_maint.append(
        {
            "MaintenanceKey": i,
            "AssetKey": asset_key_by_id.get(aid, UNKNOWN_KEY),
            "AssetID": aid or None,
            "BIMComponentKey": bim_key_by_gid.get(gid, UNKNOWN_KEY) if gid else UNKNOWN_KEY,
            "MaintenanceDateKey": to_date_key(r.get("MaintenanceDate")),
            "Activity": r.get("Activity"),
            "MaintenanceRecordType": r.get("MaintenanceRecordType"),
            "Cost": cost,
            "WorkOrderID": r.get("WorkOrderID_SYN"),
            "Contractor": r.get("Contractor_SYN"),
            "Urgency": r.get("Urgency_SYN"),
            "Status": r.get("Status_SYN"),
            "CostIsSynthetic": "true" if cost is not None else None,
            "SourceRecordID": r.get("SourceRecordID"),
            "PipelineRunId": run_id,
        }
    )
write_rows(TABLE_FACT_MAINTENANCE, fact_maint, FACT_MAINT_SCHEMA)

FACT_Q_SCHEMA = StructType(
    [
        StructField("AssetQualityKey", IntegerType(), False),
        StructField("AssetKey", IntegerType(), True),
        StructField("AssetID", StringType(), True),
        StructField("QualityScore", DoubleType(), True),
        StructField("CompletenessScore", DoubleType(), True),
        StructField("ValidityScore", DoubleType(), True),
        StructField("MissingFields", StringType(), True),
        StructField("EvaluationDateKey", IntegerType(), True),
        StructField("PipelineRunId", StringType(), True),
    ]
)
fact_q = []
for i, (_, r) in enumerate(quality.iterrows(), start=1):
    aid = str(r.get("AssetID") or "")
    fact_q.append(
        {
            "AssetQualityKey": i,
            "AssetKey": asset_key_by_id.get(aid, UNKNOWN_KEY),
            "AssetID": aid or None,
            "QualityScore": parse_float(r.get("QualityScore")),
            "CompletenessScore": parse_float(r.get("CompletenessScore")),
            "ValidityScore": parse_float(r.get("ValidityScore")),
            "MissingFields": r.get("MissingFieldsJson"),
            "EvaluationDateKey": to_date_key(str(r.get("EvaluationDate") or "")[:10]),
            "PipelineRunId": run_id,
        }
    )
write_rows(TABLE_FACT_ASSET_QUALITY, fact_q, FACT_Q_SCHEMA)

# Reconciliation
RECON_SCHEMA = StructType(
    [
        StructField("ReconciliationKey", IntegerType(), False),
        StructField("PipelineRunId", StringType(), True),
        StructField("SourceSystem", StringType(), True),
        StructField("ProcessDateKey", IntegerType(), True),
        StructField("SourceCount", LongType(), True),
        StructField("IngestedCount", LongType(), True),
        StructField("AcceptedCount", LongType(), True),
        StructField("GoldCount", LongType(), True),
        StructField("RunStatus", StringType(), True),
        StructField("LastSuccessfulRefreshTimestamp", StringType(), True),
    ]
)


def _count(table_name: str) -> int:
    try:
        return int(spark.table(table_name).count())
    except Exception:  # noqa: BLE001
        return -1


recon = [
    {
        "ReconciliationKey": 1,
        "PipelineRunId": run_id,
        "SourceSystem": "SRC-TOR-BRG-001",
        "ProcessDateKey": int(date.today().strftime("%Y%m%d")),
        "SourceCount": _count(TABLE_BRONZE_TORONTO),
        "IngestedCount": _count(TABLE_BRONZE_TORONTO),
        "AcceptedCount": _count(TABLE_SILVER_ASSET),
        "GoldCount": max(0, _count(TABLE_DIM_ASSET) - 1),  # exclude Unknown
        "RunStatus": "Succeeded",
        "LastSuccessfulRefreshTimestamp": ts,
    },
    {
        "ReconciliationKey": 2,
        "PipelineRunId": run_id,
        "SourceSystem": "SRC-ON-BCI-001",
        "ProcessDateKey": int(date.today().strftime("%Y%m%d")),
        "SourceCount": _count(TABLE_BRONZE_ONTARIO),
        "IngestedCount": _count(TABLE_BRONZE_ONTARIO),
        "AcceptedCount": int((source_maps["MappingStatus"].isin(["Candidate", "Verified"])).sum()),
        "GoldCount": _count(TABLE_FACT_CONDITION_HISTORY),
        "RunStatus": "Succeeded",
        "LastSuccessfulRefreshTimestamp": ts,
    },
    {
        "ReconciliationKey": 3,
        "PipelineRunId": run_id,
        "SourceSystem": "SRC-IFC-SAMPLE-001",
        "ProcessDateKey": int(date.today().strftime("%Y%m%d")),
        "SourceCount": _count(TABLE_SILVER_BIM_COMPONENT),
        "IngestedCount": _count(TABLE_BRONZE_IFC_EXTRACT),
        "AcceptedCount": max(0, _count(TABLE_DIM_BIM_COMPONENT) - 1),
        "GoldCount": _count(TABLE_BRIDGE_ASSET_BIM_MAPPING),
        "RunStatus": "Succeeded",
        "LastSuccessfulRefreshTimestamp": ts,
    },
]
write_rows(TABLE_FACT_PIPELINE_RECONCILIATION, recon, RECON_SCHEMA)

# Drop obsolete risk table if present
try:
    spark.sql("DROP TABLE IF EXISTS FactAssetRiskScreen")
    print("Dropped FactAssetRiskScreen if it existed")
except Exception as exc:  # noqa: BLE001
    print("Risk table drop note:", exc)

assert all(r["AssetKey"] is not None for r in fact_insp)
print("Integrity: fact AssetKeys present (Unknown allowed)")
display(spark.table(TABLE_DIM_ASSET).filter("AssetKey > 0").limit(5))
display(spark.table(TABLE_DIM_CONDITION))
display(spark.table(TABLE_FACT_PIPELINE_RECONCILIATION))
print("DONE nb_gold_dimensional_model")
