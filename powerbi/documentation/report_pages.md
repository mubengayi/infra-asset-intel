# Power BI report pages — as built (MVP)

Four pages on Gold. Titles below match the published report.

---

## Page 1 — Overview

**Page name:** `1 - Overview`  
**Title:** Asset Condition & Spatial Overview - Toronto Infrastructure

| Visual | Measure / fields |
| ----- | ----- |
| KPIs | Total Assets, Avg Current BCI |
| Map | Lat/Lon from DimAsset; colour by `ConditionCategory` |
| Bars | Assets by `ConditionCategory` |
| Bars | Assets by Ward (`DimLocation[District]`) |

**Slicers:** Asset Type, Ward (District), Condition Category.

---

## Page 2 — Inspections

**Page name:** `2 - Inspections`  
**Title:** Asset Inspection & Condition History (up to Year 2020) - Toronto Infrastructure

| Visual | Notes |
| ----- | ----- |
| Scatter | Construction Year vs Current BCI |
| KPIs | Overdue Inspections, Upcoming Inspections This Year |
| Line + stacked column | `FactAssetConditionHistory` — Average BCI and inspection count by Condition and by year (2011–2020, matched assets) |
| Donut | Assets by Condition Category |

---

## Page 3 — Maintenance

**Page name:** `3 - Maintenance`  
**Title:** Asset Maintenance Analysis (Years 2011 - 2020) - Toronto Infrastructure

| Visual | Notes |
| ----- | ----- |
| 100% stacked bar | Maintenance Spend by year and contractor (2011–2020, matched assets) |
| 100% stacked bar | Work Order Count by year and contractor (2011–2020, matched assets) |
| Clustered column | Maintenance Spend by Activity (MajorRehab / MinorRehab, 2011–2020, matched assets) |

**Disclaimer (on-visual or page note):** costs and work orders are synthetic enrichment (`Cost_SYN` / related attributes), not billed open-data amounts.

---

## Page 4 — BIM and Data Quality

**Page name:** `4 - BIM and Data Quality`  
**Title:** BIM Integration & Data Quality - Toronto Infrastructure

| Visual | Notes |
| ----- | ----- |
| KPIs | Avg Quality Score, BIM Mapped %, Ontario Candidate/Verified vs Unmatched, Last Refresh Date Time |
| Clustered bar | BIM Mapped Assets by Component Category and Asset Type |
| Table | `BridgeAssetBIMMapping` + component name + IfcType (Candidate typology links; mapped assets) |
| Bar | Data Quality Log Count by Error Description |

**Disclaimer:** IFC links are Ontario type/material heuristics against a sample model — not Toronto as-built GlobalIds. Only matched bridges are linked; culverts are not (ADR-014), so the Asset Type split in the bar chart will show bridges only. Consider adding "bridges only" to the page subtitle.

---

## Screenshots (committed)

Under `powerbi/screenshots/`:

- [x] `01-overview.png`
- [x] `02-inspections.png`
- [x] `03-maintenance.png`
- [x] `04-bim-data-quality.png`
- [x] `Data Pipeline.png`, `Report Lineage.png`, `Semantic Model.png`
