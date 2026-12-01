# Implementation Plan

# Infrastructure Asset Intelligence Platform (Fabric-Native MVP)

**Status:** Ready to execute  
**Authority:** [`docs/project_reference.md`](project_reference.md)  
**Repository:** `infra_asset_intel`  
**Duration:** 4–5 days (~28–35 development hours)  
**Runtime:** Microsoft Fabric only (Lakehouse, Environment, Notebooks, Data Factory, Power BI)  
**Primary sources:** City of Toronto Bridge Structures + Ontario Bridge Conditions  
**Rule:** Prefer real public data; synthetic only as labelled gap-fill

This plan is the concrete build sequence. If anything conflicts with the project reference, the reference wins — update this plan to match.

---

## 0. How to use this plan

1. Work in order (Day 0 → Day 5). Do not skip Day 0 spikes.
2. Check each day’s **Exit criteria** before starting the next day.
3. Keep provenance clear on every table and visual (`IsSynthetic`, source system, methodology).
4. Do **not** invent source fields or force Toronto ↔ Ontario joins without documented matching rules.
5. Do **not** introduce a local Python/venv as a required runtime.
6. After each major notebook or pipeline change: verify row counts, key uniqueness, and lineage metadata.

### Locked decisions (do not reopen during build)

| Topic | Decision |
| ----- | ----- |
| Runtime | Fabric notebooks + published Environment |
| Orchestration | Data Factory Essential in MVP |
| Inventory | Toronto Bridge Structures |
| Inspection enrichment | Ontario Bridge Conditions (honest matching only) |
| BC / other regions | Deferred |
| Geometry | WKT/WKB + lat/lon + CRS metadata in Delta |
| Power BI | DirectLake preferred |
| Naming example | `ON-TOR-BRG-{ref}` / `ON-TOR-BRG-{ref}-DECK` |

---

## 1. Target end state

When this plan is complete, the following exist and can be demonstrated:

```text
Toronto ArcGIS ──┐
Ontario CSV ─────┼─► Data Factory Copy ─► Bronze ─► Notebooks (Silver) ─► Gold
Sample IFC ──────┘         │
                           ▼
                    Orchestrated pipeline run
                           │
                           ▼
              Power BI (3 pages) on Gold DirectLake
```

**Must demonstrate live:**

1. Medallion Lakehouse (Bronze / Silver / Gold).
2. End-to-end Data Factory pipeline.
3. Real Toronto inventory on a map.
4. Real Ontario BCI/rehab where matched (unmatched handled honestly).
5. Data quality score + quarantine.
6. IFC extract + AssetID ↔ GlobalId mapping.
7. Three-page Power BI report including freshness/reconciliation KPI.
8. Docs that distinguish real vs synthetic.

---

## 2. Prerequisites (before Day 0)

| Prerequisite | Notes |
| ----- | ----- |
| Microsoft Fabric capacity or trial | Workspace create rights |
| Power BI access to the Fabric workspace | Same tenant preferred |
| GitHub repo `infra_asset_intel` (or this workspace) | No secrets committed |
| Browser access to Toronto FeatureServer + Ontario open data | Confirm URLs still live |
| Optional: Teams/email for pipeline failure branch | Nice-to-have |

### Source URLs to verify on Day 0

* Toronto Bridge Structure layer (confirm current):  
  `https://gis.toronto.ca/arcgis/rest/services/cot_geospatial24/FeatureServer/3`
* Ontario Bridge Conditions (English CSV + data dictionary on Ontario Data Catalogue / Open Government Portal)

---

## 3. Repository bootstrap (start of Day 0 / early Day 1)

Create the skeleton so Fabric artifacts have a home in Git:

```text
infra_asset_intel/
├── README.md
├── .gitignore
├── docs/                    # reference + this plan + ADRs as written
├── config/                  # YAML rules (also sync to Lakehouse Files)
├── data/sample/
├── data/synthetic/
├── fabric/
│   ├── environments/environment.yml
│   ├── notebooks/
│   ├── modules/
│   ├── sql/
│   └── pipelines/
├── powerbi/
└── tests/
```

