-- Gold fact reference (created by nb_gold_dimensional_model in MVP).

-- FactInspection(InspectionKey, AssetKey, AssetID, InspectionDateKey, NextInspectionDateKey, InspectionType, ConditionRating, BCI, Condition, ConditionKey, SourceRecordID, ...)
-- FactAssetConditionHistory(ConditionHistoryKey, AssetKey, InspectionDateKey, ConditionValue, Condition, ConditionKey, SourceRecordID, ...)
-- FactMaintenance(MaintenanceKey, AssetKey, BIMComponentKey, MaintenanceDateKey, Activity, Cost, CostIsSynthetic, MaintenanceRecordType, ...)
-- FactAssetQuality(AssetQualityKey, AssetKey, QualityScore, CompletenessScore, ValidityScore, ...)
-- FactPipelineReconciliation(ReconciliationKey, PipelineRunId, SourceSystem, SourceCount, IngestedCount, AcceptedCount, GoldCount, LastSuccessfulRefreshTimestamp, ...)
--
-- REMOVED: FactAssetRiskScreen (no composite priority / risk screening).

SELECT 'See nb_gold_dimensional_model for Delta table creation' AS note;
