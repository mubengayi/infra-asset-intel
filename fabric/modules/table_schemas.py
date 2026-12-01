"""Explicit Spark schemas for Silver/Gold typed tables."""

from __future__ import annotations

from pyspark.sql.types import (
    DateType,
    DoubleType,
    IntegerType,
    LongType,
    StringType,
    StructField,
    StructType,
)

SILVER_ASSET = StructType(
    [
        StructField("AssetID", StringType(), False),
        StructField("SourceAssetID", StringType(), True),
        StructField("AssetName", StringType(), True),
        StructField("AssetType", StringType(), True),
        StructField("AssetSubType", StringType(), True),
        StructField("Category", StringType(), True),
        StructField("Owner", StringType(), True),
        StructField("ConstructionYear", IntegerType(), True),
        StructField("Latitude", DoubleType(), True),
        StructField("Longitude", DoubleType(), True),
        StructField("GeometryWKT", StringType(), True),
        StructField("CoordinateReferenceSystem", StringType(), True),
        StructField("OriginalCRS", StringType(), True),
        StructField("Condition", StringType(), True),  # Toronto published CONDITION
        StructField("LastInspectionYear", IntegerType(), True),
        StructField("NextInspectionYear", IntegerType(), True),
        StructField("WardNo", StringType(), True),
        StructField("WardName", StringType(), True),
        StructField("SourceSystem", StringType(), True),
        StructField("PipelineRunId", StringType(), True),
        StructField("CreatedDate", StringType(), True),
        StructField("CoordsValid", StringType(), True),
        StructField("IsDuplicateSourceId", StringType(), True),
    ]
)

SILVER_ASSET_SOURCE_MAP = StructType(
    [
        StructField("AssetID", StringType(), False),
        StructField("SourceAssetID_Toronto", StringType(), True),
        StructField("SourceAssetID_Ontario", StringType(), True),
        StructField("SourceSystem_Toronto", StringType(), True),
        StructField("SourceSystem_Ontario", StringType(), True),
        StructField("MappingMethod", StringType(), True),
        StructField("MappingStatus", StringType(), True),
        StructField("MappingConfidence", DoubleType(), True),
        StructField("DistanceMetres", DoubleType(), True),
        StructField("NameSimilarity", DoubleType(), True),
        StructField("Notes", StringType(), True),
        StructField("OntarioCurrentBCI", DoubleType(), True),
        StructField("OntarioLastInspectionDate", DateType(), True),
        StructField("OntarioType1", StringType(), True),
        StructField("OntarioMaterial1", StringType(), True),
        StructField("OntarioCategory", StringType(), True),
        StructField("OntarioLastMajorRehab", StringType(), True),
        StructField("OntarioLastMinorRehab", StringType(), True),
        StructField("OntarioStructureName", StringType(), True),
        StructField("PipelineRunId", StringType(), True),
        StructField("CreatedDate", StringType(), True),
    ]
)

SILVER_INSPECTION = StructType(
    [
        StructField("InspectionID", StringType(), False),
        StructField("AssetID", StringType(), True),
        StructField("InspectionDate", DateType(), True),
        StructField("NextInspectionDate", DateType(), True),
        StructField("InspectionType", StringType(), True),
        StructField("Condition", StringType(), True),
        StructField("BCI", DoubleType(), True),
        StructField("InspectionStatus", StringType(), True),
        StructField("InspectionSource", StringType(), True),
        StructField("SourceRecordID", StringType(), True),
        StructField("MappingStatus", StringType(), True),
        StructField("PipelineRunId", StringType(), True),
    ]
)

SILVER_MAINTENANCE = StructType(
    [
        StructField("MaintenanceID", StringType(), False),
        StructField("AssetID", StringType(), True),
        StructField("BIMComponentID", StringType(), True),
        StructField("MaintenanceDate", DateType(), True),
        StructField("Activity", StringType(), True),
        StructField("MaintenanceRecordType", StringType(), True),
        StructField("SourceRecordID", StringType(), True),
        StructField("InspectionSource", StringType(), True),
        StructField("MappingStatus", StringType(), True),
        StructField("PipelineRunId", StringType(), True),
        # Synthetic enrichment columns (null when not generated)
        StructField("WorkOrderID_SYN", StringType(), True),
        StructField("Cost_SYN", DoubleType(), True),
        StructField("Contractor_SYN", StringType(), True),
        StructField("Urgency_SYN", StringType(), True),
        StructField("Status_SYN", StringType(), True),
    ]
)

SILVER_BIM_COMPONENT = StructType(
    [
        StructField("BIMComponentID", StringType(), False),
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
        StructField("SourceSystem", StringType(), True),
        StructField("PipelineRunId", StringType(), True),
        StructField("CreatedDate", StringType(), True),
    ]
)

SILVER_BIM_MAPPING = StructType(
    [
        StructField("AssetID", StringType(), True),
        StructField("SourceAssetID", StringType(), True),
        StructField("BIMComponentID", StringType(), True),
        StructField("GlobalId", StringType(), True),
        StructField("ComponentCategory", StringType(), True),
        StructField("MappingMethod", StringType(), True),
        StructField("MappingStatus", StringType(), True),
        StructField("MappingConfidence", DoubleType(), True),
        StructField("MappingSource", StringType(), True),
        StructField("OntarioType1", StringType(), True),
        StructField("OntarioMaterial1", StringType(), True),
        StructField("IsCurrent", StringType(), True),
        StructField("CreatedDate", StringType(), True),
        StructField("PipelineRunId", StringType(), True),
        StructField("Notes", StringType(), True),
    ]
)

DIM_CONDITION = StructType(
    [
        StructField("ConditionKey", IntegerType(), False),
        StructField("ConditionValue", StringType(), False),
        StructField("ConditionDescription", StringType(), True),
        StructField("MinimumValue", DoubleType(), True),
        StructField("MaximumValue", DoubleType(), True),
        StructField("SourceMethodology", StringType(), True),
    ]
)

DIM_ASSET = StructType(
    [
        StructField("AssetKey", IntegerType(), False),
        StructField("AssetID", StringType(), True),
        StructField("SourceAssetID", StringType(), True),
        StructField("AssetName", StringType(), True),
        StructField("AssetType", StringType(), True),
        StructField("AssetTypeKey", IntegerType(), True),
        StructField("AssetSubType", StringType(), True),
        StructField("Owner", StringType(), True),
        StructField("ConstructionYear", IntegerType(), True),
        StructField("Latitude", DoubleType(), True),
        StructField("Longitude", DoubleType(), True),
        StructField("GeometryWKT", StringType(), True),
        StructField("CoordinateReferenceSystem", StringType(), True),
        StructField("LocationKey", IntegerType(), True),
        StructField("Condition", StringType(), True),  # Toronto published
        StructField("ConditionCategory", StringType(), True),  # BCI-derived
        StructField("ConditionKey", IntegerType(), True),
        StructField("CurrentBCI", DoubleType(), True),
        StructField("LastInspectionDate", DateType(), True),
        StructField("LastInspectionYear", IntegerType(), True),
        StructField("NextInspectionYear", IntegerType(), True),
        StructField("AssetStatus", StringType(), True),
        StructField("SourceSystemKey", IntegerType(), True),
        StructField("CreatedDate", StringType(), True),
        StructField("ModifiedDate", StringType(), True),
    ]
)
