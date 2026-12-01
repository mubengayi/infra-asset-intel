# %% [markdown]
# nb_extract_ifc_metadata
# Extract IFC components; map to assets via Ontario TYPE_1/MATERIAL_1 heuristics (Candidate).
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

from ifc_category_map import map_ontario_to_component_category  # noqa: E402
from ingestion_meta import resolve_pipeline_run_id, spark_safe_row, utc_now_iso  # noqa: E402
from paths import (  # noqa: E402
    BRONZE_IFC,
    TABLE_BRONZE_IFC_EXTRACT,
    TABLE_SILVER_ASSET,
    TABLE_SILVER_ASSET_SOURCE_MAP,
    TABLE_SILVER_BIM_COMPONENT,
    TABLE_SILVER_BIM_MAPPING,
)
from spark_typed import write_typed_table  # noqa: E402
from table_schemas import SILVER_BIM_COMPONENT, SILVER_BIM_MAPPING  # noqa: E402

try:
    pipeline_run_id  # type: ignore[name-defined]
except NameError:
    pipeline_run_id = ""

run_id = resolve_pipeline_run_id(pipeline_run_id)
ts = utc_now_iso()
print("PipelineRunId:", run_id)

# %%
root = Path(BRONZE_IFC)
ifc_files = sorted([p for p in root.rglob("*") if p.suffix.lower() == ".ifc"])
if not ifc_files:
    raise RuntimeError(f"No .ifc file under {BRONZE_IFC}. Extract sample and re-run.")

ifc_path = ifc_files[0]
print("Opening:", ifc_path)

import ifcopenshell
import ifcopenshell.util.element

model = ifcopenshell.open(str(ifc_path))
schema_version = str(model.schema)
products = model.by_type("IfcProduct")
print("Schema:", schema_version, "IfcProduct:", len(products))

extract_rows = []
component_rows = []

for el in products:
    global_id = str(getattr(el, "GlobalId", "") or "")
    ifc_type = el.is_a()
    name = str(getattr(el, "Name", "") or "")
    desc = str(getattr(el, "Description", "") or "")
    object_type = str(getattr(el, "ObjectType", "") or "")

    psets = {}
    try:
        psets = ifcopenshell.util.element.get_psets(el) or {}
    except Exception:  # noqa: BLE001
        psets = {}

    material_name = ""
    try:
        mats = ifcopenshell.util.element.get_materials(el)
        if mats:
            material_name = str(getattr(mats[0], "Name", "") or mats[0])
    except Exception:  # noqa: BLE001
        material_name = ""

    if not psets:
        extract_rows.append(
            spark_safe_row(
                {
                    "GlobalId": global_id,
                    "IfcType": ifc_type,
                    "Name": name,
                    "Description": desc,
                    "ObjectType": object_type,
                    "PropertySetName": "",
                    "PropertyName": "",
                    "PropertyValue": "",
                    "MaterialName": material_name,
                    "SourceIFCFile": str(ifc_path),
                    "IFCSchemaVersion": schema_version,
                    "PipelineRunId": run_id,
                }
            )
        )
    else:
        for pset_name, props in psets.items():
            if not isinstance(props, dict):
                continue
            for prop_name, prop_val in props.items():
                if prop_name == "id":
                    continue
                extract_rows.append(
                    spark_safe_row(
                        {
                            "GlobalId": global_id,
                            "IfcType": ifc_type,
                            "Name": name,
                            "Description": desc,
                            "ObjectType": object_type,
                            "PropertySetName": str(pset_name),
                            "PropertyName": str(prop_name),
                            "PropertyValue": str(prop_val),
                            "MaterialName": material_name,
                            "SourceIFCFile": str(ifc_path),
                            "IFCSchemaVersion": schema_version,
                            "PipelineRunId": run_id,
                        }
                    )
                )

    blob = f"{ifc_type} {name} {object_type} {material_name}".lower()
    if "deck" in blob or "slab" in blob:
        category = "DECK"
    elif "pier" in blob or "column" in blob:
        category = "PIER"
    elif "abut" in blob:
        category = "ABUT"
    elif "bearing" in blob:
        category = "BEAR"
    elif "beam" in blob or "girder" in blob:
        category = "GIRD"
    elif "foundation" in blob or "footing" in blob:
        category = "FNDN"
    else:
        category = "OTHER"

    if global_id:
        component_rows.append(
            {
                "BIMComponentID": global_id,
                "GlobalId": global_id,
                "IfcType": ifc_type,
                "ComponentName": name or None,
                "ComponentCategory": category,
                "ComponentDescription": desc or None,
                "ObjectType": object_type or None,
                "MaterialName": material_name or None,
                "IFCSchemaVersion": schema_version,
                "SourceIFCFile": str(ifc_path),
                "PropertySetReference": json.dumps(list(psets.keys())),
                "SourceSystem": "SRC-IFC-SAMPLE-001",
                "PipelineRunId": run_id,
                "CreatedDate": ts,
            }
        )