**`.gitignore` must exclude:** credentials, `.pbix` with embedded secrets if any, large raw downloads if licence/size problematic, Fabric temporary exports with tokens.

---

## 4. Fabric workspace layout

| Artifact | Suggested name |
| ----- | ----- |
| Workspace | `ws-infra-asset-intel` |
| Lakehouse | `lh_infra_asset_intel` |
| Environment | `env-infra-geo-bim` |
| Pipeline | `pl_infra_asset_intel` |
| Semantic model / report | `sm_infra_asset_intel` / `rpt_infra_asset_intel` |

### Lakehouse folder conventions

```text
Files/
  bronze/
    toronto/
    ontario/
    ifc/
    synthetic/
  config/
    asset_types.yaml
    data_quality_rules.yaml
    asset_naming_convention.yaml
    toronto_ontario_matching.yaml
    ifc_mapping.yaml
  modules/                  # shared .py helpers
Tables/
  bronze_*                  # or Files-only Bronze + Silver/Gold as tables
  silver_*
  gold_* / Dim* / Fact*
```

**MVP convention (recommended):**

| Layer | Pattern | Examples |
| ----- | ----- | ----- |
| Bronze | `bronze_<source>` tables and/or `Files/bronze/...` | `bronze_toronto_bridge_structure`, `bronze_ontario_bridge_conditions` |
| Silver | `silver_<entity>` | `silver_asset`, `silver_inspection`, `silver_maintenance`, `silver_bim_component`, `silver_asset_source_map` |
| Gold | `Dim*` / `Fact*` | `DimAsset`, `FactInspection`, `FactPipelineReconciliation` |
| Governance | dedicated tables | `DataQualityLog`, `DataQuarantine` |

Every write should stamp: `IngestionTimestamp`, `PipelineRunId`, `SourceSystem`.

---

## 5. Day 0 — Environment and spikes (2–3 hours)

**Goal:** De-risk Fabric packages, confirm real schemas, pick IFC sample.

### Tasks

| # | Task | Output |
| --: | ----- | ----- |
| 0.1 | Create Fabric workspace + Lakehouse | Workspace + `lh_infra_asset_intel` |
| 0.2 | Create Environment `env-infra-geo-bim` with packages: `geopandas`, `shapely`, `pyproj`, `fiona` or `pyogrio`, `ifcopenshell` | Published Environment |
| 0.3 | Attach Environment to a spike notebook; import GeoPandas; read a tiny GeoJSON/point frame | Pass/fail note |
| 0.4 | Spike IfcOpenShell: open a sample IFC from Lakehouse Files; print schema version + 5 GlobalIds | Pass/fail note |
| 0.5 | Query Toronto FeatureServer `?f=pjson` / sample query; capture actual field list | Schema snapshot in docs or config |
| 0.6 | Download Ontario CSV header + data dictionary; capture field list | Schema snapshot |
| 0.7 | Select buildingSMART (or other permitted) IFC sample; record schema version and limitations | `data/sample/` + notes |
| 0.8 | Write spike outcomes into `docs/design-decisions.md` | ADR stubs |

### Environment package list (document in `fabric/environments/environment.yml`)

```yaml
# Documented mirror of Fabric Environment packages — install via Fabric UI/Environment, not local venv
name: env-infra-geo-bim
dependencies:
  - geopandas
  - shapely
  - pyproj
  - pyogrio   # or fiona
  - ifcopenshell
```

### Exit criteria (Day 0)

- [ ] Lakehouse exists and is writable.
- [ ] GeoPandas import works in a notebook attached to the Environment.
- [ ] IfcOpenShell either works **or** fallback path is documented (committed sample extract Parquet + limitation ADR). Prefer success.
- [ ] Toronto and Ontario field lists captured from live sources (no invented columns).
- [ ] IFC sample selected and schema version recorded.

### Fallback if IfcOpenShell fails in Fabric

1. Document failure in `docs/design-decisions.md` and `docs/limitations.md`.
2. Commit a small pre-extracted Parquet under `data/sample/ifc_extract_sample.parquet`.
3. Keep `nb_extract_ifc_metadata` notebook structure that *would* call IfcOpenShell, with a clear `USE_PREEXTRACTED_FALLBACK` config flag.
4. Still build Gold BIM dimension + mapping + Power BI governance page.

