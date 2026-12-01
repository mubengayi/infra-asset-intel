# PROJECT REFERENCE DOCUMENT

# Infrastructure Asset Intelligence & Lifecycle Analytics Platform

**Project name:** Infrastructure Asset Intelligence Platform  
**Project subtitle:** An End-to-End Infrastructure Asset Information, BIM Integration, Data Engineering and Lifecycle Analytics Solution  
**Domain:** Civil Engineering / Infrastructure Asset Management / Digital Engineering  
**Initial asset focus:** Municipal Bridges and Culverts  
**Initial geographic focus:** City of Toronto / Ontario (Canadian municipal and provincial infrastructure)  
**Primary technology platform:** Microsoft Fabric (Lakehouse, Notebooks, Data Factory, OneLake)  
**Development approach:** AI-assisted software and data engineering  
**Target repository:** `infra_asset_intel`  
**Initial delivery target:** 4–5 days (approximately 28–35 development hours) — rich demonstrable MVP  
**Future roadmap:** BIM/IFC integration expansion, infrastructure digital twin and predictive maintenance

---

# 1. PROJECT VISION

## 1.1 Overview

Build an end-to-end Infrastructure Asset Intelligence Platform that demonstrates how a civil engineering consultancy or municipal infrastructure authority can integrate fragmented infrastructure asset information into a governed enterprise data platform.

The platform will focus initially on municipal bridges and culverts in the City of Toronto, enriched with Ontario provincial bridge condition and rehabilitation information where genuine relationships can be established.

It will integrate information from:

* GIS infrastructure inventories.
* Engineering asset registers.
* Bridge inspection and condition records (real public sources preferred).
* Maintenance and rehabilitation records (real rehab attributes where available; synthetic work orders only to fill gaps).
* BIM and CAD engineering deliverables, particularly IFC files (sample models for MVP).
* Infrastructure asset documentation and component information.

The platform will transform these disparate information sources into a common, governed infrastructure asset information model that supports asset management, engineering information governance, lifecycle analytics and operational decision-making.

The solution will use **Microsoft Fabric as the exclusive runtime and orchestration platform**: Fabric Environments and notebooks for Python (including GeoPandas and IfcOpenShell), Fabric Data Factory pipelines for ingestion and orchestration, SQL/PySpark for transformation, OneLake/Lakehouse for storage, and Power BI for analytics.

It will also demonstrate how BIM information can be connected to enterprise asset information using IFC GlobalIds and organisation-specific asset identifiers.

The architecture should provide a foundation for future infrastructure digital twins without requiring the initial implementation to become a full digital twin solution.

## 1.2 Core value proposition

The platform demonstrates the ability to connect engineering information with enterprise data platforms and transform fragmented engineering data into reliable operational intelligence.

It showcases the intersection of:

* Civil engineering and infrastructure asset management.
* Enterprise data architecture.
* Data engineering and integration (Fabric-native).
* BIM and engineering information management.
* Spatial data management.
* Data governance and quality.
* Business intelligence and analytics.
* Digital transformation.

The project should be presented as a practical demonstration of how engineering consultancies can modernise infrastructure information management.

## 1.3 Solution narrative

The solution integrates GIS, engineering inspection information, maintenance records and BIM/IFC component information into a governed Microsoft Fabric Lakehouse, providing asset managers with reliable information for condition assessment, maintenance planning, lifecycle analysis and decision-making — with Data Factory orchestration, data quality governance, and explicit BIM-to-asset traceability.

## 1.4 What the project is not

The initial project is not intended to be:

* A complete commercial asset management system.
* A structural engineering design application.
* A structural safety assessment tool.
* A complete BIM authoring or coordination platform.
* A full-scale 3D digital twin.
* A predictive engineering application requiring validated structural deterioration models.
* A multi-province GIS portfolio (BC and other regions are deferred unless they add material real-data richness).

It is an infrastructure asset information management and analytics platform with an extensible BIM integration architecture.

## 1.5 Central demonstration narrative

The engineering information integration journey is the centrepiece of the demo:

**GIS + Inspection + Maintenance + IFC/BIM**  
→ Fragmented engineering information  
→ Microsoft Fabric Lakehouse (Bronze → Silver → Gold)  
→ Governed Infrastructure Asset Information Model  
→ Asset IDs ↔ IFC GlobalIds ↔ Components ↔ Lifecycle records  
→ Infrastructure Asset Intelligence (Condition · Maintenance · Risk · Quality · Lifecycle analytics)

---

# 2. BUSINESS SCENARIO

## 2.1 Business problem

A municipal infrastructure authority manages hundreds of bridges, culverts and related structures.

Its infrastructure information is distributed across multiple systems and formats:

| Information source | Typical information |
| ----- | ----- |
| GIS inventories | Asset locations, coordinates, geographic boundaries, road networks |
| Asset registers | Asset identifiers, asset types, construction years, ownership |
| Engineering inspection systems | Inspection dates, condition ratings, defects, inspection history |
| Maintenance systems | Work orders, maintenance activities, repair dates, costs |
| Financial systems | Maintenance expenditure, budgets, capital planning |
| BIM/CAD deliverables | Bridge components, engineering properties, model identifiers, geometry |
| Engineering documents | Drawings, reports, specifications, inspection documentation |

These systems frequently operate independently.

Consequently, the organisation faces several information management challenges:

* Duplicate or inconsistent asset identifiers.
* Missing or incomplete asset attributes.
* Inconsistent asset naming conventions.
* Difficulty matching GIS assets with BIM components.
* Limited traceability between engineering models and asset registers.
* Inconsistent inspection and maintenance records.
* Missing historical maintenance information.
* Difficulty consolidating maintenance expenditure.
* Limited visibility into asset condition and maintenance backlogs.
* Difficulty determining whether asset information is complete and reliable.

## 2.2 Business objectives

The platform should address the following objectives:

1. Establish a consistent infrastructure asset inventory.
2. Integrate spatial and non-spatial infrastructure information.
3. Connect BIM/IFC engineering components to enterprise asset records.
4. Establish a common asset information model.
5. Identify missing, inconsistent and unreliable information.
6. Maintain data quality, lineage and source traceability.
7. Analyse asset condition and inspection history.
8. Identify assets requiring maintenance or further investigation.
9. Analyse maintenance expenditure and lifecycle information.
10. Provide consolidated decision-support information to infrastructure and asset managers.
11. Establish an extensible foundation for BIM integration and future digital twins.
12. Demonstrate governed, orchestrated enterprise data pipelines on Microsoft Fabric.

## 2.3 Why bridges and culverts?

Bridges and culverts are suitable initial asset classes because:

* They are recognisable infrastructure assets across engineering consultancies.
* They involve structural, geotechnical, transportation, materials and asset management disciplines.
* They combine GIS, engineering inspection, maintenance and financial information.
* They contain physical components that can be represented in BIM/IFC models.
* They support component-level asset information management.
* They provide a natural foundation for lifecycle analytics.
* They create a credible connection between civil engineering knowledge and enterprise data engineering.

The platform should initially focus on bridges, while allowing culverts and other infrastructure structures to be introduced through the asset type model.

---

# 3. BUSINESS QUESTIONS AND USE CASES

The solution must answer the following business questions.

| # | Business question | Capability demonstrated |
| ----- | ----- | ----- |
| 1 | What infrastructure assets does the organisation own or manage? | Asset information management |
| 2 | Where are the assets geographically? | GIS and spatial data integration |
| 3 | Which bridges have the poorest condition ratings? | Engineering asset analytics |
| 4 | Which bridges require priority inspections or maintenance? | Risk-based asset management |
| 5 | What maintenance expenditure is associated with each asset? | Financial and operational analytics |
| 6 | How complete, consistent and reliable is the asset information? | Data governance and data quality |
| 7 | Which BIM components are associated with each infrastructure asset? | BIM/IFC information integration |
| 8 | Can an engineering model component be traced to an enterprise asset record? | Information traceability |
| 9 | What is the historical maintenance and inspection profile of an asset? | Lifecycle information management |
| 10 | How does maintenance expenditure relate to asset condition over time? | Lifecycle analytics |
| 11 | Which assets have incomplete BIM or engineering information? | BIM information governance |
| 12 | What is the maintenance backlog and where should management attention be focused? | Capital planning and decision support |
| 13 | When did the last governed pipeline refresh complete, and did reconciliation succeed? | Operational data platform control |

