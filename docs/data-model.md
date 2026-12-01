# Enterprise data model (Gold)

```mermaid
erDiagram
  DimAsset ||--o{ FactInspection : has
  DimAsset ||--o{ FactMaintenance : has
  DimAsset ||--o{ FactAssetQuality : has
  DimAsset ||--o{ FactAssetConditionHistory : has
  DimAsset ||--o{ BridgeAssetBIMMapping : maps
  DimAsset ||--o{ BridgeAssetSourceMapping : maps
  DimBIMComponent ||--o{ BridgeAssetBIMMapping : maps
  DimDate ||--o{ FactInspection : on
  DimDate ||--o{ FactMaintenance : on
  DimLocation ||--o{ DimAsset : locates
  DimAssetType ||--o{ DimAsset : types
  DimCondition ||--o{ FactInspection : classifies
  DimCondition ||--o{ DimAsset : classifies
```

## Condition fields (do not conflate)

| Field / grain | Source | Values |
| ----- | ----- | ----- |
| `DimAsset[Condition]` | Toronto published `CONDITION` | As published (may be verbose, e.g. `GOOD - Rehabilitated`) |
| `DimAsset[ConditionCategory]` | Ontario BCI if matched; else normalised Toronto Condition | Standard **Good / Fair / Poor / Unknown** only |
| `DimCondition` | BCI band lookup + Unknown member | `ConditionKey` 0=Unknown, 1=Good, 2=Fair, 3=Poor |
| `FactAssetConditionHistory` | Ontario yearly BCI | Matched assets only |

## Ownership

* `DimAsset[Owner]` derived from Toronto `CON_AGENCY`.
* **ManagingOrganisation** is not modelled (not used in analysis).

## Matching statuses

* `Candidate` — automatic spatial/name/owner rules.
* `Verified` — **manual overrides only** (`config/toronto_ontario_matching.yaml`).
* `Unmatched` — Toronto-complete: every Toronto asset has a mapping row.

## Removed

* `FactAssetRiskScreen` / composite priority scoring — removed entirely (no replacement).