---

## 6. Day 1 — Ingestion and Bronze (6–7 hours)

**Goal:** Land raw sources via Data Factory; prove Bronze preservation and schema profiling.

### 6.1 Config skeletons

Create (repo + copy to `Files/config/`):

| File | Purpose |
| ----- | ----- |
| `config/asset_types.yaml` | Bridge / Culvert / Elevated / Other mappings |
| `config/asset_naming_convention.yaml` | `ON-TOR-BRG-...` rules |
| `config/data_quality_rules.yaml` | Weights, ranges, severities |
| `config/toronto_ontario_matching.yaml` | Distance tolerance, owner filters, statuses |
| `config/ifc_mapping.yaml` | IfcType → ComponentCategory |

### 6.2 Data Factory Copy activities

Pipeline draft: `pl_infra_asset_intel` (partial on Day 1).

| Activity | Source | Sink |
| ----- | ----- | ----- |
| `Copy_Toronto_Bridge_Structure` | ArcGIS Feature Service REST or staged GeoJSON/CSV export | `Files/bronze/toronto/` and/or `bronze_toronto_bridge_structure` |
| `Copy_Ontario_Bridge_Conditions` | Ontario open data CSV URL or staged file | `Files/bronze/ontario/` and/or `bronze_ontario_bridge_conditions` |
| `Copy_IFC_Sample` (or manual upload Day 1) | Sample IFC | `Files/bronze/ifc/` |

**Ingestion metadata (minimum):** source name, extraction timestamp, pipeline run id, source URL/path, record count.

If Feature Service Copy is awkward on day one: download once via notebook/HTTP into Files, then treat Files as the Copy source for repeatable pipeline runs — still orchestrate via Data Factory.

### 6.3 Notebooks

| Notebook | Responsibility |
| ----- | ----- |
| `nb_ingest_toronto_inventory` | Profile Bronze Toronto; validate geometry/lat-lon presence; write profiling summary |
| `nb_ingest_ontario_bridge_conditions` | Profile Bronze Ontario; unpivot readiness check for yearly BCI columns; write profiling summary |
| Optional helper | Write/update `docs/data-source-register.md` rows from profiling output |

### 6.4 Data source register (draft)

Populate for at least:

1. Toronto Bridge Structures (real).
2. Ontario Bridge Conditions (real).
3. IFC sample (real file, demonstration mapping).
4. Synthetic maintenance generator (synthetic).

### Exit criteria (Day 1)

- [ ] Bronze contains unmodified Toronto source fields + source IDs.
- [ ] Bronze contains unmodified Ontario CSV fields.
- [ ] IFC sample is in Lakehouse Files.
- [ ] At least one Data Factory pipeline with Copy activities runs successfully.
- [ ] Schema profiles match live sources.
- [ ] Real vs synthetic strategy documented (short section in source register or ADR).

---

## 7. Day 2 — Silver, quality, IFC (7–8 hours)

**Goal:** Conform assets, match Ontario honestly, extract IFC, apply quality + quarantine, extend pipeline.

### 7.1 Silver asset conform — `nb_silver_conform_assets`

Transform Toronto Bronze → `silver_asset`:

| Step | Detail |
| ----- | ----- |
| Types | Parse years, coerce numerics, normalise condition text |
| IDs | `SourceAssetID = STR_ID`; generate enterprise `AssetID` per naming convention |
| Spatial | Validate lat/lon; set analytics CRS EPSG:4326; store `GeometryWKT`/`GeometryWKB` + CRS metadata |
| Classification | Map `STR_TYPE` / `CATEGORY` → standard asset types via YAML |
| Lineage | Preserve all source IDs; stamp run metadata |
| Duplicates | Flag duplicate `STR_ID` into quarantine / quality log |

### 7.2 Ontario cleanse + matching

Extend Ontario notebook or add cells/module:

1. Cleanse types; parse `LAST INSPECTION DATE`, rehab dates, BCI numerics.
2. Build candidate matches to `silver_asset` using **only** rules in `toronto_ontario_matching.yaml`, e.g.:
   - Optional owner filter (MTO / provincial within Toronto extent).
   - Spatial proximity within configured metres **and/or** name similarity as **Candidate** only.
3. Write `silver_asset_source_map` with `MappingMethod`, `MappingStatus`, `MappingConfidence`.
4. **Never** set `Verified` from name similarity alone without manual config override list.

### 7.3 Real inspection + rehab facts (Silver staging)

| Output | Source logic |
| ----- | ----- |
| `silver_inspection` | Toronto `CONDITION` + `LAST_INSP`/`NEXT_INSP` → inspection rows (`IsSynthetic=false`, methodology=`TorontoConditionCategory`) |
| `silver_inspection` (+ history) | Ontario yearly BCI columns unpivoted for **matched** assets (`IsSynthetic=false`, methodology=`OntarioBCI`) |
| `silver_maintenance` | Ontario major/minor rehab → `MaintenanceRecordType=RehabAttribute`, `IsSynthetic=false` |
| Unmatched Ontario | Keep in Bronze/Silver staging for benchmarking; do not silently attach to Toronto assets |

### 7.4 Synthetic gap-fill — `nb_generate_synthetic_maintenance`

* Generate work orders linked to real Toronto-based AssetIDs.
* Always `IsSynthetic=true`.
* Skip or reduce synthetics where a real rehab row already exists for same asset/period (document rule).
* Optional: minimal synthetic inspections **only** for assets lacking any real inspection history.

### 7.5 IFC extraction — `nb_extract_ifc_metadata`

1. Open IFC from `Files/bronze/ifc/`.
2. Extract GlobalId, IfcType, Name, Description, ObjectType, property sets, materials where available.
3. Write `bronze_ifc_extract` (raw-ish) and `silver_bim_component` (normalised).
4. Seed `config/ifc_mapping.yaml` + initial `BridgeAssetBIMMapping` candidates (manual Verified subset for demo).

### 7.6 Data quality — `nb_data_quality`

Implement configurable checks from `data_quality_rules.yaml`:

* Required IDs, duplicates, year ranges, coordinate validity.
* Condition domain by methodology.
* IFC GlobalId presence.
* Mapping referential checks.

Write:

* `DataQualityLog`
* `DataQuarantine`
* Per-asset quality score inputs (completeness/validity as available)

### 7.7 Pipeline wiring

Extend `pl_infra_asset_intel`:

```text
Copy_Toronto → Copy_Ontario → Copy_IFC
        → nb_silver_conform_assets
        → nb_ingest_ontario (match + inspections/rehab)
        → nb_extract_ifc_metadata
        → nb_generate_synthetic_maintenance
        → nb_data_quality
```

Set **Retry > 0** on notebook activities. Add a simple On Failure path (e.g. notebook that logs failure, or Teams webhook if available).

### Exit criteria (Day 2)

- [ ] `silver_asset` populated from Toronto with enterprise AssetIDs.
- [ ] Ontario matching table exists with explicit statuses; no blind ID joins.
- [ ] Real inspection rows exist from Toronto (and Ontario history for matches if any).
- [ ] Real rehab maintenance rows for matches where rehab dates exist.
- [ ] Synthetic maintenance labelled.
- [ ] BIM components extracted (or fallback Parquet loaded).
- [ ] Quality log + quarantine + score inputs exist.
- [ ] Pipeline runs Copy → Silver/quality notebooks without manual notebook clicking.

---

## 8. Day 3 — Gold dimensional model (6–7 hours)

**Goal:** Star schema + mappings + reconciliation + orchestrated Bronze→Gold run.

### 8.1 Notebook / SQL — `nb_gold_dimensional_model` (+ `fabric/sql/*.sql` as needed)

Build in dependency order:

**Dimensions**