Question 6 is particularly important. A dashboard is only as reliable as the information supporting it. The platform must therefore demonstrate how fragmented engineering information is transformed into trusted, governed information.

**Asset Information Quality** is a first-class product capability — not only a Power BI page. Completeness, validity, consistency and traceability form the narrative spine of the solution.

---

# 4. FUNCTIONAL SCOPE

## 4.1 Asset information management

The platform must:

* Ingest infrastructure asset inventory records.
* Maintain unique enterprise asset identifiers.
* Standardise asset types.
* Store asset location and geographic coordinates.
* Maintain construction year and asset age.
* Maintain asset ownership and administrative location.
* Associate inspection records with assets.
* Associate maintenance records with assets.
* Associate BIM components with assets.
* Support multiple source systems.
* Preserve source identifiers and lineage.

## 4.2 Engineering inspection information

The platform must support:

* Inspection dates.
* Next scheduled inspection dates.
* Inspection condition ratings.
* Bridge Condition Index (BCI), where available from real sources.
* Inspection history (prefer real historical BCI series where available).
* Inspection source information and methodology.
* Inspection data quality validation.
* Identification of overdue inspections.
* Identification of missing inspection information.

The system must preserve the original condition rating and its source methodology.

Different condition rating systems must not be assumed to be directly comparable.

## 4.3 Maintenance information

The platform must support:

* Maintenance work orders (synthetic where real work-order systems are unavailable).
* Real rehabilitation / major–minor rehab attributes from public datasets where available.
* Maintenance activity types.
* Maintenance dates.
* Maintenance costs (synthetic where not published).
* Contractor information (synthetic where not published).
* Work order urgency and status.
* Asset-to-maintenance relationships.
* Historical maintenance expenditure.
* Maintenance backlog analysis.

Example activities:

* Bridge deck resurfacing.
* Bearing replacement.
* Scour repair.
* Concrete repairs.
* Joint replacement.
* Structural rehabilitation.
* Routine inspection-related maintenance.

## 4.4 BIM/IFC information management

The platform must support an initial IFC integration capability.

Required functionality:

* Read an IFC file using IfcOpenShell in a Fabric notebook (Environment package).
* Extract IFC GlobalId.
* Extract IFC entity type.
* Extract component name.
* Extract relevant property sets.
* Extract material information where available.
* Extract component classification information where available.
* Export extracted information into structured Parquet/Delta tables in the Lakehouse.
* Associate IFC components with enterprise infrastructure assets.
* Maintain the relationship between AssetID and IFC GlobalId.
* Identify unmatched BIM components.
* Identify asset records without associated BIM components.
* Provide BIM-to-asset traceability reporting.

The initial implementation does not require a full BIM viewer.

**Day-0 spike:** Confirm IfcOpenShell installs and runs in the published Fabric Environment. If installation fails, document the limitation and use a committed sample extraction Parquet as a fallback — but prefer getting IfcOpenShell working in Fabric.

## 4.5 Data governance

The platform must implement:

* Asset identifier validation.
* Duplicate detection.
* Required-field validation.
* Domain and data type validation.
* Geospatial validation.
* Inspection date validation.
* Condition rating validation.
* IFC identifier validation.
* BIM-to-asset mapping validation.
* Source-to-target reconciliation.
* Record-level lineage.
* Data quality logging.
* Quarantine handling.
* Asset information completeness scoring (completeness, validity, consistency, traceability dimensions).

## 4.6 Analytics and reporting

The platform must provide consolidated information for:

* Infrastructure inventory.
* Asset condition (Toronto published + BCI-derived category, kept separate).
* Inspection status.
* Maintenance expenditure.
* Maintenance backlog.
* Asset age.
* Geographic distribution.
* BIM component traceability.
* Asset information completeness.
* Data quality exceptions.
* Pipeline freshness and reconciliation status (operational control).

## 4.7 Operational control (MVP)

Demonstrate enterprise platform awareness with a thin operational layer:

* Pipeline run metadata (run ID, start/end, status).
* Source-to-target reconciliation snapshots per source.
* Last successful Gold refresh timestamp surfaced on the Power BI overview page.
* Failure path awareness in Data Factory (retry + documented failure branch).

---

# 5. TECHNOLOGY STACK

## 5.1 Recommended technology

| Component | Technology | Priority |
| ----- | ----- | ----- |
| Runtime | Microsoft Fabric notebooks + published Environment | Essential |
| Orchestration | Microsoft Fabric Data Factory pipelines | Essential |
| Data extraction / engineering | Python in Fabric notebooks | Essential |
| Data manipulation | Pandas | Essential |
| Spatial processing | GeoPandas, Shapely, pyproj (Fabric Environment) | Essential |
| BIM/IFC extraction | IfcOpenShell (Fabric Environment) | Essential (spike Day 0) |
| Data interchange | CSV, GeoJSON, JSON, Parquet | Essential |
| Data storage | Microsoft Fabric Lakehouse / OneLake | Essential |
| Data transformation | Python, SQL, PySpark in Fabric | Essential |
| Storage format | Delta tables / Parquet; geometry as WKT/WKB + lat/lon + CRS metadata | Essential |
| Data modelling | Dimensional modelling / Star schema | Essential |
| Data quality | Python validation rules, SQL, PySpark | Essential |
| Spatial representation | GeoJSON, WGS84, GeoPandas | Essential |
| Business intelligence | Power BI (prefer DirectLake on Gold) | Essential |
| Analytics | DAX | Essential |
| GIS visualisation | Power BI Azure Maps or ArcGIS visuals; simplified geometries for maps | Essential |
| Configuration | YAML/JSON in Lakehouse Files | Essential |
| Architecture diagrams | Draw.io or Excalidraw | Essential |
| Version control | Git / GitHub | Essential |
| BIM standard | buildingSMART IFC | Essential |
| Information management | ISO 19650-inspired practices | Essential design principle |
| Local Python / conda / venv | Not used for MVP development or runtime | Excluded |
| GIS desktop platform | QGIS or ArcGIS | Optional (outside Fabric) |
| 3D model visualisation | IFC viewer / Autodesk / Bentley tools | Phase 3 |
| Predictive analytics | Python machine learning | Phase 4 |
| Additional geographies (e.g. BC) | Deferred unless real inspection/maintenance/IFC richness warrants | Deferred |

## 5.2 Technology selection principles

Do not introduce technologies simply because they are available.

The initial platform should concentrate on:

* Microsoft Fabric (Lakehouse, Notebooks, Environment, Data Factory, OneLake).
* Python in Fabric (Pandas, GeoPandas, IfcOpenShell).
* SQL / PySpark.
* Power BI.
* GeoJSON and spatial processing.
* IFC / IfcOpenShell.

These technologies are sufficient to demonstrate a credible end-to-end solution.

Use Fabric's medallion architecture to organise data processing and progressively improve data quality.

**Do not require a separate local Python environment.** All extraction, geospatial processing, IFC parsing, synthetic generation and validation run in Fabric notebooks attached to a published Environment. Prefer Environment packages over session `%pip` so Data Factory notebook activities remain reproducible.

## 5.3 Fabric Environment packages (MVP)

Publish a Fabric Environment that includes at least:

* `geopandas`
* `shapely`
* `pyproj`
* `fiona` or `pyogrio`
* `ifcopenshell` (validate in Day-0 spike)
* supporting libraries as required (`pandas` is typically available; pin versions in Environment)

Attach the Environment to all production notebooks used by pipelines.

## 5.4 Architecture decision records (locked for MVP)

