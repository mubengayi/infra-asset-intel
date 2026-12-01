# Solution architecture

```mermaid
flowchart TB
  subgraph sources [Sources]
    TOR[Toronto_Bridge_Structure]
    ON[Ontario_Bridge_Conditions]
    IFC[IFC_Sample_ViadottoAcerno]
  end

  subgraph fabric [Microsoft_Fabric]
    DF[Data_Factory_Pipeline]
    ENV[Environment_env_infra_geo_bim]
    NB[Fabric_Notebooks]
    LH[Lakehouse_OneLake]
    subgraph medallion [Medallion]
      BR[Bronze]
      SV[Silver]
      GD[Gold]
    end
  end

  PBI[Power_BI_Report]

  TOR --> DF
  ON --> DF
  IFC --> DF
  DF --> BR
  BR --> NB
  ENV --> NB
  NB --> SV
  SV --> NB
  NB --> GD
  BR --> LH
  SV --> LH
  GD --> LH
  GD --> PBI
```

## Runtime principles

* No local Python venv — notebooks + published Fabric Environment.
* Data Factory orchestrates notebook sequence (Day 1–3).
* Real data preferred; synthetic maintenance labelled `IsSynthetic=true`.
* Ontario links use explicit mapping statuses (Toronto-complete; Verified = manual only; never blind ID join).
* `DimAsset[Condition]` = Toronto published as-is; `ConditionCategory` = BCI bands when matched, else normalised Toronto → Good/Fair/Poor/Unknown.
* No composite risk/priority fact table.
* IFC↔asset links are demonstrative unless Verified.

See also: [`project_reference.md`](project_reference.md), [`design-decisions.md`](design-decisions.md).
