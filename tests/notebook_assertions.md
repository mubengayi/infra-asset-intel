# Notebook assertion checklist

Run these checks as assertion cells inside Fabric notebooks (or as post-run validation notebook).  
Mark results during Day 2–4 builds.

## Bronze

- [ ] Toronto Bronze row count > 0 and equals source extract count (± documented filter)
- [ ] Ontario Bronze row count > 0
- [ ] Source field names preserved (spot-check `STR_ID`, `ID (SITE N°)`)
- [ ] `PipelineRunId` / ingestion timestamp populated

## Silver

- [ ] `silver_asset.SourceAssetID` unique (duplicates quarantined or flagged)
- [ ] Enterprise `AssetID` non-null and matches naming pattern `ON-TOR-...`
- [ ] Lat/lon within configured Ontario envelope for accepted rows
- [ ] Ontario matches only via mapping table; no silent ID equality join
- [ ] Mapping is Toronto-complete (one row per Toronto asset); statuses Candidate / Unmatched / Verified
- [ ] Automatic rules never emit `Verified` (manual overrides only)
- [ ] `Cost_SYN` / contractor fields only from synthetic enrichment of real rehab (or labelled generators)
- [ ] BIM components have `GlobalId` for accepted extract rows
- [ ] `DataQuarantine` table always exists (may be 0 rows)

## Gold

- [ ] DimAsset count (excl. Unknown member) reconciles to accepted Silver assets
- [ ] FactInspection / FactMaintenance keys resolve to DimAsset (incl. Unknown key 0 when needed)
- [ ] `DimAsset[Condition]` = Toronto published; `ConditionCategory` = BCI bands or Unknown
- [ ] Unmatched assets have `ConditionCategory = Unknown`
- [ ] No Verified BIM mapping without valid component + asset keys
- [ ] `FactPipelineReconciliation` row written for successful run
- [ ] `FactAssetRiskScreen` does not exist
- [ ] No `ManagingOrganisation` column on DimAsset

## Power BI

- [ ] Total Assets matches Gold DimAsset count excl. Unknown (`nb_gold_kpi_validation`)
- [ ] Overdue / spend cards match validation notebook
- [ ] CostIsSynthetic slicer changes maintenance totals as expected
- [ ] Last refresh KPI populated from reconciliation fact
- [ ] Map renders using DimAsset lat/lon; colour by ConditionCategory
- [ ] Page 2 has no composite risk/priority score
- [ ] Page 3 shows BIM demo disclaimer + Asset→GlobalId table