| Decision | Choice | Rationale |
| ----- | ----- | ----- |
| Runtime | Fabric notebooks + Environment only | Avoid dual local/cloud environments; portfolio demonstrates Fabric fluency |
| Orchestration | Data Factory Essential in MVP | Shows enterprise ingestion and scheduling, not only ad-hoc notebooks |
| Primary inventory | City of Toronto Bridge Structures | Rich GIS + condition + inspection-year attributes; Canadian municipal credibility |
| Inspection enrichment | Ontario Bridge Conditions | Real multi-year BCI history and rehab attributes; use only with documented matching rules |
| BC / other regions | Deferred | Open BC structure layers are primarily GIS inventory without comparable open inspection/maintenance/IFC depth |
| Geometry in Delta | WKT/WKB + lat/lon + CRS metadata | Portable across Spark/Python/Power BI without native GIS column types |
| Power BI mode | DirectLake preferred | Lakehouse-native; document Import fallback if needed |
| Synthetic data | Gap-fill only; always labelled | Maximise real public data; never imply synthetic records are official |

---

# 6. DATA SOURCES

The platform must support both public real-world information and clearly identified synthetic demonstration data. **Prefer real data wherever it exists.** Synthetic records are permitted only to fill operational gaps (e.g. detailed work orders, costs, contractors) and must be explicitly labelled.

## 6.1 Primary infrastructure inventory: City of Toronto Bridge Structures

**Baseline inventory dataset: City of Toronto Bridge Structure (ArcGIS Feature Service).**

Source: City of Toronto Open Data / ArcGIS REST FeatureServer (Bridge Structure layer).

Reference endpoint (verify current before implementation):  
`https://gis.toronto.ca/arcgis/rest/services/cot_geospatial24/FeatureServer/3`

Expected attributes (confirm against live schema; do not invent fields):

* `STR_ID` — structure identifier.
* `STR_TYPE`, `STR_USE`, `CATEGORY` — structure classification.
* `LOC_DESC` — location description.
* `YEAR_BUILT` — construction year.
* `CONDITION` — published condition category (e.g. Good / Fair / Poor).
* `LAST_INSP`, `NEXT_INSP`, `VALI_YEAR` — inspection year fields.
* `CON_AGENCY`, `CON_METHOD` — ownership / construction context.
* `WARD_NO`, `WARD_NAME` — administrative location.
* `LONGITUDE`, `LATITUDE`, `X`, `Y` — coordinates.
* `PHOTO_THUM`, `PHOTO_MAIN` — photo URLs where present.
* Point geometry.

Coverage includes bridges (span ≥ 3 m), culverts (opening ≥ 3 m) and elevated components of the F.G. Gardiner Expressway within Toronto, across City, MTO, TTC, Metrolinx and other owners as published.

Use the actual downloaded dataset schema as the source of truth.

## 6.2 Ontario Bridge Conditions (real inspection / BCI history)

Source: Ontario Ministry of Transportation / Ontario Open Data Catalogue — Bridge conditions.

Dataset provides OSIM-aligned Bridge Condition Index information, including multi-year BCI columns and rehabilitation attributes.

Expected contribution (confirm against published CSV / data dictionary):

* Site / structure ID.
* Structure name, highway, owner, region/county.
* Latitude / longitude.
* Category, type, material, year built.
* Last major / minor rehab dates.
* Last inspection date.
* Current BCI and historical yearly BCI values (approximately 2000–2020 in the referenced release).

**Integration rules (mandatory):**

1. Do **not** assume Ontario `ID (SITE N°)` equals Toronto `STR_ID`.
2. Treat Ontario as a separate Bronze source.
3. Create Silver/Gold links only where a documented matching method succeeds (e.g. spatial proximity within a defined tolerance **and/or** owner + name heuristics for MTO assets inside Toronto).
4. Record `MappingMethod`, `MappingStatus`, and `MappingConfidence` for every link.
5. Preserve Ontario methodology separately in `DimCondition` / fact grain — do not conflate Toronto CONDITION categories with Ontario BCI scores.
6. Unmatched Ontario records may remain as a provincial benchmarking / lineage demonstration set, clearly separated from the Toronto enterprise inventory unless matched.

Ontario **last major/minor rehab** fields should be landed as real maintenance/rehab events where assets are matched — reducing reliance on synthetic maintenance for those assets.

## 6.3 BC and other municipal/provincial datasets — deferred

BC Data Catalogue highway/road structure layers and municipal open inventories were evaluated for MVP enrichment.

**Decision:** Do **not** include BC (or additional municipalities) in the MVP unless a source is later shown to provide materially richer **real** inspection, maintenance and/or IFC-linked information — not merely additional GIS points.

Adapters should still be designed so a future region can be added without redesigning the Gold asset model. Naming and keys must not be Toronto-hard-coded in Gold.

## 6.4 Datasets explicitly out of MVP scope

| Source | Reason for deferral |
| ----- | ----- |
| Statistics Canada – Bridge and Tunnel Asset Condition | National context only; not asset-grain for Toronto MVP |
| FHWA National Bridge Inventory | Different country/schema; requires separate profile |
| Yukon / other sparse inventories | Limited inspection/maintenance depth for this MVP |

## 6.5 IFC sample data

Source: buildingSMART sample IFC files (prefer IFC4 / IFC 4.3 infrastructure or bridge-related samples where available).

No publicly available IFC models are assumed for specific Toronto bridges. The MVP demonstrates the **integration architecture** using a sample IFC file plus an explicit mapping table to selected enterprise assets.

Potential extracted information:

* IfcBridge (where present in the sample schema).
* IfcElement and relevant component subtypes.
* GlobalId, Name, Description, Object type.
* Property sets, material associations, classifications.

Do not assume every sample contains IfcBridge. Document schema version and limitations. A building sample may validate the extraction pipeline if a bridge model is unavailable.

## 6.6 Maintenance records — real rehab first, synthetic gap-fill

**Priority 1 — Real:** For Toronto assets matched to Ontario records, materialise maintenance/rehab fact rows from Ontario `LAST MAJOR REHAB` / `LAST MINOR REHAB` (and related attributes), labelled as real public rehab attributes (`IsSynthetic = false`, source = Ontario Bridge Conditions).

**Priority 2 — Synthetic work orders:** Generate simulated maintenance work orders in a Fabric notebook for portfolio completeness (costs, contractors, urgency, multi-year activity mix), linked to real Toronto `STR_ID`-based enterprise AssetIDs.

Rules:

* Clearly identify synthetic records (`IsSynthetic = true`).
* Do not imply generated work orders represent actual municipal maintenance activities.
* Prefer real rehab attributes over synthetic duplicates for the same asset/date where both exist.

## 6.7 Synthetic inspection records — minimise

Toronto already provides CONDITION + inspection years. Ontario provides multi-year BCI history for matched/provincial assets.

Generate synthetic inspections **only** where needed to demonstrate multi-event history for assets that lack real historical rows — and label them clearly. Prefer deriving FactInspection from real Toronto and Ontario fields first.

## 6.8 Data source register

Create a data source register containing:

* Source ID.
* Source name.
* Source organisation.
* Dataset description.
* Source URL.
* Geographic coverage.
* Data format.
* Refresh frequency, if known.
* Extraction date.
* Source licence.
* Real/synthetic classification.
* Known limitations.
* Available identifiers.
* Intended destination tables.
* Matching rules (for cross-source links).

---

# 7. END-TO-END TECHNICAL ARCHITECTURE

## 7.1 Logical architecture

```text
SOURCE SYSTEMS
  1. Toronto Bridge Structures (ArcGIS / Open Data)
  2. Ontario Bridge Conditions (CSV / Open Data)
  3. Sample IFC file(s)
  4. Synthetic maintenance / inspection gap-fill (Fabric notebook)

FABRIC DATA FACTORY (orchestration)
  Copy activities → Bronze files/tables
  Notebook activities → cleanse, geo, IFC, quality, gold
  Schedule + retry + failure branch
  Parameters into notebooks; optional exit values for branching

MICROSOFT FABRIC LAKEHOUSE / ONELAKE
  Bronze — raw preserved sources + ingestion metadata
  Silver — cleaned, conformed, validated, quarantined
  Gold — dimensional model + quality + reconciliation metrics

ANALYTICS
  Power BI on Gold (DirectLake preferred)
  Overview · Condition & Maintenance · Information Quality & BIM Governance
  Operational freshness / reconciliation KPIs

FUTURE
  Full BIM/IFC · 3D visualisation · Digital twin · Predictive maintenance
```