1. `DimDate` (generate range covering min/max inspection & maintenance dates ± buffer).
2. `DimLocation` (from Toronto wards / municipality defaults).
3. `DimAssetType`
4. `DimCondition` (BCI bands Good/Fair/Poor + Unknown member; no ConditionSystem column)
5. `DimAsset` (surrogate `AssetKey`; `Condition` = Toronto published; `ConditionCategory` = BCI-derived or Unknown; `Owner` from CON_AGENCY; no ManagingOrganisation)
6. `DimBIMComponent`

**Maps / governance**

7. `BridgeAssetSourceMapping` (Toronto-complete; Verified = manual only)
8. `BridgeAssetBIMMapping`
9. Promote `DataQualityLog` / `DataQuarantine` if not already Gold-visible

**Facts**

10. `FactInspection`
11. `FactAssetConditionHistory` (Ontario yearly BCI grain)
12. `FactMaintenance` (`RehabAttribute` + `Cost_SYN` enrichment; `CostIsSynthetic`)
13. `FactAssetQuality` (0–100 score + optional dimension scores)
14. `FactPipelineReconciliation` (per source counts for the run)

**Removed:** `FactAssetRiskScreen` / composite priority scoring (no replacement).

### 8.2 Surrogate key + integrity rules

* Generate surrogate keys deterministically or via row_number with stable business key order.
* Enforce fact → dimension key presence (orphans map to Unknown key 0 or fail assertion).
* Unique business keys on dimensions.
* Keep Toronto `Condition` and BCI `ConditionCategory` as separate fields — never blend into one KPI.

### 8.3 Portfolio screening without composite risk

Use overdue inspections, `ConditionCategory`, Toronto `Condition`, and maintenance spend directly. Do **not** invent a weighted priority score.

### 8.4 Full pipeline

Final happy path:

```text
Copies (Toronto, Ontario, IFC)
  → Silver conform
  → Ontario match + real facts staging
  → IFC extract
  → Synthetic gap-fill
  → Data quality
  → Gold model
  → (optional) write reconciliation + exit value
```

Run once end-to-end; capture screenshots of pipeline success + Lakehouse tables.

### Exit criteria (Day 3)

- [ ] All core Dim/Fact tables listed above exist and are queryable.
- [ ] Referential integrity assertions pass for primary facts.
- [ ] At least one Verified (or clearly labelled Candidate) BIM mapping exists for demo.
- [ ] `FactPipelineReconciliation` has a row for the successful run.
- [ ] One-click (or scheduled) pipeline rebuilds Gold from sources.

---

## 9. Day 4 — Power BI and hardening (6–7 hours)

**Goal:** Three-page report on Gold; KPI validation; tests/assertions; diagrams.

### 9.1 Semantic model

1. Connect to Lakehouse Gold (DirectLake if available; else Import — document choice in ADR).
2. Relationships: facts → dims; mapping tables as needed for BIM traceability.
3. Hide surrogate keys where appropriate; expose business labels.

### 9.2 Core DAX measures (minimum)

| Measure | Intent |
| ----- | ----- |
| Total Assets | Count of DimAsset excl. Unknown member |
| Assets by ConditionCategory | BCI-derived Good/Fair/Poor/Unknown |
| Overdue Inspections | Based on next inspection vs as-of date |
| Maintenance Spend | Sum FactMaintenance[Cost] with CostIsSynthetic filter |
| Quality Score Avg | FactAssetQuality |
| BIM Mapped % | Assets with Verified/Candidate mapping |
| Quarantine Count | DataQuarantine |
| Last Refresh | From FactPipelineReconciliation |
| Source Reconciliation Delta | Ingested vs Gold counts |

### 9.3 Report pages (as built — 4 pages)

See [`powerbi/documentation/report_pages.md`](../powerbi/documentation/report_pages.md):

1. **Overview** — Total Assets, Avg Current BCI, map by ConditionCategory, ward bars  
2. **Inspections** — overdue/upcoming, ConstructionYear vs BCI, BCI history 2011–2020  
3. **Maintenance** — synthetic spend/work orders by year, contractor, activity  
4. **BIM and Data Quality** — quality, BIM mapped %, Ontario match vs unmatched, last refresh, BIM mapping table  

No composite risk/priority score.

### 9.4 Hardening

