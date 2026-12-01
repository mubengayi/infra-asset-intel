# Data Source Register

Portfolio register of datasets used by the Infrastructure Asset Intelligence Platform.  
Update extraction dates when Bronze landing runs in Fabric.

| Source ID | Source name | Organisation | Description | URL | Geography | Format | Refresh | Real/Synthetic | Licence | Key identifiers | Destination | Known limitations |
| ----- | ----- | ----- | ----- | ----- | ----- | ----- | ----- | ----- | ----- | ----- | ----- | ----- |
| SRC-TOR-BRG-001 | Bridge Structure | City of Toronto | Municipal/regional bridge & structure inventory with condition and inspection years | https://gis.toronto.ca/arcgis/rest/services/cot_geospatial24/FeatureServer/3 | City of Toronto | ArcGIS Feature Service (GeoJSON/CSV export) | Periodic / annual inspection cycle | Real | City of Toronto open data terms (confirm on download) | `STR_ID` | Bronze → Silver `silver_asset` / Gold `DimAsset` | CONDITION is categorical; year fields are strings; query timeouts possible |
| SRC-ON-BCI-001 | Bridge conditions | Ontario Ministry of Transportation | OSIM-aligned BCI current + historical yearly values; rehab attributes | https://data.ontario.ca/dataset/bridge-conditions | Ontario | CSV (~1.5 MB English) | Yearly (dataset vintage ~2020 release) | Real | Open Government Licence – Ontario | `ID (SITE N°)` | Bronze → Silver inspections/rehab; Gold facts via matching only | Not joinable to Toronto by ID equality; MTO/provincial focus |
| SRC-IFC-SAMPLE-001 | Viadotto Acerno bridge IFC sample | buildingSMART / ACCA (IFC4.x-IF) | Public IFC4.3 bridge sample for extraction demo | https://github.com/buildingSMART/IFC4.x-IF/tree/main/IFC-files/ACCA/Bridge-for-MINnD | N/A (sample model) | IFC (zipped) | Static sample | Real file / demonstrative mapping | Check repository licence/terms | IFC `GlobalId` | Bronze Files → Silver BIM components | Not a Toronto as-built model |
| SRC-SYN-MNT-001 | Synthetic maintenance work orders | Portfolio generator (Fabric notebook) | Gap-fill work orders/costs/contractors linked to real AssetIDs | n/a (generated) | Toronto AssetIDs | Delta/Parquet | On pipeline run | **Synthetic** | n/a | Generated WorkOrderID | Silver/Gold `FactMaintenance` | Must set `IsSynthetic=true`; not municipal fact |
| SRC-SYN-INSP-001 | Synthetic inspections (optional) | Portfolio generator | Only if an asset lacks any real inspection history | n/a | Toronto AssetIDs | Delta/Parquet | On pipeline run | **Synthetic** | n/a | Generated SourceRecordID | Silver/Gold `FactInspection` | Prefer real Toronto/Ontario rows first |

## Provenance rules

1. Every Gold fact row carries source lineage and `IsSynthetic` where applicable.
2. Ontario rows attach to Toronto assets only through `BridgeAssetSourceMapping` with explicit status.
3. Dashboard filters must allow separating real vs synthetic maintenance/inspections.

## Real vs synthetic strategy (Day 1+)

* **Day 1 Bronze** lands only real sources (Toronto, Ontario, IFC sample file). No synthetic tables are created.
* **Synthetic maintenance** (and optional synthetic inspections) are generated later in Silver notebooks, always with `IsSynthetic=true`, and only to fill gaps where open data lacks work-order grain.
* Prefer Ontario rehab attributes and Toronto inspection/condition fields over synthetic duplicates.
