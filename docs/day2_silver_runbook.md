# Day 2 — Silver, IFC, quality runbook (Fabric)

Prerequisites: Day 1 Bronze tables exist (`bronze_toronto_bridge_structure`, `bronze_ontario_bridge_conditions`, IFC under `Files/bronze/ifc/`).

## 1. Sync updated modules + config

Upload **all** of `fabric/modules/*.py` to `Files/modules/` (overwrite), including `matching.py`, `condition_utils.py`, `spark_typed.py`, `table_schemas.py`, `ifc_category_map.py`.  
There is **no** `risk_screening.py` (removed).

Sync `config/*.yaml` → `Files/config/` (matching rules: Verified = manual-only; Toronto-complete unmatched policy).

## 2. Create / update Fabric notebooks

Paste from repo (`# %%` = cell breaks). Attach Lakehouse + Environment `env-infra-geo-bim`.

| Order | Notebook source | Writes |
| ----: | ----- | ----- |
| 1 | `nb_silver_conform_assets.py` | `silver_asset`, quarantine flags |
| 2 | `nb_ontario_match_and_enrich.py` | `silver_asset_source_map`, `silver_inspection`, `silver_maintenance` (real rehab) |
| 3 | `nb_extract_ifc_metadata.py` | `bronze_ifc_extract`, `silver_bim_component`, `silver_bridge_asset_bim_mapping` |
| 4 | `nb_generate_synthetic_maintenance.py` | rebuilds `silver_maintenance` = real + synthetic |
| 5 | `nb_data_quality.py` | `DataQualityLog`, `DataQuarantine`, `silver_asset_quality_score` |

Optional parameter on each: `pipeline_run_id`.

## 3. Run order (manual first)

```text
nb_silver_conform_assets
  → nb_ontario_match_and_enrich
  → nb_extract_ifc_metadata
  → nb_generate_synthetic_maintenance
  → nb_data_quality
```

### Notes

* `DataQuarantine` is only populated for **Critical/High** issues (e.g. missing/duplicate IDs, invalid coordinates, bad BIM refs). **Medium/Low** findings go to `DataQualityLog` only. If your portfolio was clean on High/Critical rules, the table could previously be missing — current notebooks always create it (possibly 0 rows).
* Ontario matching never uses `STR_ID == site id`. Output is **Toronto-complete** (one map row per Toronto asset). Statuses: `Candidate` / `Unmatched` / `Verified` (Verified **only** via config overrides).
* Matching uses accuracy-first multi-signal one-to-one resolution (`MultiSignal_MutualBest`): 300 m geographic search radius, weighted proximity/name/type/year scoring (missing year excluded from denominator), Bridge-vs-Culvert conflict rejection, mutual-best 1:1 assignment (zero duplicate Ontario sites), and an ambiguity margin between the best and second-best candidates. Per-signal audit scores and rejection reasons are written to `Notes` (no schema changes). Thresholds and weights live in `config/toronto_ontario_matching.yaml`.
* Map is Toronto-complete (~1,829 rows); watch **Candidate+Verified** and **Duplicate Ontario assignments (must be 0)** in the notebook diagnostics.
* After matching, a missing Toronto `YEAR_BUILT` is filled from the matched Ontario record (ADR-013) and `silver_asset` is rewritten; the notebook prints how many years were filled. Matching itself always uses Toronto's source year (restored from Bronze).
* Expect many Unmatched Toronto rows: Ontario BCI is primarily provincial/MTO inventory.
* `Owner` on silver_asset comes from Toronto `CON_AGENCY` (no ManagingOrganisation).
* IFC→asset mappings seeded as **Candidate** demo links (Ontario TYPE/MATERIAL heuristic) — not as-built Toronto BIM. Bridges only (culverts excluded); IFC components are categorised by IfcType first; component choice is deterministic and span-aware (ADR-014). The notebook prints the IfcType→category counts, Ontario span columns found, culverts excluded and span-aware picks — review these after each run. Re-sync `config/ifc_mapping.yaml` and `fabric/modules/ifc_category_map.py` to the Lakehouse.
* Synthetic enrichment writes `*_SYN` fields on **real rehab** rows (and optional WorkOrder generators); Gold surfaces `CostIsSynthetic`.
* If IFC extract fails on `ifcopenshell.util.element`, ensure Environment has a recent IfcOpenShell; property sets can be empty and components still land.

## 4. Extend Data Factory pipeline

Append Day 2 notebook activities after Day 1:

```text
… Day1 notebooks …
  → nb_silver_conform_assets
  → nb_ontario_match_and_enrich
  → nb_extract_ifc_metadata
  → nb_generate_synthetic_maintenance
  → nb_data_quality
```

Pass `@pipeline().RunId` as `pipeline_run_id`. Retry = 1–2.

## 5. Exit checklist

- [ ] `silver_asset` row count ≈ Toronto bronze
- [ ] `silver_asset_source_map` row count ≈ `silver_asset` (Toronto-complete); Candidate / Unmatched / optional Verified
- [ ] `silver_inspection` has Toronto rows; Ontario history only for Candidate/Verified assets
- [ ] `silver_maintenance` has `RehabAttribute` with optional `*_SYN` enrichment and/or WorkOrder rows
- [ ] `silver_bim_component` populated from IFC
- [ ] `DataQualityLog` + `DataQuarantine` (possibly empty) + `silver_asset_quality_score` populated
- [ ] Pipeline or documented manual sequence completed

## 6. Next

Day 3 — Gold dimensional model (`nb_gold_dimensional_model`) per [`implementation-plan.md`](implementation-plan.md).