| Item | Action |
| ----- | ----- |
| Assertions | Notebook cells or `tests/notebook_assertions.md` checklist executed |
| Pure functions | `tests/test_validation_rules.py`, `tests/test_matching_rules.py` for extractable helpers |
| KPI reconcile | Spot-check Power BI totals vs Spark/SQL counts |
| Diagrams | Architecture + star schema (Draw.io/Excalidraw → `docs/`) |

### Exit criteria (Day 4)

- [ ] Three Power BI pages render on Gold.
- [ ] Map works with lat/lon or simplified geometry.
- [ ] BIM traceability visible on Page 3.
- [ ] Freshness/reconciliation KPI visible on Page 1.
- [ ] Critical assertions documented and passing.
- [ ] Architecture + data model diagrams committed.

---

## 10. Day 5 — Documentation and demo polish (4–6 hours)

**Goal:** Portfolio-ready packaging.

### Deliverables checklist

| Artifact | Path / location |
| ----- | ----- |
| README (how it works, architecture summary, how to run pipeline) | `README.md` |
| Design decisions / ADRs | `docs/design-decisions.md` |
| Data dictionary | `docs/data-dictionary.md` |
| Data source register (final) | `docs/data-source-register.md` |
| Lineage notes | `docs/lineage.md` |
| Limitations | `docs/limitations.md` |
| BIM/IFC notes | `docs/bim-ifc-integration.md` |
| Screenshots | `powerbi/screenshots/`, Lakehouse/pipeline shots in docs |
| Walkthrough video (optional) | Linked from README |
| Personal resume bullets | Keep under local `private/` (gitignored); only claim what was built |

### Exit criteria (Day 5)

- [ ] README enables a technical reader to understand and re-run the demo story.
- [ ] Real vs synthetic called out in README and dashboard.
- [ ] No secrets in Git.
- [ ] Success criteria in project reference §21.1 can be ticked honestly.

---

## 11. Pipeline activity map (final)

| Order | Activity name | Type | Writes |
| ----: | ----- | ----- | ----- |
| 1 | `Copy_Toronto_Bridge_Structure` | Copy | Bronze Toronto |
| 2 | `Copy_Ontario_Bridge_Conditions` | Copy | Bronze Ontario |
| 3 | `Copy_IFC_Sample` | Copy | Bronze IFC files |
| 4 | `nb_silver_conform_assets` | Notebook | `silver_asset` |
| 5 | `nb_ontario_match_and_enrich` | Notebook | maps, silver inspection/maintenance (real) |
| 6 | `nb_extract_ifc_metadata` | Notebook | silver BIM components |
| 7 | `nb_generate_synthetic_maintenance` | Notebook | silver maintenance (synthetic) |
| 8 | `nb_data_quality` | Notebook | quality log, quarantine, score inputs |
| 9 | `nb_gold_dimensional_model` | Notebook | Dim*/Fact*/mappings |
| 10 | Optional semantic refresh / notify | Refresh / Teams | — |

Notebooks 4–5 may be merged if it improves clarity; keep logical boundaries in code sections.

Pass `pipeline_run_id` (and as-of date) as notebook parameters from Data Factory.

---

## 12. Data object checklist

### Bronze

- [ ] `bronze_toronto_bridge_structure` (or Files equivalent)
- [ ] `bronze_ontario_bridge_conditions`
- [ ] `Files/bronze/ifc/*.ifc`
- [ ] Optional `bronze_ifc_extract`

### Silver

- [ ] `silver_asset`
- [ ] `silver_inspection`
- [ ] `silver_maintenance`
- [ ] `silver_bim_component`
- [ ] `silver_asset_source_map`

### Gold / governance

- [ ] `DimAsset`, `DimBIMComponent`, `DimDate`, `DimLocation`, `DimAssetType`, `DimCondition`
- [ ] `FactInspection`, `FactMaintenance`, `FactAssetQuality`
- [ ] `FactAssetConditionHistory`
- [ ] `FactPipelineReconciliation`
- [ ] `BridgeAssetBIMMapping`, `BridgeAssetSourceMapping`
- [ ] `DataQualityLog`, `DataQuarantine`

