# Design Decisions (ADRs)

Living record of architecture decisions for the Infrastructure Asset Intelligence Platform.  
Authority: [`project_reference.md`](project_reference.md). Build sequence: [`implementation-plan.md`](implementation-plan.md).

---

## ADR-001 — Fabric-native runtime (no local Python venv)

* **Status:** Accepted  
* **Date:** 2026-11-26  
* **Decision:** All MVP Python workloads run in Microsoft Fabric notebooks attached to a published Environment (`env-infra-geo-bim`).  
* **Rationale:** Demonstrates Fabric fluency; keeps Data Factory notebook activities reproducible; avoids dual local/cloud environments.  
* **Consequences:** Package installs must live in the Fabric Environment (not session `%pip` for pipelines). Local `requirements.txt`/venv is not a project dependency.

## ADR-002 — Data Factory orchestration is Essential in MVP

* **Status:** Accepted  
* **Date:** 2026-11-26  
* **Decision:** End-to-end ingestion and transform are orchestrated by Fabric Data Factory (`pl_infra_asset_intel`).  
* **Rationale:** Shows enterprise operational capability beyond ad-hoc notebooks.  
* **Consequences:** Notebooks must accept pipeline parameters (`pipeline_run_id`, etc.) and Environment packages must be attached for scheduled runs.

## ADR-003 — Primary sources Toronto + Ontario; BC deferred

* **Status:** Accepted  
* **Date:** 2026-11-26  
* **Decision:** MVP inventory = City of Toronto Bridge Structures; inspection/rehab enrichment = Ontario Bridge Conditions. BC open structure layers deferred.  
* **Rationale:** Toronto provides GIS + condition + inspection years; Ontario provides multi-year BCI and rehab attributes. BC open layers are primarily GIS inventory without comparable open inspection/maintenance/IFC depth.  
* **Consequences:** Matching rules must be explicit; Gold keys must not be Toronto-hard-coded so future regions can be added.

## ADR-004 — No blind join of Toronto STR_ID to Ontario site ID

* **Status:** Accepted (amended)  
* **Date:** 2026-11-26 (amended 2026-12-03)  
* **Decision:** Never assume identifier equality across sources. Links require documented methods and statuses per `config/toronto_ontario_matching.yaml`. Mapping is **Toronto-complete** (one row per Toronto asset) and accuracy-first: geographic candidate radius (300 m) + multi-signal weighted scoring (proximity, name similarity, structure type compatibility, year built) + mutual-best one-to-one assignment + ambiguity margin (`min_score_margin`). No unbounded name-only automatic matches. Automatic rules emit **Candidate** only; **Verified** is manual-only via `verified_overrides`.  
* **Rationale:** Different agencies and identifier systems; false joins or duplicate Ontario assignments destroy credibility. Auto-Verified would overstate confidence.  
* **Consequences:** At most one Toronto asset automatically links to any Ontario site. Unmatched Toronto assets keep inventory rows and fall back to normalized Toronto `Condition` for `ConditionCategory` (ADR-010); Ontario BCI history and rehab rows attach only when Candidate/Verified.

## ADR-005 — Geometry stored as WKT/WKB + lat/lon + CRS metadata

* **Status:** Accepted  
* **Date:** 2026-11-26  
* **Decision:** Persist analytics-friendly geometry columns in Delta (not native GIS column types). Standardise analytics CRS to EPSG:4326 while preserving original CRS metadata.  
* **Rationale:** Portability across Spark/Python/Power BI.  
* **Consequences:** Power BI maps should use lat/lon or simplified geometries.

## ADR-006 — Synthetic data is gap-fill only and always labelled

* **Status:** Accepted  
* **Date:** 2026-11-26  
* **Decision:** Prefer real Toronto/Ontario fields. Use synthetic maintenance (and rare synthetic inspections) only to fill gaps; always set `IsSynthetic=true`.  
* **Rationale:** Maximise real public data credibility.  
* **Consequences:** Dashboards must expose a real vs synthetic filter.

## ADR-007 — IFC sample for architecture demo (not Toronto-specific models)

* **Status:** Accepted  
* **Date:** 2026-11-26  
* **Decision:** Use a public bridge IFC sample (preferred: buildingSMART IFC4.x-IF ACCA Bridge-for-MINnD / Viadotto Acerno, IFC4X3_ADD2) plus explicit AssetID ↔ GlobalId mapping.  
* **Rationale:** No public IFC models for specific Toronto bridges.  
* **Consequences:** Mapping is demonstrative; document limitations. IfcOpenShell must be spiked in Fabric Environment (ADR-008).

## ADR-008 — IfcOpenShell in Fabric Environment (Day-0 spike)

* **Status:** Accepted (Fabric Environment published; confirm schema printout in spike notebook if not already saved)  
* **Date:** 2026-11-26  
* **Decision:** Prefer live IfcOpenShell extraction in Fabric. If install/import fails, use committed pre-extracted Parquet fallback with `use_preextracted_fallback: true` and document limitation.  
* **Rationale:** BIM differentiator requires demonstrable extraction path.  
* **Consequences:** Pipeline must tolerate fallback flag; documentation must stay honest about demo vs as-built BIM.

## ADR-009 — Power BI connectivity modes (Direct Lake + Import)

* **Status:** Accepted (as built)  
* **Date:** 2026-11-26 (amended 2026-12-01)  
* **Decision:** Use **two report copies** with different connectivity modes:  
  * **Internal** workspace report → **Direct Lake on SQL** against Gold (Lakehouse-native).  
  * **Public** published report → **Import** mode (required for public publish / share).  
