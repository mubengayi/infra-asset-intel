# DAX measures — as built (MVP)

Numeric/date Gold columns are typed — avoid `VALUE()` unless a leftover text column appears.

Filter out Unknown dimension members where appropriate (`DimAsset[AssetKey] <> 0`).

## Inventory & condition

```dax
Total Assets =
CALCULATE (
    DISTINCTCOUNT ( DimAsset[AssetID] ),
    DimAsset[AssetKey] <> 0
)

Avg Current BCI =
AVERAGEX (
    FILTER ( DimAsset, DimAsset[AssetKey] <> 0 && NOT ISBLANK ( DimAsset[CurrentBCI] ) ),
    DimAsset[CurrentBCI]
)

Average BCI =
AVERAGE ( FactAssetConditionHistory[ConditionValue] )
-- Used on inspection history visuals (matched assets / BCI grain)
```

## Inspections

```dax
Overdue Inspections =
VAR CurrentYear = YEAR ( TODAY () )
RETURN
CALCULATE (
    DISTINCTCOUNT ( DimAsset[AssetID] ),
    FILTER (
        DimAsset,
        DimAsset[AssetKey] <> 0
            && NOT ISBLANK ( DimAsset[NextInspectionYear] )
            && DimAsset[NextInspectionYear] < CurrentYear
    )
)

Upcoming Inspections This Year =
VAR CurrentYear = YEAR ( TODAY () )
RETURN
CALCULATE (
    DISTINCTCOUNT ( DimAsset[AssetID] ),
    FILTER (
        DimAsset,
        DimAsset[AssetKey] <> 0
            && NOT ISBLANK ( DimAsset[NextInspectionYear] )
            && DimAsset[NextInspectionYear] = CurrentYear
    )
)

Ontario BCI History Rows =
COUNTROWS ( FactAssetConditionHistory )
```

## Maintenance

```dax
Maintenance Spend =
SUM ( FactMaintenance[Cost] )

Work Order Count =
COUNTROWS ( FactMaintenance )
-- Costs / work-order attributes are synthetic enrichment (*_SYN → Gold Cost, etc.)
```

## Quality / BIM / Ontario matching / ops

```dax
Avg Quality Score =
AVERAGE ( FactAssetQuality[QualityScore] )

Quality Log Count =
COUNTROWS ( DataQualityLog )

BIM Mapped Assets =
CALCULATE (
    DISTINCTCOUNT ( BridgeAssetBIMMapping[AssetID] ),
    BridgeAssetBIMMapping[MappingStatus] IN { "Candidate", "Verified" }
)

BIM Mapped % =
DIVIDE ( [BIM Mapped Assets], [Total Assets] )

Ontario Candidate Or Verified Matches =
CALCULATE (
    COUNTROWS ( BridgeAssetSourceMapping ),
    BridgeAssetSourceMapping[MappingStatus] IN { "Candidate", "Verified" }
)

Ontario Unmatched Toronto Assets =
CALCULATE (
    COUNTROWS ( BridgeAssetSourceMapping ),
    BridgeAssetSourceMapping[MappingStatus] = "Unmatched"
)

Last Refresh Date Time =
MAX ( FactPipelineReconciliation[LastSuccessfulRefreshTimestamp] )
```

## Notes

* `DimAsset[Condition]` = Toronto published text as-is.
* `DimAsset[ConditionCategory]` = Ontario BCI when matched, else normalised Toronto → Good/Fair/Poor/Unknown.
* Maintenance spend/contractor/work orders use synthetic attributes on real rehab rows — label visuals accordingly.
* No composite risk / priority score in MVP.