---

## 13. Demonstration script (validate on Day 4/5)

Walk through these scenarios in order (matches project reference §21.2):

1. **Inventory** — total assets + map.
2. **Condition** — filter Poor/Fair; show methodology label.
3. **Inspections** — overdue list; Ontario BCI history for a matched asset if available.
4. **Maintenance** — slicer Real rehab vs Synthetic work orders.
5. **Quality** — low score assets + quarantine example.
6. **BIM traceability** — pick asset → components → GlobalId.
7. **Lineage** — show source system fields on an asset.
8. **Pipeline control** — last refresh + reconciliation counts.

Timebox demo to 3–5 minutes for recording.

---

## 14. Risks and mitigations

| Risk | Impact | Mitigation |
| ----- | ----- | ----- |
| IfcOpenShell fails in Fabric Environment | BIM differentiator weakened | Day 0 spike; pre-extracted Parquet fallback; still ship mapping architecture |
| Toronto ↔ Ontario yield zero verified matches | Less real history on municipal assets | Keep Ontario as benchmarking source; still show Candidate matching UI/table; rely on Toronto inspection years + CONDITION |
| Feature Service Copy flaky | Ingestion blocked | Stage GeoJSON/CSV in Files; pipeline Copies from Files |
| DirectLake unavailable | Report connectivity friction | Import mode ADR; same Gold tables |
| Scope creep (SCD, multi-IFC, BC, ML) | Miss demo quality | Strict defer list in reference §18 |
| Geometry too heavy for Power BI | Map fails | Points/lat-lon only for MVP maps |
| Synthetic mistaken for real | Credibility risk | `IsSynthetic` everywhere + dashboard slicer + README |

---

## 15. Definition of done (MVP)

The MVP is done when **all** are true:

1. Data Factory pipeline lands Toronto + Ontario (+ IFC file) into Bronze without manual file hunting for the happy path.
2. Silver/Gold built only via Fabric notebooks on the published Environment.
3. No required local Python environment in README runbooks.
4. Dimensional model supports asset, inspection, maintenance, quality, BIM mapping, reconciliation.
5. Ontario links use documented matching statuses (no silent ID equality).
6. Synthetic rows are filterable and labelled.
7. IFC extraction path exists (live IfcOpenShell **or** documented fallback).
8. Power BI three pages work, including quality/BIM and freshness KPI.
9. Documentation and diagrams committed; secrets absent.
10. Project reference success criteria (§21.1) can be affirmed without exaggeration.

---

## 16. Suggested execution order for AI-assisted implementation

When building with Cursor (or similar), implement in this sequence and stop to verify after each block:

1. Repo skeleton + config YAML + `.gitignore`
2. Day 0 spike notes + Environment package doc
3. Bronze landing (Toronto, Ontario, IFC) + source register
4. `silver_asset` + naming/geometry helpers
5. Ontario matching module + real inspection/rehab silver tables
6. IFC notebook + BIM silver + mapping config
7. Synthetic maintenance gap-fill
8. Quality/quarantine/scores
9. Gold dims/facts + reconciliation
10. Data Factory full DAG
11. Power BI model + 3 pages
12. Tests/assertions + docs/diagrams + README

Do not start Power BI before Gold integrity checks pass.

---

## 17. Out of scope during this plan

Explicitly do **not** implement in this MVP window:

* BC or multi-province portfolios
* Local conda/venv runtime
* Full digital twin / 3D viewer
* Predictive deterioration models
* Multi-IFC federation / clash detection
* FME, streaming, elaborate CI/CD
* Production multi-environment promotion
* FHWA / Statistics Canada integration

---

## 18. Next action after approving this plan

Start **Day 0**:

1. Create Fabric workspace + Lakehouse.
2. Publish `env-infra-geo-bim` and run GeoPandas + IfcOpenShell spikes.
3. Capture Toronto and Ontario live schemas into the repo.
4. Commit repo skeleton + `fabric/environments/environment.yml` + config stubs.

Then proceed Day 1 Bronze ingestion.

---

**END OF IMPLEMENTATION PLAN**
