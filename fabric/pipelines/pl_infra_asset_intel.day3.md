# Pipeline stub — `pl_infra_asset_intel` (through Day 3)

| Order | Name |
| ----: | ----- |
| 1 | `nb_ingest_toronto_inventory` |
| 2 | `nb_ingest_ontario_bridge_conditions` |
| 3 | `nb_bronze_ifc_inventory` |
| 4 | `nb_silver_conform_assets` |
| 5 | `nb_ontario_match_and_enrich` |
| 6 | `nb_extract_ifc_metadata` |
| 7 | `nb_generate_synthetic_maintenance` |
| 8 | `nb_data_quality` |
| 9 | `nb_gold_dimensional_model` |

```text
pipeline_run_id = @pipeline().RunId
```

Retry: 2 on notebook activities.