## 7.2 Architecture principles

The implementation must:

1. Separate ingestion from transformation.
2. Preserve raw source information.
3. Avoid modifying source identifiers.
4. Maintain traceability from source to final analytical records.
5. Use reusable source-specific ingestion notebooks/modules.
6. Use a common enterprise asset information model.
7. Separate actual, synthetic and derived data.
8. Apply data quality validation at appropriate processing stages.
9. Maintain explicit BIM-to-asset relationships.
10. Support incremental ingestion design (batch acceptable for MVP).
11. Avoid hard-coded source-specific business logic in the Gold layer.
12. Document architecture decisions and trade-offs.
13. Run all Python workloads in Fabric (no local venv dependency).
14. Orchestrate MVP end-to-end with Data Factory.

## 7.3 Medallion architecture

### Bronze: Raw source data

Purpose: Preserve source information as received.

Store:

* Raw Toronto GIS inventory (GeoJSON/Parquet/files as landed).
* Raw Ontario bridge conditions CSV.
* Raw IFC file(s) and/or raw IFC extraction output.
* Raw synthetic generation outputs (still preserved as landed files).
* Source metadata and ingestion metadata.

Requirements:

* Preserve source field names.
* Preserve source identifiers.
* Capture ingestion timestamp, pipeline run ID, source name, file/reference.
* Avoid destructive transformations.

### Silver: Cleaned and conformed information

Purpose: Establish trusted, standardised engineering information.

Transformations include:

* Data type standardisation.
* Asset identifier standardisation (enterprise AssetID; preserve SourceAssetID).
* Duplicate detection.
* Missing-value identification.
* Coordinate validation and CRS transformation to EPSG:4326 for analytics (preserve original CRS metadata).
* Date validation.
* Condition rating validation by source methodology.
* Asset type standardisation.
* BIM component normalisation.
* IFC identifier validation.
* BIM-to-asset mapping.
* Toronto–Ontario candidate matching with explicit status.
* Data quality logging and quarantine processing.

Spatial requirements:

* Preserve the original coordinate reference system metadata.
* Standardise analytics coordinates to EPSG:4326 (WGS84).
* Store geometry as WKT and/or WKB plus latitude/longitude columns.
* Do not assume all Canadian datasets use the same CRS.

Naming requirements:

Use an ISO 19650-inspired asset naming and information management convention.

Example:

`ON-TOR-BRG-00412-DECK`

Where:

* ON-TOR = geographic / organisational scope (Ontario — Toronto).
* BRG = bridge asset class.
* 00412 = asset reference.
* DECK = component identifier.

This is an example portfolio convention, not an official ISO 19650 identifier.

### Gold: Business-ready information

Purpose: Provide consistent data structures for analytics and decision support.

Store:

* Asset dimensions.
* BIM component dimensions.
* Inspection facts (real-first).
* Maintenance facts (real rehab + synthetic work orders).
* Asset quality metrics.
* Asset condition metrics (Toronto Condition + BCI ConditionCategory, kept separate).
* Maintenance and lifecycle analytics.
* Reconciliation and pipeline freshness metrics.

Use a dimensional model with clearly defined business keys and surrogate keys.

## 7.4 Target Data Factory pipeline shape

Suggested MVP pipeline (activities may be combined where practical):

1. **Copy** Toronto Feature Service / exported GeoJSON → Bronze.
2. **Copy** Ontario Bridge Conditions CSV → Bronze.
3. **Copy** IFC sample file → Bronze Files.
4. **Notebook** — inventory + geo cleanse (GeoPandas) → Silver assets.
5. **Notebook** — Ontario cleanse + candidate matching → Silver inspections / rehab.
6. **Notebook** — IFC extract (IfcOpenShell) → Silver BIM components.
7. **Notebook** — synthetic gap-fill generation (labelled).
8. **Notebook** — data quality + quarantine + quality scores.
9. **Notebook** / **Spark SQL** — Gold dimensional model + mapping tables.
10. Optional: semantic model refresh; on-failure notification branch; retries on notebook activities.

---

# 8. BIM / IFC INTEGRATION

## 8.1 Strategic purpose

BIM integration is a core architectural capability of this project.

Engineering consultancies receive information from design and construction teams in different formats.

A key challenge is connecting BIM model information to enterprise asset registers, GIS inventories and operational asset management systems.

The platform should demonstrate how this can be achieved through IFC extraction and structured asset information mapping.

## 8.2 IFC technology

Use:

* buildingSMART IFC standard.
* IFC4 or another suitable supported IFC schema version (prefer IFC 4.3 relevance to infrastructure where a sample exists).
* IfcOpenShell in a Fabric Environment.
* Python / Pandas in Fabric notebooks.
* Parquet / Delta in the Lakehouse.

IFC is a vendor-neutral, machine-interpretable standard for built asset information.

The implementation should identify the actual IFC schema version used by each sample model.

## 8.3 IFC extraction

Create a Fabric notebook (and optional shared module), e.g.:

`nb_extract_ifc_metadata.ipynb`

Responsibilities:

1. Open the IFC file from Lakehouse Files.
2. Identify the IFC schema version.
3. Extract model objects.
4. Extract GlobalId, IfcType, Name, Description, ObjectType.
5. Extract relevant property sets (dynamic; do not assume fixed properties).
6. Extract material and classification references where available.
7. Extract relevant spatial containment or decomposition relationships where practical.
8. Write results to Bronze/Silver Delta or Parquet.
9. Record source IFC file metadata and pipeline run ID.

Example extraction fields:

| Field | Description |
| ----- | ----- |
| GlobalId | Unique IFC object identifier |
| IfcType | IFC entity type |
| Name | Object name |
| Description | Object description |
| ObjectType | IFC object type |
| PropertySetName | Property set name |
| PropertyName | Property name |
| PropertyValue | Property value |
| MaterialName | Associated material, where available |
| SourceIFCFile | Original IFC file |
| IFCSchemaVersion | IFC schema version |

## 8.4 BIM component information

Support component-level categories such as deck, pier, abutment, bearing, girder, foundation and other structural elements.

Map actual IFC entities and classifications to enterprise component categories using a documented mapping configuration in Lakehouse Files (`config/ifc_mapping.yaml`).

## 8.5 Asset-to-BIM mapping

**An IFC GlobalId is not automatically the same as an organisation's asset identifier.**

Maintain an explicit mapping:

`AssetID → IFC GlobalId → IFC Component → Inspection Records → Maintenance Records`

Example (illustrative):

* Enterprise Asset ID: `ON-TOR-BRG-00412`
* Component ID: `ON-TOR-BRG-00412-DECK`
* BIM GlobalId: extracted from the IFC model

## 8.6 BIM mapping architecture

Table: `BridgeAssetBIMMapping`

Suggested fields:

* AssetBIMMappingKey, AssetKey, AssetID, BIMComponentKey, GlobalId.
* ComponentCategory, MappingMethod, MappingStatus, MappingConfidence.
* MappingSource, ValidFrom, ValidTo, IsCurrent, CreatedDate.

Possible mapping statuses: Verified (manual overrides only), Candidate (automatic rules), Unmatched (Toronto-complete). Rejected / RequiresReview reserved for future review workflows.

Do not treat name similarity alone as a verified mapping. Initial mappings may be a manually maintained config file; candidate matching can follow.

## 8.7 BIM information governance

Identify:

* IFC components with valid GlobalIds.
* Components without required identifiers.
* Mapped vs unmapped BIM components.
* Assets without BIM relationships.
* Duplicate or conflicting mappings.
* Missing required component properties.

Provide a BIM-to-asset lineage view in Power BI.

## 8.8 IFC limitations

