# Pipeline stub — `pl_infra_asset_intel` (Day 1)

Fabric Data Factory pipelines are authored in the portal. Use this as the activity contract when building `pl_infra_asset_intel`.

## Parameters

| Name | Type | Value |
| ----- | ----- | ----- |
| (none required beyond system) | | Use `@pipeline().RunId` as notebook `pipeline_run_id` |

## Activities (Day 1)

| Order | Name | Type | Notebook / source | Depends on |
| ----: | ----- | ----- | ----- | ----- |
| 1 | `nb_ingest_toronto_inventory` | Notebook | `nb_ingest_toronto_inventory` | — |
| 2 | `nb_ingest_ontario_bridge_conditions` | Notebook | `nb_ingest_ontario_bridge_conditions` | 1 success |
| 3 | `nb_bronze_ifc_inventory` | Notebook | `nb_bronze_ifc_inventory` | 2 success |

## Notebook base parameters

For each Notebook activity → Base parameters:

```text
pipeline_run_id = @pipeline().RunId
```

## Retry

* Notebook activities: Retry = 2, interval 30–60s

## Expected Lakehouse outputs

* Tables: `bronze_toronto_bridge_structure`, `bronze_ontario_bridge_conditions`, `bronze_ingestion_log`, `bronze_source_profile`
* Files: `Files/bronze/toronto/*.json`, `Files/bronze/ontario/*.csv`, `Files/bronze/ifc/*`

## Later days (do not build yet)

Copy → Silver → IFC extract → synthetic → quality → Gold activities will append to this pipeline.
