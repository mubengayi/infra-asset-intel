"""Lakehouse path constants for the Infrastructure Asset Intelligence MVP."""

from __future__ import annotations

FILES_ROOT = "/lakehouse/default/Files"

BRONZE_TORONTO = f"{FILES_ROOT}/bronze/toronto"
BRONZE_ONTARIO = f"{FILES_ROOT}/bronze/ontario"
BRONZE_IFC = f"{FILES_ROOT}/bronze/ifc"
BRONZE_SYNTHETIC = f"{FILES_ROOT}/bronze/synthetic"
CONFIG_DIR = f"{FILES_ROOT}/config"
MODULES_DIR = f"{FILES_ROOT}/modules"

TORONTO_LAYER_URL = (
    "https://gis.toronto.ca/arcgis/rest/services/cot_geospatial24/FeatureServer/3"
)
ONTARIO_CSV_URL = (
    "https://data.ontario.ca/dataset/37a472f6-b7ea-4a41-9d4b-64a0c8e5025a/"
    "resource/703cdf01-ff09-4b86-b017-6e8d87b11fd2/download/"
    "bridge_condition_open_data_2020_en.csv"
)

TABLE_BRONZE_TORONTO = "bronze_toronto_bridge_structure"
TABLE_BRONZE_ONTARIO = "bronze_ontario_bridge_conditions"
TABLE_BRONZE_INGESTION_LOG = "bronze_ingestion_log"
TABLE_BRONZE_PROFILE = "bronze_source_profile"
TABLE_BRONZE_IFC_EXTRACT = "bronze_ifc_extract"

TABLE_SILVER_ASSET = "silver_asset"
TABLE_SILVER_INSPECTION = "silver_inspection"
TABLE_SILVER_MAINTENANCE = "silver_maintenance"
TABLE_SILVER_BIM_COMPONENT = "silver_bim_component"
TABLE_SILVER_ASSET_SOURCE_MAP = "silver_asset_source_map"
TABLE_SILVER_BIM_MAPPING = "silver_bridge_asset_bim_mapping"
TABLE_DATA_QUALITY_LOG = "DataQualityLog"
TABLE_DATA_QUARANTINE = "DataQuarantine"
TABLE_ASSET_QUALITY_SCORE = "silver_asset_quality_score"

TABLE_DIM_DATE = "DimDate"
TABLE_DIM_LOCATION = "DimLocation"
TABLE_DIM_ASSET_TYPE = "DimAssetType"
TABLE_DIM_CONDITION = "DimCondition"
TABLE_DIM_ASSET = "DimAsset"
TABLE_DIM_BIM_COMPONENT = "DimBIMComponent"
TABLE_BRIDGE_ASSET_SOURCE_MAPPING = "BridgeAssetSourceMapping"
TABLE_BRIDGE_ASSET_BIM_MAPPING = "BridgeAssetBIMMapping"
TABLE_FACT_INSPECTION = "FactInspection"
TABLE_FACT_CONDITION_HISTORY = "FactAssetConditionHistory"
TABLE_FACT_MAINTENANCE = "FactMaintenance"
TABLE_FACT_ASSET_QUALITY = "FactAssetQuality"
TABLE_FACT_PIPELINE_RECONCILIATION = "FactPipelineReconciliation"

# Unknown dimension member key convention
UNKNOWN_KEY = 0