The initial IFC implementation is an information extraction and integration exercise.

It does not require full geometry reconstruction, BIM authoring, model federation, clash detection, detailed structural analysis or full coordination workflows.

---

# 9. ENTERPRISE DATA MODEL

## 9.1 Modelling approach

Use a dimensional model based on a star schema.

The model should support:

* Asset-level reporting.
* Component-level reporting.
* Historical inspections.
* Maintenance transactions.
* Spatial analytics.
* Data quality reporting.
* BIM integration.
* Operational reconciliation metrics.

Use surrogate keys for enterprise dimensions and preserve source business keys.

## 9.2 Core dimensions

### DimAsset

Purpose: Master infrastructure asset information.

Suggested fields:

* AssetKey, AssetID, SourceAssetID, AssetName.
* AssetType, AssetSubType, Owner (from Toronto CON_AGENCY; no ManagingOrganisation).
* ConstructionYear, Latitude, Longitude.
* GeometryWKT (and/or GeometryWKB), CoordinateReferenceSystem.
* Condition (Toronto published as-is), ConditionCategory (BCI if matched else normalised Toronto → Good/Fair/Poor/Unknown), CurrentBCI.
* MaterialType, SpanLength, LocationKey, AssetStatus.
* SourceSystemKey, CreatedDate, ModifiedDate.

### DimBIMComponent

* BIMComponentKey, GlobalId, IfcType, ComponentName, ComponentCategory.
* ComponentDescription, ObjectType, MaterialName.
* IFCSchemaVersion, SourceIFCFile, PropertySetReference, SourceSystemKey.

### DimDate

* DateKey, Date, Day, Month, MonthName, Quarter, Year, FinancialYear, WeekNumber.

### DimLocation

* LocationKey, Country, Province, Municipality, Region, District.
* Latitude, Longitude, CoordinateReferenceSystem.

### DimAssetType

Examples: Bridge, Culvert, Elevated roadway structure, Other structure.

### DimCondition

* ConditionKey, ConditionValue, ConditionDescription.
* MinimumValue, MaximumValue, SourceMethodology.
* BCI bands: Good ≥70, Fair 60–69, Poor 0–59, plus Unknown member (`ConditionKey = 0`).

Toronto published CONDITION lives on `DimAsset[Condition]` separately — do not conflate with BCI-derived `DimAsset[ConditionCategory]`.

## 9.3 Core fact tables

### FactInspection

* InspectionKey, AssetKey, InspectionDateKey, NextInspectionDateKey.
* InspectionType, ConditionRating, BCI, Condition, ConditionKey, InspectionStatus.
* InspectionSource, SourceRecordID.

### FactMaintenance

* MaintenanceKey, AssetKey, BIMComponentKey (nullable), MaintenanceDateKey.
* WorkOrderID, Activity, Cost (from Cost_SYN enrichment), Contractor, Urgency, Status.
* CostIsSynthetic, SourceRecordID, MaintenanceRecordType (`RehabAttribute` | `WorkOrder`).

### FactAssetQuality

* AssetQualityKey, AssetKey, QualityCheckKey.
* MissingFields, ValidationStatus, QualityScore.
* CompletenessScore, ValidityScore, ConsistencyScore, TraceabilityScore (where implemented).
* EvaluationDateKey, SourceSystemKey.

### FactAssetConditionHistory

Optional where historical condition snapshots need a dedicated grain (especially Ontario yearly BCI).

* ConditionHistoryKey, AssetKey, InspectionDateKey.
* ConditionValue (BCI), Condition, ConditionKey, SourceRecordID.

### FactMaintenanceCost

Implement only if financial transactions are materially different from FactMaintenance. Avoid duplicating costs across facts without a clear aggregation strategy. **MVP may keep costs on FactMaintenance only.**

### FactPipelineReconciliation (operational)

* ReconciliationKey, PipelineRunId, SourceSystemKey, ProcessDateKey.
* SourceCount, IngestedCount, AcceptedCount, RejectedCount, DuplicateCount, GoldCount.
* RunStatus, LastSuccessfulRefreshTimestamp.

## 9.4 Additional mapping and governance tables

* `BridgeAssetBIMMapping` — enterprise assets ↔ BIM components.
* `BridgeAssetSourceMapping` — enterprise assets ↔ source-system identifiers (Toronto, Ontario, …).
* `DataQualityLog` — validation outcomes.
* `DataQuarantine` — rejected or unresolved records.
* `SourceSystem` — source system metadata.
* `DataSourceRegister` — external datasets and files.
* `AssetIdentifierHistory` — optional SCD-style identifier history (defer elaborate SCD if time-constrained).

## 9.5 Modelling principles

Implement:

* Surrogate keys and business keys.
* Referential integrity.
* Source-system identifiers and record-level lineage.
* Effective dates where required.
* Explicit handling of missing and unknown values.
* Historical inspection records.
* Component-to-asset relationships.
* Separation of transaction facts and reference dimensions.
* No automatic combining of incompatible condition methodologies.

Document the reasons for modelling decisions.

---

# 10. DATA ENGINEERING AND DATA QUALITY

## 10.1 Data ingestion (Fabric-native)

Develop modular Fabric notebooks (and shared `.py` modules in Lakehouse Files where useful):

* `nb_ingest_toronto_inventory`
* `nb_ingest_ontario_bridge_conditions`
* `nb_extract_ifc_metadata`
* `nb_generate_synthetic_maintenance` (gap-fill)
* `nb_generate_synthetic_inspections` (gap-fill only)
* `nb_silver_conform_assets`
* `nb_data_quality`
* `nb_gold_dimensional_model`

Data Factory Copy activities land files/tables into Bronze; notebooks perform engineering.

Responsibilities:

* Read source data from Bronze / external endpoints via Copy.
* Capture source metadata and pipeline run ID.
* Validate file formats and expected schema (after inspecting real schemas).
* Preserve source identifiers.
* Capture extraction timestamps.
* Record ingestion results / reconciliation counts.
* Write raw data to Bronze without destructive transforms.

## 10.2 Data validation rules

Implement validation checks for:

| Validation | Example |
| ----- | ----- |
| Required asset identifier | AssetID / SourceAssetID cannot be null |
| Asset identifier uniqueness | Duplicate asset identifiers flagged |
| Construction year | Must be within an acceptable historical range |
| Geographic coordinates | Must be valid for the applicable CRS |
| Inspection date | Must be valid |
| Future inspection date | Checked against business rules |
| Condition rating | Must fall within the source-defined range / domain |
| Maintenance cost | Non-negative unless explicitly justified |
| IFC GlobalId | Must meet applicable IFC identifier requirements |
| BIM mapping | Must reference valid asset and component records |
| Foreign keys | Must reference valid dimensions |
| Asset type | Must belong to an approved classification |
| Cross-source match | Toronto–Ontario links require documented method + status |

Rules must be configurable (Lakehouse `Files/config/data_quality_rules.yaml`).

Do not apply one condition range to all source systems.

## 10.3 Data quarantine

Invalid records should not silently disappear.

Implement `DataQualityLog` and `DataQuarantine` with fields such as:

* QualityLogKey, SourceSystem, SourceRecordID, AssetID.
* ValidationRule, Severity, ErrorDescription.
* ProcessingStage, DetectedDate, ResolutionStatus, PipelineRunId.

Severity levels: Critical, High, Medium, Low.

## 10.4 Source-to-target reconciliation

Document and persist:

* Source record count.
* Ingested record count.
* Accepted / rejected / duplicate counts.
* Transformed and final Gold counts.

Provide reconciliation metrics per source and surface them in Power BI / FactPipelineReconciliation.

## 10.5 Data lineage

Maintain traceability from:

Original source file or system → Bronze → Silver → Gold → Power BI.

For BIM:

IFC file → Extracted IFC object → BIM component → Asset/BIM mapping → inspection or maintenance analytics.

## 10.6 Incremental ingestion

Design for incremental ingestion. MVP may use full batch loads.