* **Rationale:** Direct Lake is preferred for operational analytics on OneLake; public distribution currently requires Import.  
* **Public URL:** see README live demo section (`rp_infra_asset_intel_public`).  
* **Consequences:** Keep Gold tables as the single analytical source; document that public visuals may lag until Import refresh/republish.  

## ADR-010 — Condition methodologies must not be conflated

* **Status:** Accepted (amended)  
* **Date:** 2026-11-26 (amended 2026-11-29)  
* **Decision:** Keep Toronto published CONDITION and analytical `ConditionCategory` as **separate columns** on `DimAsset`. `Condition` stays Toronto as-is. `ConditionCategory` is always one of Good/Fair/Poor/Unknown: prefer Ontario BCI bands when matched; otherwise **normalise** Toronto Condition text (e.g. `GOOD - Rehabilitated` → `Good`); blank/unrecognised → Unknown.  
* **Rationale:** Different methodologies remain visible on `Condition`, while portfolio KPIs need a complete standard category.  
* **Consequences:** Unmatched assets can still slice by ConditionCategory from Toronto; BCI always wins when present.

## ADR-011 — No composite risk / priority screening

* **Status:** Accepted  
* **Date:** 2026-11-29  
* **Decision:** Remove `FactAssetRiskScreen` and any composite priority score entirely — no replacement score.  
* **Rationale:** Stakeholder feedback; overdue inspections, condition, and maintenance spend already support portfolio screening without a synthetic composite.  
* **Consequences:** Power BI Page 2 focuses on condition & maintenance; KPI validation no longer asserts risk row counts.

## ADR-012 — Owner from CON_AGENCY; drop ManagingOrganisation

* **Status:** Accepted  
* **Date:** 2026-11-29  
* **Decision:** Model `DimAsset[Owner]` from Toronto `CON_AGENCY`. Do not create `ManagingOrganisation` (unused in analysis).  
* **Rationale:** Avoid unused attributes that imply agency governance we do not have.  

## ADR-013 — Fill missing Toronto ConstructionYear from the matched Ontario record

* **Status:** Accepted  
* **Date:** 2026-12-03  
* **Decision:** When Toronto `YEAR_BUILT` is missing and the asset has a Candidate/Verified Ontario match with a plausible `YEAR BUILT` (1800 – current year + 1), `silver_asset.ConstructionYear` (and therefore `DimAsset.ConstructionYear`) takes the Ontario value. An existing Toronto value is never overwritten.  
* **Rationale:** Improves completeness for the Construction Year vs BCI analysis without changing any table schema.  
* **Consequences:**  
  * The fill runs *after* matching, and matching always scores on Toronto's source year (restored from Bronze), so a filled year never feeds back into match decisions on re-runs.  
  * Provenance is recorded only in the mapping row `Notes` (`ConstructionYear <year> filled from Ontario <site id>`); there is no per-asset flag in `DimAsset`.  
  * Data quality runs afterwards, so filled assets no longer raise `RNG_YEAR_BUILT` and the Asset Information Quality Score reflects the enriched asset. The run log of the match notebook prints how many years were filled.  
  * Quality of the filled year is only as good as the match (Candidate, not Verified).  

## ADR-014 — BIM mapping rules (bridges only, IfcType-first, span-aware, deterministic)

* **Status:** Accepted  
* **Date:** 2026-12-03  
* **Decision:**  
  1. **Bridges only.** Matched culverts get no BIM link (the sample IFC has no culvert components).  
  2. **IfcType-first component categories.** `config/ifc_mapping.yaml` `ifc_type_rules` classify by IfcType (optionally refined by name); keyword heuristics are a fallback only. Fasteners, diaphragms etc. no longer inflate GIRD/DECK.  
  3. **Span-aware selection.** Ontario `NUMBER OF SPAN / CELLS` (else the `(n)=` listing in `SPAN DETAILS (m)`) excludes IFC components whose encoded span index exceeds the bridge's span count. Components without a span index are always eligible. Unknown span count means no filter.  
  4. **Deterministic pick.** CRC32 of `AssetID` over a pool sorted by `GlobalId`; Python's built-in `hash()` is randomized per process and produced different links on every run.  
* **Rationale:** The IFC link is a demonstrative typology match against one sample viaduct. These rules make it internally plausible, explainable and repeatable without claiming it is an as-built mapping.  
* **Consequences:** BIM Mapped % is lower than before (culverts excluded). Confidence stays a flat 0.45 and status stays Candidate. The selection basis is written to the BIM mapping `Notes`. No schema changes; span data is read from Ontario Bronze at run time.  

---

## Day-0 spike log

| Spike | Result | Date | Notes |
| ----- | ----- | ----- | ----- |
| Fabric workspace + Lakehouse created | Done (user) | 2026-11-26 | Portal Day-0 steps completed |
| Environment `env-infra-geo-bim` published | Done (user) | 2026-11-26 | See `fabric/environments/environment.yml` |
| GeoPandas import in Fabric notebook | Done (user) | 2026-11-26 | Confirmed via portal Day-0 completion |
| IfcOpenShell open sample IFC | Done (user) | 2026-11-26 | Confirmed via portal Day-0 completion — record schema version in notebook output if not yet noted |
| Toronto live schema captured | Done (repo) | 2026-11-26 | Layer metadata OK; feature queries 503 timed out outside Fabric — ingest from Fabric |
| Ontario live schema captured | Done (repo) | 2026-11-26 | CSV header + 2 sample rows captured |
| IFC sample selected / landed | Done (user) | 2026-11-26 | ACCA Viadotto Acerno in Lakehouse per portal steps |
