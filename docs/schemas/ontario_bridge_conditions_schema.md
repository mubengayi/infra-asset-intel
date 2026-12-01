# Schema snapshot — Ontario Bridge Conditions

**Captured:** 2026-11-26  
**Dataset:** Bridge conditions (Ontario Ministry of Transportation)  
**Catalogue:** https://data.ontario.ca/dataset/bridge-conditions  
**English CSV:** https://data.ontario.ca/dataset/37a472f6-b7ea-4a41-9d4b-64a0c8e5025a/resource/703cdf01-ff09-4b86-b017-6e8d87b11fd2/download/bridge_condition_open_data_2020_en.csv  
**Licence:** Open Government Licence – Ontario  
**Sample head:** [`ontario_bridge_conditions_sample_head.csv`](ontario_bridge_conditions_sample_head.csv)  
**Temporal coverage (published metadata):** approx. 2012–2020 (yearly BCI columns extend 2000–2020)

## Columns (from live CSV header)

| Column | Role |
| ----- | ----- |
| ID (SITE N°) | Ontario site / structure identifier |
| STRUCTURE NAME | Name |
| FRENCH NAME | French name |
| HIGHWAY NAME | Highway |
| LATITUDE | Latitude (text in CSV — parse to float) |
| LONGITUDE | Longitude (text in CSV — parse to float) |
| CATEGORY | e.g. Culvert / Bridge |
| SUBCATEGORY 1 | Subcategory |
| TYPE 1 | Structure type |
| MATERIAL 1 | Material |
| YEAR BUILT | Year built |
| LAST MAJOR REHAB | Real rehab attribute (prefer for FactMaintenance) |
| LAST MINOR REHAB | Real rehab attribute |
| NUMBER OF SPAN / CELLS | Spans/cells |
| SPAN DETAILS (m) | Span details |
| DECK / CULVERTS LENGTH (m) | Length |
| WIDTH TOTAL (m) | Width |
| REGION | Region |
| COUNTY | County |
| OPERATION STATUS | Operational status |
| OWNER | Owner (often Provincial) |
| LAST INSPECTION DATE | Last inspection date |
| CURRENT BCI | Current Bridge Condition Index |
| 2020 … 2000 | Historical yearly BCI values (unpivot for FactAssetConditionHistory) |

## Sample rows observed

First data rows are provincial culverts on Hwy 403 (Brant), Owner=`Provincial`, with CURRENT BCI and sparse yearly history.

## Implementation notes

* Do **not** join `ID (SITE N°)` to Toronto `STR_ID` by equality.
* Parse coordinates and BCI numerics carefully (CSV types are text).
* Unpivot year columns `2000`–`2020` into inspection/condition history grain.
* Use `LAST MAJOR REHAB` / `LAST MINOR REHAB` as real maintenance/rehab events when an asset is matched.
* Unmatched Ontario rows may remain as a benchmarking set.
* **Delta Bronze table** uses sanitized column names (spaces/special chars removed). Mapping is stored in `bronze_source_profile.SourceColumnRenameMapJson`; the raw CSV under `Files/bronze/ontario/` retains original headers.