Future: modified-date detection, file version tracking, incremental loads, duplicate prevention, reprocessing, historical snapshots, idempotent ingestion.

## 10.7 Asset Information Quality Score

Implement an asset information completeness and quality score between 0 and 100.

Initial proposed methodology:

| Data quality rule | Weight |
| ----- | ----: |
| Asset ID exists and is unique | 25% |
| Geographic coordinates are valid | 20% |
| Construction year is available | 15% |
| Condition information is available | 20% |
| Inspection dates are valid | 20% |
| **Total** | **100%** |

Scoring should be configurable. If a criterion is not applicable, document score handling.

This is a portfolio methodology, not an official engineering or ISO standard.

Distinguish where possible:

* Completeness — is required information present?
* Validity — does it satisfy validation rules?
* Consistency — does it agree across sources?
* Traceability — can it be traced to its source?

## 10.8 Illustrative data quality results

Dashboard metrics must be calculated from loaded data. Any example percentages in documentation are illustrative only.

---

# 11. ASSET RISK AND MAINTENANCE PRIORITISATION

## 11.1 Decision (MVP)

**Composite risk / priority screening is out of scope for MVP.**  
`FactAssetRiskScreen` and weighted priority scores are **not** implemented.

Portfolio attention uses the underlying fields directly:

* Toronto published `Condition` and BCI-derived `ConditionCategory` / `CurrentBCI`.
* Overdue / upcoming inspections.
* Maintenance spend and rehab attributes.
* Information quality score.

Do not invent a replacement composite score without an explicit future ADR.

## 11.2 Inputs (for analysis / future, not a single score)

* Condition rating / BCI (by source methodology — keep separate).
* Inspection status and overdue inspection status.
* Asset age.
* Maintenance / rehab history.
* Maintenance backlog.
* Information quality.

## 11.3 Former scoring approach (superseded)

Earlier drafts proposed a configurable 0–100 weighted score (condition 50% / inspection 25% / age 15% / maintenance 10%). That design is **withdrawn** for MVP — see ADR-011.

Document assumptions, normalisation, weighting, thresholds and limitations.

Do not imply the score measures structural failure probability.

## 11.4 Risk categories

Example: High / Medium / Low priority. Thresholds configurable and documented.

## 11.5 Maintenance analytics

Analyse:

* Maintenance expenditure by asset and activity.
* Historical expenditure and backlog / deferred maintenance (assumption-based).
* Upcoming maintenance.
* Expenditure versus condition trends.
* Activity by BIM component where mappings exist.

---

# 12. POWER BI DASHBOARD

## 12.1 Report structure

Three pages, retaining engineering analytics and data quality emphasis with BIM governance.

### Page 1 — Infrastructure Asset Overview and Capital Planning

Purpose: Executive view of the infrastructure portfolio.

KPIs:

* Total assets.
* Average asset condition (only where comparable; otherwise segmented by methodology).
* Assets requiring attention.
* Overdue inspections.
* Total maintenance expenditure.
* Deferred maintenance backlog (documented assumptions).
* High-priority structures.
* Last successful data refresh / reconciliation status.
* Total replacement value only if defensible data or explicitly documented assumptions exist.

Visualisations:

* Geographic distribution (Azure Maps / ArcGIS visual).
* Map coloured by condition or management priority (simplified geometries).
* Condition distribution, assets by age, condition by asset type.
* Asset count by ward/municipality.
* Maintenance expenditure by asset.
* Condition versus maintenance trend where data supports it.

### Page 2 — Asset Condition, Risk and Maintenance Prioritisation

Purpose: Help asset managers identify assets requiring further investigation or maintenance planning.

Visualisations:

* Assets ranked by maintenance priority.
* Condition versus age.
* Maintenance expenditure and backlog.
* Upcoming and overdue inspections.
* Maintenance activity distribution.
* Historical inspection / BCI trends (real Ontario history where matched).
* Asset condition history.

Clearly label the score as a management screening indicator, not a structural safety assessment.

### Page 3 — Engineering Information Quality and BIM Governance

Purpose: Engineering information management and BIM-to-asset traceability.

Visualisations:

* Asset information completeness and quality dimensions.
* Missing identifiers, invalid coordinates, missing inspection dates, duplicates.
* Source-to-target reconciliation.
* Data quality exceptions / quarantine.
* IFC components extracted; GlobalIds linked; unmatched components; assets without BIM.
* Mapping status and required BIM property completeness.

## 12.2 Power BI implementation

Use:

* Power BI semantic model on Fabric Gold tables.
* DAX measures.
* **DirectLake preferred**; document Import fallback.
* Azure Maps or ArcGIS visual where available.
* Simplified geometries / lat-lon for map performance.

## 12.3 KPI rules

All metrics must be calculated from actual loaded data. Clearly distinguish real vs synthetic underlying rows in tooltips or filters where relevant.

---

# 13. FOUR-TO-FIVE-DAY IMPLEMENTATION PLAN

## 13.1 Delivery objective

Produce a rich, demonstrable end-to-end MVP within approximately 28–35 hours of development effort.

The objective is not production readiness. The objective is to demonstrate:

* Fabric-native engineering data pipelines (no local Python environment).
* Data Factory orchestration.
* A functional Fabric Lakehouse (Bronze / Silver / Gold).
* A documented asset information model.
* Real Toronto + Ontario data integration with honest matching rules.
* Data quality validation and operational reconciliation.
* IFC extraction and asset mapping.
* A three-page Power BI dashboard.
* Professional GitHub documentation.

## 13.2 Day 0 — Environment and spikes (2–3 hours)

1. Create Fabric workspace + Lakehouse.
2. Publish Fabric Environment (GeoPandas stack + IfcOpenShell spike).
3. Confirm Toronto Feature Service schema and Ontario CSV schema.
4. Select IFC sample; confirm schema version.
5. Record spike outcomes in `docs/design-decisions.md` (to be created during implementation).

## 13.3 Day 1 — Ingestion and Bronze (6–7 hours)

1. Data Factory Copy: Toronto inventory → Bronze.
2. Data Factory Copy: Ontario conditions → Bronze.
3. Land IFC sample into Lakehouse Files.
4. Notebook: schema profiling + source register entries.
5. Notebook: GeoPandas inventory landing validation.
6. Document real vs synthetic strategy.

Deliverables: Bronze tables/files, source register draft, working Copy activities.

## 13.4 Day 2 — Silver, quality, IFC (7–8 hours)

1. Silver asset conform (IDs, CRS, types, geometry WKT/WKB).
2. Ontario cleanse + candidate matching to Toronto (documented rules).
3. Fact-ready inspection rows from real fields.
4. Rehab attribute → maintenance facts for matched assets.
5. Synthetic work-order gap-fill (labelled).
6. IFC extraction notebook → BIM components.
7. Data quality rules, quarantine, quality scores.
8. Wire notebook activities into Data Factory after Copy.

Deliverables: Silver tables, quality logs, IFC extract, initial BIM mapping config.

## 13.5 Day 3 — Gold model (6–7 hours)

1. DimAsset, DimLocation, DimAssetType, DimCondition, DimDate.
2. DimBIMComponent.
3. FactInspection, FactMaintenance, FactAssetQuality.
4. FactAssetConditionHistory where Ontario yearly BCI is used.
5. BridgeAssetBIMMapping + BridgeAssetSourceMapping.
6. FactPipelineReconciliation.
7. Risk / prioritisation score fields or Gold table.
8. End-to-end pipeline run (Copy → notebooks → Gold).

Deliverables: Star schema in Gold, successful orchestrated run, reconciliation metrics.

## 13.6 Day 4 — Power BI and hardening (6–7 hours)

1. Connect Power BI to Gold (DirectLake if available).
2. Semantic model + DAX.
3. Build three report pages including operational freshness KPI.
4. Spatial visuals; BIM traceability.
5. Validate KPIs against Gold counts.
6. Automated/notebook assertion tests for critical rules.
7. Architecture + data model diagrams.

## 13.7 Day 5 (buffer / polish) — Documentation and demo (4–6 hours)

