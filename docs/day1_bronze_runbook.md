# Day 1 — Bronze landing runbook (Fabric)

Prerequisites: Day-0 portal steps complete (workspace, Lakehouse, Environment, config, IFC upload).

## 1. Sync repo code into the Lakehouse

Upload these folders/files into the Lakehouse:

| Repo path | Lakehouse path |
| ----- | ----- |
| `fabric/modules/*.py` | `Files/modules/` |
| `config/*.yaml` | `Files/config/` (if not already) |
| Notebook sources below | Create Fabric notebooks and paste contents |

Notebook sources:

* [`fabric/notebooks/nb_ingest_toronto_inventory.py`](../fabric/notebooks/nb_ingest_toronto_inventory.py)
* [`fabric/notebooks/nb_ingest_ontario_bridge_conditions.py`](../fabric/notebooks/nb_ingest_ontario_bridge_conditions.py)
* [`fabric/notebooks/nb_bronze_ifc_inventory.py`](../fabric/notebooks/nb_bronze_ifc_inventory.py)

For each notebook in Fabric:

1. New Notebook → attach Lakehouse `lh_infra_asset_intel`
2. Attach Environment `env-infra-geo-bim`
3. Paste cells from the `.py` file (`# %%` marks cell breaks)
4. Add notebook parameter `pipeline_run_id` (string, default empty) for Data Factory

## 2. Manual first run (recommended before pipeline)

Run in order:

1. `nb_ingest_toronto_inventory` — should create `bronze_toronto_bridge_structure`
2. `nb_ingest_ontario_bridge_conditions` — should create `bronze_ontario_bridge_conditions`
3. `nb_bronze_ifc_inventory` — verifies IFC under `Files/bronze/ifc/` and smoke-tests IfcOpenShell

Also created/appended:

* `bronze_ingestion_log`
* `bronze_source_profile`

### If Ontario notebook fails with OneLake HEAD 400 / Bad Request

Symptom: `Operation failed: "Bad Request", 400, HEAD, .../Files/bronze/ontario/....csv`

Cause: Spark `read.csv("/lakehouse/default/Files/...")` often cannot HEAD a file just written via Python.

Fix: Use the updated notebook that **downloads with Python → `pandas.read_csv` → `spark.createDataFrame`** (no Spark file read). Re-paste [`nb_ingest_ontario_bridge_conditions.py`](../fabric/notebooks/nb_ingest_ontario_bridge_conditions.py) into Fabric and re-run.

### If Ontario fails with DELTA_INVALID_CHARACTERS_IN_COLUMN_NAMES

Cause: Ontario headers contain spaces / `()` / `°` / `/`, which Delta rejects.

Fix: Re-upload `fabric/modules/column_names.py` to `Files/modules/` and re-paste the Ontario notebook. Delta columns are sanitized (e.g. `ID (SITE N°)` → `ID_SITE_N`); originals remain in the raw CSV and in `bronze_source_profile.SourceColumnRenameMapJson`.

### If Toronto download fails inside Fabric

1. Export GeoJSON/CSV from ArcGIS Hub / REST export in browser
2. Upload to `Files/bronze/toronto/`
3. Temporarily adjust the Toronto notebook to read the staged file instead of live REST (or add a Copy activity from that file)

### If IFC notebook fails with CANNOT_DETERMINE_TYPE

Cause: `spark.createDataFrame([{...}])` cannot infer types when fields are `None` (e.g. schema version before open succeeds).

Fix: Re-upload `fabric/modules/ingestion_meta.py` and re-paste [`nb_bronze_ifc_inventory.py`](../fabric/notebooks/nb_bronze_ifc_inventory.py) (nulls coerced to `""` / `0`).

### If IFC is still zipped

Extract so at least one `.ifc` exists under `Files/bronze/ifc/` before Day 2 extraction.

## 3. Data Factory pipeline `pl_infra_asset_intel` (Day 1 slice)

Create a pipeline with **Notebook** activities (Copy optional once files are staged):

```text
nb_ingest_toronto_inventory
        → nb_ingest_ontario_bridge_conditions
                → nb_bronze_ifc_inventory
```

Settings:

* Pass `@pipeline().RunId` into each notebook as `pipeline_run_id`
* Retry = 1–2 on notebook activities
* On failure: mark pipeline failed (Teams notify optional)

Ontario can alternatively use a **Copy** activity from the public CSV URL into `Files/bronze/ontario/`, then a thinner notebook that only profiles/loads Delta. Day-1 notebooks already download + load for simplicity.

## 4. Exit checklist

- [ ] `bronze_toronto_bridge_structure` has rows; `STR_ID` present
- [ ] `bronze_ontario_bridge_conditions` has rows; `ID (SITE N°)` present
- [ ] IFC file visible under `Files/bronze/ifc/`
- [ ] `bronze_ingestion_log` has three source rows for the run
- [ ] `bronze_source_profile` captured column lists
- [ ] Pipeline (or documented manual sequence) completed successfully
- [ ] Real vs synthetic strategy acknowledged (see source register — no synthetic landed on Day 1)

## 5. After Day 1

Proceed to Day 2: Silver conform, Ontario matching, IFC extract, quality — per [`implementation-plan.md`](implementation-plan.md).
