# IFC sample selection

**Status:** Selected for MVP (file to be uploaded to Fabric Lakehouse on Day 0/1)  
**Date:** 2026-11-26

## Preferred sample

| Item | Value |
| ----- | ----- |
| Source | buildingSMART IFC4.x Implementers Forum |
| Repository | https://github.com/buildingSMART/IFC4.x-IF |
| Path | `IFC-files/ACCA/Bridge-for-MINnD` |
| Package | `Viadotto Acerno.zip` (~8.4 MB) |
| Download URL | https://raw.githubusercontent.com/buildingSMART/IFC4.x-IF/main/IFC-files/ACCA/Bridge-for-MINnD/Viadotto%20Acerno.zip |
| Expected schema | IFC4X3_ADD2 (confirm after open with IfcOpenShell) |
| Why chosen | Public bridge IFC sample aligned to IFC 4.3 infrastructure concepts |

Listing captured in [`ifc_bridge_github_listing.json`](ifc_bridge_github_listing.json).

## Lakehouse landing target

```text
Files/bronze/ifc/Viadotto_Acerno/
  (extracted .ifc from zip)
```

Do **not** commit the large zip/IFC binary to Git by default (see `.gitignore`). Keep pointer docs here; store the working file in OneLake.

## Limitations (must document in demo)

* Sample is **not** a City of Toronto bridge model.
* AssetID ↔ GlobalId links are **architectural demonstration mappings**, not as-built municipal BIM handover.
* Confirm actual entities/property sets from the file; do not invent IfcBridge presence.

## Day-0 spike checklist

1. Download zip and extract `.ifc` into Lakehouse `Files/bronze/ifc/`.
2. In Fabric notebook with Environment `env-infra-geo-bim`:
   ```python
   import ifcopenshell
   model = ifcopenshell.open(path)
   print(model.schema)
   print(len(model.by_type("IfcProduct")))
   ```
3. Record schema version + entity counts in `docs/design-decisions.md` ADR-008 spike log.
4. If import fails, enable pre-extracted Parquet fallback per implementation plan.