1. README, data dictionary, lineage, limitations, ADRs.
2. Dashboard and Lakehouse screenshots.
3. Repository cleanup (no secrets).
4. 3–5 minute walkthrough recording (optional but recommended).
5. Public README and limitations aligned to what was actually built (personal resume wording stays local under `private/`).

## 13.8 MVP prioritisation

**Must have:**

1. Real Toronto inventory ingestion via Data Factory.
2. Fabric notebooks + Environment (GeoPandas).
3. Bronze / Silver / Gold.
4. Asset dimensional model.
5. Data quality rules + quality score.
6. Power BI overview + condition/maintenance + quality pages.
7. Professional documentation.
8. Data Factory end-to-end orchestration.

**High-value differentiators (in MVP for this rich delivery):**

9. Ontario real BCI/rehab integration with explicit matching.
10. IFC metadata extraction in Fabric.
11. BIM component dimension + mapping + governance visuals.
12. Operational reconciliation / freshness KPI.

**Can follow immediately after MVP:**

13. Additional geographies (BC only if real-data rich).
14. Detailed BIM property-set / hierarchy expansion.
15. Elaborate SCD and incremental load automation.
16. Predictive analytics.
17. Full CI/CD.

---

# 14. GITHUB REPOSITORY STRUCTURE

Recommended repository: `infra_asset_intel`

```text
infra_asset_intel/
│
├── README.md
│
├── docs/
│   ├── project_reference.md
│   ├── project-overview.md
│   ├── architecture.md
│   ├── architecture-diagram.png
│   ├── data-model.md
│   ├── data-model-diagram.png
│   ├── data-dictionary.md
│   ├── data-source-register.md
│   ├── data-quality-framework.md
│   ├── bim-ifc-integration.md
│   ├── lineage.md
│   ├── design-decisions.md
│   ├── implementation-plan.md
│   └── limitations.md
│
├── data/
│   ├── sample/                 # small public samples safe to commit
│   └── synthetic/              # generation outputs or seeds (no secrets)
│
├── fabric/
│   ├── environments/
│   │   └── environment.yml     # documented package list for Fabric Environment
│   ├── notebooks/
│   │   ├── nb_ingest_toronto_inventory.ipynb
│   │   ├── nb_ingest_ontario_bridge_conditions.ipynb
│   │   ├── nb_extract_ifc_metadata.ipynb
│   │   ├── nb_generate_synthetic_maintenance.ipynb
│   │   ├── nb_silver_conform_assets.ipynb
│   │   ├── nb_data_quality.ipynb
│   │   └── nb_gold_dimensional_model.ipynb
│   ├── modules/                # shared .py helpers synced to Lakehouse Files
│   ├── sql/
│   │   ├── create_dimensions.sql
│   │   ├── create_facts.sql
│   │   ├── create_mapping_tables.sql
│   │   └── quality_metrics.sql
│   └── pipelines/
│       └── pl_infra_asset_intel.json  # exported pipeline definition if available
│
├── config/
│   ├── asset_types.yaml
│   ├── data_quality_rules.yaml
│   ├── asset_naming_convention.yaml
│   ├── toronto_ontario_matching.yaml
│   └── ifc_mapping.yaml
│
├── powerbi/
│   ├── screenshots/
│   ├── measures/
│   └── documentation/
│
├── tests/
│   ├── test_validation_rules.py      # pure functions where extractable
│   ├── test_ifc_extraction.py
│   ├── test_matching_rules.py
│   └── notebook_assertions.md       # checklist for Fabric assertion cells
│
├── .gitignore
└── private/                          # local-only personal materials (gitignored)
```

Notes:

* There is **no** primary local `requirements.txt` / venv workflow for MVP runtime. `fabric/environments/environment.yml` documents Fabric Environment packages.
* Adapt to actual Fabric workspace export formats and Power BI project formats.
* Do not commit credentials, tokens, private datasets or licensed IFC models without permission.

---

# 15. TESTING AND QUALITY ASSURANCE

Without a local Python runtime as the primary environment, testing emphasises:

1. **Pure-function unit tests** for validation/matching helpers (runnable where a minimal CI Python is available, or executed inside Fabric).
2. **Notebook assertion cells** checking row counts, null rates, key uniqueness and reconciliation.
3. **Gold reconciliation tables** compared to source counts.
4. **Manual analytics checks** for KPI totals.

## 15.1 Functional tests

Test:

* Source schema expectations after inspection.
* Asset identifier validation and duplicate detection.
* Coordinate validation.
* Toronto–Ontario matching rules (including non-matches).
* Synthetic labelling (`IsSynthetic`).
* IFC parsing / GlobalId extraction / property-set extraction.
* Export / Delta write validation.
* Asset/BIM mapping statuses.

## 15.2 Data pipeline tests

Test:

* Bronze record counts.
* Silver accepted vs rejected.
* Gold referential integrity and surrogate key uniqueness.
* Fact-to-dimension relationships.
* Quality log and quarantine creation.
* Pipeline reconciliation fact population.

## 15.3 Analytics tests

Validate asset counts, inspection counts, maintenance totals, overdue inspections, quality scores, BIM mapping percentages and prioritisation calculations against Gold.

---

# 16. SECURITY, GOVERNANCE AND OPERATIONAL CONSIDERATIONS

Although this is a portfolio MVP, demonstrate awareness of enterprise implementation considerations:

* Access control and workspace RBAC.
* Data ownership and source system ownership.
* Data classification and sensitive engineering information.
* Auditability, lineage and version control.
* Source licensing (Toronto / Ontario open licences).
* Data retention, refresh and reprocessing.
* Error handling and pipeline retries.
* Credential management (no secrets in Git; use Fabric connections).

For the portfolio implementation:

* Use public datasets wherever possible.
* Keep secrets out of source code.
* Store configuration in Lakehouse Files / repo config without secrets.
* Clearly document all data limitations and real vs synthetic provenance.

---

# 17. ARCHITECTURE AND PROJECT DOCUMENTATION

Document at an architecture and solution-design level.

## 17.1 Required diagrams

1. Solution architecture (sources → Data Factory → Lakehouse medallion → Power BI).
2. Data flow per source.
3. Enterprise data model (dimensions, facts, mappings, quality).
4. BIM-to-asset relationship.
5. Data lineage (source → Gold → KPI).

## 17.2 Architecture decision records

Document:

* Why bridges were selected.
* Why Microsoft Fabric was selected.
* Why Fabric-native notebooks replaced a local Python environment.
* Why Data Factory is Essential in the MVP.
* Why Toronto + Ontario were selected and BC deferred.
* Why medallion + dimensional modelling.
* Why IFC GlobalIds are mapped rather than treated as enterprise asset IDs.
* Why synthetic records are used only as gap-fill.
* Why condition scores from different methodologies are not automatically combined.
* Why the initial project does not implement a complete digital twin.
* Geometry storage convention (WKT/WKB + lat/lon).
* DirectLake preference for Power BI.

---

# 18. WHAT TO DELIBERATELY EXCLUDE FROM THE INITIAL MVP

Do not spend the MVP window implementing:

* A complete 3D digital twin.
* A custom web application.
* Sophisticated predictive maintenance models.
* Full integration of multiple IFC models / BIM federation.
* Advanced geometry processing / raster workflows.
* Full engineering document management.
* FME integration.
* Real-time streaming.
* Elaborate CI/CD pipelines.
* Production-grade multi-environment promotion.
* Automated structural safety assessments.
* BC or multi-province portfolios without proven real-data richness.
* A separate local conda/venv as a required runtime.

---

# 19. FUTURE DEVELOPMENT ROADMAP

## Phase 1 — Infrastructure Asset Intelligence Platform (this MVP)

Timeline: 4–5 days.

Technology: Microsoft Fabric (Lakehouse, Notebooks, Environment, Data Factory), Python (GeoPandas, IfcOpenShell), SQL/PySpark, Power BI, GeoJSON/Delta.

Capabilities: Toronto inventory, Ontario inspection/rehab enrichment, GIS integration, maintenance analytics (real + synthetic gap-fill), data quality, dimensional modelling, IFC extraction and mapping, orchestrated pipelines, operational reconciliation.

