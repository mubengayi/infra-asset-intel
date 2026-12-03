# Known Limitations (MVP)

Update as implementation progresses.

## Data

* Toronto CONDITION is a published category, not a raw BCI score — stored separately from BCI-derived `ConditionCategory`.
* Ontario Bridge Conditions release used for MVP is a point-in-time open dataset (≈2020 vintage metadata); not a live operational feed.
* Toronto `STR_ID` and Ontario `ID (SITE N°)` are different identifier systems — matches are Candidate (automatic) or Verified (manual only), never blind ID equality.
* No public as-built IFC models for specific Toronto bridges; BIM demo uses a public sample model with explicit typology heuristic mapping.
* Where Toronto `YEAR_BUILT` is missing, `ConstructionYear` is filled from the matched Ontario record (ADR-013). The source of each filled year is recorded only in the mapping `Notes`, not as a column on `DimAsset`.
* Detailed work-order costs/contractors are generally unavailable in open data → `*_SYN` enrichment on real rehab rows (flagged `CostIsSynthetic`).

## Platform

* Fabric Environment package availability (especially IfcOpenShell) must be confirmed in Day-0 spike.
* ArcGIS Feature Service queries can time out (observed HTTP 503 wait timeout on 2026-11-26 from non-Fabric networks); prefer staged files + Data Factory Copy for Bronze, ideally executed from Fabric/Azure.
* Power BI DirectLake availability depends on capacity/SKU; Import is the documented fallback.
* Geometry in Delta is WKT/WKB + lat/lon — not a full GIS editing environment.
* Delta rejects spaces and many special characters in column names; Ontario Bronze Delta columns are sanitized while the raw CSV preserves original headers.

## Analytical

* No composite risk / priority score — intentionally removed; use condition, overdue inspections, and maintenance spend directly.
* Asset Information Quality Score is a portfolio methodology, not an ISO/engineering standard.
* Condition methodologies must not be compared as if identical (`Condition` vs `ConditionCategory`).
* IFC↔asset links are demonstrative typology matches, not as-built Toronto GlobalIds. Only matched **bridges** are linked (the sample IFC has no culvert components), so BIM Mapped % is a share of all assets, not of bridges (ADR-014).
* Power BI maintenance page (spend / work orders / contractor) uses **synthetic enrichment** on real rehab rows — not billed municipal financials.
* Inspection / BCI history visuals are strongest for **Ontario-matched** assets; many Toronto municipal assets remain Unmatched by design.
