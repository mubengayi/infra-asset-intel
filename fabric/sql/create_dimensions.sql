-- Gold dimension reference (created by nb_gold_dimensional_model in MVP).
-- Kept for documentation / optional Spark SQL rebuilds.
-- Each dimension includes Unknown member with *Key = 0.

-- DimDate(DateKey INT, Date DATE, Day INT, Month INT, MonthName STRING, Quarter INT, Year INT, ...)
-- DimLocation(LocationKey INT, Country, Province, Municipality, Region, District, ...)
-- DimAssetType(AssetTypeKey INT, AssetType, AssetTypeDescription)
-- DimCondition(ConditionKey INT, ConditionValue, ConditionDescription, MinimumValue, MaximumValue, SourceMethodology)
--   BCI bands: Unknown(0), Good(1) 70-100, Fair(2) 60-69, Poor(3) 0-59 — no ConditionSystem column
-- DimAsset(AssetKey INT, AssetID, SourceAssetID, AssetName, AssetType, Owner from CON_AGENCY,
--          Condition [= Toronto published], ConditionCategory [= BCI-derived or Unknown],
--          CurrentBCI, ConstructionYear, Latitude, Longitude, GeometryWKT, LocationKey, ...)
--   No ManagingOrganisation column.
-- DimBIMComponent(BIMComponentKey INT, GlobalId, IfcType, ComponentName, ComponentCategory, ...)

SELECT 'See nb_gold_dimensional_model for Delta table creation' AS note;
