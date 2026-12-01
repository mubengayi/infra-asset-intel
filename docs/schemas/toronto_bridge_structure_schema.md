# Schema snapshot — City of Toronto Bridge Structure

**Captured:** 2026-11-26  
**Layer:** Bridge Structure (FeatureServer layer ID 3)  
**Endpoint:** `https://gis.toronto.ca/arcgis/rest/services/cot_geospatial24/FeatureServer/3`  
**Layer metadata file:** [`toronto_bridge_structure_layer.json`](toronto_bridge_structure_layer.json)  
**Geometry type:** `esriGeometryPoint`  
**Service spatial reference:** WKID 102100 / 3857 (Web Mercator)  
**Source spatial reference:** WKID 2147 / 2952 (NAD83 CSRS MTM 10)  
**Max record count:** 2000  
**Capabilities:** Query  
**Supported export formats:** sqlite, filegdb, shapefile, csv, geojson  

## Description (from service)

Bridges with span ≥ 3 m, culverts with opening ≥ 3 m, and elevated components of the F.G. Gardiner Expressway. Includes structure id, location, year built, condition, last/next inspection year.

## Fields (live `fields` array)

| Name | Type | Length | Notes |
| ----- | ----- | ----: | ----- |
| OBJECTID | OID | | Primary object id |
| STR_ID | String | 50 | Source structure identifier (business key) |
| STR_TYPE | String | 10 | Structure type |
| STR_USE | String | 25 | Structure use |
| LOC_DESC | String | 250 | Location description |
| YEAR_BUILT | String | 15 | Construction year (string in source) |
| CONDITION | String | 250 | Condition category (e.g. Good/Fair/Poor — confirm distinct values on ingest) |
| LAST_INSP | String | 4 | Last inspection year |
| VALI_YEAR | String | 4 | Validation year |
| NEXT_INSP | String | 4 | Next inspection year |
| CON_AGENCY | String | 250 | Construction / owner agency context |
| CON_METHOD | String | 250 | Construction method |
| CATEGORY | String | 250 | Category |
| WARD_NO | SmallInteger | | Ward number |
| WARD_NAME | String | 50 | Ward name (display field) |
| X | Double | | Projected X |
| Y | Double | | Projected Y |
| LONGITUDE | Double | | WGS84 longitude (prefer for analytics) |
| LATITUDE | Double | | WGS84 latitude (prefer for analytics) |
| PHOTO_THUM | String | 250 | Thumbnail photo URL |
| PHOTO_MAIN | String | 250 | Main photo URL |
| WESS_DIST | SmallInteger | | |
| VERT_CLEAR | Single | | Vertical clearance |
| SHAPE | Geometry | | Point geometry |

## Implementation notes

* Treat published field list as source of truth; do not invent columns.
* Prefer `LONGITUDE`/`LATITUDE` for EPSG:4326 analytics; still store CRS metadata.
* `YEAR_BUILT`, `LAST_INSP`, `NEXT_INSP` are strings in source — parse carefully in Silver.
* `STR_ID` is the Toronto source business key (`SourceAssetID`).
* Ad-hoc REST query samples may time out under load from some networks; layer metadata (`?f=pjson`) is reliable.
* For Bronze, prefer Data Factory Copy or a staged GeoJSON/CSV landed in Lakehouse Files rather than interactive query pagination alone.
