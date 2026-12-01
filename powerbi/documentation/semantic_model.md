# Semantic model — Gold (Fabric / Power BI)

## Connectivity (as built — ADR-009)

| Copy | Mode |
| ----- | ----- |
| Internal workspace report | **Direct Lake on SQL** |
| Public published report | **Import** (required for public share) |

Public URL / iframe: see repository [`README.md`](../../README.md).

## Tables to include

| Role | Tables |
| ----- | ----- |
| Dimensions | `DimAsset`, `DimDate`, `DimLocation`, `DimAssetType`, `DimCondition`, `DimBIMComponent` |
| Maps | `BridgeAssetSourceMapping`, `BridgeAssetBIMMapping` |
| Facts | `FactInspection`, `FactMaintenance`, `FactAssetQuality`, `FactAssetConditionHistory`, `FactPipelineReconciliation` |
| Ops (optional on report) | `DataQualityLog`, `DataQuarantine` |

`FactAssetRiskScreen` has been removed — do not include it.

---

## Relationship diagram (logical)

```text
DimLocation ←── DimAsset ←──┬── FactInspection ──────────→ DimDate (InspectionDateKey)
DimAssetType ←─┘            ├── FactMaintenance ─────────→ DimDate (MaintenanceDateKey)
DimCondition ←─┘            ├── FactAssetQuality ────────→ DimDate (EvaluationDateKey)
                            ├── FactAssetConditionHistory → DimDate (InspectionDateKey)
                            └── BridgeAssetBIMMapping ───→ DimBIMComponent

DimCondition ←── FactInspection
DimCondition ←── FactAssetConditionHistory
DimBIMComponent ←── FactMaintenance   (optional; many rows use Unknown key 0)

BridgeAssetSourceMapping → DimAsset   (Ontario link status / enrichment lineage)
FactPipelineReconciliation            (standalone ops fact — no required dim joins)
DataQualityLog / DataQuarantine       (standalone or soft-link on AssetID text)
```

---

## Relationships to create in the model

### Core fact → asset (always create)

| # | From (many) | To (one) | From column | To column | Cardinality | Cross-filter | Active |
| -: | ----- | ----- | ----- | ----- | ----- | ----- | ----- |
| 1 | `FactInspection` | `DimAsset` | `AssetKey` | `AssetKey` | Many:1 | Single (dim → fact) | Yes |
| 2 | `FactMaintenance` | `DimAsset` | `AssetKey` | `AssetKey` | Many:1 | Single | Yes |
| 3 | `FactAssetQuality` | `DimAsset` | `AssetKey` | `AssetKey` | Many:1 | Single | Yes |
| 4 | `FactAssetConditionHistory` | `DimAsset` | `AssetKey` | `AssetKey` | Many:1 | Single | Yes |

**Notes**

* `AssetKey = 0` is the **Unknown** asset member. Prefer filtering `DimAsset[AssetKey] <> 0` on portfolio visuals.
* Do **not** also relate facts to `DimAsset[AssetID]` — use the surrogate key only.

### Asset snowflake (create)

| # | From (many) | To (one) | From column | To column | Cardinality | Cross-filter | Active |
| -: | ----- | ----- | ----- | ----- | ----- | ----- | ----- |
| 5 | `DimAsset` | `DimLocation` | `LocationKey` | `LocationKey` | Many:1 | Single | Yes |
| 6 | `DimAsset` | `DimAssetType` | `AssetTypeKey` | `AssetTypeKey` | Many:1 | Single | Yes |
| 7 | `DimAsset` | `DimCondition` | `ConditionKey` | `ConditionKey` | Many:1 | Single | Yes |

**Notes**

* Filtering `DimLocation[District]` / ward, `DimAssetType`, or `DimCondition` flows through `DimAsset` into all related facts (typical star/snowflake behaviour).
* `DimAsset[ConditionCategory]` is also on the asset row (Good/Fair/Poor/Unknown). You can slice by that column **without** needing `DimCondition` for most portfolio visuals. Keep the `DimCondition` relationship for fact-level condition keys and band descriptions.