## Phase 2 — BIM / IFC Information Integration (deeper)

More advanced IFC extraction, entity classification, property sets, materials, component hierarchy, BIM-to-GIS integration, richer ISO 19650-inspired information management, component-level inspection/maintenance associations.

## Phase 3 — Infrastructure Digital Twin Foundation

3D bridge visualisation connected to enterprise asset information, condition and maintenance views on components.

## Phase 4 — Predictive Infrastructure Maintenance

Condition forecasting and prioritisation using real historical series where possible. Never present synthetic-based predictions as validated engineering models.

---

# 20. PERSONAL CAREER MATERIALS (NOT IN REMOTE REPO)

Resume bullets, target-role mapping, and outreach drafts are kept **local only** under `private/` (gitignored). They are not part of the published project documentation.

**Public demo:** see README live report URL (Import mode); internal copy uses Direct Lake on SQL (ADR-009).

---

# 21. PROJECT SUCCESS CRITERIA

## 21.1 MVP success criteria

The MVP is demonstrable when:

1. Toronto Bridge Structures successfully ingested via Data Factory into Bronze.
2. Ontario Bridge Conditions ingested and linked only through documented matching rules.
3. Fabric Environment + notebooks perform geo and (preferably) IFC processing — no required local venv.
4. Bronze, Silver and Gold layers exist in the Lakehouse.
5. Documented engineering asset data model is implemented.
6. Data quality validation, quarantine and quality score work.
7. Inspection and maintenance analytics datasets exist (real-first, synthetic labelled).
8. IFC extraction and at least some AssetID ↔ GlobalId mappings exist.
9. Data Factory runs the end-to-end path with retry/failure awareness.
10. Power BI dashboard with spatial analytics and quality/BIM page exists.
11. Operational refresh/reconciliation KPI is visible.
12. Professional GitHub repository and architecture documentation exist.
13. Real vs simulated information is clearly distinguished everywhere.

## 21.2 Demonstration scenarios

1. **Asset inventory** — consolidated Toronto portfolio and map.
2. **Asset condition** — condition analytics with methodology labels.
3. **Inspection management** — overdue inspections and historical BCI where matched.
4. **Maintenance expenditure** — rehab attributes + synthetic work orders, filtered by provenance.
5. **Engineering information quality** — scorecard, exceptions, quarantine.
6. **BIM-to-asset traceability** — AssetID → GlobalId → component.
7. **Source lineage** — source → Bronze → Silver → Gold → KPI.
8. **Pipeline control** — last refresh and reconciliation counts.

---

# 24. IMPORTANT IMPLEMENTATION GUIDELINES FOR AI CODING ASSISTANTS

The project will be developed using an AI-assisted workflow (e.g. Cursor). This document is the primary project specification.

## 24.1 General development principles

* Follow the documented architecture.
* Do not unnecessarily expand scope.
* Prefer modular Fabric notebooks and shared modules.
* Use configuration files for source mappings and validation rules.
* Separate business logic from ingestion logic.
* Preserve source identifiers and lineage.
* Clearly identify synthetic data.
* Use explicit data types.
* Document non-obvious transformation logic.
* Implement error handling.
* Include tests/assertions for important functions.
* Avoid hard-coded credentials.
* Inspect actual source schemas before developing transformations.
* Do not invent IFC entities, property sets or source fields.
* Do not assume all assets have BIM models or verified mappings.
* Do not introduce a local Python environment as a required project dependency.

## 24.2 Architecture implementation principles

Keep these responsibilities separate:

1. Source ingestion (Data Factory Copy).
2. Raw storage (Bronze).
3. Cleansing and standardisation (Silver notebooks).
4. Common asset information model.
5. BIM information extraction.
6. BIM-to-asset mapping.
7. Data quality and governance.
8. Dimensional modelling (Gold).
9. Analytics and reporting (Power BI).
10. Orchestration and operational control (Data Factory + reconciliation facts).

## 24.3 Data modelling principles

* Surrogate keys + natural business keys.
* Explicit relationships and mapping tables.
* Dimensional modelling in Gold.
* Historical inspections preserved.
* No combining incompatible condition methodologies.
* Prefer real Ontario/Toronto facts over synthetic duplicates.

## 24.4 BIM implementation principles

* Use IfcOpenShell in Fabric Environment.
* Preserve GlobalIds; extract property sets dynamically.
* Keep BIM identifiers separate from enterprise asset identifiers.
* Record mapping status and provenance; no unverified-as-confirmed matches.

## 24.5 Data quality principles

* Configurable reusable validation.
* Log failures; quarantine rather than silent drop.
* Maintain reconciliation metrics.
* Distinguish missing, invalid and inconsistent information.

## 24.6 Development workflow

Recommended sequence:

1. Day-0 Fabric Environment + schema + IfcOpenShell spikes.
2. Repository structure and config skeletons.
3. Data Factory Copy → Bronze for Toronto and Ontario.
4. Silver geo/asset conform notebooks.
5. Ontario matching + real inspection/rehab facts.
6. IFC extraction + mapping.
7. Synthetic gap-fill only where needed.
8. Quality + quarantine + scores.
9. Gold dimensional model + reconciliation fact.
10. Wire full Data Factory pipeline.
11. Power BI three pages.
12. Tests/assertions + documentation + demo.

After each major stage: verify counts, schemas, quality results, update docs, confirm prior functionality still works.

## 24.7 AI coding assistant must not

* Invent data sources or download URLs.
* Assume fields without inspecting source schemas.
* Generate false real-world inspection records or present simulated values as actual engineering information.
* Claim ISO 19650 compliance merely because an inspired naming convention is used.
* Claim structural safety assessments.
* Treat IFC GlobalIds as enterprise asset IDs.
* Force false joins between Toronto and Ontario identifiers.
* Introduce unnecessary technologies or a required local Python runtime.
* Build a full digital twin during the MVP.
* Replace the agreed architecture without documenting the reason.
* Remove functionality simply to make implementation easier.

## 24.8 Definition of done

A feature is complete only when:

* Its implementation exists.
* Inputs/outputs are documented.
* Data structures are validated.
* Relevant tests/assertions pass.
* Errors are handled appropriately.
* Limitations are documented.
* It is integrated with the intended downstream component (including pipeline orchestration where applicable).

---

# 25. FINAL PROJECT RECOMMENDATION

The recommended project is an Infrastructure Asset Intelligence & Lifecycle Analytics Platform focused initially on City of Toronto bridges and culverts, enriched with Ontario Bridge Conditions where honest matching is possible.

It should combine infrastructure asset management, Fabric-native enterprise data engineering, spatial data integration, BIM/IFC information management, data governance and business intelligence.

The strongest differentiator is not the Power BI dashboard alone.

It is the complete information management journey:

**Fragmented engineering data → Fabric Data Factory + Lakehouse (Bronze → Silver → Gold) → Governed Infrastructure Asset Information Model → BIM-to-asset traceability → Lifecycle analytics → Management decision support.**

The 4–5 day implementation should establish a rich, orchestrated data engineering and analytics foundation — maximising real public data, labelling any synthetic gap-fill, and demonstrating IFC integration architecturally from day one.

Present the project as an example of how enterprise data engineering and information architecture create practical value in a civil engineering and infrastructure consulting environment.

---

## Guiding recommendations (preserve throughout development)

1. Do not compromise enterprise architecture for speed. Even if some components are simulated, architecture, data model, lineage and governance should be designed properly.
2. Make IFC integration demonstrable — extract actual IFC objects and link at least some to enterprise asset identifiers.
3. Keep provenance clear for every dataset: real Toronto, real Ontario, synthetic gap-fill, and derived indicators must be distinguishable.
4. Build for extensibility, not premature complexity — multiple municipalities and IFC models later without redesign.
5. Stay Fabric-native — notebooks + Environment + Data Factory; no required local Python environment.

---

**END OF PROJECT REFERENCE DOCUMENT**