dedup = {r["GlobalId"]: r for r in component_rows}
component_rows = list(dedup.values())
print("Extract rows:", len(extract_rows), "components:", len(component_rows))

spark.createDataFrame(extract_rows).write.format("delta").mode("overwrite").option(
    "overwriteSchema", "true"
).saveAsTable(TABLE_BRONZE_IFC_EXTRACT)
write_typed_table(spark, component_rows, SILVER_BIM_COMPONENT, TABLE_SILVER_BIM_COMPONENT)

# %%
# Candidate BIM maps from Ontario type/material → component category
assets = spark.table(TABLE_SILVER_ASSET).toPandas()
source_maps = spark.table(TABLE_SILVER_ASSET_SOURCE_MAP).toPandas()
comps_by_cat: dict[str, list[dict]] = {}
for c in component_rows:
    comps_by_cat.setdefault(c["ComponentCategory"], []).append(c)

map_rows = []
linked = source_maps[source_maps["MappingStatus"].isin(["Candidate", "Verified"])]
for _, m in linked.iterrows():
    cat = map_ontario_to_component_category(
        m.get("OntarioType1"), m.get("OntarioMaterial1"), m.get("OntarioCategory")
    )
    pool = comps_by_cat.get(cat) or comps_by_cat.get("OTHER") or component_rows
    if not pool:
        continue
    # Deterministic pick: hash asset id into pool
    idx = abs(hash(str(m["AssetID"]))) % len(pool)
    comp = pool[idx]
    arow = assets[assets["AssetID"] == m["AssetID"]]
    source_asset = arow.iloc[0]["SourceAssetID"] if len(arow) else None
    map_rows.append(
        {
            "AssetID": m["AssetID"],
            "SourceAssetID": source_asset,
            "BIMComponentID": comp["BIMComponentID"],
            "GlobalId": comp["GlobalId"],
            "ComponentCategory": comp["ComponentCategory"],
            "MappingMethod": "OntarioTypeMaterialHeuristic",
            "MappingStatus": "Candidate",
            "MappingConfidence": 0.45,
            "MappingSource": "Day2IfcNotebook",
            "OntarioType1": m.get("OntarioType1"),
            "OntarioMaterial1": m.get("OntarioMaterial1"),
            "IsCurrent": "true",
            "CreatedDate": ts,
            "PipelineRunId": run_id,
            "Notes": (
                "Demonstrative typology link using Ontario TYPE/MATERIAL → IFC category; "
                "not an as-built Toronto GlobalId mapping"
            ),
        }
    )

print("BIM Candidate mappings:", len(map_rows))
write_typed_table(spark, map_rows, SILVER_BIM_MAPPING, TABLE_SILVER_BIM_MAPPING)
display(spark.table(TABLE_SILVER_BIM_MAPPING).limit(10))
print("DONE nb_extract_ifc_metadata")
