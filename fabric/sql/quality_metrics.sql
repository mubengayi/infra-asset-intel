-- Example Gold quality / ops queries for validation

-- Average asset information quality score
-- SELECT AVG(CAST(QualityScore AS DOUBLE)) AS avg_quality FROM FactAssetQuality;

-- Condition category distribution (BCI-derived; Unknown = no Ontario match)
-- SELECT ConditionCategory, COUNT(*) AS assets
-- FROM DimAsset
-- WHERE AssetKey <> 0
-- GROUP BY ConditionCategory;

-- Ontario match status
-- SELECT MappingStatus, COUNT(*) AS rows FROM BridgeAssetSourceMapping GROUP BY MappingStatus;

-- Last successful refresh
-- SELECT SourceSystem, LastSuccessfulRefreshTimestamp, SourceCount, GoldCount
-- FROM FactPipelineReconciliation
-- ORDER BY ReconciliationKey;

SELECT 'Uncomment example queries as needed in a Fabric SQL / notebook cell' AS note;