### Fact → condition (create)

| # | From (many) | To (one) | From column | To column | Cardinality | Cross-filter | Active |
| -: | ----- | ----- | ----- | ----- | ----- | ----- | ----- |
| 8 | `FactInspection` | `DimCondition` | `ConditionKey` | `ConditionKey` | Many:1 | Single | Yes |
| 9 | `FactAssetConditionHistory` | `DimCondition` | `ConditionKey` | `ConditionKey` | Many:1 | Single | Yes |

**Ambiguity warning:** both `DimAsset` and `FactInspection` relate to `DimCondition`. In Power BI this is valid if filter paths are clear, but slicers on `DimCondition` can filter assets *and* inspections. For a single “condition” slicer on overview pages, prefer **`DimAsset[ConditionCategory]`** to avoid dual-path confusion. Use `DimCondition` when analysing inspection/BCI fact grains.

### Fact → date (role-playing)

`DimDate` is shared. Create **one active** date relationship per fact; mark extras inactive if you add them.

| # | From (many) | To (one) | From column | To column | Role | Active |
| -: | ----- | ----- | ----- | ----- | ----- | ----- |
| 10 | `FactInspection` | `DimDate` | `InspectionDateKey` | `DateKey` | Inspection date | **Yes** |
| 11 | `FactInspection` | `DimDate` | `NextInspectionDateKey` | `DateKey` | Next inspection | **No** (inactive) |
| 12 | `FactMaintenance` | `DimDate` | `MaintenanceDateKey` | `DateKey` | Maintenance date | **Yes** |
| 13 | `FactAssetConditionHistory` | `DimDate` | `InspectionDateKey` | `DateKey` | BCI history date | **Yes** |
| 14 | `FactAssetQuality` | `DimDate` | `EvaluationDateKey` | `DateKey` | Quality eval date | **Yes** |
| 15 | `FactPipelineReconciliation` | `DimDate` | `ProcessDateKey` | `DateKey` | Pipeline process date | Optional |

**Notes**

* `DateKey` format is `YYYYMMDD` integer (e.g. `20201115`). Unknown / missing → `0`.
* Only **one active** relationship can exist between the same two tables. That is why `NextInspectionDateKey` must be inactive (or use a second date table / `USERELATIONSHIP` in measures).
* If Power BI complains about multiple active paths between facts and `DimDate` via different facts, that is normal — facts do not relate to each other; each fact↔date pair is separate.

### BIM mapping bridge

| # | From (many) | To (one) | From column | To column | Cardinality | Cross-filter | Active |
| -: | ----- | ----- | ----- | ----- | ----- | ----- | ----- |
| 16 | `BridgeAssetBIMMapping` | `DimAsset` | `AssetKey` | `AssetKey` | Many:1 | Single | Yes |
| 17 | `BridgeAssetBIMMapping` | `DimBIMComponent` | `BIMComponentKey` | `BIMComponentKey` | Many:1 | Single | Yes |
| 18 | `FactMaintenance` | `DimBIMComponent` | `BIMComponentKey` | `BIMComponentKey` | Many:1 | Single | Optional |

**Notes**

* Page 3 BIM traceability: start from `BridgeAssetBIMMapping` (or DimAsset → mapping → component).
* Many maintenance rows use `BIMComponentKey = 0` (Unknown) — relating maintenance→BIM is optional and often noisy; create only if you need component-level spend demos.

### Ontario source mapping

| # | From (many) | To (one) | From column | To column | Cardinality | Cross-filter | Active |
| -: | ----- | ----- | ----- | ----- | ----- | ----- | ----- |
| 19 | `BridgeAssetSourceMapping` | `DimAsset` | `AssetKey` | `AssetKey` | Many:1 | Single | Yes |

**Notes**

* Toronto-complete: ~one row per Toronto asset (`MappingStatus` = Candidate / Verified / Unmatched).
* Use for match-rate visuals and Ontario enrichment lineage (`OntarioCurrentBCI`, `MappingMethod`, etc.).
* Prefer relating on `AssetKey`, not `AssetID`, for consistency with facts.

