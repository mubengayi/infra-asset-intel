# Pipeline stub — `pl_infra_asset_intel` (through Day 2)

## Activity order

| Order | Name | Type |
| ----: | ----- | ----- |
| 1 | `nb_ingest_toronto_inventory` | Notebook |
| 2 | `nb_ingest_ontario_bridge_conditions` | Notebook |
| 3 | `nb_bronze_ifc_inventory` | Notebook |
| 4 | `nb_silver_conform_assets` | Notebook |
| 5 | `nb_ontario_match_and_enrich` | Notebook |
| 6 | `nb_extract_ifc_metadata` | Notebook |
| 7 | `nb_generate_synthetic_maintenance` | Notebook |
| 8 | `nb_data_quality` | Notebook |

Each notebook parameter:

```text
pipeline_run_id = @pipeline().RunId
```

Retry: 2 on notebook activities.
