# Day 3 — Gold dimensional model runbook (Fabric)

Prerequisites: Day 2 Silver tables populated successfully.

## 1. Sync modules + config

Upload/overwrite **all** of `fabric/modules/*.py` to `Files/modules/` (includes typed schemas, matching, condition helpers; **no** `risk_screening.py` — removed).

Also sync `Files/config/` from repo `config/` (`toronto_ontario_matching.yaml`, `data_quality_rules.yaml`, IFC maps).

## 2. Create notebook

Create Fabric notebook **`nb_gold_dimensional_model`** from:

[`fabric/notebooks/nb_gold_dimensional_model.py`](../fabric/notebooks/nb_gold_dimensional_model.py)

Attach Lakehouse + Environment `env-infra-geo-bim`. Optional parameter: `pipeline_run_id`.

## 3. Run

Execute the notebook once. It builds:

### If you see `CANNOT_MERGE_TYPE` LongType vs DoubleType

Cause: `spark.createDataFrame` inferred mixed int/float in one column.

Fix: Re-upload modules + re-paste `nb_gold_dimensional_model.py` (typed schemas / stringified rows), then re-run.

**Dimensions:** `DimDate`, `DimLocation`, `DimAssetType`, `DimCondition`, `DimAsset`, `DimBIMComponent`  
**Maps:** `BridgeAssetSourceMapping`, `BridgeAssetBIMMapping`  
**Facts:** `FactInspection`, `FactAssetConditionHistory`, `FactMaintenance`, `FactAssetQuality`, `FactPipelineReconciliation`  
**Ops:** `DataQualityLog`, `DataQuarantine` (promoted / already Silver)

`FactAssetRiskScreen` is **dropped** if present — risk screening removed entirely.

### Important semantics

* `DimAsset[Condition]` = Toronto published CONDITION as-is (may be verbose or blank).
* `DimAsset[ConditionCategory]` = standard Good/Fair/Poor/**Unknown**: Ontario BCI when matched, else normalised Toronto Condition (e.g. `GOOD - Rehabilitated` → `Good`).
* `DimCondition` is BCI bands + Unknown member (`ConditionKey = 0`); no `ConditionSystem` column.
* Every dimension has an **Unknown** member; facts map missing keys to it.
* Ontario `Verified` links are manual-only (config overrides). Automatic matches stay `Candidate`.
* `Owner` on DimAsset comes from Toronto `CON_AGENCY`. **ManagingOrganisation** is not modelled.
* Maintenance `Cost` comes from `Cost_SYN` enrichment of real rehab rows; `CostIsSynthetic` flags those attributes.
* BIM mappings remain Candidate/demo unless manually Verified.
* Integrity assertions fail the notebook if inspection/maintenance facts orphan from `DimAsset`.

## 4. Extend pipeline

Append after Day 2:

```text
… nb_data_quality
  → nb_gold_dimensional_model
```

Parameter: `pipeline_run_id = @pipeline().RunId`

## 5. Exit checklist

- [ ] All Dim/Fact tables listed above exist and are queryable
- [ ] `FactPipelineReconciliation` has rows with `LastSuccessfulRefreshTimestamp`
- [ ] `FactAssetRiskScreen` does **not** exist (or was dropped)
- [ ] Notebook integrity assertions printed “passed”
- [ ] At least one BIM mapping row exists for demo (`BridgeAssetBIMMapping`)
- [ ] Unmatched Toronto assets have `ConditionCategory = Unknown`

## 6. Next

Day 4 — Power BI three-page report on Gold (DirectLake preferred) per [`day4_powerbi_runbook.md`](day4_powerbi_runbook.md).