### Ops tables (usually unconnected)

| Table | Recommendation |
| ----- | ----- |
| `FactPipelineReconciliation` | Relate to `DimDate` on `ProcessDateKey` if you want a date slicer; otherwise leave standalone and use cards/tables. |
| `DataQualityLog` | Optional Many:1 to `DimAsset` on `AssetID` (text) — only if keys align; otherwise keep disconnected. |
| `DataQuarantine` | Same as quality log — often disconnected. |

---

## How to set each relationship in Power BI / Fabric

1. Model view → drag **many-side key** onto **one-side key** (or Manage relationships → New).
2. Cardinality: **Many to one** (`*` → `1`).
3. Cross-filter direction: **Single** (dimension filters fact). Avoid Both unless you have a specific many-to-many pattern.
4. Make sure **“Assume referential integrity”** is only enabled if every many-side key exists on the one side (Gold writes Unknown key `0` for missing keys — RI is usually safe for fact→dim if Unknown is present).
5. For inactive date roles: create the relationship, then uncheck **Active**, and activate in DAX with `USERELATIONSHIP` when needed.

Example inactive next-inspection measure:

```dax
Inspections By Next Date =
CALCULATE (
    [Inspection Rows],
    USERELATIONSHIP ( FactInspection[NextInspectionDateKey], DimDate[DateKey] )
)
```

---

## Keys cheat sheet

| Table | Primary key | Common foreign keys |
| ----- | ----- | ----- |
| `DimAsset` | `AssetKey` | `LocationKey`, `AssetTypeKey`, `ConditionKey` |
| `DimDate` | `DateKey` | — |
| `DimLocation` | `LocationKey` | — |
| `DimAssetType` | `AssetTypeKey` | — |
| `DimCondition` | `ConditionKey` | — |
| `DimBIMComponent` | `BIMComponentKey` | — |
| `FactInspection` | `InspectionKey` | `AssetKey`, `InspectionDateKey`, `NextInspectionDateKey`, `ConditionKey` |
| `FactMaintenance` | `MaintenanceKey` | `AssetKey`, `MaintenanceDateKey`, `BIMComponentKey` |
| `FactAssetQuality` | `AssetQualityKey` | `AssetKey`, `EvaluationDateKey` |
| `FactAssetConditionHistory` | `ConditionHistoryKey` | `AssetKey`, `InspectionDateKey`, `ConditionKey` |
| `BridgeAssetSourceMapping` | (composite / row) | `AssetKey` |
| `BridgeAssetBIMMapping` | (composite / row) | `AssetKey`, `BIMComponentKey` |

Unknown convention: all dimension surrogate keys use **`0`** for Unknown.

---

## Suggested hide-from-report fields

Hide surrogate keys from end users (keep visible for modeling):  
`AssetKey`, `LocationKey`, `AssetTypeKey`, `ConditionKey`, `BIMComponentKey`, `DateKey`, `*DateKey` on facts, `InspectionKey`, `MaintenanceKey`, etc.

Keep visible: `AssetID`, `AssetName`, `Condition`, `ConditionCategory`, `MappingStatus`, `Cost`, `CostIsSynthetic`, geo fields for maps.

---

## Typed columns (no VALUE() needed)

* `DimAsset`: ConstructionYear (int), Latitude/Longitude (float), CurrentBCI (float), LastInspectionDate (date), inspection years (int)
* `FactMaintenance[Cost]` (float)
* `FactAssetQuality[QualityScore]` (float)
* `FactInspection[BCI]` (float); dates via DateKey → `DimDate[Date]`

## Report filters (as built)

* Exclude Unknown assets for portfolio KPIs: `DimAsset[AssetKey] <> 0`
* Page 1 slicers: Asset Type, Ward (`DimLocation[District]`), Condition Category
* Maintenance visuals: filter years 2011–2020; disclose synthetic costs/work orders
* BIM table: Candidate typology links only — not as-built Toronto GlobalIds

## As-built report surface

Four pages — see [`report_pages.md`](report_pages.md). Measures — see [`../measures/dax_measures.md`](../measures/dax_measures.md).
